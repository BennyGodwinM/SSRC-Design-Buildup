"""Gear variant d (wheel in wing root y 0.115, x 2.0): thickened root to 23.7 mm locally; wide fin patch (12 extra, xi0 0.10), fin arm x0.80 (235 mm), 28 kPa. Static + modal, then hand checks printed.
SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.g_gear_root_d"""
import json, numpy as np
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct import run_static, run_modal
K0 = 28/59; th0 = WingGeom.th
def mk(bulge):
    def ramp(v, a, b, w): return float(np.clip(min((v-(a-w))/w, ((b+w)-v)/w), 0, 1))
    WingGeom.th = (lambda self, y, xi: th0(self, y, xi)+max(0.0267-th0(self, y, xi), 0.0)*ramp(y, 0.10, 0.13, 0.05)*ramp(xi, 0.17, 0.28, 0.07)) if bulge else th0
    g = WingGeom(); ws = g.ws; ws["layup"]["patch_extra"] = [0]*16; ws["layup"]["skin_cap_extra"] = [0]*8; ws["structure"]["tipfin"]["patch"]["xi0"] = 0.34; ws["structure"]["tipfin"]["patch"]["y0"] = 0.15
    tf = ws["structure"]["tipfin"]; tf["up"]["F"] = [x*K0 for x in tf["up"]["F"]]; tf["up"]["M"] = [x*K0*0.80 for x in tf["up"]["M"]]; tf["up"]["M"][2] += 0.055*tf["up"]["F"][1]*0.80
    tf["down"].update(F=[0, 0, 0], M=[0, 0, 0], mass_kg=0.0); return WingGeom(ws=ws)
out = {}
for name, b in (("bulge 23.7 mm ramped 20:1 26.7 mm, patch y0 0.15 xi0 0.34 16 plies", True),):
    g = mk(b); run_static.WingGeom = lambda g=g: g
    r = run_static.run(fem=WingFEM(g), tag="gd", verbose=False); ms = {k: v["MS_min"] for k, v in r["results"].items()}
    m = run_modal.run(fem=WingFEM(mk(b)), tag="gd")
    out[name] = dict(MS_fin=min(v for k, v in ms.items() if k.startswith("FIN")), MS_non=min(v for k, v in ms.items() if not k.startswith("FIN") and "LC6" not in k), kg_half=sum(r["mass"].values()), freq=m["freq_Hz"][:4], ms=ms)
    print(name, {k: v for k, v in out[name].items() if k != "ms"}, flush=True)
WingGeom.th = th0; json.dump(out, open("structlight/out/g_gear_root_d3.json", "w"), indent=1)
