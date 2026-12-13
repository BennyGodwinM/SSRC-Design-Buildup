"""Rev E geometry exports from params/ssrc1_revE.json (single source): CadQuery STEP/STL, geometry.json (consumed by the FreeCAD macro), AeroSandbox
airplane -> OpenVSP .vspscript, AVL, XFLR5.   python3 -m ssrc.export_reve  -> cad/revE/, exports/revE/, freecad/ssrc1_revE_build.FCMacro"""
import os, json, numpy as np
from .design import Design, ROOT
from .reve import load_E, RevE, canard_surface
from . import export_cad as ec

OUT = os.path.join(ROOT, "cad", "revE"); EXP = os.path.join(ROOT, "exports", "revE")

def geometry(P=None):
    P = P or load_E(); R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); d = R.d; can = canard_surface(P)
    xs = np.linspace(0, d.L, 90)
    g = dict(name="SSRC-1 Rev E", units="m", length=d.L, stations=[[float(x), float(np.interp(x, d.x, d.r))] for x in xs],
             wing={k: float(d.wing[k]) for k in ("area", "ar", "taper", "tc", "span", "semi", "cr", "ct", "sweep_le", "x_le")},
             canard={k: float(can[k]) for k in ("area", "ar", "taper", "tc", "span", "semi", "cr", "ct", "sweep_le", "x_le")},
             vtail={k: float(d.vtail[k]) for k in ("area", "ar", "taper", "tc", "span", "semi", "cr", "ct", "sweep_le", "x_le")},
             engine=dict(model=d.engine.name if hasattr(d.engine, "name") else "P1000", x_face=float(d.x_eng_face), length=float(d.engine.length), diameter=float(d.engine.diameter)),
             x_cg_fuel_fwd=None, x_cg_dash=float(R.ms["x_cg"]), mass_dash_kg=float(R.ms["mass"]))
    return g, d, can, R

def build_cad(P=None):
    g, d, can, R = geometry(P); os.makedirs(OUT, exist_ok=True)
    comps = {"fuselage_oml": ec.fuselage_solid(d), "wing": ec.surface_solid(d.wing, 0), "canard": ec.surface_solid(can, 0), "vtail": ec.surface_solid(d.vtail, 0, vertical=True)}
    import cadquery as cq
    asm = cq.Assembly(name="SSRC-1 Rev E")
    for n, w in comps.items():
        cq.exporters.export(w, os.path.join(OUT, f"revE_{n}.step")); asm.add(w, name=n)
    asm.save(os.path.join(OUT, "revE_assembly.step"))
    from .aero import Aero
    fe = ec.fuselage_solid(d, True, Aero(d).A_cap); u = fe.union(comps["wing"]).union(comps["canard"]).union(comps["vtail"])
    cq.exporters.export(u, os.path.join(OUT, "revE_cfd_equivalent.stl"), tolerance=0.0012, angularTolerance=0.15)
    for n in ("wing", "canard", "vtail"): cq.exporters.export(comps[n], os.path.join(OUT, f"revE_cfd_{n}.stl"), tolerance=0.0012, angularTolerance=0.15)
    g["volumes_m3"] = {n: float(w.val().Volume()) for n, w in comps.items()}
    json.dump(g, open(os.path.join(OUT, "geometry.json"), "w"), indent=1)
    return g

def build_asb(P=None):
    import aerosandbox as asb
    g, d, can, R = geometry(P); os.makedirs(EXP, exist_ok=True)
    af = lambda tc: asb.Airfoil("naca00%02d" % int(round(tc*100)))
    def wing(s, name, vertical=False, z=0.0):
        t = np.tan(s["sweep_le"])
        tip = [s["x_le"]+t*s["semi"], 0 if vertical else s["semi"], s["semi"] if vertical else z]
        return asb.Wing(name=name, symmetric=not vertical, xsecs=[asb.WingXSec(xyz_le=[s["x_le"], 0, z], chord=s["cr"], airfoil=af(s["tc"])), asb.WingXSec(xyz_le=tip, chord=s["ct"], airfoil=af(s["tc"]))])
    xs = np.linspace(0, d.L, 40); fus = asb.Fuselage(name="Fuselage", xsecs=[asb.FuselageXSec(xyz_c=[float(x), 0, 0], radius=float(np.interp(x, d.x, d.r))) for x in xs])
    ap = asb.Airplane(name="SSRC-1 RevE", xyz_ref=[R.ms["x_cg"], 0, 0], wings=[wing(d.wing, "Main wing (delta)"), wing(can, "Canard"), wing(d.vtail, "Fin", vertical=True)], fuselages=[fus], s_ref=d.wing["area"], c_ref=d.wing["mac"], b_ref=d.wing["span"])
    out = {}
    for fn, name in (("export_OpenVSP_vspscript", "revE.vspscript"), ("export_AVL", "revE.avl"), ("export_XFLR", "revE_xflr5.xml")):
        try: getattr(ap, fn)(os.path.join(EXP, name)); out[name] = "ok"
        except Exception as e: out[name] = "failed: "+repr(e)[:120]
    return out

MACRO = '''# -*- coding: utf-8 -*-
# SSRC-1 Rev E parametric FreeCAD macro. Reads cad/revE/geometry.json (generated from params/ssrc1_revE.json by `python3 -m ssrc.export_reve`),
# so a change in the parameter file flows: params -> geometry.json -> this macro. NOT executed in the generating environment (no FreeCAD binary);
# the CadQuery STEP files in cad/revE/ are the verified geometry. Run: FreeCAD -> Macro -> Execute, or `freecadcmd ssrc1_revE_build.FCMacro`.
import json, math, os
import FreeCAD as App, Part
G = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cad", "revE", "geometry.json")))
V = App.Vector; doc = App.newDocument("SSRC1_RevE")
wires = [Part.Wire(Part.makeCircle(max(r, 1e-3), V(x, 0, 0), V(1, 0, 0))) for x, r in G["stations"]]
Part.show(Part.makeLoft(wires, False)).Label = "Fuselage_OML"
def surface(name, s, vertical=False):
    tc = s["tc"]
    def sec(x0, y, c):
        up = []; lo = []
        for i in range(17):
            xi = i/16; h = 2*tc*c*xi*(1-xi); up.append((x0+c*xi, h))
        pts = [V(x, y if not vertical else h, h if not vertical else y) for x, h in up]
        pts += [V(x, y if not vertical else -h, -h if not vertical else y) for x, h in reversed(up[1:-1])]
        pts.append(pts[0]); return Part.Wire(Part.makePolygon(pts))
    tip = s["x_le"]+math.tan(s["sweep_le"])*s["semi"]
    solid = Part.makeLoft([sec(s["x_le"], 0.0, s["cr"]), sec(tip, s["semi"], s["ct"])], True)
    if not vertical: solid = solid.fuse(solid.mirror(V(0, 0, 0), V(0, 1, 0)))
    Part.show(solid).Label = name
surface("Wing_delta", G["wing"]); surface("Canard", G["canard"]); surface("Fin", G["vtail"], vertical=True)
e = G["engine"]; Part.show(Part.makeCylinder(e["diameter"]/2, e["length"], V(e["x_face"], 0, 0), V(1, 0, 0))).Label = "Engine_envelope"
doc.recompute()
'''

def build_macro():
    open(os.path.join(ROOT, "freecad", "ssrc1_revE_build.FCMacro"), "w").write(MACRO)

if __name__ == "__main__":
    g = build_cad(); print("CAD volumes", {k: round(v, 5) for k, v in g["volumes_m3"].items()}); print(build_asb()); build_macro()
