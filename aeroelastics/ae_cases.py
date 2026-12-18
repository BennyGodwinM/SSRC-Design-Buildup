"""Case builders and aero-relief helpers for Rev E aeroelastics."""
import numpy as np, sys, os
from surfaces import *
from ae_core import *
from ssrc.stability import _cla_surface

S, P, R, d, FEA = surfaces()
def r_fus(x): return float(np.interp(x, d.x, d.r))

def f3d_for(g):
    """3-D relief factor CLa_3D / strip slope (strip slope = 4 kappa / M).  Clipped to 1."""
    def f(M, kap):
        cl3 = _cla_surface(max(M, 0.3), g["ar"], g["sweep_le"], g["taper"]); strip = 4*kap/M
        return float(min(cl3/strip, 1.0))
    return f

def fin_panel(E_scale=1.0, k_root=None, k_twist=None, **kw):
    fs = P["fin_structure"]; g = S["fin"][0]
    pa = Panel(g, 1, 1, layup=dict(ts=fs["ts_mm"]*1e-3, sp=fs["spar_cap_mm"]*1e-3, sp_x0=fs["spar_x0"], sp_x1=fs["spar_x1"], E_s=70e9, rho_s=1550, rho_c=75, mass_panel=0.496), E_scale=E_scale, **kw)
    _attach(pa, k_root, k_twist); return pa

def wing_panel(E_scale=1.0, k_root=None, k_twist=None, mass_factor=1.0, **kw):
    g = S["wing"][0]; y0 = kw.pop("y0", r_fus(g["x_le"]+0.5*g["cr"]))
    ts = P["wing_structure"]["ts_mm"]*1e-3
    base = Panel(g, 1, 1, y0=y0, layup=dict(ts=ts, E_s=70e9, rho_s=1550, rho_c=75), **kw)
    skin_mass = base.mass()
    pa = Panel(g, 1, 1, y0=y0, layup=dict(ts=ts, E_s=70e9, rho_s=1550, rho_c=75, mass_panel=skin_mass*1.4*mass_factor), E_scale=E_scale, **kw)   # +40 % for ribs/spars/bond lines (ASSUMED)
    _attach(pa, k_root, k_twist); return pa

def _attach(pa, k_root, k_twist):
    if k_root is not None: pa.add_bend("root_bend", k_root)
    if k_twist is not None:
        xr = pa.x0 + 0.5*pa.cr; pa.add_rigid("root_twist", xr, k=k_twist)

def canard_panel(k_hinge=300.0, hinge_frac=0.30, E_scale=1.0, y0=None, mass_balance_frac=0.0, **kw):
    """all-moving canard: exposed panel from the fuselage wall, rigid pitch about a spanwise hinge at hinge_frac of the ROOT chord"""
    g = S["canard"][0]; y0 = r_fus(g["x_le"]) if y0 is None else y0
    pa = Panel(g, FEA["canard_panel"]["E_eq"], FEA["canard_panel"]["rho"], y0=y0, E_scale=E_scale, **kw)
    # per-panel mass: FEA 0.114 kg for the panel from the centreline; exposed part scaled by area
    xh = g["x_le"] + hinge_frac*g["cr"] + g["sweep_le"]*0   # straight spanwise hinge line at constant x (shaft normal to the flow)
    pa.hinge_x = xh
    pa.add_rigid("pitch", xh, k=k_hinge)
    return pa

def elevon_panel(k_servo=60.0, E_scale=1.0, cf=0.25, y_in=0.30, y_out=0.95, mass_balance=0.0, **kw):
    g = S["wing"][0]; wp = wing_panel(E_scale=E_scale, **kw); semi = g["semi"]
    ylo = wp.y0 + y_in*(semi-wp.y0); yhi = wp.y0 + y_out*(semi-wp.y0)
    xh = lambda Y: wp.xle(Y) + (1-cf)*wp.chord(Y)
    wp.add_rigid("elevon", None, y_lo=ylo, y_hi=yhi, x_from=True, k=k_servo, hinge_x_of_y=xh)
    wp.elevon_span = (ylo, yhi); wp.cf = cf; wp.mass_balance = mass_balance; return wp

# ------------------------------------------------------------------ static aeroelastics
def cla_fun(g):
    def f(M):
        Mc = M if M >= 1.0 else min(max(M, 0.3), 0.95)
        return _cla_surface(Mc, g["ar"], g["sweep_le"], g["taper"])
    return f

def canard_static(hinge_frac, k_hinge, M, h, g=None):
    """All-moving canard, per panel (rigid-pitch DOF only, elastic modes at >2 kHz): aero hinge stiffness
    dH/dtheta = q CLa_3D(M) * Sum(c(y) (x_ac(y)-x_h) dy)  (positive = restoring).  Returns net stiffness, divergence q, hinge moment per rad."""
    g = S["canard"][0] if g is None else g
    pa = canard_panel(k_hinge=k_hinge, hinge_frac=hinge_frac)
    T, p, rho, a = isa(h); V = M*a; q = 0.5*rho*V*V; cla = cla_fun(g)(M); xl = ac_frac(M)
    Y, dy, c, Wv, WX = pa.line_basis(xl); xac = pa.xle(Y) + xl*c
    arm_int = float(np.sum(c*(xac-pa.hinge_x)*dy))              # m^2 (first moment of strip area about hinge)
    k_aero = q*cla*arm_int
    Sp = float(np.sum(c*dy))
    return dict(q=q, k_aero=k_aero, k_net=k_hinge+k_aero, area_panel=Sp, cla=cla, xac_over_c=xl, arm_int=arm_int)


def flap_panel(kind="elevon", cf=0.25, arm=0.5, k=60.0, balance="as_built", y_in=0.30, y_out=0.95, E_scale=1.0):
    """Flap on the wing (elevon) or fin (rudder).  Flap = last cf*chord; 'arm' = hinge-to-flap-load-centre distance as a fraction of cf (0.5 = hinge at the
    flap leading edge, 0.3 = hinge set back 0.2 cf: aerodynamic balance, 0.2 cf of the flap is ahead of the hinge).
    balance: 'as_built' (flap mass distributed like the skin) or 'zero' (lead added ahead of the hinge so static unbalance about the hinge = 0).
    Returns panel, info (static unbalance S [kg m], balance mass [kg])."""
    pa = wing_panel(E_scale=E_scale) if kind == "elevon" else fin_panel(E_scale=E_scale)
    semi = pa.semi; ylo = pa.y0 + y_in*(semi-pa.y0); yhi = pa.y0 + y_out*(semi-pa.y0)
    xh = lambda Y: pa.xle(Y) + (1-cf*(1-(0.5-arm)/0.5*0.4*0.0) + (0.5-arm)*cf)*pa.chord(Y) if False else pa.xle(Y) + (1-cf + (0.5-arm)*cf)*pa.chord(Y)
    xlo = lambda Y: pa.xle(Y) + (1-cf)*pa.chord(Y)
    reg = (pa.Yp >= ylo) & (pa.Yp <= yhi) & (pa.Xp >= xlo(pa.Yp))
    hx = xh(pa.Yp); S = float(np.sum(pa.W*pa.mg*(pa.Xp-hx)*reg)); mb = 0.0
    if balance == "zero" and S > 0:
        # lead in a strip 0.4 cf wide immediately ahead of the hinge over the flap span (a realistic spanwise balance weight)
        bal = (pa.Yp >= ylo) & (pa.Yp <= yhi) & (pa.Xp < hx) & (pa.Xp >= hx - 0.4*cf*pa.chord(pa.Yp))
        area_arm = float(np.sum(pa.W*(hx-pa.Xp)*bal)); e = S/area_arm; pa.mg = pa.mg + e*bal; mb = float(np.sum(pa.W*e*bal))
    xfrom = (lambda Y: np.minimum(xlo(Y), xh(Y) - 0.4*cf*pa.chord(Y))) if balance == "zero" else xlo     # balance weight rotates with the flap
    pa.add_rigid("flap", None, y_lo=ylo, y_hi=yhi, x_from=xfrom, k=k, hinge_x_of_y=xh)
    pa.flap_span = (ylo, yhi); pa.cf = cf
    return pa, dict(S_kgm=S, balance_mass_kg=mb, flap_mass_kg=float(np.sum(pa.W*pa.mg*reg)))
