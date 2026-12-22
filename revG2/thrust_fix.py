"""Corrected rating law and haircut variants for the dash Monte-Carlo on G.2 rc1 (10:35Z). SSRC_REV=G2R PYTHONPATH=src python3 revG2/thrust_fix.py -> revG2/out/thrust_fix.json
Old: rate = 1 + U(0.5,1)*(rating_gain-1) = x1.06-1.12 for the 6 % rating. New: rate = (1+r)^k, k ~ U(2.6, 3.5) (deck law, PR #92): 6 % -> x1.16-1.23, 8 % -> x1.22-1.31.
Reheat realisation of the cycle gain: tri(0.75,0.92,1.08) ('haircut', old) or 1.0 (no haircut). Thrust adds (N) are added to the net thrust, last 5 s only. Mass shifts on basis F."""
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
rey = {8000: .07, 9000: .12}; M = 1.05
rows = mp.get(P, 1.0)["rows"]; rng = np.random.default_rng(5); n = 100000
mm = np.array([r["kg"] for r in rows]); sg = np.array([mp.SIGMA[r["status"]] for r in rows]); keep = np.array([r["id"] != "C01" for r in rows])
gr = sum(r["kg"]*mp.GROWTH[r["status"]] for r in rows if r["id"] != "C01"); tot = (mm*(1+sg*rng.standard_normal((n, len(rows))))*keep).sum(1)
ne = rng.poisson(gr/(0.15*np.exp(0.81/2)), n); mass = tot+np.array([rng.lognormal(np.log(0.15), 0.9, k).sum() for k in ne])
CFG = [("A: 6 % rating (deck law), no extras", 0.06, 0.0, 0.0), ("B: R-lite = 8 % rating + nozzle Cv +8 N, +0.05 kg", 0.08, 8.0, 0.05), ("C: B + tapered 2100 K late fuel +24 N, +0.15 kg total", 0.08, 32.0, 0.15)]
out = dict(config=[c[0] for c in CFG], runs=[])
for h in (9000, 8000):
    F1 = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]; ok = np.isfinite(F1); r_dry = dry.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; r_wet = eng.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; gain = r_wet/r_dry/eng.rating_gain
    for rn, newlaw in (("old rating (x1.06-1.12 at 6 %)", False), ("deck law k 2.6-3.5", True)):
        for hn, hair in (("haircut 0.92", True), ("no haircut", False)):
            for nm, r, dT, dm in CFG:
                if not newlaw and r != 0.06: continue
                rr = np.random.default_rng(3); real = rr.triangular(0.75, 0.92, 1.08, N) if hair else np.ones(N); u = rr.uniform(0.5, 1.0, N); k = rr.uniform(2.6, 3.5, N); uu = rr.uniform(0, 1, N)
                rate = (1+r)**k if newlaw else 1+u*(eng.rating_gain-1)
                Fb = F1*r_dry*(1+(gain-1)*real)*rate
                for case, rs in (("mid", 0.5), ("full", 1.0)):
                    F = (Fb*(1-uu*rey[h]*1.3*rs)+dT)
                    pm = float((mass+dm <= 25).mean())
                    for D9 in (440.0, 478.5, 429.5, 399.5, 384.5, 369.5):
                        Dh = D9*float(pf.drag(M, h, 22.0))/float(pf.drag(M, 9000, 22.0)); dash = float(((F/(Dh*np.clip(np.random.default_rng(4).normal(1, .06, N), .5, None)))[ok] >= 1).mean())
                        out["runs"].append(dict(h=h, rating=rn, haircut=hn, config=nm, reynolds=case, D9=D9, p_mass=pm, F_median=float(np.median(F[ok])), dash=dash, joint=pm*dash*0.94*0.99*0.92))
json.dump(out, open(os.path.join(R, "revG2", "out", "thrust_fix.json"), "w"), indent=1)
