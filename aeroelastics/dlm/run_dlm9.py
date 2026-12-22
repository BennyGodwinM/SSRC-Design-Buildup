"""+-45 ply sensitivity of the reworked wing WITHOUT tip fins (split balanced pivoting panels).  -> analysis/aeroelastics/dlm_results9_p{part}.json"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tipfin import *
import run_dlm as R1
R1.ALTS = (0.0, 3000.0); R1.MACHS = (0.7, 0.9, 0.95)
SPLIT = (0.221-Y_BODY)/(S["wing"][0]["semi"]-Y_BODY)
CASES = [("10-ply (6 x45 + 4 x0)", 6, 4), ("8-ply (4 x45 + 4 x0)", 4, 4), ("6-ply (4 x45 + 2 x0)", 4, 2), ("4-ply (2 x45 + 2 x0)", 2, 2)]
def main(part, nparts):
    W = ReworkWing(); out = {}
    for i, (label, n45, n0) in enumerate(CASES):
        if i % nparts != part: continue
        pa = W.variant(n45, n0, split=SPLIT, balance="zero"); pa.tag = "wing"; sysm = TipSystem("tip", pa, fins=False, sym=+1, nm=9)
        row = R1.margins(sysm, label); row["worst"] = R1.worst(row); row.update(n45=n45, n0=n0, mass_delta_kg=pa.mass_delta)
        out[label] = row; json.dump(out, open(os.path.join(R1.OUT, f"dlm_results9_p{part}.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main(int(sys.argv[1]), int(sys.argv[2]))
