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
TAIL = os.environ.get("G2_TAIL") == "1"
if TAIL:   # ABM-1 127 mm module grown tail (same need() as ctx option F, engine at the master station): skin = max(skin, need + 0.5 mm)
    ab = json.load(open("cadasm/inputs/abm1_geometry.json")); Rn = ab["D"]/2e3+ab["t_liner"]*1e-3+ab["gap_to_skin"]*1e-3+0.0004; x0 = c.x_exit; x1 = x0+0.2; x2 = x1+0.4
    def need(x):
        rj = ab["D_eng"]/2e3+0.0165
        if x < x0: return 0.0
        if x < x1: return rj+(Rn-rj)*(x-x0)/0.2
        if x < x2: return Rn
        return Rn-(Rn-0.0526)*min(1, (x-x2)/0.12)
    st = np.array([[x, max(r, need(x)+0.0005)] for x, r in st]); print("tail growth max mm", max(r2-r1 for (_, r1), (_, r2) in zip(np.array(c.st), st))*1000, "x_exit", x0)
g.oml = np.interp(g.x, st[:, 0], st[:, 1])          # swap in the CAD skin on the same x grid (tail beyond the skin length keeps the last radius)
for a in ("r", "R", "radius"):
    if hasattr(g, a) and getattr(g, a, None) is not None and np.shape(getattr(g, a)) == np.shape(g.x): setattr(g, a, g.oml)
d = os.path.join(O.OUT, ({"c": "gear_d3c_cadskin", "d": "gear_d3d_cadskin", "e": "gear_d3e_cadskin", "f": "gear_d3f_cadskin", "g": "gear_d3g_cadskin", "h": "gear_d3h_cadskin", "i": "gear_d3i_cadskin", "h2": "gear_d3h2_cadskin", "h3": "gear_d3h3_cadskin", "h4": "gear_d3h4_cadskin", "h5": "gear_d3h5_cadskin", "h6": "gear_d3h6_cadskin", "h7": "gear_d3h7_cadskin", "c2": "gear_c2_cadskin", "c3": "gear_c3_cadskin", "c2b": "gear_c2b_cadskin", "c3b": "gear_c3b_cadskin"}.get(os.environ.get("G3_VARIANT"), "gear_d3b_cadskin")) + ("_tail" if TAIL else "")); os.makedirs(d, exist_ok=True)
O_make = O.make; O.make = lambda var, v: (g, None)
B = O.build("long"); O.make = O_make
VAR = os.environ.get("G3_VARIANT", "b")
if VAR in ("c", "d", "e", "f", "g", "h", "i", "h2", "h3"):
    from . import geard3c as G3C

if VAR in ("h4", "h5"):
    from . import geard3h4 as G4
    if VAR == "h5": G4.PAR.update(round=1, ta=0.008, tb=0.008, ped_h=0.013, ped_half=0.025); G4.M = 0.0026   # structure PR #124: pedestal 50x50, ears 13 mm; oval tube 24x15
    for sg, nm in ((1, "R"), (-1, "L")): B["MAINGEAR_FAIRING_"+nm], _ = G4.build_side(g, sg)
if VAR in ("h6", "h7"):
    from . import geard3h6 as G6
    G6.set_hw(); G6.set_axis(0.0015 if VAR == "h7" else 0.0); P6 = {"h6": G6.PH6, "h7": G6.PH7}[VAR]; F6 = G6.field(g, P6)
    for sg, nm in ((1, "R"), (-1, "L")): B["MAINGEAR_FAIRING_"+nm], _ = G6.build(g, sg, P6, F6)
if VAR in ("c2", "c2b", "c3b"):
    from . import gearbelly as GB
    B.pop("MAINGEAR_FAIRING_R"); B.pop("MAINGEAR_FAIRING_L"); B["MAINGEAR_FAIRING_C"] = GB.build(g, {"c2": GB.PC2, "c2b": GB.PC2B, "c3b": GB.PC3B}[VAR])
for sg, nm in (() if VAR in ("c2", "c2b", "c3b", "h4", "h5", "h6", "h7") else ((1, "R"), (-1, "L"))): B["MAINGEAR_FAIRING_"+nm], _ = (G3C.build_side(g, sg, **({"p": {"d": G3C.PD, "e": G3C.PE, "f": G3C.PF, "g": G3C.PG, "h": G3C.PH, "i": G3C.PI, "h2": G3C.PH2, "h3": G3C.PH3}[VAR]} if VAR in ("d", "e", "f", "g", "h", "i", "h2", "h3") else {})) if VAR in ("c", "d", "e", "f", "g", "h", "i", "h2", "h3") else G3.build_side(g, sg))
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
