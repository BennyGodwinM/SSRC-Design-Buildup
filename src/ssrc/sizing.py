"""Empennage and wing-location sizing from stability criteria (parametric). Writes updated geometry into params/ssrc1.json.
Criteria (documented in report Sec. 8):  SM(M0.3,full fuel) in [6,14] %;  SM(M1.2) <= 35 %;  |delta_trim| <= 6 deg for M in [0.3,1.3] (1 g level);
Cn_beta >= 0.07 /rad for all M;  tail hinge torque <= servo limit (checked separately).
Objective: minimise empennage planform area (drag + mass)."""
import copy, json, numpy as np
from scipy.optimize import minimize
from .design import Design, load
from .stability import Stab
from .mass import summary

def with_(p, xw, Sh, Sv, ARv, xh=None):
    xw = float(np.clip(xw, 0.55, 0.85)); Sh = float(np.clip(Sh, 0.03, 0.30)); Sv = float(np.clip(Sv, 0.03, 0.40)); ARv = float(np.clip(ARv, 0.9, 2.4))
    q = copy.deepcopy(p); L = q["fuselage"]["length"]
    q["wing"]["x_le_root_frac"] = float(xw); q["htail"]["area"] = float(Sh); q["vtail"]["area"] = float(Sv); q["vtail"]["aspect_ratio"] = float(ARv)
    h = Design(q).htail; q["htail"]["x_le_root_frac"] = float((L-h["cr"]-0.01)/L)
    v = Design(q).vtail; q["vtail"]["x_le_root_frac"] = float((L-v["cr"]-0.01)/L)
    return q

def criteria(q):
    d = Design(q); S = Stab(d)
    D3 = S.derivs(0.3, 0.0); D12 = S.derivs(1.2)
    res = {}
    res["SM_low"] = D3["SM"]; res["SM_12"] = D12["SM"]
    ds = []; cn = []
    for M in (0.3, 0.6, 0.9, 1.05, 1.2, 1.3):
        al, de, D = S.trim(M, 0.0 if M < 0.4 else None); ds.append(abs(de)); cn.append(D["Cn_b"])
    res["delta_max"] = max(ds); res["cnb_min"] = min(cn)
    return res

def cost(x, p):
    q = with_(p, *x); c = criteria(q)
    pen = 0
    pen += max(0, 0.06-c["SM_low"])*200 + max(0, c["SM_low"]-0.14)*100
    pen += max(0, c["SM_12"]-0.35)*100
    pen += max(0, c["delta_max"]-6.0)*5
    pen += max(0, 0.07-c["cnb_min"])*150
    return (x[1]+x[2])*10 + pen

if __name__ == "__main__":
    p = load()
    best = None
    for x0 in ([0.72, 0.10, 0.20, 1.2], [0.80, 0.14, 0.30, 1.0], [0.68, 0.08, 0.15, 1.5]):
        r = minimize(cost, x0, args=(p,), method="Nelder-Mead", options=dict(maxiter=500, xatol=1e-3, fatol=1e-4))
        c = criteria(with_(p, *r.x)); print(np.round(r.x, 3), round(r.fun, 3), {k: round(v, 3) for k, v in c.items()})
        if best is None or r.fun < best[0]: best = (r.fun, r.x)
    q = with_(p, *best[1]); json.dump(q, open("params/ssrc1.json", "w"), indent=1)
    print("written", np.round(best[1], 3))
