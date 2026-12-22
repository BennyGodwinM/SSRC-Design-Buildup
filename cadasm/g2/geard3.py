"""gear_d3: wing-root main gear with the wheel stowed BETWEEN the 30 % and 62 % spars (x 2.085, y 0.115), pivot moved aft to x 1.74 with a 0.07 m forward-raked extended leg (axle stays x 1.67).
Reason (structure 10.15 + CAD wing model): CAD wing total thickness (biconvex 4 %) is 4.5 mm at x 1.93, 7.1 at 1.95, 11.2 at 2.00 (d2), 13.7 at the 30 % spar 2.032, 16.1 at 2.09: moving the wheel forward makes the bulge DEEPER (about 22 mm), aft makes it shallower (11.5 mm) and puts the well in the spar bay (no spar notch).
Bulge cross-section: rounded trapezoid, flat 60 mm + 30 mm cosine blends each side (structure: all edges blended >= 30 mm), depth 11.5 mm below the wing lower surface; fore/aft ramps cosine 0.10 m fwd, 0.165 m aft. Leg cover: 56 x 14 half-ellipse from the pivot to the blend into the bulge.
python3 -m cadasm.g2.geard3 -> out/oml3d/gear_d3/"""
import os, json, math, shutil
import numpy as np
import cadquery as cq
from . import oml3d as O
from . import area as A
from .gearvar import wing_half_t
from .study2 import make
from .geard2 import nose_pocket
S = O.S
P = dict(xp=1.74, x0=1.66, xc0=1.70, xc1=1.95, xb0=2.035, xb1=2.135, x1=2.30, a_cover=0.028, b_cover=float(os.environ.get("G3_BCOVER", 0.014)), hf=0.030, wb=0.030, b_bulge=0.0123, y_leg=0.082, y_wheel=0.115, nose_x1=0.765)
def prof_ellipse(a, b, n=21): t = np.linspace(-1, 1, n); return t*a, b*np.sqrt(np.maximum(1-t*t, 0))
def prof_trap(hf, wb, b, n=21):
    y = np.linspace(-(hf+wb), hf+wb, n); d = np.where(np.abs(y) <= hf, b, b*0.5*(1+np.cos(np.pi*(np.abs(y)-hf)/wb))); return y, d
def build_side(g, sg, p=P):
    R = lambda x: float(np.interp(x, g.x, g.oml))
    def center(x):
        yb = min(p["y_leg"]+0.004*0, 0.95*R(x)); zb = -math.sqrt(max(R(x)**2-yb**2, 0))
        t = np.clip((x-p["xc1"])/(p["xb0"]-p["xc1"]), 0, 1); s = t*t*(3-2*t)
        yw = p["y_wheel"]; zw = -float(wing_half_t(x, yw)); return yb+(yw-yb)*s, zb+(zw-zb)*s
    xs = [p["x0"], p["xc0"], p["xc1"], p["xb0"], p["xb1"], p["x1"]]
    # blend weight 0 = cover ellipse, 1 = bulge trapezoid ; end ramps scale depth
    wt = [0, 0, 0, 1, 1, 1]; sc = [0.05, 1, 1, 1, 1, 0.05]
    X = np.unique(np.concatenate([np.linspace(p["x0"], p["x1"], 40), xs])); ws = []
    for x in X:
        w = np.interp(x, xs, wt); k = np.interp(x, xs, sc); yc, zc = center(x)
        ye, de = prof_ellipse(p["a_cover"], p["b_cover"]); yt, dt = prof_trap(p["hf"], p["wb"], p["b_bulge"]); 
        # stretch both profiles to a common parameter t in [-1,1]
        y = (1-w)*ye+w*yt; d = ((1-w)*de+w*dt)*k
        # leg cover fades into the bulge: before xb0 the half-width is the cover's
        pts = [cq.Vector((x)*S, (sg*(yc+yy))*S, (zc-dd)*S) for yy, dd in zip(y, d)]
        pts = pts[::-1] if sg < 0 else pts
        ws.append(cq.Wire.makePolygon(pts, close=True))
    return cq.Solid.makeLoft(ws, True), X
if __name__ == "__main__":
    R = json.load(open(os.path.join(os.path.dirname(O.OUT), "study2.json")))["long"]; g, _ = make("long", np.array(R["growth_mm"]))
    B = O.build("long"); base = os.path.join(O.OUT, "long"); d = os.path.join(O.OUT, os.environ.get("G3_DIR", "gear_d3")); os.makedirs(d, exist_ok=True)
    new = {}
    for sg, nm in ((1, "R"), (-1, "L")): new["MAINGEAR_FAIRING_"+nm], X = build_side(g, sg)
    new["NOSEGEAR_POCKET"], _ = nose_pocket(g, P["nose_x1"])
    bodies = {n: s for n, s in B.items() if not n.startswith("MAINGEAR_FAIRING") and n != "NOSEGEAR_POCKET"}; bodies.update(new)
    for n, s in bodies.items():
        f = os.path.join(d, n)
        if n in new: w = cq.Workplane("XY").add(s); cq.exporters.export(w, f+".step"); cq.exporters.export(w, f+".stl", tolerance=0.2, angularTolerance=0.1)
        else:
            for e in (".step", ".stl"): shutil.copy(os.path.join(base, n+e), f+e)
    asm = cq.Assembly()
    for n, s in bodies.items(): asm.add(cq.Workplane("XY").add(s), name=n)
    asm.save(os.path.join(d, "G2_long_%s_OML_assembly" % os.environ.get("G3_DIR", "gear_d3") + ".step"))
    side = new["MAINGEAR_FAIRING_R"]; body = bodies["BODY_OML"]; wing = bodies["WING_R"]
    # exposed frontal area: max over x of section area outside body and above... approximate: section area minus the part inside the body OML (slice test)
    xs = np.linspace(P["x0"]+0.02, P["x1"]-0.02, 60); fro = []; wet = side.Area()/1e6*0.5
    for x in xs:
        try:
            sl = cq.Workplane("YZ").workplane(offset=x*S).rect(400, 400).extrude(0.01).val(); a1 = side.intersect(sl).Volume()/0.01
            a2 = side.intersect(sl).intersect(body).Volume()/0.01; a3 = side.intersect(sl).intersect(wing).Volume()/0.01
            fro.append((x, (a1-a2-a3)/100.0))
        except Exception as e: pass
    fmax = max(v for _, v in fro)
    info = dict(frontal_cm2_each_max_exposed=fmax, frontal_cm2_pair=2*fmax, exposed_wetted_m2_each=wet, shell_mass_kg_pair=0.65*2*wet, d2_frontal_pair_cm2=13.9, d2_wetted_each=0.0413,
                loft_volume_cm3_each=side.Volume()/1e3, valid={k: v.isValid() for k, v in new.items()}, bbox_mm=[side.BoundingBox().xmin, side.BoundingBox().xmax, side.BoundingBox().ymin, side.BoundingBox().ymax, side.BoundingBox().zmin, side.BoundingBox().zmax])
    json.dump(info, open(os.path.join(d, "gear_d3_info.json"), "w"), indent=1); print(json.dumps(info, indent=1))
