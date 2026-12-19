"""(Pitch designs now come from robust.py; this runs the roll/yaw designs.)  Design pitch (g-command) and roll/yaw SAS at every envelope point and sweep servo bandwidth.  python3 -m ssrc.sas.run_design -> analysis/sas/{pitch,lat}_design.json"""
import json, os, numpy as np
from multiprocessing import Pool
from .plant import envelope
from . import pitch as PI, lat as LT
from ..design import ROOT
WA_P = [40.0, 60.0, 100.0, 150.0, 250.0]; WA_L = [60.0, 150.0, 250.0]

def _js(x):
    import numpy as np
    return x.tolist() if isinstance(x, np.ndarray) else float(x)

def job(a):
    kind, n, wa = a; p = envelope()[n]
    try: o = (PI if kind == "pitch" else LT).design(p, wa=wa)
    except Exception as e: return a, dict(error=str(e))
    if o is None: return a, None
    o = json.loads(json.dumps(o, default=_js)); o["feasible"] = bool((PI if kind == "pitch" else LT).feasible(o)); return a, o

if __name__ == "__main__":
    env = envelope(); jobs = [("lat", n, 150.0) for n in env]+[("lat", n, wa) for n in ("dash_1.1_30", "landing_app") for wa in (60.0, 250.0)]
    out = dict(pitch={}, lat={}); os.makedirs(os.path.join(ROOT, "analysis", "sas"), exist_ok=True)
    with Pool(4) as pool:
        for (k, n, wa), o in pool.imap_unordered(job, jobs, chunksize=1):
            out[k].setdefault(n, {})[str(wa)] = o; print(k, n, wa, (o or {}).get("feasible"), flush=True)
            for kk in out: json.dump(out[kk], open(os.path.join(ROOT, "analysis", "sas", f"{kk}_design.json"), "w"), indent=1)
    for k in out:
        for n in out[k]: print(k, n, {wa: (o["feasible"] if o and "feasible" in o else None) for wa, o in out[k][n].items()})
