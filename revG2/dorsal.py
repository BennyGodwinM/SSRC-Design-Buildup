"""Single centreline dorsal fin vs wing-tip fins on G.2 rc2 (SSRC_REV=G2C PYTHONPATH=src python3 revG2/dorsal.py -> out/dorsal.json). Chain stability.py (Cn_b, Cl_b, Cn_r) and aero.py (drag, x1.87 increment), same Design; fin area sweep."""
import os, sys, json, copy
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(R, "src"))
from ssrc.design import Design
from ssrc.reve import load_E
from ssrc.performance import Perf
from ssrc.stability import Stab
from ssrc.mass import summary
P0 = load_E(); out = []
def run(label, P):
    d = Design(P); pf = Perf(d); A = pf.A; ms = summary(d); S = Stab(d, A, ms); mq = pf.m0-0.5*pf.fuel0; r = dict(case=label, L=float(d.L), x_cg=float(ms["x_cg"]))
    for M in (0.3, 0.9, 1.05):
        D = S.derivs(M, 1000.0 if M < 0.5 else 9000.0); r["Cnb_%g" % M] = float(D["Cn_b"]); r["Clb_%g" % M] = float(D["Cl_b"]); r["Cnr_%g" % M] = float(D["Cn_r"]); r["SM_%g" % M] = float(D["SM"])
    for h, M in ((9000.0, 1.05), (8000.0, 1.05)):
        A.h = h; Dg = A.drag(M, mq*9.80665, h)[0]; r["D_%d_%g" % (h, M)] = float(Dg)
    out.append(r); print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
run("tip fins (2 up, 2 down) baseline", copy.deepcopy(P0))
P1 = copy.deepcopy(P0); P1["tipfins"]["fins"] = [f for f in P1["tipfins"]["fins"] if f["role"] == "up"]; run("tip fins up only", P1)
for ar_ in (0.04, 0.06, 0.08, 0.10):
    P2 = copy.deepcopy(P0); P2.pop("tipfins"); P2["vtail"]["area"] = ar_; P2["vtail"]["count"] = 1; run("dorsal %.2f m2" % ar_, P2)
json.dump(out, open(os.path.join(R, "revG2", "out", "dorsal.json"), "w"), indent=1)
