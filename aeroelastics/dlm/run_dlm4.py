"""Servo-mass sensitivity of the balanced pivoting elevon (arm 0.10 cf): DA 26 (0.270 kg) or ServoMax20HD (0.156 kg) mounted in the wing -> analysis/aeroelastics/dlm_results4.json"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes import *; from flutter import *
import run_dlm as R1
def main():
    g = S["wing"][0]; y_in = (0.4*g["semi"]-Y_BODY)/(g["semi"]-Y_BODY); R = dict(cases=[])
    for mass, nm_ in ((0.270, "DA 26 (0.270 kg)"), (0.156, "ServoMax20HD (0.156 kg)")):
        for k in (300.0, 100.0):
            pa = wing_flap(cf=0.25, arm=0.10, k=k, balance="zero", y_in=y_in, y_out=0.995); pa.tag = "wing"
            yc = Y_BODY + 0.03; xc = pa.xle(yc) + 0.55*pa.chord(yc); pa.point_masses = [(mass, xc, yc)]
            sysm = System("wing", [pa], sym=+1, nm=6); row = R1.margins(sysm, f"balanced elevon arm 0.10, k {k:g}, {nm_} in wing at y {yc:.2f} m"); row["worst"] = R1.worst(row); row["servo_kg"] = mass
            R["cases"].append(row); json.dump(R, open(os.path.join(R1.OUT, "dlm_results4.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main()
