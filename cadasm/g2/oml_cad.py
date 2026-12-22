"""CFD OML on the CAD part-set skin (skin_G2_long.json via Ctx.st, authoritative since rc7) with gear_d3b (leg cover 15 mm over the CAD skin).
SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json python3 -m cadasm.g2.oml_cad -> out/oml3d/gear_d3b_cadskin/*.step *.stl, area_curve_cadskin.csv, README.md"""
import os, sys, json, shutil, numpy as np, cadquery as cq
os.environ.setdefault("G3_BCOVER", "0.015")
from . import oml3d as O, geard3 as G3
from .study2 import make
from ..ctx import Ctx
c = Ctx(refresh_master=False); st = np.array(c.st)
R = json.load(open(os.path.join(os.path.dirname(O.OUT), "study2.json")))["long"]
g, _ = make("long", np.array(R["growth_mm"]))
g.oml = np.interp(g.x, st[:, 0], st[:, 1])          # swap in the CAD skin on the same x grid (tail beyond the skin length keeps the last radius)
for a in ("r", "R", "radius"):
    if hasattr(g, a) and getattr(g, a, None) is not None and np.shape(getattr(g, a)) == np.shape(g.x): setattr(g, a, g.oml)
d = os.path.join(O.OUT, "gear_d3b_cadskin"); os.makedirs(d, exist_ok=True)
O_make = O.make; O.make = lambda var, v: (g, None)
B = O.build("long"); O.make = O_make
for sg, nm in ((1, "R"), (-1, "L")): B["MAINGEAR_FAIRING_"+nm], _ = G3.build_side(g, sg)
B["BODY_OML"].isValid()
info = {}; asm = cq.Assembly()
for k, s in B.items():
    w = cq.Workplane("XY").add(s); cq.exporters.export(w, os.path.join(d, k+".step")); cq.exporters.export(w, os.path.join(d, k+".stl"), tolerance=0.2, angularTolerance=0.1)
    info[k] = dict(volume_cm3=s.Volume()/1e3, valid=s.isValid()); asm.add(w, name=k)
asm.save(os.path.join(d, "G2_long_cadskin_gear_d3b_OML_assembly.step"))
# area curve: section area of the union at x (sum of body disc + parts outside the body), mm2 -> m2
body = B["BODY_OML"]; xs = np.linspace(0.05, 2.55, 126); rows = []; dx = 4.0
for x in xs:
    slab = cq.Workplane("YZ").workplane(offset=x*1000-dx/2).rect(800, 800).extrude(dx).val()
    ab = body.intersect(slab).Volume()/dx; tot = ab
    for k, s in B.items():
        if k == "BODY_OML": continue
        try:
            v = s.intersect(slab); a = v.Volume()/dx
            if a > 1e-6: a -= v.intersect(body).Volume()/dx
            tot += max(a, 0.0)
        except Exception: pass
    rows.append((x, ab/1e6, tot/1e6))
np.savetxt(os.path.join(d, "area_curve_cadskin.csv"), np.array(rows), delimiter=",", header="x_m,body_only_area_m2,total_area_m2 (sum, parts outside the body only; wing/canard/fin overlap each other negligible)", comments="")
open(os.path.join(d, "README.md"), "w").write("# G.2 rc6/rc7 CFD OML on the CAD part-set skin (skin_G2_long.json) + gear_d3b main-gear fairings (cover 15 mm over this skin). Units mm, x aft, y right, z up. Bodies: "+", ".join(B)+". BODY_OML is a closed revolve (no inlet cut). Area curve: area_curve_cadskin.csv. Rule: this skin is authoritative per owner thread (rc7).\n")
json.dump(info, open(os.path.join(d, "bodies.json"), "w"), indent=1); print(json.dumps({k: (round(v["volume_cm3"]), v["valid"]) for k, v in info.items()}))
print("max area m2", max(r[2] for r in rows), "wet check body vol L", info["BODY_OML"]["volume_cm3"]/1e3)
