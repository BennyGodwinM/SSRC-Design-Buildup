"""Fin-case Monte-Carlo on Rev G.0 at the 28 kPa envelope, up fin only, 8-ply patch xi0 0.34. Fin load sigma 25 % (scaled-from-F load, no G.0 CFD yet), wing 8 %, ply t 3 %, allowable 8 %.
SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.mc_q28 -> out/mc_q28.json"""
import json, numpy as np
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct import run_static
K0 = 28/59
def fe(wl=1.0, fl=1.0, tply=1.0, kd=1.0):
    g = WingGeom(); ws = g.ws; ws["layup"]["patch_extra"] = [0]*8
    m = ws["materials"]["cfrp_ud"]; m["t_ply"] *= tply; m["knock_down"] *= kd; ws["loads"]["ult"] *= wl
    tf = ws["structure"]["tipfin"]; tf["up"]["F"] = [x*K0*fl for x in tf["up"]["F"]]; tf["up"]["M"] = [x*K0*fl for x in tf["up"]["M"]]
    tf["down"].update(F=[0, 0, 0], M=[0, 0, 0], mass_kg=0.0)
    run_static.WingGeom = lambda: g
    r = run_static.run(fem=WingFEM(g), tag="mc", verbose=False)
    return max(v["fi_max"] for k, v in r["results"].items() if k.startswith("FIN"))
b = fe(); cw = np.log(fe(wl=1.10)/b)/np.log(1.10); cf = np.log(fe(fl=1.5)/b)/np.log(1.5); ct = np.log(fe(tply=1.05)/b)/np.log(1.05); ck = np.log(fe(kd=0.9)/b)/np.log(0.9)
rng = np.random.default_rng(7); N = 20000
FI = b*rng.lognormal(0, .08, N)**cw*rng.lognormal(0, .25, N)**cf*rng.normal(1, .03, N)**ct*rng.normal(1, .08, N)**ck; MS = 1/FI-1
o = dict(MS_base=1/b-1, coeffs=dict(wing=cw, fin=cf, ply=ct, allow=ck), MS_mean=float(MS.mean()), MS_p5=float(np.percentile(MS, 5)), P_MS_lt_0=float((MS < 0).mean()))
print(o); json.dump(o, open("structlight/out/mc_q28.json", "w"), indent=1)
