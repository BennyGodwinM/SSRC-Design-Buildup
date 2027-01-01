"""Assist-spring sizing and servo+spring torque margin through the stroke (extension at V_e, retraction at V_r and on the ground).
Spring: linear-force model on a crank (radius r, fixed anchor distance d, dead centre at the stowed pose): T_sp(psi) = F(l) r d sin(phi)/l, phi = Th - psi.
Servo: constant torque at the leg T_srv = eta*derate*TS*R, R = 91/113.2 (energy-equivalent ratio; the real R(psi) must be shaped, PR 161 candidates are 0.37-0.66).
usage: python3 ext_assist.py -> ext_assist.json"""
import json, copy, numpy as np
import ext_cases as C, ext_load as E
TS, ETA, DER = 1.029, 0.90, 0.80; R = 91.0/113.16
T_SRV = TS*ETA*DER*R
A = C.A; TH = E.Th
def spring(r, d, F1, F2):
    phi = TH-A; l = np.sqrt(d*d+r*r-2*d*r*np.cos(phi)); lmin, lmax = l.min(), l.max()
    F = F1+(F2-F1)*(lmax-l)/(lmax-lmin)   # compression 0 at the down stop (lmax)
    T = F*r*d*np.sin(phi)/l
    W = float(np.trapezoid(T, A)); return T, F, (lmax-lmin)*1000, W
def margins(T_sp, Ve, faired, band="best", fair_cd=None):
    kw = dict(best={}, hi=dict(comp=C.lo_hi("hi"), kv=1.05, fr=0.3, n=0.8))[band]
    if fair_cd is not None and band == "best":
        comp = copy.deepcopy(E.BASE); comp["fair_cd"] = fair_cd; kw = dict(comp=comp)
    M, G, dem = C.curve(Ve, alpha=C.ALPHA.get(Ve, 9.0) if Ve in C.ALPHA else 9.0*(140/Ve)**2, faired=faired, **kw)
    fr = kw.get("fr", 0.2)
    ext = (T_SRV+T_sp)/np.maximum(dem, 1e-3)
    return M, G, fr, ext
def retract_margin(T_sp, Vr, faired, band="best"):
    kw = dict(best={}, hi=dict(comp=C.lo_hi("hi"), kv=1.05, fr=0.3, n=0.8))[band]
    fr = kw.get("fr", 0.2)
    if Vr == 0: M = np.zeros_like(A); G = np.array([E.gravity(a, n=kw.get("n", 1.0)) for a in A])
    else: M, G, _ = C.curve(Vr, alpha=6.0 if Vr <= 150 else 3.0, faired=faired, **kw)
    need = T_sp+np.maximum(-G, 0)+fr        # spring + gravity opposing + friction (servo must beat these minus aero)
    return (M+T_SRV)/np.maximum(need, 1e-3)
out = {"servo_torque_at_leg_Nm": round(T_SRV, 3)}
designs = {"G1 faired-best: 2 x gas 3/8, r 15 d 30 F1 80 F2 112": (0.015, 0.030, 80, 112),
           "G2 bare-best: gas 4/12, r 20 d 40 F1 150 F2 210": (0.020, 0.040, 150, 210),
           "S1 steel comp. spring faired: r 15 d 30 F1 40 F2 130": (0.015, 0.030, 40, 130),
           "S2 steel comp. spring bare: r 20 d 40 F1 60 F2 180": (0.020, 0.040, 60, 180)}
for name, (r, d, F1, F2) in designs.items():
    T, F, S, W = spring(r, d, F1, F2); o = dict(stroke_mm=round(S, 1), E_J=round(W, 2), T_peak_Nm=round(float(T.max()), 2), T_at_stow_Nm=round(float(T[-1]), 3), T_at_downstop_Nm=round(float(T[0]), 2), ext={}, ret={})
    for f in (True, False):
        for Ve in (118, 126, 140):
            for band in ("best", "hi"):
                _, _, _, m = margins(T, Ve, f, band); o["ext"][f"{'faired' if f else 'bare'}_{Ve}_{band}"] = [round(float(m.min()), 2), round(float(np.degrees(A[m.argmin()])), 0)]
        for Vr in (0, 130, 150):
            m = retract_margin(T, Vr, f); o["ret"][f"{'faired' if f else 'bare'}_{Vr}"] = [round(float(m.min()), 2), round(float(np.degrees(A[m.argmin()])), 0)]
    out[name] = o
# fairing Cd sensitivity for a stowable (thinner) section, no spring
out["stowable_fairing_W_J_no_spring"] = {}
for cd in (0.15, 0.25, 0.35, 0.5):
    comp = copy.deepcopy(E.BASE); comp["fair_cd"] = cd
    out["stowable_fairing_W_J_no_spring"][str(cd)] = {str(V): round(C.work(C.curve(V, faired=True, comp=comp)[2]), 2) for V in (126, 140)}
json.dump(out, open("ext_assist.json", "w"), indent=1)
#print(json.dumps(out, indent=0))
