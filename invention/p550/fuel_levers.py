"""Round 3: mission-fuel levers for the single P550 + reheat at M1.05, 8 km (G.0: dry 19.4 kg).  Uses prop550 tables (method 2, reheat gain x0.92, rating x1.06).
(a) baseline segment burns  (b) energy-height minimum-fuel climb/acceleration, dry vs reheat-assisted, h non-decreasing  (c) ground ops, idle flow, dash length, descent with shutdown/relight below 6 km, reserve.
Run: SSRC_REV=F2 python3 invention/p550/fuel_levers.py -> out/fuel_levers.json"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mission550 import *
HD = 8000; MD = 1.05; MDRY = 19.4
def tabs(reheat=True, M_on=0.88): 
    tb = p550_tables(T0, G, reheat=reheat, method=2, ab_gain_real=0.92, M_on=M_on, size_pen=1.0); tb.kt = 1.06; return tb
R = {}
def seg_burn(r):
    s = seg(r); return {k: round(float(v["burn"]), 3) for k, v in s.items()}, {k: round(float(v["t"]), 1) for k, v in s.items()}
def fly(**kw):
    tb = kw.pop("tb", None) or tabs(); base = dict(h_dash=HD, M_dash=MD, t_dash=10.0, t_ground=40.0); base.update(kw)
    return mm.fly(7.0, tb, m_dry=MDRY, **base)
r0 = fly(); b0, t0 = seg_burn(r0); R["baseline"] = dict(burn=float(r0["burn_kg"]), seg=b0, t=t0, ok=bool(r0["ok"]), burn_at_dash=float(r0["burn_at_dash"]), glide_ok=bool(r0["desc_ok"]))
print("baseline", R["baseline"])
# (c) ground ops and misc through mission knobs
for lab, kw in (("ground idle 40 -> 10 s (tow/start at threshold)", dict(t_ground=10.0)), ("dash 10 -> 8 s (5 s hold + 3 s)", dict(t_dash=8.0)),
                ("idle fuel x0.6 (altitude idle 1.4-2.4 g/s)", dict(idle_scale=0.6)), ("landing pattern 30 -> 15 s", dict(t_pat=15.0))):
    r = fly(**kw); R[lab] = dict(burn=float(r["burn_kg"]), saving=float(r0["burn_kg"] - r["burn_kg"])); print(lab, round(R[lab]["saving"], 3))
# shutdown from 8 km to 6 km, relight at 6 km (JetCat P1000 envelope; P550 unstated)
L = r0["log"]; sh = 0.0; t_sh = 0.0; mf_idle = []
for a, b in zip(L[:-1], L[1:]):
    if a[0] == "descent" and a[3] > 6000.0 and b[1] > a[1]: sh += max(b[6]-a[6], 0); t_sh += b[1]-a[1]
R["shutdown_8to6km"] = dict(idle_burn_above_6km=float(sh), time_above_6km_s=float(t_sh), relight_fuel=0.05, saving=float(sh - 0.05)); print("shutdown above 6 km saves", round(sh-0.05, 3), "in", round(t_sh), "s")
# reserve policy
R["reserve"] = dict(idle_g_s_sl=4.0, r60=0.24, r30=0.12, saving=0.12)
# (b) energy-height climb
Wn = (MDRY + 4.5)*9.80665
Ms = np.concatenate([np.arange(0.15, 0.3, 0.025), np.arange(0.3, 1.0501, 0.025)]); Hs = np.arange(0.0, 8001.0, 250.0)
def ps_tab(tb):
    P = np.zeros((len(Ms), len(Hs))); MF = np.zeros_like(P); E = np.zeros_like(P)
    for i, M in enumerate(Ms):
        for j, h in enumerate(Hs):
            a = float(isa(h)[3]); V = M*a; F, mf, _ = tb.full(M, h); D = tb.drag(M, h, Wn)
            P[i, j] = (F - D)*V/Wn; MF[i, j] = mf; E[i, j] = h + V*V/(2*G0)
    return P, MF, E
def eh_fuel(tb_dry, tb_wet, e0, e1, qmax=45e3, allow_wet=True):
    Pd, Md_, E = ps_tab(tb_dry); Pw, Mw, _ = ps_tab(tb_wet)
    es = np.arange(e0, e1, 25.0); fuel = 0.0; tt = 0.0; hprev = 0.0; wet_t = 0.0; path = []
    q = np.array([[0.5*float(isa(h)[2])*(M*float(isa(h)[3]))**2 for h in Hs] for M in Ms])
    for e in es:
        best = None
        for i in range(len(Ms)):
            for j in range(len(Hs)):
                if abs(E[i, j]-e) > 120 or Hs[j] < hprev - 1e-6 or q[i, j] > qmax: continue
                for wet in ((False, True) if allow_wet else (False,)):
                    P = Pw[i, j] if wet else Pd[i, j]; mf = Mw[i, j] if wet else Md_[i, j]
                    if P < 1.0: continue
                    c = mf/P
                    if best is None or c < best[0]: best = (c, i, j, wet, P)
        if best is None: return None, es[0], e
        c, i, j, wet, P = best; fuel += c*25.0; tt += 25.0/P; hprev = Hs[j]; wet_t += (25.0/P if wet else 0)
        path.append((float(e), float(Ms[i]), float(Hs[j]), bool(wet)))
    return dict(fuel=float(fuel), time=float(tt), wet_time=float(wet_t), path=path[::8]), None, None
tbd = tabs(reheat=False); tbw = tabs(reheat=True, M_on=0.0)
a1 = float(isa(HD)[3]); e1 = HD + (MD*a1)**2/(2*G0); e0 = 0.0 + 57.0**2/(2*G0)
for lab, allow in (("energy-height, dry only", False), ("energy-height, reheat allowed", True)):
    res, bad0, bad1 = eh_fuel(tbd, tbw, e0, e1, allow_wet=allow)
    if res is None: R[lab] = dict(note="no feasible path (dry Ps<=0 near E=%.0f..%.0f m)" % (bad0, bad1)); print(lab, R[lab]); continue
    R[lab] = dict(fuel=res["fuel"], time=res["time"], wet_time=res["wet_time"], path=res["path"]); print(lab, round(res["fuel"], 3), "kg", round(res["time"]), "s, wet", round(res["wet_time"]), "s")
mission_to_dash = r0["burn_at_dash"] - 0.04 - 40*mm.IDLE_MF_SL - 0.0
R["mission_roll_to_dash_fuel"] = float(mission_to_dash)
json.dump(R, open(os.path.join(OUT, "fuel_levers.json"), "w"), indent=1, default=float)
# robustness of the energy-height saving to thrust level kt (rating realised / reheat gain)
R["kt_sweep"] = {}
for kt in (0.94, 1.0, 1.06, 1.12):
    td = tabs(reheat=False); td.kt = kt; tw = tabs(reheat=True, M_on=0.0); tw.kt = kt; tm = tabs(); tm.kt = kt
    r = mm.fly(7.0, tm, m_dry=MDRY, h_dash=HD, M_dash=MD, t_dash=10.0, t_ground=40.0)
    res, _, _ = eh_fuel(td, tw, e0, e1, allow_wet=True)
    mis = (r["burn_at_dash"] - 0.04 - 40*mm.IDLE_MF_SL - 0.28) if r["ok"] else None
    R["kt_sweep"][str(kt)] = dict(mission_ok=bool(r["ok"]), mission_climb_accel=None if mis is None else float(mis), eh_fuel=None if res is None else res["fuel"], eh_wet_s=None if res is None else res["wet_time"], eh_time=None if res is None else res["time"])
    print("kt", kt, R["kt_sweep"][str(kt)], flush=True)
json.dump(R, open(os.path.join(OUT, "fuel_levers.json"), "w"), indent=1, default=float)
