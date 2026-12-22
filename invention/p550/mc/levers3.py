import sys
exec(open("/home/user/ssrc/invention/p550/mc/levers.py").read().split("res = {}")[0])
res = {}
body = get("BODY_OML"); wR, wL = get("WING_R"), get("WING_L"); cR, cL = get("CANARD_R"), get("CANARD_L"); fR, fL = get("UPFIN_R"), get("UPFIN_L"); spine = get("SPINE"); gR, gL = get("MAINGEAR_FAIRING_R"), get("MAINGEAR_FAIRING_L"); L0 = 2.57
def ramps(g, k, xc=(1.35, 1.72)):
    g = g.copy(); v = g.vertices.copy(); x = v[:, 0]; v[:, 0] = np.where(x < xc[0], xc[0]-(xc[0]-x)*k, np.where(x > xc[1], xc[1]+(x-xc[1])*k, x)); g.vertices = v; return g
for k, tag in ((1.5, "G 3.4:1 ramps (plateau and section unchanged)"), (2.2, "H 5:1 ramps (plateau and section unchanged)"), (3.0, "I 7:1 ramps")):
    evaluate([body, wR, wL, cR, cL, fR, fL, spine, ramps(gR, k), ramps(gL, k)], L0, tag, res)
# 5:1 ramps plus plateau moved 0.1 m aft (rear ramp then ends near the tail)
evaluate([body, wR, wL, cR, cL, fR, fL, spine, shifted(ramps(gR, 2.2), 0.10), shifted(ramps(gL, 2.2), 0.10)], L0, "J 5:1 ramps, plateau 0.10 m aft", res)
evaluate([body, wR, wL, cR, cL, fR, fL, spine, shifted(ramps(gR, 2.2), -0.10), shifted(ramps(gL, 2.2), -0.10)], L0, "K 5:1 ramps, plateau 0.10 m fwd", res)
json.dump(res, open("/home/user/ssrc/invention/p550/out/machcut_levers3.json", "w"), indent=1)
