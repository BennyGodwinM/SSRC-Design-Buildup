"""Follow-up DLM sweeps (hinge stiffness thresholds, installed-root floors, flight-point damping) + supersonic piston re-check with the FE-calibrated surfaces.
-> analysis/aeroelastics/dlm_results2.json"""
import sys, os, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modes import *; from flutter import *
import run_dlm as R1
OUT = R1.OUT; T0 = time.time()
rat = fin_installed_ratio()[0]
def roots(sys_, M, h):
    T, p, rho, a = isa(h); pr = sys_.pk(M*a, rho, a)
    return [dict(label=sys_.labels[i], f_Hz=float(abs(pr[i].imag)/2/np.pi), zeta=float(-pr[i].real/abs(pr[i]))) for i in range(sys_.m)]
def main():
    R = dict(cases=[], roots=[], piston=[])
    def add(sys_, label, group, flight=False):
        row = R1.margins(sys_, label); row["group"] = group; row["worst"] = R1.worst(row)
        if flight: row["roots_SL"] = {str(M): roots(sys_, M, 0.0) for M in (0.7, 0.9, 0.95)}
        R["cases"].append(row); json.dump(R, open(os.path.join(OUT, "dlm_results2.json"), "w"), indent=1, default=float)
    for k in (100.0, 150.0, 200.0, 600.0):
        wp = wing_flap(k=k, balance="as_built"); wp.tag = "wing"; add(System("wing", [wp], sym=+1, nm=6), f"wing sym, elevon as_built, k {k:g}", "wing_k", True)
    for k in (200.0, 500.0, 1500.0, 5000.0):
        fl = fin_flap(arm=0.5, k=k, balance="as_built", ratio_f1=rat); fl.tag = "fin"; add(System("rudder", [fl], sym=+1, nm=5), f"rudder arm 0.5 cf, as_built, hinge k {k:g}", "rudder_k", True)
    for ratio in (0.78, 0.74, 0.72):
        fp = fin(ratio_f1=ratio); fp.tag = "fin"; add(System("fin", [fp], sym=+1, nm=4), f"fin installed ratio {ratio}", "fin_ratio")
    # balanced flaps at flight point damping
    wp = wing_flap(k=300.0, balance="zero"); wp.tag = "wing"; add(System("wing", [wp], sym=+1, nm=6), "wing sym, elevon zero, k 300 (roots)", "roots", True)
    fl = fin_flap(arm=0.5, k=60.0, balance="zero", ratio_f1=rat); fl.tag = "fin"; add(System("rudder", [fl], sym=+1, nm=5), "rudder arm 0.5, zero, k 60 (roots)", "roots", True)
    # supersonic bridge with calibrated surfaces: corrected piston theory (3-D relief) and line-load model, DIP 0.75, V_D from the placard
    import ae_run as AR
    from ae_cases import f3d_for, cla_fun, S as SS
    from ae_core import flutter_scan, flutter_scan_line
    surf = {"fin installed": (fin(ratio_f1=rat), SS["fin"][0]), "fin clamped": (fin(), SS["fin"][0]), "wing (elevon k 300)": (wing_flap(k=300.0), SS["wing"][0]),
            "wing (elevon balanced, k 60)": (wing_flap(k=60.0, balance="zero"), SS["wing"][0])}
    for nm_, (pa, g) in surf.items():
        for h in (0.0, 3000.0, 5000.0):
            m = AR.vf_methods(pa, g, h, vmax=4.0); VD = AR.V_D(h); a = isa(h)[3]
            R["piston"].append(dict(surface=nm_, h=h, VD=VD, MD=VD/a, **{k: dict(Vf=v[0], Mf=None if v[0] is None else v[0]/a, margin=None if v[0] is None else v[0]*AR.DIP/VD, type=v[1]) for k, v in m.items()}))
    json.dump(R, open(os.path.join(OUT, "dlm_results2.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main()
