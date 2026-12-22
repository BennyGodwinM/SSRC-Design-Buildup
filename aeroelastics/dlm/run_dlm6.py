"""Hinge-moment-resolved flap cases: 16 chordwise boxes (flap spans 4 boxes) -- the nc = 10 lattice under-resolves the flap hinge moment (see report 4.3).
Mach 0.7, 0.9, 0.95 at sea level and 3 km.  -> analysis/aeroelastics/dlm_results6_p{part}.json"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes import *; from flutter import *
import run_dlm as R1
R1.ALTS = (0.0, 3000.0); R1.MACHS = (0.7, 0.9, 0.95)
NC = 16
def jobs():
    g = S["wing"][0]; y_in = (0.4*g["semi"]-Y_BODY)/(g["semi"]-Y_BODY); rat = fin_installed_ratio()[0]; J = []
    for arm, bal, k in ((0.5, "as_built", 60.0), (0.5, "as_built", 150.0), (0.5, "as_built", 300.0), (0.5, "zero", 0.0), (0.5, "zero", 300.0),
                        (0.3, "zero", 0.0), (0.3, "zero", 30.0), (0.3, "zero", 100.0), (0.3, "as_built", 100.0), (0.3, "as_built", 300.0),
                        (0.1, "zero", 0.0), (0.1, "zero", 10.0), (0.1, "zero", 30.0), (0.1, "zero", 100.0), (0.1, "zero", 300.0), (0.1, "as_built", 30.0), (0.1, "as_built", 100.0), (0.1, "as_built", 300.0)):
        J.append((f"elevon arm {arm} cf, {bal}, k {k:g}", lambda arm=arm, bal=bal, k=k: wing_flap(cf=0.25, arm=arm, k=k, balance=bal, y_in=y_in, y_out=0.995), "wing", dict(nm=6), dict(arm=arm, bal=bal, k=k, kind="elevon")))
    for arm, bal, k in ((0.5, "as_built", 0.0), (0.5, "as_built", 200.0), (0.5, "as_built", 1500.0), (0.5, "zero", 0.0), (0.5, "zero", 60.0), (0.3, "zero", 60.0)):
        J.append((f"rudder arm {arm} cf, {bal}, k {k:g}", lambda arm=arm, bal=bal, k=k: fin_flap(arm=arm, k=k, balance=bal, ratio_f1=rat), "fin", dict(nm=5), dict(arm=arm, bal=bal, k=k, kind="rudder")))
    return J
def main(part, nparts):
    out = {}
    for i, (label, mk, tag, kw, meta) in enumerate(jobs()):
        if i % nparts != part: continue
        pa = mk(); pa.tag = tag; sysm = System(tag, [pa], sym=+1, nc={0: NC}, ns={0: 10}, **kw)
        row = R1.margins(sysm, label); row["worst"] = R1.worst(row); row.update(meta)
        # static aerodynamic hinge stiffness per unit q of the flap DOF at M 0.7 (positive = restoring)
        lat = sysm.lat; Wc, WXc = basis_at(pa, lat.xc, lat.yc); Wl, _ = basis_at(pa, lat.xs, lat.ys); D = lat.aic(0.7, 0.0, sym=+1)
        row["k_aero_per_q_m3_M0.7"] = float(-((Wl[-1]*lat.S)@np.linalg.solve(D, -WXc[-1])).real)
        out[label] = row; json.dump(out, open(os.path.join(R1.OUT, f"dlm_results6_p{part}.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main(int(sys.argv[1]), int(sys.argv[2]))
