"""Weighted scoring matrix + weight sensitivity for the layout trade. Reads analysis/layout_trade.json and acd_trade.json -> analysis/trade_score.json"""
import json, os, numpy as np
from .design import ROOT
A = os.path.join(ROOT, "analysis")
L = {r["key"]: r for r in json.load(open(os.path.join(A, "layout_trade.json")))}
ACD = json.load(open(os.path.join(A, "acd_trade.json")))
keys = [k for k in "RABCD" if k in L and k in ACD]
# 3-D CFD correction (inviscid Euler, M1.1, 3 km) for finalists: drag_k = model drag of R + (CFD_k - CFD_R); 5 km scaled by q ratio
CFD = {r["name"]: r["total_N"] for r in json.load(open(os.path.join(A, "cfd3d_runs.json")))}
CF = {"R": CFD["revD_L3"], "C": CFD["tradeC"], "D": CFD["tradeD"]}
CORR = {}
for k in CF:
    dl = CF[k]-CF["R"]; p = L[k]["perf"]; q5 = p["D_5000_1.1"]/p["D_3000_1.1"]
    p["3000_1.1c"] = p["T_3000_1.1"]/(L["R"]["perf"]["D_3000_1.1"]+dl); p["5000_1.1c"] = p["T_5000_1.1"]/(L["R"]["perf"]["D_5000_1.1"]+dl*q5); CORR[k] = dl
QUAL = {"R": (0.6, 0.8), "A": (0.7, 0.6), "B": (0.5, 0.4), "C": (0.35, 0.3), "D": (0.5, 0.5)}
def m(k):
    r = L[k]; s = r["stab"]; p = r["perf"]
    return {
     "T/D M1.1, 3 km": (0.12, p.get("3000_1.1c", p["3000_1.1"]), 0.95, 1.12),
     "T/D M1.1, 5 km": (0.06, p.get("5000_1.1c", p["5000_1.1"]), 1.05, 1.25),
     "Mass margin (kg)": (0.10, r["margin"], 0.0, 0.9),
     "Approach speed (kt)": (0.10, r["landing"]["Vapp_kt"], 110, 85),
     "Pitch authority left at 3 g": (0.12, 1 - abs(s["auth3g"]), 0.0, 1.0),
     "Static-margin miss at M1.1 (pts)": (0.05, -abs(s["1.1"]["SM"]-40), -25, 0),
     "Short-period damping M1.1": (0.07, s["1.1"]["sp_zeta"], 0.08, 0.2),
     "Min flutter ratio": (0.05, r["flutter"]["min_ratio"], 1.3, 3.0),
     "Hinge moment at 3 g (N m)": (0.05, s["H3g_Nm"], 15.0, 0.0),
     "ACD constraint margin (T/W)": (0.08, ACD[k]["min_tw_margin"], -0.10, 0.0),
     "Integration / mfg risk (qual.)": (0.08, QUAL[k][0], 0, 1),
     "Design maturity (qual.)": (0.08, QUAL[k][1], 0, 1)}
rows = {}
for k in keys:
    for nm, (w, v, lo, hi) in m(k).items():
        rows.setdefault(nm, dict(w=w, lo=lo, hi=hi, vals={}, sc={}))
        rows[nm]["vals"][k] = v; rows[nm]["sc"][k] = float(np.clip((v-lo)/(hi-lo), 0, 1))
names = list(rows); W0 = np.array([rows[n]["w"] for n in names]); W0 /= W0.sum()
S = np.array([[rows[n]["sc"][k] for k in keys] for n in names]); tot = W0 @ S
rng = np.random.default_rng(1); wins = {k: 0 for k in keys}; N = 20000
for _ in range(N):
    w = rng.dirichlet(np.ones(len(names))*2.0); wins[keys[int(np.argmax(w @ S))]] += 1
oat = {}
for i, n in enumerate(names):
    for f in (0.5, 2.0):
        w = W0.copy(); w[i] *= f; w /= w.sum(); oat[f"{n} x{f}"] = keys[int(np.argmax(w @ S))]
q = {k: 0 for k in keys}
for _ in range(5000):
    S2 = S.copy(); S2[-2:] = np.clip(S2[-2:] + rng.uniform(-0.2, 0.2, S2[-2:].shape), 0, 1); q[keys[int(np.argmax(W0 @ S2))]] += 1
out = dict(keys=keys, names=names, weights=W0.tolist(), scores=S.tolist(), total=dict(zip(keys, tot.tolist())),
           rows={n: dict(w=rows[n]["w"], lo=rows[n]["lo"], hi=rows[n]["hi"], vals=rows[n]["vals"]) for n in names},
           dirichlet_win_frac={k: wins[k]/N for k in keys}, oat_winner=oat, qual_noise_win={k: q[k]/5000 for k in keys}, cfd_total_N=CF, cfd_delta_vs_R_N=CORR)
json.dump(out, open(os.path.join(A, "trade_score.json"), "w"), indent=1)
best = max(out["total"], key=out["total"].get)
print("total", {k: round(v, 3) for k, v in out["total"].items()}); print("dirichlet", out["dirichlet_win_frac"]); print("qual noise", out["qual_noise_win"])
print({k: v for k, v in oat.items() if v != best})
