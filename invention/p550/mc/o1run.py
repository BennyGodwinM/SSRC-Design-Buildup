import sys, json, numpy as np
sys.path[:0] = ["/home/user/ssrc/invention/p550/mc"]
exec(open("/home/user/ssrc/invention/p550/mc/levers.py").read().split("res = {}")[0])
import o1
res = {}; body = get("BODY_OML"); wR, wL = get("WING_R"), get("WING_L"); cR, cL = get("CANARD_R"), get("CANARD_L"); fR, fL = get("UPFIN_R"), get("UPFIN_L"); spine = get("SPINE"); L0 = 2.57
core = [body, wR, wL, cR, cL, fR, fL, spine]
evaluate(core, L0, "R0 clean + spine, no fairings", res)
for k, xc, tag in ((5, 1.67, "R1 O1 5:1 at axle x 1.67"), (8, 1.67, "R2 O1 8:1"), (5, 1.77, "R3 O1 5:1, 0.10 m aft"), (8, 1.77, "R4 O1 8:1, 0.10 m aft"), (10, 1.77, "R5 O1 10:1, 0.10 m aft"), (8, 1.87, "R6 O1 8:1, 0.20 m aft"), (8, 1.57, "R7 O1 8:1, 0.10 m forward")):
    evaluate(core+[o1.fairing(xc, k, +1), o1.fairing(xc, k, -1)], L0, tag, res)
json.dump(res, open("/home/user/ssrc/invention/p550/out/machcut_o1.json", "w"), indent=1)
