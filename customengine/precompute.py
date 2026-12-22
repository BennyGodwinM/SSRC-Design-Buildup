"""Precompute per-draw engine quantities (400 draws, same as PR #74/#82) at the study conditions.  python3 customengine/precompute.py -> out/pre.npz  (about 1-2 min)"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "propulsion", "propulsion/weight", "propulsion/reheat"): sys.path.insert(0, os.path.join(ROOT, p))
from p1000_deck import P1000, duct_revE, GAM_H, R
from engine_uncertainty import draw
from reheat_calc import wet
from ssrc.atmos import isa
N = 400; S = draw(N, 11)
CONDS = [(1.02, 4000), (1.1, 3000), (1.1, 4000), (1.1, 5000), (1.2, 4000), (0.9, 4000)]
TT7 = (1550, 1800, 2000, 2200)
out = {}
def eng(i):
    e = P1000(flow_exp=S["flow_exp"][i], egt_cap_C=S["egt_cap_C"][i], sfc=S["sfc"][i], eta_c=S["eta_c"][i], duct=duct_revE); e.d_egt += float(S["d_egt_dev"][i]); return e
E_ = [eng(i) for i in range(N)]
for k in CONDS:
    M, h = k; key = f"{M}_{h}"
    Fd = np.zeros(N); mf = np.zeros(N); egt = np.zeros(N); lim = np.zeros(N); Fcd = np.zeros(N); Fw = {a: np.zeros(N) for a in (30, 50)}; Fob = {a: np.zeros(N) for a in (40, 80, 120)}
    rat = {t: np.zeros(N) for t in TT7}; mfab = {t: np.zeros(N) for t in TT7}; Fn = {}
    for i, e in enumerate(E_):
        p = e.point(M, h); u = S["thrust_unit"][i]; Fd[i] = p["F"]*u; mf[i] = p["mf"]; egt[i] = p["egt_C"]; lim[i] = p["egt_limited"]
        st = e._state(e._solve_T4(M, h, p["n"]), M, h, p["n"])
        # C-D nozzle: ideal full expansion, eta_cd 0.98 on the velocity, same core state (ECU holds rpm)
        mn = st["md"]*(1+st["f"]); Vj = 0.98*math.sqrt(2*1148.0*st["Tt5"]*(1-(st["p0"]/st["pt5"])**((GAM_H-1)/GAM_H)))
        Fcd[i] = (mn*Vj-st["md"]*st["V0"])*u
        for t in TT7:
            try: r = wet(e, M, h, float(t), 0.8)
            except Exception: r = {"ok": False}
            if r.get("ok"): rat[t][i] = r["ratio"]; mfab[t][i] = r["mf_ab"]
            else: rat[t][i] = 1.0
        for dT in Fob:                       # dash overspeed: rpm n=1+dT/1000*... (dT=40 -> n 1.03, 80 -> 1.06, 120 -> 1.09) with EGT probe limit raised by dT K
            c0 = e.cap; e.cap = c0+dT; Fob[dT][i] = e.point(M, h, n=1+0.00075*dT)["F"]*u; e.cap = c0
        for w in Fw:                         # water injection at the compressor face: Tt2 lowered by w K; ECU trims rpm to hold the EGT cap
            T0, p0, _, a0, _ = isa(h); T0, p0, a0 = float(T0), float(p0), float(a0); V0 = M*a0; Tt2 = T0*(1+0.2*M*M); pt0 = p0*(1+0.2*M*M)**3.5
            eta_r = 1-0.075*(M-1)**1.35 if M > 1 else 1.0; pt2 = pt0*eta_r*duct_revE(h); rig = (pt2, Tt2-w, p0, V0)
            def at(n):
                T4 = e._solve_T4(0, 0, n, rig=rig); st2 = e._state(T4, 0, 0, n, rig=rig); return st2
            try:
                n = 1.0; st2 = at(n)
                if st2["Tt5"]-e.d_egt > e.cap+0.5:
                    lo, hi = 0.7, 1.0
                    for _ in range(30):
                        mid = 0.5*(lo+hi); sm = at(mid)
                        if sm["Tt5"]-e.d_egt > e.cap: hi = mid
                        else: lo = mid
                    st2 = at(lo)
                wj = 0.02*st2["md"]    # injected water adds to the jet (2 % of airflow, ASSUMED)
                Fw[w][i] = (e._thrust(st2)+wj*math.sqrt(2*1148*st2["Tt5"]*0.25))*u
            except Exception: Fw[w][i] = np.nan
    out[f"Fd_{key}"] = Fd; out[f"mf_{key}"] = mf; out[f"egt_{key}"] = egt; out[f"lim_{key}"] = lim; out[f"Fcd_{key}"] = Fcd
    for t in TT7: out[f"rat{t}_{key}"] = rat[t]; out[f"mfab{t}_{key}"] = mfab[t]
    for dT in Fob: out[f"Fob{dT}_{key}"] = Fob[dT]
    for w in Fw: out[f"Fw{w}_{key}"] = Fw[w]
    print(key, "Fd med %.0f  CD gain %.3f  OB80 %.3f  W30 %.3f  rat2000 %.3f  EGT-limited frac %.2f" % (np.median(Fd), np.median(Fcd/Fd), np.median(Fob[80]/Fd), np.median(Fw[30]/Fd), np.median(rat[2000]), lim.mean()))
for n in ("inst", "thrust_unit", "sfc", "flow_exp", "egt_cap_C"): out[n] = np.asarray(S[n])
np.savez(os.path.join(HERE, "out", "pre.npz"), **out)
