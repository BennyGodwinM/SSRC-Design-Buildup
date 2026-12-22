"""Cross-section area curve, area-rule screening drag, spine/gear/servo add-ons for the Rev G.2 packaging model."""
import os, sys, json, math
import numpy as np
from .oml import G2, ROOT
sys.path.insert(0, os.path.join(ROOT, "src"))
from ssrc.areaRule import mach_cut_drag
from ssrc.atmos import isa

M0 = json.load(open(os.path.join(ROOT, "geom", "ssrc_master.json")))
SURF = {s["name"]: s for s in M0["surfaces"]}

def wave_exact(x, S, l, nterms=60):
    """Ward/Hayes D/q for closed S(x) via the sine series S = sum A_n sin(n theta), x = l/2 (1-cos theta): D/q = (6 pi / l^2) sum n A_n^2 (exact for Sears-Haack: 9 pi/2 (Smax/l)^2).
    60 terms (project default was 14, which smooths local bumps). Residual end areas are closed with a quadratic ramp."""
    th = np.linspace(0, np.pi, 2001); xs = 0.5*l*(1-np.cos(th)); Sg = np.interp(xs, x, S)
    t = xs/l; Sg = Sg-Sg[0]*(1-t)**2-Sg[-1]*t**2
    n = np.arange(1, nterms+1)
    A = (2/np.pi)*np.trapezoid(Sg[None, :]*np.sin(n[:, None]*th[None, :]), th, axis=1)
    return float((6*np.pi/l**2)*np.sum(n*A**2))

def planform_wing():
    w = SURF["wing"]; tanL = (w["root_chord_m"]-w["tip_chord_m"])/w["semi_m"]
    xle = lambda y, w=w: w["x_le_root_m"]+(w["x_le_tip_m"]-w["x_le_root_m"])*np.abs(y)/w["semi_m"]
    ch = lambda y, w=w: w["root_chord_m"]+(w["tip_chord_m"]-w["root_chord_m"])*np.abs(y)/w["semi_m"]
    return dict(x_le=xle, chord=ch, tc=w["tc"], y0=0.0, y1=w["semi_m"], plane="h")

def planform_canard():
    w = SURF["canard"]
    xle = lambda y, w=w: w["x_le_root_m"]+(w["x_le_tip_m"]-w["x_le_root_m"])*np.abs(y)/w["semi_m"]
    ch = lambda y, w=w: w["root_chord_m"]+(w["tip_chord_m"]-w["root_chord_m"])*np.abs(y)/w["semi_m"]
    return dict(x_le=xle, chord=ch, tc=w["tc"], y0=0.0, y1=w["semi_m"], plane="h")

def cut_area(pf, x, r_body):
    """normal-plane cut area of both panels (exposed outside the body radius), biconvex t = 4 tc c xi (1-xi)"""
    ys = np.linspace(pf["y0"], pf["y1"], 200); out = np.zeros_like(x)
    xle = pf["x_le"](ys); ch = pf["chord"](ys)
    xi = (x[:, None]-xle[None, :])/ch[None, :]
    thick = np.where((xi > 0) & (xi < 1), 4*pf["tc"]*ch[None, :]*xi*(1-xi), 0.0)
    rb = np.interp(x, x, r_body)[:, None]
    mask = ys[None, :] > rb
    return 2*np.trapezoid(np.where(mask, thick, 0.0), ys, axis=1)

def fin_cut(x, g):
    """up tip fins (G.2: down fins deleted). Rev E.5 fin geometry re-seated on the G.2 wing: eta 0.7 of the semi-span, root on the aft 60 % of the local chord, height 0.2925, taper 0.4, t/c 3 %. ASSUMED re-seating."""
    w = SURF["wing"]; y = 0.7*w["semi_m"]
    ch = w["root_chord_m"]+(w["tip_chord_m"]-w["root_chord_m"])*y/w["semi_m"]
    xle_w = w["x_le_root_m"]+(w["x_le_tip_m"]-w["x_le_root_m"])*y/w["semi_m"]
    cr = 0.6*ch; xr = xle_w+0.4*ch; H = 0.2925; tap = 0.4; sw = math.radians(18.1); tc = 0.03
    zs = np.linspace(0, H, 100); c = cr*(1-(1-tap)*zs/H); xl = xr+np.tan(sw)*zs
    xi = (x[:, None]-xl[None, :])/c[None, :]
    th = np.where((xi > 0) & (xi < 1), 4*tc*c[None, :]*xi*(1-xi), 0.0)
    return 2*np.trapezoid(th, zs, axis=1), dict(y=y, x_le_root=xr, root_chord=cr, height=H, area_each=0.5*(cr+cr*tap)*H)

def spine(x, g, shift=0.0):
    """dorsal spine of layout L: cells x 0.20-0.98 (stack 23.55 mm in the annulus), canard-servo section x 0.62-0.72 (44 mm wide), camera taper to 1.17.
    Proud height = stack - available radial gap, with the 5:1 fore/aft ramp cover. Returns proud height h(x), width w(x), area."""
    pk = g.pk; gap = g.oml-g.duct_outer()-0.0005   # skin counted in the stack
    req = np.zeros_like(x); wid = np.zeros_like(x)
    c0, c1 = pk["spine_cells"]
    m = (x >= c0) & (x <= c1); req[m] = np.maximum(pk["cell_stack"]-gap[m], 0); wid[m] = pk["spine_w"]
    m = (x >= 0.62) & (x <= 0.72); req[m] = np.maximum(0.0234-gap[m], 0); wid[m] = 0.044          # 2 x HV70 side by side (layout L)
    m = (x >= c1) & (x <= 1.10); req[m] = np.maximum(req[m], np.maximum(0.0205+0.001-gap[m], 0)*0+np.maximum(0.0 ,0.0)); wid[m] = np.maximum(wid[m], 0.020)  # FPV camera pod 26 mm window, proud 9 mm
    m = (x >= 1.00) & (x <= 1.10); req[m] = np.maximum(req[m], 0.009)
    # 5:1 ramp cover
    h = np.zeros_like(x)
    idx = np.nonzero(req > 0)[0]
    for i in idx: h = np.maximum(h, req[i]-np.abs(x-x[i])/5.0)
    h = np.maximum(h, 0); wmax = np.zeros_like(x)
    for i in idx: wmax = np.maximum(wmax, np.where(np.abs(x-x[i]) <= req[i]*5.0, wid[i], 0))
    A = 0.78*wmax*h
    return h, wmax, A

def gear_areas(x, shift=-0.07):
    """main gear blisters (gear_fairings_G0.json, moved 0.07 m forward with the engine) and the nose-gear stowage blister (see nose_gear())."""
    d = json.load(open("/mnt/project-files/gear_f/gear_fairings_G0.json"))["main_fairing_each_side"]
    xs = [d["x_start"]+shift, d["x_plateau_start"]+shift, d["x_plateau_end"]+shift, d["x_end"]+shift]
    a_pl = 0.5*3.381*(d["width"]/2)*d["depth_below_body_surface"]      # half super-ellipse n=2.5 (area factor 3.381 ab)
    prof = np.interp(x, xs, [0, 1, 1, 0], left=0, right=0)
    prof = np.where((x >= xs[0]) & (x <= xs[3]), prof, 0)
    return 2*a_pl*prof, dict(x=xs, area_each_cm2=a_pl*1e4)

def nose_gear(g, wheel_d=0.050, wheel_t=0.025, pivot=0.45, strut=0.25, clr=0.003, door=0.001):
    """Nose wheel stowed flat (axis vertical) in a ventral pocket under the duct, no pod. Needed depth = wheel_t + 2*clr + door. Available radial depth = OML - duct outer - outer skin.
    Pocket x = pivot to pivot+strut (folds aft), width = wheel_d + 2*clr. Returns dict and blister area profile (ventral blister below the OML, 5:1 ramps)."""
    x = g.x; x0 = pivot; x1 = pivot+strut+wheel_d/2
    need = wheel_t+2*clr+door
    avail = np.where((x >= x0) & (x <= x1), g.oml-g.duct_outer()-0.0005, np.nan)
    a = np.nanmin(avail)
    depth = max(need-a, 0.0); w = wheel_d+2*clr
    A_pl = 0.5*3.381*(w/2)*depth if depth > 0 else 0.0
    L_ramp = 5*depth
    xs = [x0-L_ramp, x0, x1, x1+L_ramp]
    prof = np.interp(x, xs, [0, 1, 1, 0], left=0, right=0)*A_pl
    return prof, dict(wheel_d=wheel_d, wheel_t=wheel_t, x_pocket=[x0, x1], min_avail_mm=a*1e3, need_mm=need*1e3, bulge_mm=depth*1e3, width_mm=w*1e3, A_plateau_cm2=A_pl*1e4, ramp_len_m=L_ramp)

def components(g, nose_prof=None, shift_gear=-0.07):
    x = g.x
    r = g.oml
    S_body = np.pi*r**2
    A_cap = g.d.inlet_capture_area(g.P["mission"]["altitude_test_m"])
    S_net = np.maximum(S_body-A_cap, 0)
    pw, pc = planform_wing(), planform_canard()
    S_w = cut_area(pw, x, r); S_c = cut_area(pc, x, r)
    S_f, finfo = fin_cut(x, g)
    h, wid, S_sp = spine(x, g)
    S_g, ginfo = gear_areas(x, shift_gear)
    S_n = nose_prof if nose_prof is not None else np.zeros_like(x)
    return dict(x=x, r=r, S_body=S_body, A_cap=A_cap, S_net=S_net, S_wing=S_w, S_canard=S_c, S_fins=S_f, S_spine=S_sp, S_gear=S_g, S_nose_gear=S_n, spine_h=h, spine_w=wid, finfo=finfo, ginfo=ginfo, planforms=[pw, pc])

def total(c, net=True):
    return (c["S_net"] if net else c["S_body"])+c["S_wing"]+c["S_canard"]+c["S_fins"]+c["S_spine"]+c["S_gear"]+c["S_nose_gear"]

def D_screen(c, M=1.05, h_m=8000.0, which="all", nphi=7):
    """Mach-cut equivalent area + exact Lighthill integral, averaged over roll angle. Returns D [N] and D/q [m2]. Fins excluded from the Mach cut (constant across variants)."""
    x = c["x"]; l = x[-1]
    S_fus = c["S_net"]+c["S_spine"]+c["S_gear"]+c["S_nose_gear"]
    Ss, xg = mach_cut_drag(M, l, x, S_fus, c["planforms"], nphi=nphi)
    D = np.mean([wave_exact(xg, S, l) for S in Ss])
    T, p, rho, a, mu = isa(h_m); q = 0.5*float(rho)*(M*float(a))**2
    return D*q, D

if __name__ == "__main__":
    # calibration: Sears-Haack
    l = 2.5; xs = np.linspace(0, l, 401); Smax = 0.02
    S = Smax*(4*xs/l*(1-xs/l))**1.5
    print("SH exact", wave_exact(xs, S, l), "theory", 9*np.pi/2*(Smax/l)**2)
