# Executed INSIDE FreeCAD: opens the generated FCStd, edits Params cells, recomputes and reports volume/bbox ratios (expression-driven proof).
import json, os, FreeCAD as App
d = App.openDocument(os.environ["SSRC_FCSTD"]); sh = d.getObject("Params"); d.recompute()
def val(a): return float(sh.get(a).Value if hasattr(sh.get(a), "Value") else sh.get(a))
def vol(n): return d.getObject(n).Shape.Volume/1e9
def xr(n):
    b = d.getObject(n).Shape.optimalBoundingBox(True, False); return b.XMin/1e3, b.XMax/1e3
def setq(a, f):
    cur = sh.get(a); u = {"m": "m", "deg": "deg", "": ""}; old = cur.Value if hasattr(cur, "Value") else float(cur)
    unit = str(cur.Unit.Type) if hasattr(cur, "Unit") else ""
    cell = sh.getCellFromAlias(a); newv = f(old)
    if hasattr(cur, "Value"):
        # quantities in the sheet are stored in mm internally; keep the unit family
        txt = "=%.10g %s" % (newv/1000.0 if "Length" in unit else newv, "m" if "Length" in unit else "deg")
    else: txt = "%.10g" % newv
    sh.set(cell, txt)
    for o in d.Objects:
        if o.ExpressionEngine: o.touch()        # headless equivalent of a forced recompute (Ctrl+Shift+R) after editing a cell
    d.recompute()
res = {}
base = {n: vol(n) for n in ("Wing", "Canard", "Fin", "Fuselage_OML", "Engine", "Wheel_nose")}; bx = xr("Canard"); bf = xr("Fuselage_OML")
setq("wing_semi", lambda v: v*1.2); res["wing_semi x1.2 -> wing volume ratio"] = (vol("Wing")/base["Wing"], 1.2)
setq("wing_tc", lambda v: v*1.25); res["wing_tc x1.25 -> wing volume ratio"] = (vol("Wing")/base["Wing"]/1.2, 1.25)
setq("canard_x_le", lambda v: v+50.0); res["canard_x_le +50 mm -> xmin shift [m]"] = (xr("Canard")[0]-bx[0], 0.05)
setq("eng_D", lambda v: v*1.1); res["eng_D x1.1 -> engine volume ratio"] = (vol("Engine")/base["Engine"], 1.21)
setq("wheel_nose_r", lambda v: v*2.0); res["wheel_nose_r x2 -> wheel volume ratio"] = (vol("Wheel_nose")/base["Wheel_nose"], 4.0)
import math
def leglen():
    g = lambda k: float(sh.get("leg_main_R_%s" % k).Value); return math.sqrt(sum((g("axle_%s" % c)-g("root_%s" % c))**2 for c in "xyz"))
l0 = leglen(); v0 = d.getObject("Leg_main_R").Shape.Volume
setq("leg_main_R_axle_z", lambda v: v-100.0)      # axle 100 mm lower: leg longer and steeper
l1 = leglen(); lg = d.getObject("Leg_main_R").Shape; zmin = lg.optimalBoundingBox(True, False).ZMin; az = float(sh.get("leg_main_R_axle_z").Value)
res["leg_main_R axle z -100 mm -> leg volume ratio"] = (lg.Volume/v0, l1/l0)
g_ = lambda k: float(sh.get("leg_main_R_%s" % k).Value); dz_ = g_("axle_z")-g_("root_z"); ang = math.acos(dz_/l1)       # tilt of the leg axis; the lowest point of the end cap sits r*sin(tilt) below the axle point
res["leg_main_R axle z -100 mm -> lowest z minus axle z [mm]"] = (zmin-az, -6.0*math.sin(ang))
setq("L", lambda v: v*1.05); res["L x1.05 -> fuselage xmax [m]"] = (xr("Fuselage_OML")[1], 2.8*1.05)
bad = [o.Name for o in d.Objects if any(s in str(o.State) for s in ("Invalid", "Error"))]
ok = all(abs(a/b-1) < 0.02 if abs(b) > 0.1 else abs(a-b) < 0.05 for a, b in res.values()) and not bad
print("SSRC_FCCHECK " + json.dumps(dict(results={k: list(v) for k, v in res.items()}, passed=bool(ok), errors=bad)))
