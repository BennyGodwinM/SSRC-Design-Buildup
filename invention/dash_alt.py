"""Concept T1/T2: dash altitude and Mach target vs thrust-to-drag probability (Rev F.2 chain).
Run from repo root:  SSRC_REV=F2 PROP82=/path/to/extracted/propulsion-parent python3 invention/dash_alt.py
PROP82 = directory containing propulsion/ from PR #82 (branch claude/project-thread-8chx8u) with src -> repo src symlink (see invention/README.md).
Method: thrust = P1000 deck x wide-prior Monte-Carlo draw (propulsion/weight/engine_uncertainty.draw, 400 samples, installation 0.935 sampled) as in engine_survey;
drag = mission_model_hi Tables.drag (Rev F.2 Aero + CFD offset) x N(1,0.06). NaN deck points (solver non-convergence) are excluded, as in engine_survey, and reported."""
import os, sys, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROP = os.environ.get("PROP82", "/tmp/p82")
for p in (os.path.join(ROOT, "mission"), os.path.join(ROOT, "src"), os.path.join(PROP, "propulsion"), os.path.join(PROP, "propulsion", "weight")): sys.path.insert(0, p)
from mission_model_hi import Tables, build_tables
from engine_uncertainty import draw
from ssrc.atmos import isa
tb = Tables(build_tables())
S = draw(400, 11); n = S["n"]; rng = np.random.default_rng(5)
HS = [3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000]; MS = [1.02, 1.05, 1.08, 1.10, 1.20]
W = 25.0*9.80665                                    # lift = weight at mid-dash mass (N); induced drag is small at these q
out = dict(HS=HS, MS=MS, P={}, TD50={}, TD10={}, F50={}, D={}, nan_frac={})
for M in MS:
    for h in HS:
        F = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]
        ok = np.isfinite(F); out["nan_frac"][f"{M}_{h}"] = float(1-ok.mean())
        D = tb.drag(M, h, W)*np.clip(rng.normal(1, 0.06, n), 0.5, None)
        td = (F/D)[ok]
        k = f"{M}_{h}"
        out["P"][k] = float((td >= 1).mean()); out["TD50"][k] = float(np.percentile(td, 50)); out["TD10"][k] = float(np.percentile(td, 10))
        out["F50"][k] = float(np.nanmedian(F)); out["D"][k] = float(tb.drag(M, h, W))
json.dump(out, open(os.path.join(ROOT, "invention", "out", "dash_alt.json"), "w"), indent=1)
print("P(T/D>=1) rows M, cols h =", HS)
for M in MS: print(M, " ".join(f"{out['P'][f'{M}_{h}']:.2f}" for h in HS), "| TD50", " ".join(f"{out['TD50'][f'{M}_{h}']:.2f}" for h in HS))
# analytic cross-check (second method): turbojet lapse F ~ rho^0.7..0.8 (textbook), drag ~ p x CdA(Re)
from math import isclose
r = lambda h: float(isa(h)[2])/float(isa(0)[2]); p = lambda h: float(isa(h)[1])
for a, b in ((4000, 6000), (4000, 8000), (4000, 10000)):
    Fd = out["F50"][f"1.1_{b}"]/out["F50"][f"1.1_{a}"]; Dd = out["D"][f"1.1_{b}"]/out["D"][f"1.1_{a}"]
    print(f"{a}->{b} m: deck F ratio {Fd:.3f}  rho^0.7 {r(b)**0.7/r(a)**0.7:.3f} rho^0.8 {r(b)**0.8/r(a)**0.8:.3f} | chain D ratio {Dd:.3f}  p ratio {p(b)/p(a):.3f}  p*(rho ratio)^-0.15 {p(b)/p(a)*(r(b)/r(a))**-0.15:.3f}")
