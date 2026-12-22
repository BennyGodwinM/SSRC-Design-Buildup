"""Design the pitch SAS at every envelope point and sweep servo bandwidth.  python3 -m ssrc.sas.run_pitch -> analysis/sas/pitch_design.json"""
import json, os, sys, numpy as np
from multiprocessing import Pool
from .plant import envelope
from . import pitch as PI
from ..design import ROOT
WA = [40.0, 60.0, 100.0, 150.0, 250.0]

def job(a):
    n, wa = a; p = envelope()[n]
    try: o = PI.design(p, wa=wa)
    except Exception as e: return n, wa, None
    if o is None: return n, wa, None
    o = dict(g=[float(x) for x in o["g"]], mg=o["mg"], zeta=float(o["zeta"]), step=o["step"], feasible=PI.feasible(o))
    return n, wa, o

if __name__ == "__main__":
    env = envelope(); jobs = [(n, wa) for n in env for wa in WA]
    with Pool(3) as pool: res = pool.map(job, jobs, chunksize=1)
    out = {}
    for n, wa, o in res: out.setdefault(n, {})[str(wa)] = o
    os.makedirs(os.path.join(ROOT, "analysis", "sas"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "analysis", "sas", "pitch_design.json"), "w"), indent=1, default=float)
    for n in out:
        print(n, {wa: (o["feasible"] if o else None) for wa, o in out[n].items()})
