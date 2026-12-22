"""Dash P vs chain-to-CFD drag gap (G.2 provisional params). SSRC_REV=G2 PYTHONPATH=src python3 revG2/cfd_gap.py ; same thrust model as engine_survey/revg_mc.py (CFD 440 N at 9 km scaled to 8 km by the chain drag ratio, i.e. same CD ratio assumed; needs propulsion/ from PR #82)."""
import os, sys, json
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [os.path.join(R, "src"), os.path.join(R, "propulsion"), os.path.join(R, "propulsion", "weight")]
from engine_uncertainty import draw
from ssrc.design import Design
from ssrc.reve import load_E
from ssrc.performance import Perf
from ssrc.engine import ENGINES, Engine
P = load_E(); d = Design(P); pf = Perf(d); eng = d.engine; N = 400; S = draw(N, 11); p1000 = ENGINES["P1000"]; dry = Engine("d", 550, 0.93, 5.4, .1786, .416, .144, pr0=3.8)
rey = {8000: .07, 9000: .12}; M = 1.05; mmid = 23.8-0.5*5.0+0.0
out = {}
for h in (8000, 9000):
    F1 = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]; ok = np.isfinite(F1); r_dry = dry.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; r_wet = eng.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; gain = r_wet/r_dry/eng.rating_gain
    Dc = float(pf.drag(M, h, mmid)); q = 0.5*1.4*{8000: 35600, 9000: 30800}[h]*M*M
    row = dict(D_chain=Dc, T_det=float(pf.thrust(M, h)[0]), q_kPa=q/1000)
    for case, rs in (("none", 0.0), ("mid", 0.5), ("full", 1.0)):
        for nm, Dt in (("chain", Dc), ("cfd_440", 440.0*Dc/357.0), ("cfd_+10%", 484.0*Dc/357.0), ("cfd_-10%", 396.0*Dc/357.0), ("cfd_no_resize_credit_only", Dc/0.915)):
            rr = np.random.default_rng(3); F = F1*r_dry*(1+(gain-1)*rr.triangular(0.75, 0.92, 1.08, N))*(1+rr.uniform(0.5, 1.0, N)*(eng.rating_gain-1))*(1-rr.uniform(0, 1, N)*rey[h]*1.3*rs)
            row["%s_%s" % (nm, case)] = float(((F/(Dt*np.clip(rr.normal(1, .06, N), .5, None)))[ok] >= 1).mean())
    out[h] = row
json.dump(out, open(os.path.join(R, "revG2", "out", "cfd_gap.json"), "w"), indent=1)
for h, r in out.items(): print(h, {k: round(v, 3) for k, v in r.items()})
