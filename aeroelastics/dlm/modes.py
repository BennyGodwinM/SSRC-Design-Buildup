"""FE-calibrated modal models for the DLM flutter runs (Ritz panels from ../ae_core.py scaled to the FE frequencies of the structures threads)."""
import sys, os, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); AE = os.path.dirname(HERE); ROOT = os.path.dirname(AE)
sys.path.insert(0, AE)
from ae_cases import S, P, FEA, fin_panel, wing_panel, elevon_panel, r_fus, d
from ae_core import Panel, modal, isa
from ae_beam import beam

FE_FIN_F1 = 89.7        # fin/results/fea.json (clamped, CalculiX S8R composite shell)
FE_FIN_SWEEP = [(64242., 89.7), (19273., 78.4), (12848., 72.7), (9636., 68.0), (6424., 61.0), (3212., 48.5)]   # (K_theta row, f1) fin/results/fea_installed.json
K_FUS_FIN = 53.7e3; K_JOINT_FIN = 810e3       # fuselage FE roll-couple stiffness (fuselage/data/finroot_lean2.json), fin joint (fin/results/attach.json) [N m/rad]
FE_WING_F1 = 209.3; FE_WING_MASS = 0.2093      # wingstruct/out/wing_structure_results.json modal, exposed half-wing
Y_BODY = 0.12                                   # wingstruct root station
FE_CANARD_F1 = 1726.0                           # analysis/canard/fea.json (PR #35)
FE_FUS_F1 = 58.6                                # fuselage/data/sizing_lean2.json f_bending_Hz[0]
CANARD_PIVOT_X = 0.757                          # params/canard_act.json (PR #35)
CANARD_I_PAIR = 2.5585e-5                       # kg m^2, total pitch inertia of the canard assembly, analysis/canard/sizing.json

def f1(pa):
    K, M = pa.matrices(); return float(modal(K, M)[0][0])

def solve_scale(build, target, lo=0.02, hi=5.0):
    for _ in range(50):
        mid = np.sqrt(lo*hi)
        if f1(build(mid)) < target: lo = mid
        else: hi = mid
    return float(np.sqrt(lo*hi))

def fin(ratio_f1=1.0, k_root=None):
    """FE-calibrated fin: E scaled so clamped f1 = 89.7 Hz; root bending spring k_root (twist spring k/2) or set by installed f1 ratio"""
    s = solve_scale(lambda e: fin_panel(E_scale=e), FE_FIN_F1)
    if k_root is None and ratio_f1 < 1.0:
        lo, hi = 1.0, 1e7
        for _ in range(60):
            mid = np.sqrt(lo*hi); pa = fin_panel(E_scale=s, k_root=mid, k_twist=mid*0.5)
            if f1(pa) < ratio_f1*FE_FIN_F1: lo = mid
            else: hi = mid
        k_root = float(np.sqrt(lo*hi))
    pa = fin_panel(E_scale=s, k_root=k_root, k_twist=None if k_root is None else k_root*0.5) if k_root else fin_panel(E_scale=s)
    pa.k_root = k_root; pa.E_scale = s; return pa

def fin_installed_ratio():
    """installed f1 / clamped f1 from FE data: series of FE root-row stiffness (64.2 kN m/rad nominal), fuselage and joint stiffness, interpolated in the FE sweep"""
    Ks = 1/(1/FE_FIN_SWEEP[0][0] + 1/K_FUS_FIN + 1/K_JOINT_FIN)
    Kx = [k for k, f in FE_FIN_SWEEP][::-1]; fx = [f for k, f in FE_FIN_SWEEP][::-1]
    f = float(np.interp(Ks, Kx, fx)); return f/FE_FIN_F1, f, Ks

def wing(k_servo=300.0, ratio_f1=1.0, elevon=True, mass_match=True):
    """wing (+ elevon DOF) calibrated to the wingstruct FE: exposed-half mass 0.2093 kg and f1 = 209.3 Hz with a stiff elevon hinge"""
    mf = 1.0
    if mass_match:
        mf = FE_WING_MASS/wing_panel(y0=Y_BODY).mass()
    s = solve_scale(lambda e: wing_panel(E_scale=e, mass_factor=mf, y0=Y_BODY), FE_WING_F1)
    kw = dict(E_scale=s, mass_factor=mf, y0=Y_BODY)
    if elevon: pa = elevon_panel(k_servo=k_servo, **kw)
    else: pa = wing_panel(**kw)
    pa.E_scale = s; pa.mass_factor = mf; return pa

def wing_with_root(ratio, k_servo=300.0):
    """wing with a root bending spring chosen so that the first mode drops to ratio x clamped (engine cut-out / carry-through compliance bracket)"""
    base = wing(k_servo=k_servo); f0 = f1(base); s, mf = base.E_scale, base.mass_factor
    lo, hi = 1.0, 1e8
    for _ in range(60):
        mid = np.sqrt(lo*hi); pa = elevon_panel(k_servo=k_servo, E_scale=s, mass_factor=mf, y0=Y_BODY, k_root=mid, k_twist=mid*0.5)
        if f1(pa) < ratio*f0: lo = mid
        else: hi = mid
    kr = float(np.sqrt(lo*hi)); pa = elevon_panel(k_servo=k_servo, E_scale=s, mass_factor=mf, y0=Y_BODY, k_root=kr, k_twist=kr*0.5); pa.k_root = kr; return pa

def canard(K_pair=100.0):
    """exposed canard panel (FE: E_eq 50.6 GPa, rho 1425, f1 1726 Hz) with rigid pitch about the fixed pivot x = 0.757 m; K_pair = servo+shaft stiffness of the pair [N m/rad]
    (each panel carries half of K and half of the assembly inertia)"""
    g = S["canard"][0]; pa = Panel(g, 50.586e9, 1424.9, y0=r_fus(g["x_le"])); pa.hinge_x = CANARD_PIVOT_X
    pa.add_rigid("pitch", CANARD_PIVOT_X, k=0.5*K_pair)
    return pa

def canard_extra_inertia(pa):
    K, M = pa.matrices(); I_pan = M[-1, -1]; return max(0.5*CANARD_I_PAIR - I_pan, 0.0), I_pan

def fuselage(f1_target=FE_FUS_F1):
    """free-free beam, shell thickness tuned so f1 equals the fuselage FE bending frequency"""
    lo, hi = 0.2e-3, 3e-3
    for _ in range(40):
        mid = 0.5*(lo+hi)
        if beam(t_eff=mid)["f"][0] < f1_target: lo = mid
        else: hi = mid
    return beam(t_eff=0.5*(lo+hi)), 0.5*(lo+hi)

# ------------------------------------------------------------------ basis evaluation at arbitrary points
def basis_at(pa, X, Y):
    """all Ritz/rigid basis functions: returns W, WX of shape (nbasis, npts)"""
    X = np.asarray(X, float); Y = np.asarray(Y, float); nb = len(pa.B)
    W = np.zeros((nb, X.size)); WX = np.zeros_like(W)
    Xn = (X-pa.x0)/pa.bnorm; Yn = (Y-pa.y0)/pa.L
    for i, b in enumerate(pa.B):
        sp = b.get("spec")
        if sp is None:
            m, n = divmod(i, pa.nn); a = m+2
            W[i] = Yn**a*Xn**n; WX[i] = Yn**a*(n*Xn**(n-1) if n > 0 else 0*Xn)/pa.bnorm
        elif sp[0] == "bend": W[i] = Y-pa.y0
        else:
            _, hx, hxf, ylo, yhi, xfrom = sp
            xh = hxf(Y) if hxf is not None else hx + 0*Y
            reg = np.ones_like(Y)
            if ylo is not None: reg = reg*((Y >= ylo) & (Y <= yhi))
            if xfrom is not None: reg = reg*(X >= (xfrom(Y) if callable(xfrom) else xh))
            W[i] = -(X-xh)*reg; WX[i] = -reg
    return W, WX

def panel_modes(pa, nmodes=6, extra_inertia=None):
    """mass-normalised modes: freqs [Hz], coefficient matrix Phi (nbasis x nm).  extra_inertia = (index, I) adds rotary inertia on a rigid DOF;
    pa.point_masses = [(kg, x, y)] adds lumped masses (e.g. servos inside the wing) through the basis functions at their location"""
    K, M = pa.custom_KM() if hasattr(pa, "custom_KM") else pa.matrices()
    if extra_inertia is not None: M = M.copy(); M[extra_inertia[0], extra_inertia[0]] += extra_inertia[1]
    for (mp, xp, yp) in getattr(pa, "point_masses", []):
        Wp, _ = basis_at(pa, [xp], [yp]); v = Wp[:, 0]; M = M + mp*np.outer(v, v)
    f, Phi, T = modal(K, M, nmodes=nmodes); return f, Phi

# ------------------------------------------------------------------ flap-equipped surfaces (elevon on wing, rudder on fin)
def _flap(pa, cf, arm, k, balance, y_in, y_out, name="flap"):
    """flap DOF = rotation of the last cf of chord between y_in..y_out (fractions of exposed span); arm 0.5 = hinge at flap leading edge, 0.3 = set back (aero balance).
    balance 'zero': lead in a strip 0.4 cf wide ahead of the hinge so the static unbalance about the hinge is zero."""
    semi = pa.semi; ylo = pa.y0 + y_in*(semi-pa.y0); yhi = pa.y0 + y_out*(semi-pa.y0)
    xh = lambda Y: pa.xle(Y) + (1-cf + (0.5-arm)*cf)*pa.chord(Y)
    xlo = lambda Y: pa.xle(Y) + (1-cf)*pa.chord(Y)
    reg = (pa.Yp >= ylo) & (pa.Yp <= yhi) & (pa.Xp >= xlo(pa.Yp)); hx = xh(pa.Yp)
    S_ = float(np.sum(pa.W*pa.mg*(pa.Xp-hx)*reg)); mb = 0.0
    if balance == "zero" and S_ > 0:
        bal = (pa.Yp >= ylo) & (pa.Yp <= yhi) & (pa.Xp < hx) & (pa.Xp >= hx-0.4*cf*pa.chord(pa.Yp))
        e = S_/float(np.sum(pa.W*(hx-pa.Xp)*bal)); pa.mg = pa.mg + e*bal; mb = float(np.sum(pa.W*e*bal))
    xfrom = (lambda Y: np.minimum(xlo(Y), xh(Y)-0.4*cf*pa.chord(Y))) if balance == "zero" else xlo
    pa.add_rigid(name, None, y_lo=ylo, y_hi=yhi, x_from=xfrom, k=k, hinge_x_of_y=xh)
    pa.flap_mass = float(np.sum(pa.W*pa.mg*reg)); pa.unbalance = S_; pa.balance_mass = mb; pa.flap_span = (ylo, yhi)
    return pa

def wing_flap(cf=0.25, arm=0.5, k=300.0, balance="as_built", y_in=0.30, y_out=0.95, k_root=None):
    s = solve_scale(lambda e: wing_panel(E_scale=e, mass_factor=FE_WING_MASS/wing_panel(y0=Y_BODY).mass(), y0=Y_BODY), FE_WING_F1)
    mf = FE_WING_MASS/wing_panel(y0=Y_BODY).mass()
    pa = wing_panel(E_scale=s, mass_factor=mf, y0=Y_BODY, k_root=k_root, k_twist=None if k_root is None else 0.5*k_root)
    return _flap(pa, cf, arm, k, balance, y_in, y_out)

def fin_flap(cf=0.32, arm=0.5, k=60.0, balance="as_built", y_in=0.10, y_out=0.95, ratio_f1=1.0):
    pa = fin(ratio_f1=ratio_f1)
    return _flap(pa, cf, arm, k, balance, y_in, y_out)

def body_modes(B, n=1):
    """free-free fuselage bending modes as (f, phi(x), phi'(x)) with unit modal mass"""
    return dict(modes=[(B["f"][i], (lambda x, i=i: B["phi"](i, x)), (lambda x, i=i: B["dphi"](i, x))) for i in range(n)])
