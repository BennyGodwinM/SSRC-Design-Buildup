"""Rev E.3 baseline: reworked wing (12-ply skin variants), split balanced pivoting elevon panels, up/down tip-fin pairs at 70 % span.  -> analysis/aeroelastics/dlm_results7_p{part}.json"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tipfin import *
import run_dlm as R1
R1.ALTS = (0.0, 3000.0); R1.MACHS = (0.7, 0.9, 0.95)
SPLIT = (0.221-Y_BODY)/(S["wing"][0]["semi"]-Y_BODY)
CASES = [("12-ply, tip fins, balanced, sym", 8, 4, True, +1, "zero"), ("12-ply, tip fins, balanced, antisym", 8, 4, True, -1, "zero"),
         ("12-ply, no tip fins, balanced, sym", 8, 4, False, +1, "zero"), ("10-ply (6 x45), tip fins, balanced, sym", 6, 4, True, +1, "zero"),
         ("8-ply (4 x45), tip fins, balanced, sym", 4, 4, True, +1, "zero"), ("8-ply (4 x45), tip fins, balanced, antisym", 4, 4, True, -1, "zero"),
         ("6-ply (4 x45 + 2 x0), tip fins, balanced, sym", 4, 2, True, +1, "zero"), ("12-ply, tip fins, as built (unbalanced), sym", 8, 4, True, +1, "as_built")]
def main(part, nparts):
    W = ReworkWing(); out = {}
    for i, (label, n45, n0, fins, sym, bal) in enumerate(CASES):
        if i % nparts != part: continue
        pa = W.variant(n45, n0, split=SPLIT, balance=bal); pa.tag = "wing"
        sysm = TipSystem("tip", pa, fins=fins, sym=sym, nm=9)
        row = R1.margins(sysm, label); row["worst"] = R1.worst(row); row.update(n45=n45, n0=n0, fins=fins, sym=sym, balance=bal, mass_delta_kg=pa.mass_delta, f_noFin=[float(x) for x in sysm.f0[:6]] if fins else None)
        out[label] = row; json.dump(out, open(os.path.join(R1.OUT, f"dlm_results7_p{part}.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main(int(sys.argv[1]), int(sys.argv[2]))
