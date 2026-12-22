import sys; sys.argv=["x"]
exec(open("/home/user/ssrc/invention/p550/mc/levers.py").read().split("res = {}")[0])
res = {}
body = get("BODY_OML"); wR, wL = get("WING_R"), get("WING_L"); cR, cL = get("CANARD_R"), get("CANARD_L"); fR, fL = get("UPFIN_R"), get("UPFIN_L"); spine = get("SPINE"); gR, gL = get("MAINGEAR_FAIRING_R"), get("MAINGEAR_FAIRING_L"); L0 = 2.57
fx = lambda g: g.bounds[0][0]
def gf(f): return [f(gR), f(gL)]
cfg = {"A fairings 100 mm forward (wing fixed)": lambda g: shifted(g, -0.10), "B fairings 100 mm aft": lambda g: shifted(g, 0.10),
 "C fairings 40 % longer, same volume (slender)": lambda g: scaled(scaled(g, sx=1.4, about=(fx(g), 0, 0)), sy=1/1.2, sz=1/1.2, about=(fx(g), g.bounds[:, 1].mean(), -0.026)),
 "D fairings 50 % lower and 20 % narrower": lambda g: scaled(scaled(g, sz=0.5), sy=0.8, about=(0, g.bounds[:, 1].mean(), 0)),
 "E fairings 30 % lower and 40 % longer": lambda g: scaled(scaled(g, sz=0.7), sx=1.4, about=(fx(g), 0, 0)),
 "F fairings 30 % lower and 20 mm inboard": lambda g: shifted(scaled(g, sz=0.7), dy=-0.02*np.sign(g.bounds[:, 1].mean()))}
for tag, f in cfg.items(): evaluate([body, wR, wL, cR, cL, fR, fL, spine]+gf(f), L0, tag, res)
json.dump(res, open("/home/user/ssrc/invention/p550/out/machcut_levers2.json", "w"), indent=1)
