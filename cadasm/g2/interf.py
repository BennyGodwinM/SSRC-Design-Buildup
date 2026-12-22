"""OCC interference/fit check of the Rev G.2 packaging solids (axisymmetric revolves + primitives). Serial, no forked workers.
Frame: x aft from nose, y right, z up. Run: python3 -m cadasm.g2.interf [fit|strict] [chute=A|old]"""
import os, sys, json, math, itertools, time
import numpy as np
import cadquery as cq
from .oml import G2, abm_req
from .build import configs
from . import area as A
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(os.path.join(OUT, "step"), exist_ok=True)

def rev(prof_x, prof_r, r_in=None, angle=360.0, rot=0.0):
    """revolve (x, r) profile about the x axis; optional inner radius profile makes a ring"""
    pts = [(float(a), float(b)) for a, b in zip(prof_x, prof_r)]
    pts = [(pts[0][0], 0.0)]+pts+[(pts[-1][0], 0.0)]
    w = cq.Workplane("XY").polyline(pts).close().revolve(angle, (0, 0, 0), (1, 0, 0))
    if r_in is not None:
        pi = [(float(a), float(b)) for a, b in zip(prof_x, r_in)]; pi = [(pi[0][0], 0.0)]+pi+[(pi[-1][0], 0.0)]
        w = w.cut(cq.Workplane("XY").polyline(pi).close().revolve(360.0, (0, 0, 0), (1, 0, 0)))
    return w.rotate((0, 0, 0), (1, 0, 0), rot) if rot else w

def vol(s): return s.val().Volume()
def inter(a, b):
    try: return vol(a.intersect(b))
    except Exception: return -1.0

def build(cfg="fit", chute="old"):
    if cfg in ("long", "fwd"):
        from .study2 import make
        R2 = json.load(open(os.path.join(OUT, "study2.json")))[cfg]; g, _ = make(cfg, np.array(R2["growth_mm"]))
    else:
        cf, R = configs(); g = cf[cfg]
    x = g.x; sub = slice(0, len(x), 1)
    X = x[sub]; S = {}
    oml = g.oml[sub]
    env = rev(X, oml)
    nose_prof, ni = A.nose_gear(g)
    # nose-gear ventral blister (half-ellipse prism, 5:1 ramps approximated by a straight prism over the pocket)
    bw, bd = ni["width_mm"]/2e3, ni["bulge_mm"]/1e3
    x0, x1 = ni["x_pocket"]
    def blister(xa, xb, w2, d, z0, y0=0.0):
        # box-like section (super-ellipse n 2.5 approximated by a filleted box); z0 = top face level, d = depth below it
        e = cq.Workplane("XY").box(xb-xa, 2*w2, d, centered=False).translate((xa, y0-w2, z0-d))
        try: e = e.edges("|X and <Z").fillet(min(0.012, d*0.4, w2*0.4))
        except Exception: pass
        return e
    zb = -float(np.interp((x0+x1)/2, x, g.oml))
    BL = []
    if bd > 0: BL.append(blister(x0-0.03, x1+0.03, bw, bd+0.004, zb+0.002))
    # main-gear fairings
    gd = json.load(open("/mnt/project-files/gear_f/gear_fairings_G0.json"))["main_fairing_each_side"]
    sh = 0.0 if g.L > 2.55 else -0.07
    for sgn in (1, -1):
        bl = blister(gd["x_start"]+sh, gd["x_end"]+sh, gd["width"]/2, gd["depth_below_body_surface"], gd["z_top_at_body_surface"], sgn*gd["y_center"])
        BL.append(bl)
    S["ENVELOPE"] = env; S["_BL"] = BL
    duct_o = g.duct_outer()[sub]; rdin = (duct_o-g.pk["t_duct"])
    xf = g.xf; m = X <= xf
    S["DUCT_WALL"] = rev(X[m], duct_o[m], r_in=rdin[m])
    # tank bladder annulus
    tm = (X >= 0.30) & (X <= g.tank_end())
    S["TANK"] = rev(X[tm], (g.oml[sub]-g.pk["t_tank_out"])[tm], r_in=(duct_o+g.pk["t_tank_in"])[tm])
    # engine casing: constant r to xt, taper to flange radius 69.5 mm at xe
    xc = np.array([xf, g.xt, g.xe]); rc = np.array([g.r_cas, g.r_cas, 0.0695])
    xcc = np.linspace(xf, g.xe, 30); S["ENGINE"] = rev(xcc, np.interp(xcc, xc, rc))
    # ABM-1 blanketed outer
    xr, rr = abm_req(); shift = g.xe-g.pk["abm_flange"]
    xa = xr+shift; keep = xa <= g.L
    S["ABM1"] = rev(np.append(xa[keep], g.L), np.append(rr[keep], rr[-1]))
    # avionics boards: 150 deg dorsal sector x 0.20-0.50, 7 mm tall on the duct
    xb = np.linspace(0.2, 0.5, 12); rb0 = np.interp(xb, x, g.duct_outer())+0.0005
    # boards in two lateral sectors of 75 deg centred on +-y so the dorsal spine is free (layout L puts the cells dorsal): revolve angle runs from +y toward +z
    S["BOARDS"] = rev(xb, rb0+0.007, r_in=rb0, angle=75.0, rot=-37.5).union(rev(xb, rb0+0.007, r_in=rb0, angle=75.0, rot=180-37.5))
    # cells: ten 21700 cylinders along x, tilted with the duct, centre at duct_outer + 0.5 + 1.0 + holder
    cells = None
    xcells = [0.20+0.07*i+0.035 for i in range(6)]+[0.74+0.07*i+0.035 for i in range(4)]   # 6 cells x 0.20-0.62, 4 cells x 0.74-1.02 (canard servo section 0.62-0.72)
    for xc0 in xcells:
        sl = float(np.interp(xc0, x, np.gradient(g.duct_outer(), x)))
        zc = float(np.interp(xc0, x, g.duct_outer()))+0.0005+0.001+0.00108
        # cell + 1 mm holder as cylinder r 11.8 mm, length 0.07
        cyl = cq.Workplane("YZ").circle(0.0118).extrude(0.07).translate((xc0-0.035, 0, 0)).rotate((xc0, 0, 0), (xc0, 1, 0), -math.degrees(math.atan(sl))).translate((0, 0, zc+0.0108-0.0010))
        cells = cyl if cells is None else cells.union(cyl)
    S["CELLS"] = cells
    # canard servos 2 x HV70 (ASSUMED 20 x 40 x 38 mm) side by side dorsal-lateral at x 0.62-0.72
    z_s = float(np.interp(0.67, x, g.duct_outer()))+0.0005+0.001+0.010
    S["CANARD_SERVOS"] = cq.Workplane("XY").box(0.040, 0.020, 0.020, centered=(True, True, True)).translate((0.67, 0.011, z_s)).union(cq.Workplane("XY").box(0.040, 0.020, 0.020).translate((0.67, -0.011, z_s)))
    # nose wheel stowed flat at x 0.68
    zw = -(float(np.interp(0.68, x, g.duct_outer()))+0.0005+0.003+0.0125)
    S["NOSE_WHEEL"] = cq.Workplane("XY").circle(0.025).extrude(0.025).translate((0.68, 0, zw-0.0125))
    # main wheels stowed (G0 file, moved 0.07 forward): 82.5 mm x 27 mm, axis vertical
    w1 = None
    for sgn in (1, -1):
        c = cq.Workplane("XY").circle(0.04125).extrude(0.027).translate((1.4+sh, sgn*0.14, -0.045-0.0135))
        w1 = c if w1 is None else w1.union(c)
    S["MAIN_WHEELS"] = w1
    # chute
    if chute == "old":
        zc = float(np.interp(2.175, x, g.oml))+0.0375-0.005
        S["CHUTE"] = cq.Workplane("YZ").circle(0.0375).extrude(0.25).translate((2.05, 0, zc))
    else:   # option A: 45 mm x 0.20 m pack on the dorsal spine x 0.98-1.18 (replaces the FPV pod there), sits on the skin
        zc = float(np.interp(1.14, x, g.oml))+0.0225-0.004
        S["CHUTE"] = cq.Workplane("YZ").circle(0.0225).extrude(0.20).translate((1.04, 0, zc))
    # elevon servos X10 30 x 10 x 33.5 at y 0.14, 30 % chord
    ys = []
    sv = None
    from .area import SURF
    w = SURF["wing"]
    for sgn in (1, -1):
        y = 0.14; c = w["root_chord_m"]+(w["tip_chord_m"]-w["root_chord_m"])*y/w["semi_m"]; xle = w["x_le_root_m"]+(w["x_le_tip_m"]-w["x_le_root_m"])*y/w["semi_m"]
        b = cq.Workplane("XY").box(0.030, 0.0335, 0.010).translate((xle+0.30*c, sgn*y, 0))
        sv = b if sv is None else sv.union(b)
    S["ELEVON_SERVOS"] = sv
    return g, S

def run(cfg="fit", chute="old"):
    t0 = time.time(); g, S = build(cfg, chute); BL = S.pop("_BL"); res = dict(cfg=cfg, chute=chute, solids={k: vol(v)*1e6 for k, v in S.items()}, protrusions={}, overlaps=[])
    env = S["ENVELOPE"]
    def outside_vol(v):
        """volume of v outside (envelope U blisters), by intersections only (Shape.cut silently returned the input in this OCC build)"""
        v0 = vol(v); vin = vol(v.intersect(env)); extra = 0.0
        for b in BL:
            vb = v.intersect(b)
            if vol(vb) > 1e-12: extra += vol(vb)-vol(vb.intersect(env))
        return v0-vin-extra
    for k, v in S.items():
        if k in ("ENVELOPE", "ENGINE", "ABM1", "DUCT_WALL", "TANK", "ELEVON_SERVOS"): continue
        try: res["protrusions"][k] = outside_vol(v)*1e6
        except Exception as e: res["protrusions"][k] = -1
    # ENGINE and ABM1 must also be inside the envelope
    for k in ("ENGINE", "ABM1", "TANK", "DUCT_WALL"):
        res["protrusions"][k] = outside_vol(S[k])*1e6
    names = [k for k in S if k != "ENVELOPE"]
    for a, b in itertools.combinations(names, 2):
        if {a, b} <= {"DUCT_WALL", "TANK"}: continue
        v = inter(S[a], S[b])*1e6
        if abs(v) > 0.3: res["overlaps"].append(dict(a=a, b=b, cm3=v))
    res["runtime_s"] = time.time()-t0
    for k, v in S.items():
        try: cq.exporters.export(v, os.path.join(OUT, "step", f"G2_{cfg}_{k}.step"))
        except Exception: pass
    json.dump(res, open(os.path.join(OUT, f"interference_{cfg}_{chute}.json"), "w"), indent=1)
    return res

if __name__ == "__main__":
    cfg = sys.argv[1] if len(sys.argv) > 1 else "fit"; ch = sys.argv[2] if len(sys.argv) > 2 else "old"
    r = run(cfg, ch); print(json.dumps(r, indent=1))
