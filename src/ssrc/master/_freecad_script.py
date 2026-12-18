# Executed INSIDE FreeCAD (freecadcmd). Env: SSRC_MASTER (master json), SSRC_OUT (dir). No ssrc imports here.
# EXPRESSION-DRIVEN: every dimension of the main features is bound to a cell alias of the `Params` spreadsheet, so editing a cell and recomputing
# (Ctrl+R) updates the airplane in FreeCAD. Units: FreeCAD works in mm; spreadsheet cells carry units (m, deg).
import json, os, math
import FreeCAD as App, Part, Sketcher
V = App.Vector
m = json.load(open(os.environ["SSRC_MASTER"])); out = os.environ["SSRC_OUT"]; os.makedirs(out, exist_ok=True)
doc = App.newDocument("SSRC1_RevE")
sh = doc.addObject("Spreadsheet::Sheet", "Params")
row = [1]
def P(alias, value, unit="", note=""):
    r = row[0]; row[0] += 1
    sh.set("A%d" % r, alias); sh.set("B%d" % r, ("=%.10g %s" % (value, unit)) if unit else ("%.10g" % value)); sh.setAlias("B%d" % r, alias); sh.set("C%d" % r, note)
    return alias
def E(name): return "Params." + name
def fexpr(obj, prop, expr): obj.setExpression(prop, expr)
sh.set("D2", "After editing a cell use Edit > Recompute (force: Ctrl+Shift+R if a feature does not update).")
sh.set("D1", "Generated from geom/ssrc_master.json (params hash %s). Edit values here, recompute; regenerate from params/ssrc1_revE.json for design changes." % m["params_hash"])
L = m["fuselage"]["length_m"]; P("L", L, "m", "fuselage length"); P("S_ref", m["reference"]["S_ref_m2"], "m^2")
# ---------------- fuselage OML: 60 circles, x = L*frac (so changing L stretches), r from the master table
st = m["fuselage"]["stations"]
def r_at(tab, x):
    for i in range(len(tab)-1):
        if tab[i][0] <= x <= tab[i+1][0]:
            t = (x-tab[i][0])/max(tab[i+1][0]-tab[i][0], 1e-12); return tab[i][1]+t*(tab[i+1][1]-tab[i][1])
    return tab[-1][1]
ROT_X = App.Rotation(V(0, 1, 0), 90)           # circle/cylinder axis z -> x
def circles(prefix, n, xend_alias, xend_val, rtab, xscale_alias=None):
    cs = []
    for i in range(n):
        fr = i/(n-1); x = xend_val*fr; r = max(r_at(rtab, x), 2e-3)
        a_f = P("%s_f%02d" % (prefix, i), fr); a_r = P("%s_r%02d" % (prefix, i), r, "m")
        c = doc.addObject("Part::Circle", "%s_c%02d" % (prefix, i)); c.Radius = r*1000; c.Placement = App.Placement(V(x*1000, 0, 0), ROT_X)
        fexpr(c, "Radius", E(a_r)); fexpr(c, "Placement.Base.x", "%s * %s" % (E(xend_alias), E(a_f))); cs.append(c)
    return cs
cs = circles("fus", 60, "L", L, st)
fus = doc.addObject("Part::Loft", "Fuselage_OML"); fus.Sections = cs; fus.Solid = True; fus.Ruled = False
# ---------------- engine and inlet duct (selected diffuser: %s deg)
e = m["engine"]; dct = m["inlet"]["duct"]
P("eng_x_face", e["x_face_m"], "m"); P("eng_length", e["length_m"], "m"); P("eng_D", e["diameter_m"], "m"); P("duct_half_angle", dct["half_angle_deg"], "deg", "selected diffuser half-angle (informational; profile is tabulated)")
engine = doc.addObject("Part::Cylinder", "Engine"); engine.Radius = e["diameter_m"]*500; engine.Height = e["length_m"]*1000; engine.Placement = App.Placement(V(e["x_face_m"]*1000, 0, 0), ROT_X)
fexpr(engine, "Radius", E("eng_D") + " / 2"); fexpr(engine, "Height", E("eng_length")); fexpr(engine, "Placement.Base.x", E("eng_x_face"))
ds = dct["stations"]; xd = e["x_face_m"]
dcs = circles("duct", 40, "eng_x_face", xd, ds)
void = doc.addObject("Part::Loft", "Inlet_Duct_Void"); void.Sections = dcs; void.Solid = True; void.Ruled = False
cut1 = doc.addObject("Part::Cut", "Shell_minus_duct"); cut1.Base = fus; cut1.Tool = void
cut2 = doc.addObject("Part::Cut", "Fuselage_shell"); cut2.Base = cut1; cut2.Tool = engine
# ---------------- fuel annulus compartments (gross volume between OML and duct, before skin/liner allowances)
fu = m["components"].get("fuel")
if fu:
    x0, x1 = fu["x_tank_m"]; P("tank_x0", x0, "m"); P("tank_x1", x1, "m")
    for k in range(fu["n_compartments"]):
        b = doc.addObject("Part::Box", "FuelBox_%d" % (k+1)); b.Length = (x1-x0)/4*1000; b.Width = 1000; b.Height = 1000; b.Placement = App.Placement(V((x0+k*(x1-x0)/4)*1000, -500, -500), App.Rotation())
        fexpr(b, "Length", "(%s - %s) / 4" % (E("tank_x1"), E("tank_x0"))); fexpr(b, "Placement.Base.x", "%s + %d * (%s - %s) / 4" % (E("tank_x0"), k, E("tank_x1"), E("tank_x0")))
        cm = doc.addObject("Part::Common", "FuelAnnulus_%d" % (k+1)); cm.Base = cut1; cm.Tool = b
# ---------------- lifting surfaces: biconvex sections as sketches with expression-bound constraints; ruled loft through root and tip(s)
NS = 17; XI = [i/(NS-1) for i in range(NS)]
def section(name, s, tag, y_expr, x_expr, y_val, x_val, chord_alias, chord_val, vertical):
    """One closed 32-vertex polygon sketch; y_expr/x_expr place the section (spanwise and chordwise), vertices constrained to chord/tc aliases."""
    half = [2*s["tc"]*chord_val*a*(1-a) for a in XI]
    pts = [(chord_val*a, h) for a, h in zip(XI, half)] + [(chord_val*a, -h) for a, h in zip(XI[::-1], half[::-1])][1:-1]
    sk = doc.addObject("Sketcher::SketchObject", "%s_sec_%s" % (name, tag)); n = len(pts)
    for i in range(n):
        p0 = pts[i]; p1 = pts[(i+1) % n]; sk.addGeometry(Part.LineSegment(V(p0[0]*1000, p0[1]*1000, 0), V(p1[0]*1000, p1[1]*1000, 0)), False)
    for i in range(n): sk.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i+1) % n, 1))
    ci = lambda alias: E(alias)
    for i, (px, py) in enumerate(pts):
        if i == 0: sk.addConstraint(Sketcher.Constraint("Coincident", -1, 1, 0, 1)); continue
        if i == NS-1:
            sk.addConstraint(Sketcher.Constraint("PointOnObject", i, 1, -1))
            k = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, i, 1, px*1000)); sk.renameConstraint(k, "x%d" % i); sk.setExpression("Constraints.x%d" % i, ci(chord_alias)); continue
        a = px/chord_val
        k = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, i, 1, px*1000)); sk.renameConstraint(k, "x%d" % i); sk.setExpression("Constraints.x%d" % i, "%s * %.12g" % (ci(chord_alias), a))
        k = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, i, 1, py*1000)); sk.renameConstraint(k, "y%d" % i)
        sgn = 1.0 if py > 0 else -1.0
        sk.setExpression("Constraints.y%d" % i, "%.1f * 2 * %s * %s * %.12g * %.12g" % (sgn, ci(name+"_tc"), ci(chord_alias), a, 1-a))
    if vertical: sk.Placement = App.Placement(V(x_val*1000, 0, y_val*1000), App.Rotation()); fexpr(sk, "Placement.Base.x", x_expr); fexpr(sk, "Placement.Base.z", y_expr)
    else: sk.Placement = App.Placement(V(x_val*1000, y_val*1000, 0), App.Rotation(V(1, 0, 0), 90)); fexpr(sk, "Placement.Base.x", x_expr); fexpr(sk, "Placement.Base.y", y_expr)
    return sk
surfs = {}
for s in m["surfaces"]:
    n = s["name"]; fin = s["kind"] == "fin"
    P(n+"_x_le", s["x_le_root_m"], "m"); P(n+"_cr", s["root_chord_m"], "m"); P(n+"_ct", s["tip_chord_m"], "m"); P(n+"_semi", s["semi_m"], "m")
    P(n+"_sweep", s["sweep_le_deg"], "deg"); P(n+"_tc", s["tc"], "", "thickness/chord")
    xt = s["x_le_root_m"]+math.tan(math.radians(s["sweep_le_deg"]))*s["semi_m"]; xt_e = "%s + tan(%s) * %s" % (E(n+"_x_le"), E(n+"_sweep"), E(n+"_semi"))
    root = section(n, s, "root", "0 mm", E(n+"_x_le"), 0.0, s["x_le_root_m"], n+"_cr", s["root_chord_m"], fin)
    tipR = section(n, s, "tipR", E(n+"_semi"), xt_e, s["semi_m"], xt, n+"_ct", s["tip_chord_m"], fin)
    secs = [root, tipR]
    if not fin: secs = [section(n, s, "tipL", "-" + E(n+"_semi"), xt_e, -s["semi_m"], xt, n+"_ct", s["tip_chord_m"], fin)] + secs
    lf = doc.addObject("Part::Loft", n.capitalize()); lf.Sections = secs; lf.Solid = True; lf.Ruled = True; surfs[n] = lf
# ---------------- blow-in doors: flat flaps flush in the cowl (thin boxes at hinge x, radial position, 4 circumferential angles); size/position bound to cells
dr = m["inlet"].get("doors")
if dr:
    P("door_length", dr["length_m"], "m"); P("door_width", dr["width_m"], "m"); P("door_x_hinge", dr["x_hinge_m"], "m"); P("door_radial", dr["radial_pos_m"], "m")
    for i, ang in enumerate(dr["angles_deg"]):
        rot = App.Rotation(V(1, 0, 0), ang-0.0)
        loc = rot.multVec(V(0, -dr["width_m"]*500, dr["radial_pos_m"]*1000))
        b = doc.addObject("Part::Box", "BlowInDoor_%d" % (i+1)); b.Length = dr["length_m"]*1000; b.Width = dr["width_m"]*1000; b.Height = 0.8
        b.Placement = App.Placement(V(dr["x_hinge_m"]*1000, loc.y, loc.z), rot); fexpr(b, "Length", E("door_length")); fexpr(b, "Width", E("door_width")); fexpr(b, "Placement.Base.x", E("door_x_hinge"))
# ---------------- landing gear (wheels expression-bound; legs fixed from the gear workstream's file)
g = m["components"].get("gear")
if g:
    for nm, w, y in (("main_R", g["wheel_main"], g["wheel_main"]["y"]), ("main_L", g["wheel_main"], -g["wheel_main"]["y"]), ("nose", g["wheel_nose"], 0.0)):
        a = nm
        P("wheel_%s_r" % a, w["r"], "m"); P("wheel_%s_w" % a, w["w"], "m"); P("wheel_%s_x" % a, w["x"], "m"); P("wheel_%s_y" % a, y, "m"); P("wheel_%s_z" % a, w["z"], "m")
        c = doc.addObject("Part::Cylinder", "Wheel_" + a); c.Radius = w["r"]*1000; c.Height = w["w"]*1000
        c.Placement = App.Placement(V(w["x"]*1000, (y+w["w"]/2)*1000, w["z"]*1000), App.Rotation(V(1, 0, 0), 90))      # axis -> -y
        fexpr(c, "Radius", E("wheel_%s_r" % a)); fexpr(c, "Height", E("wheel_%s_w" % a)); fexpr(c, "Placement.Base.x", E("wheel_%s_x" % a)); fexpr(c, "Placement.Base.y", "%s + %s / 2" % (E("wheel_%s_y" % a), E("wheel_%s_w" % a))); fexpr(c, "Placement.Base.z", E("wheel_%s_z" % a))
    # legs: cylinder from root to axle; length and orientation computed from the root/axle cells by expressions (axis = z x d, angle = acos(dz/|d|))
    rN = r_at(st, g["wheel_nose"]["x"])
    legs = [("main_R", g["main_legs"][0]["root"], g["main_legs"][0]["axle"]), ("main_L", g["main_legs"][1]["root"], g["main_legs"][1]["axle"]),
            ("nose", [g["wheel_nose"]["x"], 0.0, -rN], [g["wheel_nose"]["x"], 0.0, g["wheel_nose"]["z"]])]
    P("leg_r", 0.006, "m", "leg radius (ASSUMED 12 mm dia)")
    for nm, ro, ax in legs:
        for tag, v in (("root", ro), ("axle", ax)):
            for k, c_ in zip("xyz", v): P("leg_%s_%s_%s" % (nm, tag, k), c_, "m")
        pre = "Params.leg_%s_" % nm; dx = "(%saxle_x - %sroot_x)" % (pre, pre); dy = "(%saxle_y - %sroot_y)" % (pre, pre); dz = "(%saxle_z - %sroot_z)" % (pre, pre)
        r0, r1 = V(*[1000*q for q in ro]), V(*[1000*q for q in ax]); d = r1 - r0
        c = doc.addObject("Part::Cylinder", "Leg_" + nm); c.Radius = 6; c.Height = d.Length; c.Placement = App.Placement(r0, App.Rotation(V(0, 0, 1), d))
        fexpr(c, "Radius", E("leg_r")); fexpr(c, "Height", "sqrt(%s^2 + %s^2 + %s^2)" % (dx, dy, dz))
        fexpr(c, "Placement.Base.x", pre + "root_x"); fexpr(c, "Placement.Base.y", pre + "root_y"); fexpr(c, "Placement.Base.z", pre + "root_z")
        fexpr(c, "Placement.Rotation.Axis", "vector(-%s / 1 m, %s / 1 m, 0)" % (dy, dx)); fexpr(c, "Placement.Rotation.Angle", "acos(%s / sqrt(%s^2 + %s^2 + %s^2))" % (dz, dx, dy, dz))
doc.recompute()
# ---------------- results
objs = {"fuselage_oml": fus, "fuselage_shell": cut2, "engine": engine, "inlet_duct_void": void, **{k: v for k, v in surfs.items()}}
for o in doc.Objects:
    if o.Name.startswith(("FuelAnnulus", "Wheel_", "Leg_", "BlowInDoor")): objs[o.Name] = o
vol = {k: (0.0 if o.Shape.isNull() else float(o.Shape.Volume)/1e9) for k, o in objs.items()}
bb = {k: None if (o.Shape.isNull() or o.Shape.Volume <= 0) else [*[float(q)/1e3 for q in (lambda b: (b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax))(o.Shape.optimalBoundingBox(True, False))]] for k, o in objs.items()}
ok = {k: (bool(o.Shape.isValid()) if not o.Shape.isNull() else False) for k, o in objs.items()}
bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in str(o.State)]
doc.saveAs(os.path.join(out, "ssrc1_revE.FCStd"))
import Import
Import.export([o for o in doc.Objects if o.isDerivedFrom("Part::Feature") and not o.isDerivedFrom("Part::Circle") and o.Name in [x.Name for x in objs.values()]], os.path.join(out, "ssrc1_revE_freecad.step"))
json.dump(dict(params_hash=m["params_hash"], overrides=m.get("overrides", {}), volumes_m3=vol, bbox=bb, valid=ok, recompute_errors=bad, expression_count=sum(len(o.ExpressionEngine) for o in doc.Objects), freecad_version=".".join(App.Version()[:3])), open(os.path.join(out, "freecad_summary.json"), "w"), indent=1)
print("SSRC_FREECAD_OK")
