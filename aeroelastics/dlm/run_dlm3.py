"""Feasibility check of the avionics roll-authority elevon (PR #39): hinge arm 0.10 cf (hinge 40 % of the flap chord behind its leading edge), 25 % chord, outboard 60 % semispan.
-> analysis/aeroelastics/dlm_results3.json"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes import *; from flutter import *
import run_dlm as R1
OUT = R1.OUT; RHO_PB = 11340.0
def main():
    R = dict(cases=[], balance=[])
    y_in = (0.4*S["wing"][0]["semi"]-Y_BODY)/(S["wing"][0]["semi"]-Y_BODY)
    ARM = float(sys.argv[1]) if len(sys.argv) > 1 else 0.10
    for arm in (ARM,):
        for bal in ("zero", "as_built"):
            pa = wing_flap(cf=0.25, arm=arm, k=300.0, balance=bal, y_in=y_in, y_out=0.995)
            # lead capacity: strip 0.4 cf wide ahead of the hinge, half the local thickness filled
            reg = (pa.Yp >= pa.flap_span[0]) & (pa.Yp <= pa.flap_span[1]); hx = pa.xle(pa.Yp) + (1-0.25+(0.5-arm)*0.25)*pa.chord(pa.Yp)
            bal_reg = reg & (pa.Xp < hx) & (pa.Xp >= hx-0.4*0.25*pa.chord(pa.Yp))
            cap = float(np.sum(pa.W*bal_reg*0.5*pa.h*RHO_PB))
            # for 'as_built' the unbalance is reported; for 'zero' the lead that was added
            R["balance"].append(dict(arm=arm, balance=bal, unbalance_kg_m=pa.unbalance, lead_needed_kg_per_panel=pa.balance_mass, lead_capacity_kg_per_panel=cap, flap_mass_kg=pa.flap_mass,
                                     flap_span_m=[float(x) for x in pa.flap_span], chord_at_tip_m=float(pa.chord(pa.semi)), thickness_inboard_mm=float(1e3*0.04*pa.chord(pa.flap_span[0]))))
            for k in ((300.0, 150.0, 100.0, 30.0, 0.0) if ARM == 0.10 else (300.0, 100.0, 0.0)):
                pk = wing_flap(cf=0.25, arm=arm, k=k, balance=bal, y_in=y_in, y_out=0.995); pk.tag = "wing"
                row = R1.margins(System("wing", [pk], sym=+1, nm=6), f"elevon arm {arm} cf, {bal}, k {k:g}"); row["worst"] = R1.worst(row); row["arm"] = arm; row["bal"] = bal; row["k"] = k
                R["cases"].append(row); json.dump(R, open(os.path.join(OUT, f"dlm_results3_arm{ARM:g}.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main()
