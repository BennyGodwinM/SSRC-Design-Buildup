"""G.0 skin-ply reduction at the 28 kPa envelope (fin loads x28/59, up fin only). python3 -m structlight.g_skin_q28"""
import json
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct import run_static
out=[]
for name, skin in (("6ply", [45,-45,0,0,-45,45]), ("5-ply-equiv 4 ply 0/45", [45,-45,-45,45]), ("4 ply [45,0,0,-45]sym?", [45,0,0,45])):
    g = WingGeom(); ws = g.ws; tf = ws["structure"]["tipfin"]; k = 28/59
    tf["up"]["F"] = [x*k for x in tf["up"]["F"]]; tf["up"]["M"] = [x*k for x in tf["up"]["M"]]; tf["down"].update(F=[0,0,0], M=[0,0,0], mass_kg=0.0)
    ws["layup"]["skin"] = skin; ws["layup"]["patch_extra"] = [0]*8
    g = WingGeom(ws=ws); run_static.WingGeom = lambda: g
    r = run_static.run(fem=WingFEM(g), tag="s", verbose=False); ms = {a: v["MS_min"] for a, v in r["results"].items()}
    o = dict(name=name, MS_fin=min(v for a, v in ms.items() if a.startswith("FIN")), MS_non=min(v for a, v in ms.items() if not a.startswith("FIN") and "LC6" not in a), kg_half=sum(r["mass"].values())); out.append(o); print(o, flush=True)
json.dump(out, open("structlight/out/g_skin_q28.json", "w"), indent=1)
