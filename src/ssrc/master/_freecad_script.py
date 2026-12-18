# Executed INSIDE FreeCAD (freecadcmd). Args via env SSRC_MASTER (json path) and SSRC_OUT (dir). Do not import from ssrc here.
import json, os, math
import FreeCAD as App, Part
V = App.Vector
m = json.load(open(os.environ["SSRC_MASTER"])); out = os.environ["SSRC_OUT"]; os.makedirs(out, exist_ok=True)
doc = App.newDocument("SSRC1_RevE")
# ---- parameter spreadsheet: every master value is visible and traceable in the FreeCAD model
sh = doc.addObject("Spreadsheet::Sheet", "Params"); r = 1
def put(k, v, unit=""):
    global r
    sh.set("A%d" % r, k); sh.set("B%d" % r, repr(v) if not isinstance(v, str) else v); sh.set("C%d" % r, unit); r += 1
put("params_hash", m["params_hash"]); put("fuselage_length", m["fuselage"]["length_m"], "m"); put("S_ref", m["reference"]["S_ref_m2"], "m2")
for s in m["surfaces"]:
    for k in ("area_m2", "aspect_ratio", "taper", "tc", "semi_m", "root_chord_m", "tip_chord_m", "sweep_le_deg", "x_le_root_m"): put("%s_%s" % (s["name"], k), s[k])
sh.set("D1", "Generated from geom/ssrc_master.json by ssrc.master.gen_freecad; edit params/ssrc1_revE.json, never this file.")
# ---- fuselage: loft of circles
st = m["fuselage"]["stations"]; n = 60; L = m["fuselage"]["length_m"]
xs = [L*i/(n-1) for i in range(n)]
def r_at(x):
    for i in range(len(st)-1):
        if st[i][0] <= x <= st[i+1][0]:
            t = (x-st[i][0])/max(st[i+1][0]-st[i][0], 1e-12); return st[i][1]+t*(st[i+1][1]-st[i][1])
    return st[-1][1]
wires = [Part.Wire(Part.makeCircle(max(r_at(x), 2e-3), V(x, 0, 0), V(1, 0, 0))) for x in xs]
fus = Part.makeLoft(wires, True, False); fo = doc.addObject("Part::Feature", "Fuselage"); fo.Shape = fus
def section(x, span, chord, tc, vertical, nsec=17):
    xi = [i/(nsec-1) for i in range(nsec)]; half = [2*tc*chord*a*(1-a) for a in xi]
    up = [(x+chord*a, h) for a, h in zip(xi, half)]; lo = [(x+chord*a, -h) for a, h in zip(xi[::-1], half[::-1])][1:-1]
    pts = up+lo; pts = [V(px, py, span) if vertical else V(px, span, py) for px, py in pts]; pts.append(pts[0])
    return Part.makePolygon(pts)
shapes = {"Fuselage": fus}; solids = [fus]
for s in m["surfaces"]:
    fin = s["kind"] == "fin"; xt = s["x_le_root_m"]+math.tan(math.radians(s["sweep_le_deg"]))*s["semi_m"]
    w0 = section(s["x_le_root_m"], 0.0, s["root_chord_m"], s["tc"], fin); w1 = section(xt, s["semi_m"], s["tip_chord_m"], s["tc"], fin)
    half = Part.makeLoft([w0, w1], True, True)
    if not fin: half = half.fuse(half.mirror(V(0, 0, 0), V(0, 1, 0)))
    o = doc.addObject("Part::Feature", s["name"].capitalize()); o.Shape = half; shapes[s["name"]] = half; solids.append(half)
doc.recompute()
vol = {k: float(v.Volume) for k, v in shapes.items()}; bb = {k: [float(v.BoundBox.XMin), float(v.BoundBox.XMax), float(v.BoundBox.YMin), float(v.BoundBox.YMax), float(v.BoundBox.ZMin), float(v.BoundBox.ZMax)] for k, v in shapes.items()}
ok = {k: bool(v.isValid()) for k, v in shapes.items()}
doc.saveAs(os.path.join(out, "ssrc1_revE.FCStd"))
import Import
Import.export([o for o in doc.Objects if o.isDerivedFrom("Part::Feature")], os.path.join(out, "ssrc1_revE_freecad.step"))
json.dump(dict(params_hash=m["params_hash"], volumes_m3=vol, bbox=bb, valid=ok, freecad_version=".".join(App.Version()[:3])), open(os.path.join(out, "freecad_summary.json"), "w"), indent=1)
print("SSRC_FREECAD_OK")
