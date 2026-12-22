"""Tip-fin flutter mitigation study: fin mass, chordwise position, aero on/off, stiffer wing.  -> analysis/aeroelastics/dlm_results8_p{part}.json"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tipfin import *
import run_dlm as R1
R1.ALTS = (0.0, 3000.0); R1.MACHS = (0.7, 0.9, 0.95)
SPLIT = (0.221-Y_BODY)/(S["wing"][0]["semi"]-Y_BODY)
CASES = [("fin mass 0.39 kg, x shift 0 (baseline)", dict()), ("fin mass only (aerodynamics of the fins off)", dict(fin_aero=False)), ("fin aerodynamics only (mass off)", dict(fin_mass_on=False)),
         ("fin 0.10 m forward", dict(fin_dx=-0.10)), ("fin 0.20 m forward", dict(fin_dx=-0.20)), ("fin mass 0.25 kg", dict(fin_mass=0.25)), ("fin mass 0.25 kg, 0.10 m forward", dict(fin_mass=0.25, fin_dx=-0.10)), ("fin mass 0.15 kg", dict(fin_mass=0.15))]
def main(part, nparts):
    W = ReworkWing(); out = {}
    for i, (label, kw) in enumerate(CASES):
        if i % nparts != part: continue
        pa = W.variant(8, 4, split=SPLIT, balance="zero"); pa.tag = "wing"
        sysm = TipSystem("tip", pa, fins=True, sym=+1, nm=9, **kw)
        row = R1.margins(sysm, label); row["worst"] = R1.worst(row); row["kw"] = kw; row["f_noFin"] = [float(x) for x in sysm.f0[:6]]
        out[label] = row; json.dump(out, open(os.path.join(R1.OUT, f"dlm_results8_p{part}.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main(int(sys.argv[1]), int(sys.argv[2]))
