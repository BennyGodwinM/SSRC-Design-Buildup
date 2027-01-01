"""rc8 retract drive: energy bound and candidate check (thread "Design gear retract drive linkage"). usage: same env as drive_synth; python3 -m cadasm.g2.rc8.lock.drive_check [x.json]
Energy bound: any lossless linkage gives T_leg dpsi = T_servo dtheta, so work over the leg stroke <= eta*derate*T_stall*theta_avail, theta_avail = 120 deg (X10 Pro +-60) - 29 deg (Bowden cable pull on the same shaft, 3 mm at horn r 6)."""
import json, sys, numpy as np
from . import drive_synth as D
tz = np.trapezoid
def work(V, kaero, m=0.30):
    e, r = D.demand(V=V, kaero=kaero, m=m); mk = D.PSI >= 0; return tz(e[mk], D.PSI[mk]), tz(r[mk], D.PSI[mk]), e, r
def vmax(kaero, Ts, derate, eta, th_deg, margin=1.25, cand=None):
    lo, hi = 20.0, 200.0
    for _ in range(40):
        V = 0.5*(lo+hi); e, r = D.demand(V=V, kaero=kaero)[0:2]; mk = D.PSI >= 0
        if cand is None: ok = margin*tz(e[mk], D.PSI[mk]) <= eta*derate*Ts*np.radians(th_deg)
        else: ok = (eta*derate*Ts*cand/np.maximum(e, 1e-3))[mk].min() >= margin
        lo, hi = (V, hi) if ok else (lo, V)
    return lo
if __name__ == "__main__":
    out = {}
    TH = 120.0-29.0
    for lab, ka in (("Cd model x1.52 (PR 149/D3 1.9 N m at 150 kt)", 1.52), ("raw Cd model x1.0", 1.0)):
        W140 = work(140.0, ka); out[lab] = dict(W_ext_140kt_J=round(W140[0], 2), W_ret_J_no_aero=round(W140[1], 2),
            Vmax_kt_7p4V_derated=round(vmax(ka, 1.029, 0.8, 0.9, TH), 0), Vmax_kt_8p4V_derated=round(vmax(ka, 1.127, 0.8, 0.9, TH), 0), Vmax_kt_7p4V_stall_lossless=round(vmax(ka, 1.029, 1.0, 1.0, TH), 0))
    out["work_available_J"] = dict(derated_7p4V=round(0.72*1.029*np.radians(TH), 2), stall_lossless_7p4V=round(1.029*np.radians(TH), 2), derated_8p4V=round(0.72*1.127*np.radians(TH), 2))
    if len(sys.argv) > 1:
        x = json.load(open(sys.argv[1]))["x"]; d = D.evaluate(x, True); R = d["R"]
        out["candidate"] = dict(x=x, R_min=round(float(R.min()), 2), R_at_psi0=round(float(R[np.argmin(abs(D.PSI))]), 2), R_mean_leg=round(float(R[D.PSI >= 0].mean()), 2), crank_range_deg=round(d["crank_range_deg"], 1), cable_deg=round(d["cable_deg"], 1), oop_sin=round(d["oop"], 2),
            worst_margin_ratio_140kt=round(d["worst_margin_ratio"], 2), Vmax_kt_kaero1p52=round(vmax(1.52, 1.029, 0.8, 0.9, 0, cand=R), 0), Vmax_kt_kaero1p0=round(vmax(1.0, 1.029, 0.8, 0.9, 0, cand=R), 0), shell_clear_mm=round(d["clr_shell"], 2))
    print(json.dumps(out, indent=1)); json.dump(out, open("cadasm/g2/rc8/lock/drive_check.json", "w"), indent=1)
