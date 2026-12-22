"""Re-run the k = 0 (free hinge) cases of run_dlm.py after the zero-frequency stability-threshold fix; merges into dlm_results.json"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes import *; from flutter import *
import run_dlm as R1
part, nparts = int(sys.argv[1]), int(sys.argv[2]); rat = fin_installed_ratio()[0]; jobs = []
for bal, arm in (("as_built", 0.5), ("zero", 0.5), ("as_built", 0.3), ("zero", 0.3)):
    jobs.append((f"rudder arm {arm} cf, {bal}, hinge k 0 N m/rad", "rudder", lambda bal=bal, arm=arm: fin_flap(arm=arm, k=0.0, balance=bal, ratio_f1=rat), "fin", dict(nm=5), +1))
for sym in (+1, -1):
    for bal in ("as_built", "zero"):
        jobs.append((f"wing {'sym' if sym>0 else 'antisym'}, elevon {bal}, k 0", "wing", lambda bal=bal: wing_flap(k=0.0, balance=bal), "wing", dict(nm=6), sym))
out = {}
for i, (label, grp, mk, tag, kw, sym) in enumerate(jobs):
    if i % nparts != part: continue
    pa = mk(); pa.tag = tag; row = R1.margins(System(grp, [pa], sym=sym, **kw), label); row["group"] = grp; row["worst"] = R1.worst(row); out[label] = row
    json.dump(out, open(os.path.join(R1.OUT, f"dlm_k0_p{part}.json"), "w"), default=float)
