"""P550 reheat burner performance functions (SI).  Efficiency: method A physical (spray evaporation x flame spread), method B NASA-calibrated (TN D-7212 Fig 11).  Stability: PSR+wake (Longwell) and Zukoski scaling.
Pressure loss: method 1 reheat_calc cold-loss 6 %, method 2 momentum/drag build-up.  All constants flagged ASSUMED or CALIBRATED where used."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
for p in ("src", "propulsion", "propulsion/reheat", "customengine"): sys.path.insert(0, os.path.join(ROOT, p))
GEO = json.load(open(os.path.join(HERE, "..", "out", "p550.json")))["geo"]; G9 = GEO["9000"]
CH = json.load(open(os.path.join(HERE, "out", "chemC.json"))); CA = json.load(open(os.path.join(HERE, "out", "chemA.json"))); NASA = json.load(open(os.path.join(HERE, "out", "stability_nasa.json")))["nasa"]
R = 287.0; GAM = 1.33; PT5 = G9["pt5_kPa"]*1e3; MD = G9["m5"]; F_AB_FULL = 0.0377      # added-fuel fraction at 2000 K design (21.2 g/s / 0.563 kg/s)
def Tstat_M(M, Tt=1131.0, g=GAM): return Tt/(1+(g-1)/2*M*M)
def mach_from_D(D, Tt=1131.0, cold=0.03):
    from scipy.optimize import brentq
    A = math.pi/4*D*D; f = lambda M: math.sqrt(GAM/R)*M*(1+(GAM-1)/2*M*M)**(-(GAM+1)/(2*(GAM-1)))*PT5*(1-cold)*A/math.sqrt(Tt)-MD
    return brentq(f, 0.02, 0.99)
def flow(D, B, Tt=1131.0):
    M = mach_from_D(D, Tt); T = Tstat_M(M, Tt); a = math.sqrt(GAM*R*T); u = M*a; pst = PT5*0.97*(1+(GAM-1)/2*M*M)**(-GAM/(GAM-1))
    return dict(M1=M, u1=u, u_lip=u/(1-B), T1=T, p1=pst, rho1=pst/(R*T), q1=0.5*pst*GAM*M*M)
# ---------------- stability
PHI = np.array([0.491, 0.565, 0.639, 0.791, 0.944])
def tau_ext_table(Tt):                       # ms vs phi_total, interpolate in log over the four computed temperatures
    Ts = sorted(int(k) for k in CH["tau_ext_ms"]); rows = []
    for T in Ts:
        d = CH["tau_ext_ms"][str(T)]; rows.append([d.get(f"{p:.3f}") for p in PHI])
    rows = np.array([[np.nan if v is None else v for v in r] for r in rows], float); out = []
    for j in range(len(PHI)):
        col = rows[:, j]; ok = ~np.isnan(col)
        out.append(np.exp(np.interp(Tt, np.array(Ts)[ok], np.log(col[ok]))) if ok.sum() > 1 else np.nan)
    return np.array(out)
def phi_lbo_psr(d, u_lip, Tt, k):
    tw = k*d/u_lip*1e3; te = tau_ext_table(Tt); ok = ~np.isnan(te); 
    if tw < te[ok][-1]: return 9.9, tw, te[-1]        # cannot hold even at the highest loading
    ph = PHI[ok]; ts = te[ok]
    if tw > ts[0]: return ph[0], tw, te[-1]
    return float(np.interp(math.log(tw), np.log(ts[::-1]), ph[::-1])), tw, float(te[-1])
def k_cal(kind):                              # wake factor from NASA TN D-7212 (PSR-based), pessimistic = premixed prediction at 1255 K, central = geometric mean, optimistic = measured far-spacing at 920 K
    ks = {"pess": NASA["C_1255K"]["premixed_pred"]["k"], "meas_1255": NASA["C_1255K"]["measured_close_spacing"]["k"], "opt": NASA["A_920K"]["measured_far_spacing"]["k"], "prem_920": NASA["A_920K"]["premixed_pred"]["k"]}
    return ks[kind]
SL = {f"{k}": v for k, v in CA["S_L_propane_vitiated"].items()}
def SL_of(phi, T):                            # propane/GRI-3.0 vitiated, interpolate, T scaling from the 920/1131/1255 K data
    Ts = (920, 1131); ph = (0.4, 0.55, 0.7, 0.9); vals = [[SL[f"{t}_{p}"] for p in ph] for t in Ts]     # 1255 K flames did not converge (preheat above autoignition), extrapolate with T^1.9
    row = [np.interp(phi, ph, v) for v in vals]; return float(np.interp(T, Ts, row)) if T <= 1131 else float(row[-1]*(T/1131)**1.9)
def alpha_th(T, p=1.06e5): return 2.0e-4*(T/1131.0)**1.7*(1.06e5/p)
def zukoski_const():                          # calibrate C = (d/U) S_L^2/alpha on NASA premixed blowout (920 K, f_ab 0.03 -> phi_total 0.62, d 38 mm, lip 195 m/s)
    return (0.038/195.0)*SL_of((0.012+0.03)/0.0676, 920)**2/alpha_th(920, 1.013e5)
def phi_lbo_zuk(d, u_lip, Tt, C=None):
    C = C or zukoski_const()
    for ph in np.linspace(0.35, 1.2, 171):
        if (d/u_lip)*SL_of(min(ph, 0.9), Tt)**2/alpha_th(Tt) >= C: return float(ph)
    return 9.9
# ---------------- efficiency
def evap_fraction(t, d32, Tg=1131.0, q=2.5):
    """mass fraction of fuel evaporated at time t (s): Rosin-Rammler distribution (spread q), d^2-law with lambda from Spalding B number (ASSUMED k, cp), droplet heat-up ignored."""
    k = 0.075*(Tg/1131.0)**0.7; cp = 1300.0; Ts = 480.0; Lv = 3.5e5; Bt = cp*(Tg-Ts)/Lv; lam = 8*k/(780.0*cp)*math.log(1+Bt)
    dm = d32*1.4/ math.gamma(1-1/q) if False else d32/ (math.gamma(1-1/q))          # RR scale d_m for SMD d32 = dm*Gamma(1-1/q)
    ds = np.linspace(1e-6, 6*dm, 400); w = (q/dm)*(ds/dm)**(q-1)*np.exp(-(ds/dm)**q); w = w*ds**3; w /= np.trapezoid(w, ds)    # mass-weighted
    rem = np.where(ds**2/lam > t, (1-t*lam/ds**2).clip(0)**1.5, 0.0); return float(1-np.trapezoid(w*rem, ds))
def t_residence(L, u1, T1, Tend, n=60):       # time (s) to travel L with gas heating T1->Tend exponentially (velocity ~ T)
    x = np.linspace(0, L, n); T = T1+(Tend-T1)*(1-np.exp(-x/0.10)); u = u1*T/T1; return float(np.trapezoid(1/u, x))
def eta_A(D, L, d32, Tt=1131.0, B=0.35, kS=1.0, q=2.5, evap_boost=1.0, gap_ms=0.0):
    fl = flow(D, B, Tt); t = t_residence(L, fl["u1"], fl["T1"], fl["T1"]+0.8*870.0)-gap_ms*1e-3
    ev = evap_fraction(max(t, 0)*evap_boost, d32, Tt, q); s_half = 0.26*D/2; tau_c = 1.7e-3*(Tt/1131.0)**-2.6*(s_half/0.0635)/kS      # flame-spread time scaled from NASA (spacing 12.7 cm -> 0.26 D)
    return ev*(1-math.exp(-t/tau_c)), dict(t_ms=t*1e3, evap=ev, spread=1-math.exp(-t/tau_c), tau_c_ms=tau_c*1e3)
def eta_B(D, L, Tt=1131.0, B=0.35):           # NASA-calibrated: tau_c(920 K)=2.9 ms, exponent -2.6 (fits 0.88/0.97/1.0 at 920/1090/1255 K), scaled with duct size and the same residence time
    fl = flow(D, B, Tt); t = t_residence(L, fl["u1"], fl["T1"], fl["T1"]+0.8*870.0); tau_c = 2.9e-3*(920.0/Tt)**2.6*(0.26*D/0.127); return 1-math.exp(-t/tau_c), dict(t_ms=t*1e3, tau_c_ms=tau_c*1e3)
# ---------------- pressure loss
def cold_loss_m2(D, L, B, Tt=1131.0, Cd=1.2, zeta_diff=0.10, f=0.005):
    fl = flow(D, B, Tt); ql = fl["q1"]; dp_fh = Cd*B*ql/(1-B)**2*0.5      # gutter drag, 0.5 = partial recovery, lip dynamic pressure ASSUMED
    dp_diff = zeta_diff*fl["q1"]; dp_fric = f*(L/D)*fl["q1"]*2.0           # hot-section friction with density drop ~ x2
    return (dp_fh+dp_diff+dp_fric)/PT5, dict(flameholder=dp_fh/PT5, diffuser=dp_diff/PT5, friction=dp_fric/PT5)
def thrust_ratio(eta, cold, D, Tt7=2000.0, M=1.05, h=9000.0):
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        from p1000_deck import P1000, duct_revE
        from reheat_calc import wet
        e = P1000(duct=duct_revE); w = wet(e, M, h, Tt7, eta, cold, A_duct=math.pi/4*D*D/0.5)
    return w["ratio"] if w.get("ok") else float("nan"), w
if __name__ == "__main__":
    for D in (0.097, 0.110, 0.127, 0.140):
        fl = flow(D, 0.35); print(D, {k: round(v, 3) for k, v in fl.items()}, cold_loss_m2(D, 0.5, 0.35)[0], eta_A(D, 0.5, 30e-6)[0], eta_B(D, 0.5)[0])
