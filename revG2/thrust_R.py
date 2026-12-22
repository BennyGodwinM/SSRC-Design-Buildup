"""Afterburner configuration R (PR #92 round 3, 10:11Z): mass +0.7 kg, thrust +39 N (no 8 % rating) / +56 N (8 % rating) at P50 added to F (N). Joint on G.2 rc1. SSRC_REV=G2R PYTHONPATH=src python3 revG2/thrust_R.py"""
import os, sys, json
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [os.path.join(R, "src"), os.path.join(R, "propulsion"), os.path.join(R, "propulsion", "weight")]
from engine_uncertainty import draw
from ssrc.design import Design
from ssrc.reve import load_E
from ssrc.performance import Perf
from ssrc.engine import ENGINES, Engine
from ssrc.massprops import model as mp
P = load_E(); d = Design(P); pf = Perf(d); eng = d.engine; N = 400; S = draw(N, 11); p1000 = ENGINES["P1000"]; dry = Engine("d", 550, 0.93, 5.4, .1786, .416, .144, pr0=3.8)
rey = {8000: .07, 9000: .12}; M = 1.05; m = pf.m0-0.5*pf.fuel0
# mass basis F (lumpy growth), as g2_mc.py
rows = mp.get(P, 1.0)["rows"]; rng = np.random.default_rng(5); n = 100000
mm = np.array([r["kg"] for r in rows]); sg = np.array([mp.SIGMA[r["status"]] for r in rows]); keep = np.array([r["id"] != "C01" for r in rows])
gr = sum(r["kg"]*mp.GROWTH[r["status"]] for r in rows if r["id"] != "C01"); tot = (mm*(1+sg*rng.standard_normal((n, len(rows))))*keep).sum(1)
ne = rng.poisson(gr/(0.15*np.exp(0.81/2)), n); mass = tot+np.array([rng.lognormal(np.log(0.15), 0.9, k).sum() for k in ne])
pm0, pm1 = float((mass <= 25).mean()), float((mass+0.7 <= 25).mean())
out = dict(p_mass_base=pm0, p_mass_R=pm1, rows=[])
h = 9000; F1 = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]; ok = np.isfinite(F1); r_dry = dry.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; r_wet = eng.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; gain = r_wet/r_dry/eng.rating_gain
Dchain = float(pf.drag(M, h, m)); rr = np.random.default_rng(3)
Fb = F1*r_dry*(1+(gain-1)*rr.triangular(0.75, 0.92, 1.08, N))*(1+rr.uniform(0.5, 1.0, N)*(eng.rating_gain-1)); u = rr.uniform(0, 1, N)
out["F_median_mid_N"] = float(np.median(Fb[ok]*(1-0.5*u[ok]*rey[h]*1.3))); out["T_det_chain"] = float(pf.thrust(M, h)[0])
for D9 in (478.5, 469.5, 429.5, 399.5, 384.5, 369.5):
    row = dict(D9=D9)
    for nm, dT, dm in (("baseline", 0, 0), ("R no 8% rating (+39 N, +0.7 kg)", 39, 0.7), ("R with 8% (+56 N, +0.7 kg)", 56, 0.7), ("R-lite: 8 % rating + nozzle Cv (+25 N, +0.05 kg)", 25, 0.05), ("R-mid: R-lite + late outer fuel / 0.8 mm liner (+49 N, +0.45 kg)", 49, 0.45), ("thrust only (+56 N, no mass)", 56, 0.0)):
        F = (Fb+dT)*(1-0.5*u*rey[h]*1.3); dash = float(((F/(D9*np.clip(np.random.default_rng(4).normal(1, .06, N), .5, None)))[ok] >= 1).mean())
        pm = float((mass+dm <= 25).mean()); row[nm] = dict(dash_mid=dash, p_mass=pm, joint=pm*dash*0.94*0.99*0.92)
    out["rows"].append(row)
json.dump(out, open(os.path.join(R, "revG2", "out", "thrust_R.json"), "w"), indent=1)
print(round(pm0, 3), round(pm1, 3), round(out["F_median_mid_N"], 0), round(out["T_det_chain"], 0))
for r in out["rows"]: print(r["D9"], {k: (round(v["dash_mid"], 2), round(v["joint"], 3)) for k, v in r.items() if k != "D9"})
