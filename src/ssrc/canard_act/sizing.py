"""Canard pivot, shaft, bearings, panel, inertia, servo rate/torque, stiffness and backlash sizing.  python3 -m ssrc.canard_act.sizing
Loads from the 3-D Euler CFD table (analysis/canard/cfd_body.json); SI inside.  Convention: hinge torque is RESTORING (+) when the CP is aft of the pivot."""
import os, json, numpy as np
from .common import *

# ---- materials / hardware (sources in chapter) -------------------------------------------------------------------
MAT = dict(ss17_4=dict(rho=7800, Ftu=1070e6, Fty=1000e6, G=77e9, E=197e9, src="17-4PH H1025 typical (MMPDS-class values, ASSUMED to be verified against the supplier cert)"),
           ti64=dict(rho=4430, Ftu=950e6, Fty=880e6, G=44e9, E=114e9, src="Ti-6Al-4V annealed typical"),
           al7075=dict(rho=2810, Ftu=510e6, Fty=435e6, G=27e9, E=71.7e9, src="7075-T6 typical"))
SERVO = dict(name="Volz DA 26-30-5024", T_rated=2.7, T_peak=5.0, w_noload=np.radians(290.0), w_rated=np.radians(200.0), backlash_deg=0.5, mass=0.270, V=28.0,
             src="Volz DA 26 datasheet (unmannedsystemstechnology.com, 2016): 2.7 N m rated, 5.0 N m peak, 290 deg/s no-load, 200 deg/s rated, backlash <= 0.5 deg, 270 g; bandwidth and stiffness NOT published")
BRG = dict(name="SKF 61800 (10x19x5)", C0_low=585.0, C0_high=830.0, mass=0.0025, src="RS Components listing for SKF 61800: static rating 830 N (table) / 585 N (description); the lower value is used")

def panel_inertia(g, xp_rel, sigma_skin=1.6, sigma_core=0.12, tang_kg=0.012):
    """Per-panel mass and inertia about the pivot axis.  Sandwich: 2x0.5 mm CFRP (1600 kg/m3) + 60 kg/m3 foam over 67 % of the local thickness.  tang_kg: root fitting."""
    n = 60; ys = np.linspace(g["y0"], g["semi"], n+1); ym = 0.5*(ys[1:]+ys[:-1]); dy = np.diff(ys); m = 0.0; I = 0.0
    for y, w in zip(ym, dy):
        c = g["cr_cl"]+(g["ct"]-g["cr_cl"])*y/g["semi"]; xl = g["tan_le"]*y; tt = 4*g["tc"]*c*0.25
        for i in range(40):
            xi = (i+0.5)/40; th = 4*g["tc"]*c*xi*(1-xi); dm = (2*0.5e-3*1600+max(th*0.67-1e-3, 0)*60)*(c/40)*w; x = xl+xi*c
            m += dm; I += dm*(x-xp_rel)**2
    return m+tang_kg, I+tang_kg*(0.01)**2

def backlash_df(A_deg, w_deg, n=4000):
    """Describing function of a backlash of total width w (deg) driven by sin amplitude A: gain and phase (deg) of the fundamental of the output."""
    if A_deg <= w_deg/2: return 0.0, -90.0
    th = np.linspace(0, 2*np.pi, n, endpoint=False); x = A_deg*np.sin(th); y = np.zeros(n); yp = 0.0
    for k in range(3*n):
        xi = x[k % n]
        if xi-yp > w_deg/2: yp = xi-w_deg/2
        elif xi-yp < -w_deg/2: yp = xi+w_deg/2
        if k >= 2*n: y[k-2*n] = yp
    a1 = 2/n*np.sum(y*np.sin(th)); b1 = 2/n*np.sum(y*np.cos(th)); return float(np.hypot(a1, b1)/A_deg), float(np.degrees(np.arctan2(b1, a1)))

def servo_torque_avail(w):
    """Piecewise-linear torque-speed (peak 5.0 N m at stall, 2.7 at 200 deg/s, 0 at 290 deg/s) -- shape between the datasheet points is ASSUMED."""
    S = SERVO; return float(np.interp(abs(w), [0, S["w_rated"], S["w_noload"]], [S["T_peak"], S["T_rated"], 0.0]))

def run(xp_rel=None, cfd_unc=1.3):
    g = geom(); tab = table()
    if not tab: raise SystemExit("no CFD rows yet")
    out = dict(geometry=g, cfd_table=tab, cfd_unc=cfd_unc)
    # ---- pivot scan: robust worst case over cases with CP band +-0.07 MAC_e (the CP law uncertainty used by avionics/aeroelastics) ----------------------
    band = 0.07*g["mac_e"]; xs = np.linspace(0.080, 0.170, 91); scan = []
    for xp in xs:
        worst = 0.0; kmin = 1e9
        for name, M, h, al in CASES:
            for dx in (-band, 0.0, band):
                t = 2*cfd_unc*abs(torque(tab, M, h, al, xp-dx)); worst = max(worst, t)
        for name, M, h, al in CASES:
            kmin = min(kmin, 2*qM(M, h)*interp(tab, M, "AN")*(interp(tab, M, "xcp")-xp))
        scan.append(dict(xp=float(xp), xp_abs=float(g["x_le"]+xp), T_worst=float(worst), K_aero_min=float(kmin)))
    out["pivot_scan"] = scan
    # nominal (no band) worst case for the servo-duty cases only (design deflections), and for limit cases
    if xp_rel is None:
        sel = [s for s in scan if s["K_aero_min"] > -25.0]      # allowable destabilising aero spring: 25 N m/rad for both panels (half of the 50 N m/rad per panel hinge stiffness required by aeroelastics R2)
        best = min(sel or scan, key=lambda s: s["T_worst"]); xp_rel = best["xp"]
    out["xp_rel"] = float(xp_rel); out["xp_abs"] = float(g["x_le"]+xp_rel)
    cases = []
    for name, M, h, al in CASES:
        q = qM(M, h); tp = torque(tab, M, h, al, xp_rel); N = q*interp(tab, M, "AN")*np.radians(al)
        cases.append(dict(case=name, M=M, h=h, q=q, alpha_eff=al, N_panel=float(N), ycp=interp(tab, M, "ycp"), xcp=interp(tab, M, "xcp"), arm_mm=1e3*(interp(tab, M, "xcp")-xp_rel), T_both_nom=float(2*tp), T_both_design=float(2*cfd_unc*N*(abs(interp(tab, M, 'xcp')-xp_rel)+band)), K_aero=float(2*q*interp(tab, M, "AN")*(interp(tab, M, "xcp")-xp_rel))))
    out["cases"] = cases
    # ---- shaft and bearings ---------------------------------------------------------------------------------------------
    lim = max((c for c in cases if c["case"].startswith("Limit")), key=lambda c: c["N_panel"]); N_lim = lim["N_panel"]; ult = 1.5
    y_bo = 0.058; a = lim["ycp"]-y_bo; Mb = ult*N_lim*a; Tmax = ult*max(c["T_both_design"] for c in cases if c["case"].startswith("Limit"))/2
    m = MAT["ss17_4"]; res = {}
    for d in np.arange(0.005, 0.0121, 0.0005):
        for di in (0.0, 0.5*d):
            I = np.pi/64*(d**4-di**4); J = 2*I; s = Mb*d/2/I; tau = Tmax*d/2/J; svm = np.hypot(s, 3**0.5*tau)
            ms = m["Ftu"]/(svm*1.0)-1; res[(round(d, 4), di)] = (svm, ms, J)
    d = 0.010                      # fixed by the bearing bore (SKF 61800: 10 mm); thin-wall tube, largest bore with ultimate margin >= 1.0
    pick = None
    for di in (0.008, 0.0075, 0.007, 0.006, 0.005, 0.004, 0.0):
        I = np.pi/64*(d**4-di**4); J = 2*I; s_ = Mb*d/2/I; tau = Tmax*d/2/J; svm = np.hypot(s_, 3**0.5*tau); ms = m["Ftu"]/svm-1
        if ms >= 1.0: pick = (d, di, svm, ms, J); break
    d, di, svm, ms, J = pick; Lsh = 2*(y_bo+0.020); mass_sh = m["rho"]*np.pi/4*(d*d-di*di)*Lsh
    Rb = ult*N_lim   # reaction at each bearing: two panels loaded equally -> each bearing carries N (symmetric)
    br = dict(R_ult=float(Rb), C0=BRG["C0_low"], MS_static=float(BRG["C0_low"]/(Rb*1.0)-1))
    Kshaft = m["G"]*J/(y_bo*1.0)       # one side from centre horn to a panel (torsional stiffness), N m/rad
    out["shaft"] = dict(material="17-4PH H1025", d_mm=1e3*d, d_in_mm=1e3*di, L_mm=1e3*Lsh, y_bearing_mm=1e3*y_bo, overhang_mm=1e3*a, N_lim=float(N_lim), M_bend_ult=float(Mb), T_ult=float(Tmax), sigma_vm_MPa=float(svm/1e6), Ftu_MPa=m["Ftu"]/1e6, MS=float(ms), mass_kg=float(mass_sh), K_torsion_Nm_rad=float(Kshaft), src=m["src"])
    out["bearings"] = dict(br, part=BRG["name"], n=4, mass_kg=4*BRG["mass"], src=BRG["src"], note="C0 only; life is not an issue at these loads. Duplex per side recommended for moment stiffness (alignment).")
    # ---- panel inertia, mass ------------------------------------------------------------------------------------------
    mp, Ip = panel_inertia(g, xp_rel); out["panel"] = dict(mass_each_kg=mp, I_each_kgm2=Ip, S_exposed_each_m2=g["S_e"], construction="CFRP skins 2x0.5 mm (1600 kg/m3) over 60 kg/m3 foam; root tang 12 g each (ASSUMED)")
    I_servo = 4.0e-6    # servo output + horn reflected inertia, ASSUMED (not published)
    I_tot = 2*Ip + I_servo + m["rho"]*np.pi/32*(d**4-di**4)*Lsh
    hous = 0.060; mass_total = SERVO["mass"]+mass_sh+out["bearings"]["mass_kg"]+2*mp+hous
    out["mass"] = dict(servo=SERVO["mass"], shaft=mass_sh, bearings=out["bearings"]["mass_kg"], panels=2*mp, housings_horn_fasteners=hous, total=mass_total, revE_allocation=0.46, delta_vs_revE=mass_total-0.46)
    out["inertia_total_kgm2"] = float(I_tot)
    # ---- servo: torque margin, rate, bandwidth -------------------------------------------------------------------------------
    Tdes = max(c["T_both_design"] for c in cases if not c["case"].startswith(("Limit", "Flutter"))); Tlim = max(c["T_both_design"] for c in cases if c["case"].startswith("Limit")); Tfl = max(c["T_both_design"] for c in cases if c["case"].startswith("Flutter"))
    fric = 0.03
    out["servo"] = dict(part=SERVO["name"], src=SERVO["src"], T_design_mission=float(Tdes), T_limit=float(Tlim), T_flutter_case=float(Tfl), ratio_peak_to_mission=float(SERVO["T_peak"]/(Tdes+fric)), ratio_peak_to_limit=float(SERVO["T_peak"]/(Tlim+fric)), ratio_peak_to_10deg=float(SERVO["T_peak"]/(Tfl+fric)), friction=fric)
    fs = np.array([1, 2, 4, 8, 12, 16, 24, 32, 40]); Amax = []
    for f in fs:
        w = 2*np.pi*f; lo, hi = 0.0, 20.0
        for _ in range(40):
            A = 0.5*(lo+hi); wr = np.radians(A)*w; Ti = I_tot*np.radians(A)*w*w+Tdes*0.3+fric       # peak accel torque + 30 % of the mission hinge load (bias) + friction
            ok = wr <= SERVO["w_noload"] and Ti <= servo_torque_avail(wr*0.0) and (wr <= SERVO["w_noload"]) and servo_torque_avail(wr*0.7) >= Ti*0.0+fric
            ok = ok and Ti <= SERVO["T_peak"]
            (lo, hi) = (A, hi) if ok else (lo, A)
        Amax.append(0.5*(lo+hi))
    out["servo_amp_limit"] = dict(f_Hz=fs.tolist(), A_deg=[float(a) for a in Amax])
    # required amplitude by the SAS: peak deflection <1 deg, rates <5 deg/s in gust steps (analysis/revE_sas_sim.json); at 24 Hz a 0.5 deg dither needs 75 deg/s
    out["pitch_mode"] = {k: float(np.sqrt(K/I_tot)/(2*np.pi)) for k, K in (("K=50", 50.0), ("K=100", 100.0), ("K=200", 200.0), ("K=300", 300.0), ("K=shaft_series", 1.0/(1.0/(Kshaft/2)+1/300.0)))}
    out["K_required_72Hz_Nm_rad"] = float(I_tot*(2*np.pi*72)**2)
    # ---- backlash / free-play -------------------------------------------------------------------------------------------
    bl = []
    for w in (0.05, 0.1, 0.25, 0.5):
        for A in (0.25, 0.5, 1.0, 2.0):
            gdf, ph = backlash_df(A, w); bl.append(dict(backlash_deg=w, amp_deg=A, gain=gdf, phase_deg=ph))
    out["backlash"] = bl
    # requirement: backlash phase lag at the SAS crossover <= 20 % of the worst closed-loop phase margin (dash 3 km: PM 10.6 deg, analysis/revE_results.json sas_long) at 0.5 and 1.0 deg limit-cycle amplitude
    req = {}
    for A in (0.5, 1.0):
        w_ok = 0.0
        for w in np.arange(0.01, 0.6, 0.01):
            if -backlash_df(A, w)[1] <= 0.2*10.6: w_ok = float(w)
        req[str(A)] = w_ok
    out["backlash_requirement_deg"] = req; out["PM_dash_deg"] = 10.6
    json.dump(out, open(os.path.join(OUT, "sizing.json"), "w"), indent=1, default=float); return out

if __name__ == "__main__":
    import sys; o = run(float(sys.argv[1]) if len(sys.argv) > 1 else None); print(json.dumps({k: o[k] for k in ("xp_rel", "xp_abs", "shaft", "mass", "servo", "inertia_total_kgm2", "pitch_mode", "K_required_72Hz_Nm_rad")}, indent=1, default=float))
    for c in o["cases"]: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in c.items()})
