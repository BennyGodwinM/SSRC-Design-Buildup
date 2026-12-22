"""Dash P(T/D>=1) at M1.05 for CFD-basis drag scenarios (G.2 rc1). SSRC_REV=G2R PYTHONPATH=src python3 revG2/dash_scen.py -> revG2/out/dash_scen.json
Drag at 9 km = scenario D9; at 8 km = D9 x (chain D8 / chain D9) (same CD, ASSUMED). Thrust model as engine_survey/revg_mc.py (needs propulsion/ from PR #82)."""
import os, sys, json
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [os.path.join(R, "src"), os.path.join(R, "propulsion"), os.path.join(R, "propulsion", "weight")]
from engine_uncertainty import draw
from ssrc.design import Design
from ssrc.reve import load_E
from ssrc.performance import Perf
from ssrc.engine import ENGINES, Engine
P = load_E(); d = Design(P); pf = Perf(d); eng = d.engine; N = 400; S = draw(N, 11); p1000 = ENGINES["P1000"]; dry = Engine("d", 550, 0.93, 5.4, .1786, .416, .144, pr0=3.8)
rey = {8000: .07, 9000: .12}; M = 1.05; m = pf.m0-0.5*pf.fuel0
SC = [("CFD clean G.0", 440.0), ("+ placeholders: growth 10, chute 0.5, tail friction 3, layout L 15, main gear fairings O1 10 (nose blister 0) = +38.5", 478.5), ("+ down fins out -9", 469.5),
      ("+ shaping -40 (drag study free items: area distribution, nose bevel, duct ramp)", 429.5), ("+ shaping -70 (incl. waisting, small items)", 399.5), ("+ thin-surface -20 % (-15)", 384.5), ("+ reheat 2100 K (+15 N thrust equiv, -15 N)", 369.5), ("+ reheat 2200 K (+32 N equiv, -32 N) instead", 352.5)]
out = []
for nm, D9 in SC:
    row = dict(case=nm, D9=D9)
    for h in (8000, 9000):
        F1 = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]; ok = np.isfinite(F1); r_dry = dry.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; r_wet = eng.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; gain = r_wet/r_dry/eng.rating_gain
        Dh = D9*float(pf.drag(M, h, m))/float(pf.drag(M, 9000, m))
        for case, rs in (("none", 0.0), ("mid", 0.5), ("full", 1.0)):
            rr = np.random.default_rng(3); F = F1*r_dry*(1+(gain-1)*rr.triangular(0.75, 0.92, 1.08, N))*(1+rr.uniform(0.5, 1.0, N)*(eng.rating_gain-1))*(1-rr.uniform(0, 1, N)*rey[h]*1.3*rs)
            row["%d_%s" % (h, case)] = float(((F/(Dh*np.clip(rr.normal(1, .06, N), .5, None)))[ok] >= 1).mean())
    out.append(row)
json.dump(out, open(os.path.join(R, "revG2", "out", "dash_scen.json"), "w"), indent=1)
for r in out: print(r["case"][:70], r["D9"], {k: round(v, 2) for k, v in r.items() if k[0].isdigit()})
