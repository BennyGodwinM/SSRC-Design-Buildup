"""(a) static-margin floor: pitch design feasibility vs SM (M1.1, 3 km, 60 % fuel plant shifted) and servo bandwidth; (b) schedule nodes (worst-CG design per Mach).
python3 -m ssrc.sas.run_sweeps -> analysis/sas/sm_floor.json, pitch_nodes.json"""
import json, os, numpy as np
from multiprocessing import Pool
from .plant import envelope, build
from . import pitch as PI
from .schedule import NODES, node_plant
from .run_design import _js
from ..design import ROOT
SMS = [-0.04, -0.08, -0.10, -0.12, -0.14, -0.16, -0.18, -0.20]; WAS = [100.0, 150.0, 250.0, 400.0]

def job(a):
    kind = a[0]
    if kind == "sm":
        _, sm, wa = a; p0 = envelope()["dash_1.1_60"]; p = p0.perturbed(dSM=sm-p0.SM)
    else:
        _, ni = a; p = node_plant(NODES[ni]); wa = 150.0
    o = PI.design(p, wa=wa)
    if o is None: return a, None
    o = json.loads(json.dumps(o, default=_js)); o["feasible"] = bool(PI.feasible(o)); o["pole"] = p.p_unstable(); o["SM"] = p.SM; return a, o

if __name__ == "__main__":
    jobs = [("sm", s, w) for s in SMS for w in WAS]+[("node", i) for i in range(len(NODES))]
    out = dict(sm={}, nodes={}); d = os.path.join(ROOT, "analysis", "sas")
    with Pool(4) as pool:
        for a, o in pool.imap_unordered(job, jobs, chunksize=1):
            if a[0] == "sm": out["sm"].setdefault(str(a[1]), {})[str(a[2])] = o
            else: out["nodes"][NODES[a[1]][0]] = o
            print(a, (o or {}).get("feasible"), flush=True)
            json.dump(out["sm"], open(os.path.join(d, "sm_floor.json"), "w"), indent=1); json.dump(out["nodes"], open(os.path.join(d, "pitch_nodes.json"), "w"), indent=1)
