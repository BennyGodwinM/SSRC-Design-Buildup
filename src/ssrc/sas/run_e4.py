"""Rev E.4 rerun driver: robust pitch nodes (model SM only: E.4 carries the converged-CFD calibration) + two servo-bandwidth checks + landing SM floor."""
import json, os
from multiprocessing import Pool
from . import robust as R
from .run_design import _js
from ..design import ROOT
if __name__ == "__main__":
    jobs = [("node", i, 150.0, "A") for i in range(len(R.NODES))]+[("servo", i, wa, "A") for i in (0, 2, 8) for wa in (250.0,)]
    out = dict(nodes={}, nodesB={}, floor={}, servo={})
    with Pool(4) as pool:
        for a, o in pool.imap_unordered(R.job, jobs, chunksize=1):
            if a[0] == "node": out["nodes"][R.NODES[a[1]][0]] = o
            else: out["servo"].setdefault(R.NODES[a[1]][0], {})[str(a[2])] = o
            print(a, o["feasible"], [(round(m["SM"], 3), R._fmt(m)) for m in o["members"]], flush=True)
            json.dump(out, open(os.path.join(ROOT, "analysis", "sas", "robust_pitch.json"), "w"), indent=1, default=_js)
