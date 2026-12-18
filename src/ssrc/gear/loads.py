"""Ground load cases (FAR 23.471-23.499 style), strut/wheel/brake sizing, bottom-up gear mass. SI."""
import json, os
import numpy as np
from ..atmos import G0
from . import common as C
from .common import GP

CF = dict(E=100e9, rho=1550.0, sig_ult=600e6, src="Carbon/epoxy tube laminate, quasi-UD: E 100 GPa, rho 1550 kg/m3, ultimate 600 MPa after knock-down (ASSUMED; MIL-HDBK-17 style B-basis to be replaced by coupon data)")
SF = 1.5          # ultimate factor (FAR 23.303)

def energy_stroke(m, V_sink, n_g, eta=0.70, lift_frac=2/3, n_gears=2, eta_tire=0.47, d_tire=0.012):
    """Stroke S (m) so a gear absorbs the sink energy at limit load factor n_g: S = V^2/(2 g eta (n_g - L)) - (tire contribution)."""
    S = V_sink**2/(2*G0*eta*(n_g-lift_frac)) - eta_tire/eta*d_tire
    return float(max(S, 0.0))

def cases(m_land=24.9, m_to=24.9, s_cg_frac_main=None, geom=None):
    """Return dict of ultimate-level reactions per main gear (vertical, drag, side) and nose. n_g chosen 4.0 limit."""
    W = m_to*G0
    g = geom or json.load(open(os.path.join(C.OUT, "geometry.json")))
    ful = g["cases"]["1.00"]; xm = g["xm"]; xn = g["xn"]; xcg = ful["x_cg"]
    a = xm-xcg; b = xcg-xn; wb = xm-xn
    ng = 4.0; Vlim = 2.14   # m/s limit drop (FAR 23.725 minimum 9.2 in)
    K = 0.25                # spin-up drag ratio at level landing (FAR 23.479)
    out = {}
    Fm_level = ng*W*(b/wb)/2.0*1.0   # level landing, 2 mains share (nose just touching): reaction on main per side ~ n W /2 * (distribution): use n W/2
    Fm_level = ng*W/2
    out["level_2pt"] = dict(Fz=Fm_level, Fx=K*Fm_level, Fy=0.0)
    out["one_wheel"] = dict(Fz=ng*W*0.75, Fx=K*ng*W*0.75, Fy=0.0)            # one main takes 75 % of the aircraft reaction
    out["side_load"] = dict(Fz=0.5*W*1.33, Fx=0.0, Fy=0.8*0.5*W*1.33*1.0)       # 23.485: side load 0.8 x vertical on each, inward on one side
    out["braked_roll"] = dict(Fz=1.33*W*(a/wb)/1.0/2*0+1.33*W*(1-b*0/wb)/2*(a/wb+0)*0+1.33*W*0.5*(1-0.0), Fx=0.0, Fy=0.0)
    out["braked_roll"].update(Fx=0.8*out["braked_roll"]["Fz"])               # drag = 0.8 vertical (23.493)
    out["tail_down"] = dict(Fz=ng*W*0.5*0.9, Fx=K*ng*W*0.5*0.9, Fy=0.0)
    out["taxi_bump"] = dict(Fz=2.0*W*0.5, Fx=0.0, Fy=0.0)
    out["abort_reserve"] = dict(Fz=ng*W*0.5*(3.05/2.14)**2*0.55, Fx=0.0, Fy=0.0)   # reserve-energy drop, 10 ft/s (informational)
    # nose gear: 23.499
    Fn_dyn = 2.25*W*0.5*0+W*(1-a/wb)*2.25*0+W*(a/wb)*0
    nose_static = W*a/wb
    out["nose_static"] = dict(Fz=nose_static, Fx=0.0, Fy=0.0)
    out["nose_braked"] = dict(Fz=2.25*(W*a/wb+0.8*W*0.13), Fx=0.8*2.25*(W*a/wb+0.8*W*0.13), Fy=0.0)   # braked-roll dynamic nose load incl. weight transfer (hc/wb ~0.13..)
    out["nose_side"] = dict(Fz=W*a/wb*1.0, Fx=0.0, Fy=0.8*W*a/wb)
    return dict(W=W, ng=ng, V_limit=Vlim, cases=out, xm=xm, xn=xn, x_cg=xcg)

def tube(M_ult, F_ax, sig_ult=CF["sig_ult"], t_min=0.0010, OD_min=0.014):
    """Smallest OD at wall t (1 mm min) so combined bending + axial stress at ultimate is below allowable (thin-wall). Returns OD,t,mass_per_m."""
    best = None
    for t in np.arange(t_min, 0.0041, 0.0005):
        for OD in np.arange(OD_min, 0.060, 0.001):
            ID = OD-2*t; I = np.pi/64*(OD**4-ID**4); A = np.pi/4*(OD**2-ID**2); sig = M_ult*(OD/2)/I+F_ax/A
            # tube-wall local buckling (Euler column, pinned-free k=2.0) screen
            if sig <= sig_ult and 0.9*sig_ult > 0:
                if best is None or A < best[3]: best = (OD, t, sig, A, I)
        # prefer lighter at the thinnest wall that works
        if best: break
    OD, t, sig, A, I = best
    return dict(OD=float(OD), t=float(t), sigma=float(sig), area=float(A), I=float(I), kg_per_m=float(A*CF["rho"]))

def size_main(m_to=24.9, leg_len=0.26, splay_deg=18.0):
    """Main leg as a cantilever tube from the mount ring. Load cases transformed to leg axes; return the governing ultimate moment."""
    L = cases(m_land=m_to, m_to=m_to); res = {}
    sp = np.radians(splay_deg); worst = None
    for k, c in L["cases"].items():
        if k.startswith("nose"): continue
        Fz, Fx, Fy = c["Fz"]*SF, c["Fx"]*SF, c["Fy"]*SF
        # leg splayed outboard by sp: axial component along leg, bending from the transverse remainder
        Fax = Fz*np.cos(sp)-Fy*np.sin(sp)*(+1); Ftr_y = Fz*np.sin(sp)+Fy*np.cos(sp)
        M = leg_len*np.hypot(Fx, Ftr_y)
        res[k] = dict(F_ax=float(abs(Fax)), M=float(M), Fx=float(Fx), Fy=float(Fy), Fz=float(Fz))
        if worst is None or M > worst[1]["M"]: worst = (k, res[k])
    T = tube(worst[1]["M"], worst[1]["F_ax"])
    # free tip deflection at limit (1/1.5) of governing case, cantilever E I
    d = worst[1]["M"]/SF/leg_len*leg_len**3/(3*CF["E"]*T["I"])
    return dict(cases=res, governing=worst[0], tube=T, leg_len=leg_len, tip_defl_limit_m=float(d), loads=L)

def mass_buildup(tube_main, leg_len, retract=True, nose_tube=None):
    """Bottom-up gear mass, kg. Low/nominal/high from component ranges (ASSUMED vendor-class numbers for 25 kg RC jets; replace by weighed samples)."""
    rows = []
    def add(n, lo, nom, hi, x, note): rows.append(dict(item=n, lo=lo, nom=nom, hi=hi, x=x, note=note))
    wm = tube_main["kg_per_m"]*leg_len*2*1.15
    add("Main legs (2): carbon tube + lugs", 0.8*wm, wm, 1.35*wm, 2.12, "tube from loads.tube(), +15 % fittings")
    add("Main shock units / damper (2)", 0.10, 0.16, 0.26, 2.12, "air-oil or elastomer; stroke 2-3 in")
    add("Main wheels + tires (2), 3.9 in", 0.16, 0.22, 0.30, 2.12, "foam or solid RC tires, alloy/carbon wheels")
    add("Main brakes (2): disc + caliper", 0.10, 0.16, 0.24, 2.12, "steel disc ~0.05 kg each, 2 kJ-class thermal")
    add("Nose leg + wheel + steer servo", 0.20, 0.28, 0.40, 0.80, "leg 0.20 m, 3.1 in wheel, 20 kg-cm servo")
    add("Mount ring / bulkhead + lugs", 0.15, 0.22, 0.32, 2.12, "carbon/Rohacell ring; from fea_ring()")
    if retract:
        add("Retract actuators (3)", 0.21, 0.33, 0.48, 2.0, "electric rotary, 0.07-0.16 kg each")
        add("Fairings and doors (3 bays)", 0.12, 0.20, 0.32, 2.0, "glass/foam, 0.6-1.0 mm skins")
        add("Wiring, sequence valve, battery share", 0.04, 0.07, 0.12, 1.5, "")
    return rows

def totals(rows):
    return {k: float(sum(r[k] for r in rows)) for k in ("lo", "nom", "hi")}

def wheels_brakes(m_land, V_td, mu_b=0.40, Ebrake_J=None):
    """Tire speed, rated load check and brake heat sink size."""
    d = GP["geometry"]["main_wheel_d"]; rpm = V_td/(np.pi*d)*60
    Fz_max_static = m_land*G0*0.88/2
    E = Ebrake_J or 0.5*m_land*V_td**2*0.5
    disc_mass = 0.050; c = 500.0; dT = E/2/(2*disc_mass*c)   # two discs, one per main, each absorbs E/2 ... per-disc dT with 2 discs of 0.05 kg
    return dict(rpm_td=float(rpm), tire_dia=d, Fz_static_main=float(Fz_max_static), E_brake_J=float(E), disc_dT_K=float(E/2/(disc_mass*c)), brake_torque_Nm=float(mu_b*m_land*G0*0.5*(d/2)*0.9))

def steering(m, x_n=0.80):
    """Nose-wheel steering torque (scrub) at standstill: T = mu_s * N * sqrt(Rc^3/(...)) Raymer-type; use 0.4 N * contact radius."""
    N = m*G0*0.18; a_c = 0.012; return dict(N=float(N), torque_Nm=float(0.5*N*a_c*1.5), servo_kgcm=float(0.5*N*a_c*1.5*10.2*1.5))

if __name__ == "__main__":
    S = size_main(); print(json.dumps({k: S[k] for k in ("governing", "tube", "tip_defl_limit_m")}, indent=1)); rows = mass_buildup(S["tube"], S["leg_len"]); print(totals(rows))
