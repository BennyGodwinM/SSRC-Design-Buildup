"""3-D outer mould line of the G.2 primary skin as separate bodies (STEP + STL) for CFD. Frame: x aft from nose tip (m), y right, z up. Units m in the files (STEP unit = mm via x1000 scale).
python3 -m cadasm.g2.oml3d [long|fwd] -> out/oml3d/<variant>/*.step *.stl"""
import os, sys, json, math
import numpy as np
import cadquery as cq
from .study2 import make
from . import area as A
from .interf import rev
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "oml3d")
S = 1000.0   # export in mm

def Vv(x, y, z): return cq.Vector(x*S, y*S, z*S)

def panel(xle, ch, tc, y0, y1, n=24):
    """biconvex panel between y0 and y1; xle(y), ch(y) callables (m)"""
    xi = np.linspace(0, 1, n)
    def wire(y):
        c = ch(y); x0 = xle(y); t = 4*tc*c*xi*(1-xi)/4*1.0   # biconvex: max thickness tc*c  (4 xi (1-xi) peaks at 1) -> half thickness tc*c/2
        up = [Vv(x0+c*a, y, tc*c*0.5*4*a*(1-a)) for a in xi]; lo = [Vv(x0+c*a, y, -tc*c*0.5*4*a*(1-a)) for a in xi[::-1][1:-1]]
        return cq.Wire.makePolygon(up+lo, close=True)
    return cq.Solid.makeLoft([wire(y0), wire(y1)], True)

def fin(x_root, cr, tap, H, sw, tc, y, n=24):
    xi = np.linspace(0, 1, n)
    def wire(z):
        c = cr*(1-(1-tap)*z/H); xl = x_root+math.tan(sw)*z
        a = [Vv(xl+c*q, y+tc*c*0.5*4*q*(1-q), z) for q in xi]; b = [Vv(xl+c*q, y-tc*c*0.5*4*q*(1-q), z) for q in xi[::-1][1:-1]]
        return cq.Wire.makePolygon(a+b, close=True)
    return cq.Solid.makeLoft([wire(0.0), wire(H)], True)

def ell_loft(xs, yc, zc, a, b):
    ws = []
    for x, y, z, aa, bb in zip(xs, yc, zc, a, b):
        ws.append(cq.Workplane("YZ").workplane(offset=x*S).center(y*S, z*S).ellipse(max(aa, 1e-4)*S, max(bb, 1e-4)*S).val())
    return cq.Solid.makeLoft(ws, True)

def ramp(x, xs, vs): return np.interp(x, xs, vs, left=0, right=0)

def build(var="long"):
    R = json.load(open(os.path.join(os.path.dirname(OUT), "study2.json")))[var]
    g, _ = make(var, np.array(R["growth_mm"])); x = g.x; shift = 0.0 if var == "long" else -0.07
    B = {}
    # fuselage OML: revolved solid (mm). Inlet is not cut: capture tube / flow-through duct to be added by the CFD mesher (duct inner radius in oml_table_G2_*.csv)
    pts = [(float(a*S), float(r*S)) for a, r in zip(x, g.oml)]
    prof = [(0.0, 0.0)]+pts+[(pts[-1][0], 0.0)]
    B["BODY_OML"] = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (1, 0, 0)).val()
    w = A.SURF["wing"]; c = A.SURF["canard"]
    xle = lambda y, s=w: s["x_le_root_m"]+(s["x_le_tip_m"]-s["x_le_root_m"])*abs(y)/s["semi_m"]
    ch = lambda y, s=w: s["root_chord_m"]+(s["tip_chord_m"]-s["root_chord_m"])*abs(y)/s["semi_m"]
    B["WING_R"] = panel(xle, ch, w["tc"], 0.0, w["semi_m"]); B["WING_L"] = panel(xle, ch, w["tc"], 0.0, -w["semi_m"])
    xlc = lambda y, s=c: s["x_le_root_m"]+(s["x_le_tip_m"]-s["x_le_root_m"])*abs(y)/s["semi_m"]
    chc = lambda y, s=c: s["root_chord_m"]+(s["tip_chord_m"]-s["root_chord_m"])*abs(y)/s["semi_m"]
    B["CANARD_R"] = panel(xlc, chc, c["tc"], 0.0, c["semi_m"]); B["CANARD_L"] = panel(xlc, chc, c["tc"], 0.0, -c["semi_m"])
    f = A.fin_cut(np.array([2.3]), g)[1]
    xf0 = f["x_le_root"]; z0 = 0.0
    B["UPFIN_R"] = fin(xf0, f["root_chord"], 0.4, f["height"], math.radians(18.1), 0.03, f["y"]); B["UPFIN_L"] = fin(xf0, f["root_chord"], 0.4, f["height"], math.radians(18.1), 0.03, -f["y"])
    # dorsal spine: ellipse sections centred on the skin line, semi-axes (width/2 * 1/0.78^0.5, proud) so that section area = 0.78 w h
    h, wid, _ = A.spine(x, g); idx = np.nonzero(h > 3e-4)[0]
    if len(idx):
        xs = x[idx[::6]]; hh = np.interp(xs, x, h); ww = np.interp(xs, x, wid)
        xs = np.concatenate([[xs[0]], xs, [xs[-1]]]); hh = np.concatenate([[1e-4], hh, [1e-4]]); ww = np.concatenate([[1e-3], ww, [1e-3]])
        B["SPINE"] = ell_loft(xs, np.zeros_like(xs), np.interp(xs, x, g.oml)-0.0, ww/2, hh)
    # nose gear pocket (ventral)
    n_prof, ni = A.nose_gear(g); d_pl = ni["bulge_mm"]/1e3; L5 = ni["ramp_len_m"]; x0, x1 = ni["x_pocket"]
    xs = np.linspace(x0-L5, x1+L5, 14); dd = ramp(xs, [x0-L5, x0, x1, x1+L5], [0, d_pl, d_pl, 0])+1e-4
    B["NOSEGEAR_POCKET"] = ell_loft(xs, np.zeros_like(xs), -np.interp(xs, x, g.oml), np.full_like(xs, ni["width_mm"]/2e3), dd)
    # main gear fairings
    gd = json.load(open("/mnt/project-files/gear_f/gear_fairings_G0.json"))["main_fairing_each_side"]
    xs = np.linspace(gd["x_start"]+shift, gd["x_end"]+shift, 16); d = gd["depth_below_body_surface"]
    dd = ramp(xs, [gd["x_start"]+shift, gd["x_plateau_start"]+shift, gd["x_plateau_end"]+shift, gd["x_end"]+shift], [0, d, d, 0])+1e-4
    for sg, nm in ((1, "R"), (-1, "L")):
        B["MAINGEAR_FAIRING_"+nm] = ell_loft(xs, np.full_like(xs, sg*gd["y_center"]), np.full_like(xs, gd["z_top_at_body_surface"]), np.full_like(xs, gd["width"]/2), dd)
    # chute option A blister (dorsal)
    ca = A.__dict__
    from .build2 import chute_area
    _, ci = chute_area(x, g=g); pr = ci["proud_mm"]/1e3
    x0c, Lc = 1.04, 0.20; xs = np.linspace(x0c-5*pr, x0c+Lc+5*pr, 16); pp = ramp(xs, [x0c-5*pr, x0c, x0c+Lc, x0c+Lc+5*pr], [0, pr, pr, 0])+1e-4
    B["CHUTE_BLISTER_OPTION_A"] = ell_loft(xs, np.zeros_like(xs), np.interp(xs, x, g.oml), np.full_like(xs, 0.0225), pp)
    return B

if __name__ == "__main__":
    var = sys.argv[1] if len(sys.argv) > 1 else "long"
    d = os.path.join(OUT, var); os.makedirs(d, exist_ok=True)
    B = build(var); info = {}
    asm = cq.Assembly()
    for k, s in B.items():
        w = cq.Workplane("XY").add(s)
        cq.exporters.export(w, os.path.join(d, k+".step")); cq.exporters.export(w, os.path.join(d, k+".stl"), tolerance=0.2, angularTolerance=0.1)
        info[k] = dict(volume_cm3=s.Volume()/1e3, valid=s.isValid()); asm.add(w, name=k)
    asm.save(os.path.join(d, f"G2_{var}_OML_assembly.step"))
    open(os.path.join(d, "README.md"), "w").write(f"# G.2 {var} outer mould line, separate bodies (units mm, x aft from nose tip, y right, z up)\nBodies: "+", ".join(B)+"\nBODY_OML is the solid revolve of the skin (no inlet cut: inlet duct inner radius in oml_table_G2_{var}.csv, nose lip at x 0). Wing and canard panels run from the centreline (overlap the body; union or trim in the mesher). Fins re-seated on the G.2 wing (ASSUMED). Spine, gear and chute blisters are ellipse lofts centred on the skin line.\n")
    json.dump(info, open(os.path.join(d, "bodies.json"), "w"), indent=1); print(json.dumps(info, indent=1))
