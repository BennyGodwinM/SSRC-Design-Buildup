import sys, json, numpy as np
sys.path[:0] = ["/home/user/ssrc/invention/p550/mc"]
exec(open("/home/user/ssrc/invention/p550/mc/levers.py").read().split("res = {}")[0])
import o1
res = {}; body = get("BODY_OML"); wR, wL = get("WING_R"), get("WING_L"); cR, cL = get("CANARD_R"), get("CANARD_L"); fR, fL = get("UPFIN_R"), get("UPFIN_L"); spine = get("SPINE"); L0 = 2.57
core = [body, wR, wL, cR, cL, fR, fL, spine]
def pair(xn, xp0, xp1, xt, h): return [o1.fairing2(xn, xp0, xp1, xt, s, h) for s in (+1, -1)]
H28, H17 = 0.0168, 0.0097
# gear thread: nose 1.13, tail 1.78; wheel at 1.255, pivot 1.585 -> plateau about 1.22-1.62
cases = {"F0 as defined by gear thread: 1.13 / 1.22-1.62 / 1.78 (28 cm2)": (1.13, 1.22, 1.62, 1.78, H28),
         "F1 tail ramp 10:1 (ends 1.79+... plateau 1.22-1.62, tail 1.79)": (1.13, 1.22, 1.62, 1.79, H28),
         "F2 tail ramp 20:1 (tail to 1.96)": (1.13, 1.22, 1.62, 1.96, H28),
         "F3 tail ramp 30:1 (tail to 2.12)": (1.13, 1.22, 1.62, 2.12, H28),
         "F4 thin wheel (17 cm2), tail 20:1": (1.13, 1.22, 1.62, 1.96, H17),
         "F5 nose ramp lengthened (1.05), tail 20:1": (1.05, 1.22, 1.62, 1.96, H28),
         "F6 wheel-bay plateau only 1.22-1.50, tail 30:1": (1.13, 1.22, 1.50, 1.95, H28)}
evaluate(core, L0, "R0 clean + spine", res)
for tag, a in cases.items(): evaluate(core+pair(*a), L0, tag, res)
json.dump(res, open("/home/user/ssrc/invention/p550/out/machcut_fwdfold.json", "w"), indent=1)
