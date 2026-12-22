"""Reference comparison on the recalibrated drag (cfd_inc_scale 1.87). SSRC_REV=F2 PYTHONPATH=src python3 revG2/refcompare.py -> revG2/out/refcompare.json
F.2 (P1000, dry) dash probability at 8/9 km, M1.05/M1.10: T/D>=1 with deck-prior thrust draws (propulsion/engine_uncertainty), Reynolds loss ~1 % (P1000), drag x N(1,0.06)."""
import os, sys, json
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [os.path.join(R, "src"), os.path.join(R, "propulsion"), os.path.join(R, "propulsion", "weight")]
from engine_uncertainty import draw
from ssrc.design import Design
from ssrc.reve import load_E
from ssrc.performance import Perf
from ssrc.aero import isa
P = load_E(); P["cfd_inc_scale"] = 1.87; d = Design(P); pf = Perf(d); A = pf.A; m = pf.m0-0.5*pf.fuel0
S = draw(400, 11); out = []
for h in (8000.0, 9000.0):
  for M in (1.05, 1.10):
    F = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]; ok = np.isfinite(F); F = F*0.99
    T, p, rho, a, mu = isa(h); A.h = h; D, c, q, CL = A.drag(M, m*9.80665, h)
    g = np.clip(np.random.default_rng(4).normal(1, .06, F.size), .5, None)
    out.append(dict(h=h, M=M, D=float(D), F_med=float(np.median(F[ok])), TD=float(np.median(F[ok])/D), dash=float(((F/(D*g))[ok] >= 1).mean())))
    print(out[-1])
json.dump(out, open(os.path.join(R, "revG2", "out", "refcompare.json"), "w"), indent=1)
