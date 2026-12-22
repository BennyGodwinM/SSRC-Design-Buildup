"""Analytic main-gear mount check at the wing-root/fuselage-side frame (ultimate loads). Allowables ASSUMED, FEA still open."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from ssrc.gear import loads
OUT = os.path.join(os.path.dirname(__file__), "..", "out")
S = loads.size_main(leg_len=0.23); res = dict(cases={})
s_br = 0.06       # spacing of the two pivot bearings along the retract axis, m
d_bolt = 0.004    # M4 A2-70 bolts, 2 per bearing lug
A_s = 8.78e-6; sig_u = 700e6; tau_u = 0.6*sig_u
t_frame = 0.0015; sig_br = 400e6      # 1.5 mm CFRP/foam frame local doubler, bearing allowable (ASSUMED, B-basis to be tested)
for k, c in S["cases"].items():
    M, Fax, Fx, Fy, Fz = c["M"], c["F_ax"], c["Fx"], c["Fy"], c["Fz"]
    F_couple = M/s_br                     # force per bearing from the moment
    F_res = float(np.hypot(F_couple, Fax/2))
    shear_cap = 2*A_s*tau_u               # 2 bolts per bearing in single shear
    brg_cap = 2*d_bolt*t_frame*sig_br
    res["cases"][k] = dict(M_Nm=float(M), F_bearing_N=F_res, MS_bolt_shear=float(shear_cap/F_res-1), MS_bearing=float(brg_cap/F_res-1))
gov = min(res["cases"].items(), key=lambda kv: kv[1]["MS_bearing"]); res["governing"] = gov[0]; res["MS_min"] = gov[1]["MS_bearing"]
# frame doubler sizing for MS >= +0.5: bearing area scales with thickness
res["doubler_t_mm_for_MS0p5"] = float(1.5*(1.5+1)/(1+gov[1]["MS_bearing"])*1e3/1e3*1.0)
json.dump(res, open(os.path.join(OUT, "mount_f.json"), "w"), indent=1, default=float)
for k, v in res["cases"].items(): print(k, {a: round(b, 2) for a, b in v.items()})
print(res["governing"], res["MS_min"], res["doubler_t_mm_for_MS0p5"])
