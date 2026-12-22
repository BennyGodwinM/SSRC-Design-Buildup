"""gear_d2: modified wing-root main gear on the G.2 long skin (replaces MAINGEAR_FAIRING_R/L, lengthens NOSEGEAR_POCKET to x 0.765 m).
python3 -m cadasm.g2.geard2 -> out/oml3d/gear_d2/ (STL+STEP, same datum/part names as 'long').
Outer shape per side = one ruled ellipse loft along the leg path: half-round leg cover (r 14 mm, x 1.59-1.82, outside the skin, tangent to the body side) blending into the wing-root bulge
(10 mm below the wing lower surface = local root 23.7 mm, plateau x 1.96-2.04 over the 55 mm well, 22:1 aft ramp, 20:1-class forward blend). All numbers are parameters in P."""
import os, json, math, shutil
import numpy as np
import cadquery as cq
from . import oml3d as O
from . import area as A
from .gearvar import wing_half_t
from .study2 import make
S = O.S
P = dict(x0=1.55, xc0=1.62, xc1=1.82, xb0=1.955, xb1=2.035, x1=2.26,   # cover start, cover plateau, bulge plateau, end
         r_cover=0.014, a_cover=0.028, y_leg=0.09, y_wheel=0.115, a_bulge=0.034, b_bulge=0.013, nose_x1=0.765)
def build_side(g, sg, p=P):
    R = lambda x: float(np.interp(x, g.x, g.oml))
    def center(x):
        # leg path on the body side (tangent) then on the wing lower surface at the wheel station
        yb = min(p["y_leg"], 0.95*R(x)); zb = -math.sqrt(max(R(x)**2-yb**2, 0)); 
        t = np.clip((x-p["xc1"])/(p["xb0"]-p["xc1"]), 0, 1); s = t*t*(3-2*t)
        yw = p["y_wheel"]; zw = -float(wing_half_t(x, yw))
        return yb+(yw-yb)*s, zb+(zw-zb)*s
    xs = [p["x0"], p["xc0"], p["xc1"], 1.89, p["xb0"], p["xb1"], 2.15, p["x1"]]
    ab = [0.001, p["a_cover"], p["a_cover"], 0.030, p["a_bulge"], p["a_bulge"], 0.018, 0.002]
    bb = [0.001, p["r_cover"], p["r_cover"], 0.012, p["b_bulge"], p["b_bulge"], 0.005, 0.0005]
    X = np.unique(np.concatenate([np.linspace(p["x0"], p["x1"], 34), xs]))
    a = np.interp(X, xs, ab); b = np.interp(X, xs, bb); yz = np.array([center(x) for x in X])
    return O.ell_loft(X, sg*yz[:, 0], yz[:, 1], a, b), X, yz, a, b
def nose_pocket(g, x1):
    n_prof, ni = A.nose_gear(g); d = ni["bulge_mm"]/1e3; L5 = ni["ramp_len_m"]; x0 = ni["x_pocket"][0]
    xs = np.linspace(x0-L5, x1+L5, 18); dd = O.ramp(xs, [x0-L5, x0, x1, x1+L5], [0, d, d, 0])+1e-4
    return O.ell_loft(xs, np.zeros_like(xs), -np.interp(xs, g.x, g.oml), np.full_like(xs, ni["width_mm"]/2e3), dd), ni
if __name__ == "__main__":
    R = json.load(open(os.path.join(os.path.dirname(O.OUT), "study2.json")))["long"]; g, _ = make("long", np.array(R["growth_mm"]))
    B = O.build("long"); base = os.path.join(O.OUT, "long")
    d = os.path.join(O.OUT, "gear_d2"); os.makedirs(d, exist_ok=True)
    new = {}; info = {}
    for sg, nm in ((1, "R"), (-1, "L")):
        s, X, yz, a, b = build_side(g, sg); new["MAINGEAR_FAIRING_"+nm] = s
        fr = float(np.max(0.5*math.pi*a*b))*1e4
    new["NOSEGEAR_POCKET"], ni = nose_pocket(g, P["nose_x1"])
    bodies = {n: s for n, s in B.items() if not n.startswith("MAINGEAR_FAIRING") and n != "NOSEGEAR_POCKET"}; bodies.update(new)
    for n, s in bodies.items():
        f = os.path.join(d, n)
        if n in new:
            w = cq.Workplane("XY").add(s); cq.exporters.export(w, f+".step"); cq.exporters.export(w, f+".stl", tolerance=0.2, angularTolerance=0.1)
        else:
            for e in (".step", ".stl"): shutil.copy(os.path.join(base, n+e), f+e)
    asm = cq.Assembly()
    for n, s in bodies.items(): asm.add(cq.Workplane("XY").add(s), name=n)
    asm.save(os.path.join(d, "G2_long_gear_d2_OML_assembly.step"))
    X = build_side(g, 1)[1:]; Xs, yz, a, b = X
    fro = 0.5*math.pi*a*b*1e4
    side = new["MAINGEAR_FAIRING_R"]; ref = B["MAINGEAR_FAIRING_R"]
    info = dict(frontal_cm2_each=float(fro.max()), frontal_cm2_pair=float(2*fro.max()), G0_frontal_pair_cm2=64.0,
        exposed_wetted_m2_each=side.Area()/1e6*0.5, volume_cm3_each=side.Volume()/1e3, shell_mass_kg_pair=0.65*2*side.Area()/1e6*0.5,
        old_shell_pair_kg=0.65*2*ref.Area()/1e6*0.5, nose_pocket_volume_cm3=new["NOSEGEAR_POCKET"].Volume()/1e3, nose_pocket_volume_old_cm3=B["NOSEGEAR_POCKET"].Volume()/1e3,
        valid={k: v.isValid() for k, v in new.items()})
    json.dump(info, open(os.path.join(d, "gear_d2_info.json"), "w"), indent=1); print(json.dumps(info, indent=1))
