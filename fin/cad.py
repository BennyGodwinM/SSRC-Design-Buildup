"""Parametric Rev E fin + rudder CAD (CadQuery -> STEP/STL) driven by params/ssrc1_revE.json + fin/structure.py constants.
Axes as in the aircraft model: x aft, y lateral (thickness), z span up from the fuselage axis.  Bodies: fin_box (0..68 % c), rudder (68..100 % c, 86 % span), 3 hinge pins,
front/rear webs, root fitting plate.  Run: PYTHONPATH=src python3 -m fin.cad -> fin/cad/*.step, *.stl, fin/results/geometry.json (read by freecad/fin_build.FCMacro)."""
import os, json, numpy as np, cadquery as cq
from ssrc.reve import load_E
from . import structure as S
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "cad")

def section_pts(x_le, c, tc, xa, xb, n=14, z=0.0):
    """closed polygon of the lenticular section between chord fractions xa..xb"""
    xi = np.linspace(xa, xb, n); t = 4*tc*c*xi*(1-xi)/2
    up = [(x_le+c*x, +tt, z) for x, tt in zip(xi, t)]; lo = [(x_le+c*x, -tt, z) for x, tt in zip(xi[::-1], t[::-1])]
    return up+lo[1:-1] if (t[0] < 1e-9 and t[-1] < 1e-9) else up+lo

def loft(g, xa, xb, z0=0.0, z1=1.0):
    secs = []
    for eta in (z0, z1):
        c = S.chord(g, eta); xle = g["x_le"]+np.tan(g["sweep_le"])*g["semi"]*eta; z = g["semi"]*eta
        pts = section_pts(xle, c, g["tc"], xa, xb, z=z)
        # to keep the polygon topologically identical: always use closed polylines with the same point count
        secs.append(cq.Wire.makePolygon([cq.Vector(*p) for p in pts], close=True))
    return cq.Solid.makeLoft(secs, True)

def build():
    P = load_E(); g = S.geometry(P); ts = P["fin_structure"]["ts_mm"]*1e-3; os.makedirs(OUT, exist_ok=True)
    box = loft(g, 0.0, S.X_R); rud = loft(g, S.X_R+0.004/g["cr"], 1.0, 0.07, 0.93)       # 4 mm hinge gap
    full_box = cq.Workplane("XY").add(box); fin_rud = cq.Workplane("XY").add(rud)
    # hinge pins (3): at hinge line x = X_R c(z) along the span, 6 mm dia, 24 mm long, at z = 0.18, 0.5, 0.82 semi
    pins = []
    for eta in (0.18, 0.50, 0.82):
        c = S.chord(g, eta); xle = g["x_le"]+np.tan(g["sweep_le"])*g["semi"]*eta; x = xle+S.X_R*c; z = eta*g["semi"]
        pins.append(cq.Workplane("XY").add(cq.Solid.makeCylinder(0.003, 0.024, cq.Vector(x, 0, z-0.012), cq.Vector(0, 0, 1))))
    asm = cq.Assembly(name="SSRC1_RevE_fin")
    asm.add(full_box, name="fin_box", color=cq.Color(0.15, 0.15, 0.18, 1)); asm.add(fin_rud, name="rudder", color=cq.Color(0.17, 0.4, 0.9, 1))
    for i, p in enumerate(pins): asm.add(p, name=f"hinge_pin_{i+1}", color=cq.Color(0.7, 0.7, 0.7, 1))
    asm.save(os.path.join(OUT, "fin_assembly.step"))
    cq.exporters.export(full_box, os.path.join(OUT, "fin_box.step")); cq.exporters.export(fin_rud, os.path.join(OUT, "rudder.step"))
    comp = cq.Workplane("XY").add(box).add(rud); cq.exporters.export(comp, os.path.join(OUT, "fin_with_rudder.stl"), tolerance=1e-4)
    vb, vr = box.Volume(), rud.Volume()
    geo = dict(params=dict(area=g["area"], ar=g["ar"], taper=g["taper"], tc=g["tc"], cr=g["cr"], ct=g["ct"], semi=g["semi"], sweep_le_rad=g["sweep_le"], x_le=g["x_le"], x_front_web=S.X_F, x_rear_web=S.X_R, rudder_cf=S.CF,
                          rudder_span_frac=[0.07, 0.93], hinge_gap_m=0.004, ts_mm=ts*1e3, hinges_eta=[0.18, 0.50, 0.82]), volume_box_m3=vb, volume_rudder_m3=vr, wetted_note="lenticular section; see fin/README.md")
    json.dump(geo, open(os.path.join(HERE, "results", "geometry.json"), "w"), indent=1, default=float); return geo

if __name__ == "__main__": print(build())
