"""Fin-case MC on G.0 at 28 kPa, up fin only, patch plies/xi0 sweep, wing load wired via n_pos. python3 -m structlight.mc_q28b"""
import json, numpy as np
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct import run_static
K0 = 28/59
def fe(plies, xi0, cap, sweep=0.0, wl=1.0, fl=1.0, tply=1.0, kd=1.0):
    g = WingGeom(); ws = g.ws; ws["layup"]["patch_extra"] = [0]*plies; ws["layup"]["skin_cap_extra"] = [0]*cap; ws["structure"]["tipfin"]["patch"]["xi0"] = xi0; ws["structure"]["tipfin"]["patch"]["y0"] = float(os.environ.get("PY0", 0.10))
    m = ws["materials"]["cfrp_ud"]; m["t_ply"] *= tply; m["knock_down"] *= kd; ws["loads"]["n_pos"] *= wl; ws["loads"]["n_neg"] *= wl
    tf = ws["structure"]["tipfin"]; tf["up"]["F"] = [x*K0*fl for x in tf["up"]["F"]]; tf["up"]["M"] = [x*K0*fl for x in tf["up"]["M"]]
    tf["up"]["M"][2] += (sweep*tf["up"]["F"][1]); tf["up"]["M"] = [x*ARM for x in tf["up"]["M"]]; tf["down"].update(F=[0, 0, 0], M=[0, 0, 0], mass_kg=0.0)
    run_static.WingGeom = lambda: g
    r = run_static.run(fem=WingFEM(g), tag="mc", verbose=False)
    return max(v["fi_max"] for k, v in r["results"].items() if k.startswith("FIN")), r["mass"]["patch"], sum(r["mass"].values())
import sys
CASES = [(12, .34, 8, 0.0), (12, .34, 8, 0.055), (16, .34, 8, 0.055)]
ARM = 0.80
import os
out = []
for plies, xi0, cap, sw in CASES:
    b, pm, tm = fe(plies, xi0, cap, sw); cw = np.log(fe(plies, xi0, cap, sw, wl=1.10)[0]/b)/np.log(1.10); cf = np.log(fe(plies, xi0, cap, sw, fl=1.5)[0]/b)/np.log(1.5); ct = np.log(fe(plies, xi0, cap, sw, tply=1.05)[0]/b)/np.log(1.05); ck = np.log(fe(plies, xi0, cap, sw, kd=0.9)[0]/b)/np.log(0.9)
    rng = np.random.default_rng(7); N = 20000
    FI = b*rng.lognormal(0, .08, N)**cw*rng.lognormal(0, .17, N)**cf*rng.normal(1, .03, N)**ct*rng.normal(1, .08, N)**ck; MS = 1/FI-1
    o = dict(cap=cap, sweep=sw, plies=plies, xi0=xi0, MS_base=1/b-1, cw=cw, cf=cf, patch_kg_half=pm, total_kg_half=tm, MS_p5=float(np.percentile(MS, 5)), P_neg=float((MS < 0).mean())); out.append(o); print(o, flush=True)
json.dump(out, open("structlight/out/mc_q28j.json", "w"), indent=1)
