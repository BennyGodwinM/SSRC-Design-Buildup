import sys, json, numpy as np
sys.path[:0] = ["/home/user/ssrc/invention/p550/mc"]
exec(open("/home/user/ssrc/invention/p550/mc/levers.py").read().split("res = {}")[0])
import o1
res = {}; body = get("BODY_OML"); wR, wL = get("WING_R"), get("WING_L"); cR, cL = get("CANARD_R"), get("CANARD_L"); fR, fL = get("UPFIN_R"), get("UPFIN_L"); spine = get("SPINE"); L0 = 2.57
core = [body, wR, wL, cR, cL, fR, fL, spine]
def pair(xn, xp0, xp1, xt, h): return [o1.fairing2(xn, xp0, xp1, xt, s, h) for s in (+1, -1)]
H32, H21 = 0.0192, 0.0128
cases = {"A0 gear thread (nose 1.205, plateau 1.30-1.72, tail 1.815), 32 cm2": (1.205, 1.30, 1.72, 1.815, H32),
 "A1 tail ramp 10:1 (tail 1.91)": (1.205, 1.30, 1.72, 1.91, H32), "A2 tail ramp 20:1 (tail 2.10)": (1.205, 1.30, 1.72, 2.10, H32),
 "A3 axle +0.05 m (all +0.05), tail ramp 10:1": (1.255, 1.35, 1.77, 1.96, H32), "A4 axle +0.085 m, tail ramp 10:1": (1.29, 1.385, 1.805, 1.995, H32),
 "A5 axle +0.10 m, tail ramp 10:1": (1.305, 1.40, 1.82, 2.01, H32), "A6 nose ramp 10:1 (1.11), tail 10:1": (1.11, 1.30, 1.72, 1.91, H32),
 "A7 thin wheel 21 cm2, as A0": (1.205, 1.30, 1.72, 1.815, H21), "A8 thin wheel, axle +0.05, tail 10:1": (1.255, 1.35, 1.77, 1.96, H21)}
evaluate(core, L0, "R0 clean + spine", res)
for tag, a in cases.items(): evaluate(core+pair(*a), L0, tag, res)
json.dump(res, open("/home/user/ssrc/invention/p550/out/machcut_aftfold.json", "w"), indent=1)
