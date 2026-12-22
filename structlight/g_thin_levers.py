"""Rev G.2 levers: thin wing (0.75x t/c, full span or outboard only) and 45 deg swept up fin. Strength (fin 28 kPa, up only, swept yaw moment) + modal freq. SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.g_thin_levers"""
import json, numpy as np
from wingstruct import geometry as G
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct import run_static, run_modal
K0 = 28/59; SKIN = {6: [45,-45,0,0,-45,45], 8: [45,-45,0,0,0,0,-45,45], 10: [45,-45,0,0,0,0,0,0,-45,45]}
th0 = WingGeom.th
def setup(tcs, outboard, skin, patch, cap, sweep, fin=True):
    if outboard:   # 1.0 to y 0.12, ramps to tcs by y 0.20
        f = lambda y: 1.0 if y <= 0.12 else (tcs if y >= 0.20 else 1.0+(tcs-1.0)*(y-0.12)/0.08)
    else: f = lambda y: tcs
    WingGeom.th = lambda self, y, xi: th0(self, y, xi)*f(y)
    g = WingGeom(); ws = g.ws; ws["layup"]["skin"] = SKIN[skin]; ws["layup"]["patch_extra"] = [0]*patch; ws["layup"]["skin_cap_extra"] = [0]*cap
    tf = ws["structure"]["tipfin"]
    if fin:
        tf["up"]["F"] = [x*K0 for x in tf["up"]["F"]]; tf["up"]["M"] = [x*K0 for x in tf["up"]["M"]]; tf["up"]["M"][2] += sweep*tf["up"]["F"][1]
        tf["down"].update(F=[0, 0, 0], M=[0, 0, 0], mass_kg=0.0)
    g = WingGeom(ws=ws); return g
out = []
V = [("base 4% 6ply", 1.0, 0, 6), ("thin 0.75 6ply", 0.75, 0, 6), ("thin 0.75 8ply", 0.75, 0, 8), ("thin 0.75 10ply", 0.75, 0, 10), ("outboard thin 6ply", 0.75, 1, 6), ("outboard thin 8ply", 0.75, 1, 8)]
for name, tcs, ob, sk in V:
    for patch, cap, sw in ((8, 4, 0.0), (8, 4, 0.055), (40, 8, 0.055)):
        g = setup(tcs, ob, sk, patch, cap, sw); run_static.WingGeom = lambda g=g: g
        r = run_static.run(fem=WingFEM(g), tag="th", verbose=False); ms = {k: v["MS_min"] for k, v in r["results"].items()}
        o = dict(name=name, patch=patch, cap=cap, sweep=sw, MS_fin=min(v for k, v in ms.items() if k.startswith("FIN")), MS_non=min(v for k, v in ms.items() if not k.startswith("FIN") and "LC6" not in k), kg_half=sum(r["mass"].values()), patch_kg=r["mass"]["patch"])
        if (patch, sw) == (8, 0.0):
            g2 = setup(tcs, ob, sk, 8, 4, 0.0); m = run_modal.run(fem=WingFEM(g2), tag="th"); o["freq_Hz"] = m["freq_Hz"][:5]
        out.append(o); print({k: (np.round(v, 3).tolist() if not isinstance(v, str) else v) for k, v in o.items()}, flush=True)
WingGeom.th = th0
json.dump(out, open("structlight/out/g_thin_levers.json", "w"), indent=1)
