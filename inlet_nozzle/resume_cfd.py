"""Continue an interrupted Euler inlet case and post it: python3 resume_cfd.py <case dir name> <M> <scale> <th|none> <x0>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inlet_cfd as IC
from ssrc import cfd_run as R, cfd_axi_study as S
name, M, scale, x0 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[5]); case = os.path.join(IC.R.__globals__["ROOT"] if False else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cfd", "openfoam"), name)
tl = R.advance(case, 0.024, "second", 560)
if tl >= 0.024-1e-9:
    r, m, pf = S.report(case); info = json_info = None
    out = dict(case=name, M=M, scale=scale, x0=x0, th=None if sys.argv[4] == "none" else float(sys.argv[4]), t=tl, mdot_face=m, forces={k: v["Fx"] for k, v in r.items()})
    ptf, Mf = IC.face_pt(case); out["pt_face"] = ptf
    db = json.load(open(IC.OUT)); db[name] = dict(out, scale=scale, mfr=None, recovery=None); json.dump(db, open(IC.OUT, "w"), indent=1); print(json.dumps(out))
else: print("incomplete", tl)
