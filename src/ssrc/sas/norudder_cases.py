"""No-rudder closure on shifted geometries (cases A1, A2 from the Rev E thread): Cn_beta overridden per point.  python3 -m ssrc.sas.norudder_cases <case> <point> <Cn_beta>"""
import sys, json, numpy as np
from . import norudder as N
case, pt, cnb = sys.argv[1], sys.argv[2], float(sys.argv[3])
p = N.setup(pt, 0.009); p.Cn_b = cnb; A, B, idx = N.sys_(p); ol = N.zmin(A); evs = np.linalg.eigvals(A); g, r = N.design(p)
from scipy.signal import StateSpace, lsim
from . import actuators as AC
Nn = A.shape[0]; K = N.Krow(idx, Nn, g); x0 = np.zeros(Nn); x0[0] = np.radians(1.0); t = np.linspace(0, 5, 1500)
_, y, _ = lsim(StateSpace(A-K.T[:0].T if False else A-B@K, np.zeros((Nn, 1)), -K[:1], np.zeros((1, 1))), np.zeros_like(t), t, X0=x0)
out = dict(case=case, point=pt, Cn_b=cnb, open_zeta=ol, open_maxRe=float(np.linalg.eigvals(A).real.max()), g=g, res=r, elevon_per_deg_beta=float(np.degrees(abs(y).max())), elevon_limit=AC.dmax_deg("elevon", p.q))
print(json.dumps(out, default=float)[:600], flush=True)
json.dump(out, open(f"/home/user/repo/analysis/sas/norudder_{case}_{pt}.json", "w"), indent=1, default=float)
