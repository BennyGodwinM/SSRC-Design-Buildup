"""Reconciliation with PR #40 (FE-coupled tip-fin flutter): rigid-root fin kinematics vs pointwise ('fibre') kinematics, with/without fin side force.  -> analysis/aeroelastics/dlm_results10.json"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tipfin import *
import run_dlm as R1
R1.ALTS = (0.0, 3000.0); R1.MACHS = (0.7, 0.9, 0.95)
SPLIT = (0.221-Y_BODY)/(S["wing"][0]["semi"]-Y_BODY)
CASES = [("fibre kinematics (as PR46 v1), fin aero on", dict(rigid_root=False)), ("rigid-root fin, fin aero on", dict(rigid_root=True)), ("rigid-root fin, fin side force OFF", dict(rigid_root=True, fin_aero=False)),
         ("fibre kinematics, fin side force OFF", dict(rigid_root=False, fin_aero=False)), ("rigid-root fin, 0.15 kg", dict(rigid_root=True, fin_mass=0.15))]
def main(part, nparts):
    W = ReworkWing(); out = {}
    for i, (label, kw) in enumerate(CASES):
        if i % nparts != part: continue
        pa = W.variant(8, 4, split=SPLIT, balance="zero"); pa.tag = "wing"
        row = {}
        for sym in (+1, -1):
            sysm = TipSystem("tip", pa, fins=True, sym=sym, nm=9, **kw); r = R1.margins(sysm, label); row[f"sym{sym:+d}"] = dict(worst=R1.worst(r), f=[float(x) for x in sysm.f[:6]], detail=r)
        row["kw"] = kw; out[label] = row; json.dump(out, open(os.path.join(R1.OUT, f"dlm_results10_p{part}.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main(int(sys.argv[1]), int(sys.argv[2]))
