"""Rev G.0 specific parts: reheat module, main-gear fairings, nose gear in the swell, avionics inside the swell, FPV blister, fit table.
Sources: customengine/p550 (REPORT_P550_PRELIM.md, REPORT_P550_G0.md, decks/p550_mass_cg.json), gear_f/gear_fairings_G0.json, avionics_f/G0_package_dims.json (option B'). Dimensions marked ASSUMED are chosen here."""
import json, os, numpy as np, cadquery as cq
from .geo import Part, band, rev
from .ctx import ROOT

BURNER_L = float(os.environ.get("G0_BURNER_L", "0.5"))     # 0.5 m (M5, light) or 0.7 m (M6 fallback)
LINER_T = float(os.environ.get("G0_LINER_T", "0.0005"))    # 0.5 mm film-cooled (M5/M6), 0.8 mm for M0/M7
R_DUCT = 0.04845                                            # duct gas radius: 96.9 mm bore, p550_mass_cg.json reheat_module_geometry
T_TRANS, T_NOZ = 0.03, 0.03                                 # transition diffuser and nozzle petal lengths, ASSUMED
R_THR_DRY, R_THR_WET = 0.07253/2, 0.09149/2

def reheat(c):
    """ABM-1 (customengine/abm, REPORT_ABM.md, out/geometry.json, 2026-12-22 08:40Z): 127 mm liner, diffuser 0.20 m, burner 0.40 m, one-shot nozzle 0.12 m, total 0.72 m from the engine exit cone;
    one 18 mm V-gutter, 6 spray bars, 0.5 mm IN625 heat-sink liner, 6 mm blanket (12 mm planned). Replaces the 0.5/0.7 m ducts. Engine flange geometry unknown: starts at the engine exit plane x_exit."""
    P = []; A = P.append; xe = c.x_exit; L = c.L; g = json.load(open(os.path.join(ROOT, "cadasm", "inputs", "abm1_geometry.json")))
    R = g["D"]/2e3; tl = g["t_liner"]*1e-3; Ld, Lb, Ln = g["L_diff"]*1e-3, g["L_burn"]*1e-3, g["L_noz"]*1e-3; rj = g["D_eng"]/2e3
    x0 = xe; x1 = x0+Ld; x2 = x1+Lb; x3 = x2+Ln; rd, rw = g["D8_dry"]/2e3, g["D8_wet"]/2e3
    src = "customengine/abm out/geometry.json + REPORT_ABM.md sec 1.2-1.4 (ABM-1); axial placement from the engine exit plane ASSUMED (flange geometry not available)"
    cone = lambda xa, xb, ra, rb: (lambda x: ra+(rb-ra)*(x-xa)/(xb-xa))
    f1 = cone(x0, x1, rj, R)
    A(Part("RHT-101", "ABM-1 diffuser (IN625 0.5 mm, 72.5 to 127 mm over 200 mm)", "PRP", band(x0, x1, lambda x: f1(x)-tl, f1), "IN625", status="DEFINED", source=src, layup="IN625 0.5 mm rolled cone, TIG with argon purge, one seam", tol="+/-0.3 mm", bom="P08"))
    A(Part("RHT-102", "ABM-1 burner liner (IN625 0.5 mm, ID 127 mm, 400 mm)", "PRP", band(x1, x2, lambda x: R, lambda x: R+tl), "IN625", status="DEFINED", source=src, layup="IN625 0.5 mm rolled, one longitudinal TIG seam", tol="ID +/-0.3 mm, roundness 0.5 mm", bom="P08"))
    f3 = cone(x2, x3, R, rd)
    A(Part("RHT-131", "ABM-1 dash nozzle petal ring (8 petals, IN625 0.5 mm, dry throat 72.5 mm; wet 91.5 mm)", "PRP", band(x2, x3, lambda x: f3(x)-tl, f3), "IN625", status="DEFINED", source=src+"; one-shot latch", layup="8 laser-cut IN625 petals, folded and welded to a ring (OUTSOURCE cutting)", tol="-", bom="P08"))
    A(Part("RHT-132", "Nozzle latch servo (9 g class, envelope)", "PRP", cq.Workplane("XY").box(0.023, 0.012, 0.024).translate((x2+0.01, 0.0, R+0.02)), "VENDOR", mass_kg=0.03, status="ENVELOPE", source="REPORT_ABM sec 1.3: 9 g servo (COTS)", layup="COTS", tol="-", bom="P08"))
    # gutter: V-ring, centreline dia 67.2, width 18, depth 14, 1 mm sheet; 3 struts 4 mm wide
    xg = x1+0.06; rc = g["gutter_ring_dia"]/2e3; hw = g["gutter_w"]/2e3; dp = g["gutter_depth"]*1e-3
    ring = rev([(xg-dp, rc), (xg, rc-hw), (xg, rc-hw+0.001), (xg-dp+0.001, rc), (xg, rc+hw-0.001), (xg, rc+hw), (xg-dp, rc)]) if False else \
        band(xg-dp, xg, lambda x: rc-hw*(1-(xg-x)/dp)*1.0-0.0005, lambda x: rc-hw*(1-(xg-x)/dp)*1.0+0.0005).union(band(xg-dp, xg, lambda x: rc+hw*(1-(xg-x)/dp)-0.0005, lambda x: rc+hw*(1-(xg-x)/dp)+0.0005))
    A(Part("RHT-111", "ABM-1 V-gutter ring (310 SS 1.0 mm sheet, width 18, depth 14, centreline dia 67.2)", "PRP", ring, "STEEL", status="DEFINED", source=src+"; V cross-section drawn as two 1 mm walls", layup="310 SS 1.0 mm, OUTSOURCE laser flat pattern, fold and weld", tol="-", bom="P08"))
    st = None
    for k in range(3):
        sb = cq.Workplane("XY").box(dp, 0.004, R-rc-hw+0.0005).translate((xg-dp/2, 0, 0.5*(R+rc+hw)+0.0)).rotate((0, 0, 0), (1, 0, 0), 120*k)
        st = sb if st is None else st.union(sb)
    A(Part("RHT-112", "ABM-1 gutter support struts x3 (310 SS 4 mm wide)", "PRP", st, "STEEL", status="DEFINED", source=src, layup="310 SS strip, spot- or TIG-welded to the liner", tol="-", bom="P08"))
    xb = xg-0.026-0.0
    bars = None
    for k in range(6):
        b = cq.Workplane("XY").cylinder(R-0.003, 0.0032, direct=(0, 0, 1)).translate((xb, 0, (R-0.003)/2)) if False else cq.Workplane("XY").add(cq.Solid.makeCylinder(0.0016, g["fuel_r_max"]*1e-3, cq.Vector(xb, 0, 0), cq.Vector(0, 0, 1))).rotate((0, 0, 0), (1, 0, 0), 60*k)
        bars = b if bars is None else bars.union(b)
    A(Part("RHT-121", "ABM-1 spray bars x6 (316 SS tube 3.2 x 0.5 mm, 5 x 0.20 mm orifices each)", "PRP", bars, "STEEL", mass_kg=0.14, status="DEFINED", source=src+"; mass 0.14 kg with manifold and fittings (REPORT_ABM 1.4)", layup="316 SS tube, brazed, orifices laser-drilled or jewel orifices brazed in", tol="orifice 0.20 mm", bom="P08"))
    bl = g["blanket_t"]*1e-3
    A(Part("RHT-141", "ABM-1 blanket 6 mm (12 mm planned) around the burner", "PRP", band(x1, x2, lambda x: R+tl, lambda x: R+tl+bl), "BLANKET", status="DEFINED", source=src+"; thermal isolation sec 1.5 plans 12 mm", layup="ceramic fibre blanket + 0.2 mm Ti foil", tol="-", bom="T91"))
    A(Part("RHT-142", "V-band clamps x2 (COTS stainless exhaust class, envelope)", "PRP", band(x0+0.005, x0+0.02, lambda x: rj+0.003, lambda x: rj+0.012)+band(x1-0.01, x1+0.005, lambda x: R, lambda x: R+0.008) if False else band(x0+0.005, x0+0.02, lambda x: rj+0.0005, lambda x: rj+0.012), "STEEL", mass_kg=0.12, status="ENVELOPE", source="REPORT_ABM: V-band at engine flange; flange geometry NOT available, envelope only", layup="COTS", tol="-", bom="P08"))
    rows = []
    need = lambda x: R+tl+g["gap_to_skin"]*1e-3+0.0004     # liner OD + 15 mm to skin (blanket, shield, clearance) + skin
    for x in np.arange(x0, x3+1e-9, 0.04):
        rn = (f1(x) if x < x1 else (R if x < x2 else f3(x)))+tl+g["gap_to_skin"]*1e-3+0.0004
        rows.append(dict(x=round(float(x), 3), r_oml_mm=c.r_oml(min(x, L))*1e3, r_needed_mm=rn*1e3, margin_mm=(c.r_oml(min(x, L))-rn)*1e3))
    c.g0_fit = dict(module="ABM-1", x_start=x0, x_diffuser_end=x1, x_burner_end=x2, x_nozzle_end=x3, fuselage_end=L, overrun_m=x3-L, rows=rows,
                    liner_pierces_oml_from_x=next((r["x"] for r in rows if r["r_oml_mm"] < (R+tl)*1e3), None),
                    tail_radius_needed_mm=need(0)*1e3, env_r_at_nozzle_end_mm=c.r_env(min(x3, L))*1e3)
    return P

def _swept(xs, secs):
    """Ruled loft through polyline wires at the x stations: secs[i] = list of (y, z)."""
    wires = [cq.Wire.makePolygon([cq.Vector(x, y, z) for y, z in s], close=True) for x, s in zip(xs, secs)]
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True))

def _se(wd, dp, zc, n=28, e=2.5):
    t = np.linspace(0, 2*np.pi, n, endpoint=False); ct, st = np.cos(t), np.sin(t)
    return [(0.5*wd*np.sign(a)*abs(a)**(2/e), zc+0.5*dp*np.sign(b)*abs(b)**(2/e)) for a, b in zip(ct, st)]

def main_fairings(c):
    f = json.load(open("/mnt/project-files/gear_f/gear_fairings_G0.json")) if os.path.exists("/mnt/project-files/gear_f/gear_fairings_G0.json") else json.load(open(os.path.join(ROOT, "cadasm", "inputs", "gear_fairings_G0.json")))
    m = f["main_fairing_each_side"]; P = []
    x0, x1, x2, x3 = m["x_start"], m["x_plateau_start"], m["x_plateau_end"], m["x_end"]
    xs = list(np.linspace(x0, x1, 8))+list(np.linspace(x2, x3, 8))
    def s(x):
        if x <= x1: u = (x-x0)/(x1-x0)
        elif x >= x2: u = (x3-x)/(x3-x2)
        else: return 1.0
        return max(0.02, np.sin(0.5*np.pi*u)**1.5)          # ogive-like ramp, tangent to the body at the ends (ASSUMED shape)
    for i, sg in enumerate((1, -1)):
        secs = [[(sg*(m["y_center"]+yy), zz) for yy, zz in _se(m["width"]*s(x), m["depth_below_body_surface"]*s(x), m["z_bottom"]+0.5*m["depth_below_body_surface"])] for x in xs]
        outer = _swept(xs, secs)
        body = band(x0-0.01, x3+0.01, lambda x: 0.0, lambda x: c.r_oml(x))
        o = outer.cut(body)
        secs_i = [[(sg*(m["y_center"]+yy), zz) for yy, zz in _se(max(m["width"]*s(x)-0.0012, 0.001), max(m["depth_below_body_surface"]*s(x)-0.0012, 0.001), m["z_bottom"]+0.5*m["depth_below_body_surface"])] for x in xs]
        inn = _swept(xs, secs_i).cut(body)
        P.append(Part("GER-5%02d" % (i+1), "Main gear fairing %s (ogive ramps 5:1, %.0f mm long, super-ellipse 2.5)" % ("R" if sg > 0 else "L", m["length"]*1e3), "GER", o.cut(inn), "CFRP", status="DEFINED",
                      source="gear_f/gear_fairings_G0.json (x %.3f-%.3f m, width %.0f, depth %.0f mm at y %.2f m); shell 0.6 mm; ramp profile sin^1.5 chosen here; leg-mounted door not modelled" % (x0, x3, m["width"]*1e3, m["depth_below_body_surface"]*1e3, m["y_center"]),
                      layup="CFRP 0.6 mm wet layup in a 3D-printed mould, bonded to the body flank", tol="+/-0.5 mm", bom="G06"))
    return P

def _tube(p0, p1, d):
    p0 = np.array(p0, float); p1 = np.array(p1, float); v = p1-p0; L = np.linalg.norm(v)
    return cq.Workplane(cq.Plane(origin=tuple(p0), xDir=(0, 1, 0), normal=tuple(v/L))).circle(d/2).extrude(L)

def nose_gear(c):
    """Option N2: leg pivot x 0.45 folds aft into the swell; 50 x 25 mm wheel stowed flat at x 0.68; 55 x 280 mm belly door."""
    P = []; A = P.append; g = json.load(open(os.path.join(ROOT, "cadasm", "inputs", "gear_fairings_G0.json")))["nose_gear_recommended"]
    xp = g["x_deployed_wheel"]; zp = -0.075; ax = -0.305-(0.06 if c.isG2 else 0.0); src = "gear_f/gear_fairings_G0.json nose option N2"
    A(Part("GER-301", "Nose strut (CFRP tube 10 mm OD, pivot x %.2f m)" % xp, "GER", _tube((xp, 0, zp), (xp, 0, ax), 0.010), "CFRP", status="DERIVED", source=src, layup="CFRP tube + custom fork", tol="-", bom="G07"))
    A(Part("GER-302", "Nose wheel (50 x 25 mm)", "GER", cq.Workplane("XZ", origin=(xp, 0.0125, ax)).circle(0.025).extrude(0.025), "VENDOR", mass_kg=0.05, status="ENVELOPE", source=src, layup="vendor", tol="-", bom="G07"))
    A(Part("GER-403", "Nose retract unit (JP Hobby ER-150, envelope)", "GER", cq.Workplane("XY").box(0.07, 0.03, 0.03).translate((xp+0.09, 0, zp+0.005)), "VENDOR", mass_kg=0.15, status="ENVELOPE", source="ER-150 size ASSUMED (no drawing in sources)", layup="vendor", tol="-", bom="G08"))
    d = c.swell["door"]; xm = 0.5*(d["x0"]+d["x1"]); r = c.r_oml(xm)
    dr = cq.Workplane("XY").box(d["x1"]-d["x0"]-0.002, d["w"]-0.002, 0.0015).translate((xm, 0, -(r-0.0008)))
    A(Part("GER-504", "Nose gear belly door (CFRP 1.5 mm, %.0f x %.0f mm, leg-driven)" % ((d["x1"]-d["x0"])*1e3, d["w"]*1e3), "GER", dr, "CFRP", status="DERIVED", source=src+"; flat plate in the CAD, to be moulded to the swell curve", layup="12 plies QI", tol="gap 1 mm, flush +/-0.3", bom="G09"))
    return P

def _box_az(c, pid, nm, x, az_deg, dx, dt, dr, kg, src, hdr=0.002):
    """COTS envelope in the swell annulus: dx along axis, dt tangential, dr radial; inner face on the duct radius + clearance; az 0 = dorsal, positive towards +y."""
    ri = c.r_env(x)+0.0003+0.0005+hdr
    bx = cq.Workplane("XY").box(dx, dt, dr).translate((x, 0, ri+dr/2)).rotate((0, 0, 0), (1, 0, 0), -az_deg)
    corner = np.hypot(ri+dr, dt/2); lim = c.r_oml(x-dx/2)-0.0005
    corner2 = np.hypot(ri+dr, dt/2); lim2 = min(c.r_oml(x-dx/2), c.r_oml(x+dx/2))-0.0005
    return Part(pid, nm, "AVN", bx, "VENDOR", mass_kg=kg, status="ENVELOPE", source=src, layup="COTS item in swell annulus", tol="-", bom=pid), (corner2, lim2)

def avionics_swell(c):
    P = []; A = P.append; fit = []; S = "avionics_f/G0_package_dims.json option B' (+30 mm swell); item sizes ASSUMED (PARTS.md); azimuth placement chosen here"
    spec = [("AVN-FC", "Flight controller CubePilot Cube Orange+ Mini + carrier", 0.52, 0, 0.090, 0.050, 0.024, 0.08),
            ("AVN-PDB", "Power distribution board", 0.60, 0, 0.050, 0.040, 0.008, 0.035),
            ("AVN-ADN", "Air-data node (2x MS5803-14BA)", 0.47, 35, 0.030, 0.025, 0.008, 0.012),
            ("AVN-FTS", "Flight-termination board", 0.47, -35, 0.030, 0.025, 0.008, 0.025),
            ("AVN-GNA", "GNSS Matek SAM-M10Q-5883 A", 0.66, 20, 0.025, 0.025, 0.008, 0.0075),
            ("AVN-RX", "ELRS receivers (3)", 0.66, -20, 0.030, 0.015, 0.006, 0.012),
            ("AVN-PKA", "Avionics pack A: 3 x Molicel INR21700-P42A (3S1P)", 0.58, 75, 0.075, 0.068, 0.0235, 0.243),
            ("AVN-PKB", "Avionics pack B: 3 x Molicel INR21700-P42A (3S1P)", 0.58, -75, 0.075, 0.068, 0.0235, 0.243),
            ("AVN-PKE", "Engine pack 4S1P P28A 1x4 flat 88 x 72 x 22 mm (ASSUMED)", 0.70, 115, 0.088, 0.072, 0.022, 0.32),
            ("AVN-VTX", "Video unit DJI O4 Air Unit (32 g)", 0.90, 0, 0.040, 0.032, 0.015, 0.032)]
    for pid, nm, x, az, dx, dt, dr, kg in spec:
        p, (cr, lim) = _box_az(c, pid, nm, x, az, dx, dt, dr, kg, S)
        A(p); fit.append(dict(pid=pid, x=x, az=az, corner_r_mm=cr*1e3, oml_limit_mm=lim*1e3, margin_mm=(lim-cr)*1e3))
    c.g0_avfit = fit
    # FPV blister at x 1.10 dorsal (G0_package_dims fpv_camera): window 26 mm dia, 9 mm proud, 5:1 ramps
    fx = 1.10; r0 = c.r_oml(fx)
    secs = []
    zs = [0, 0.0025, 0.005, 0.0075, 0.009]
    sh = None
    for k in range(len(zs)-1):
        pass
    prof = cq.Workplane("XY")
    e0 = cq.Workplane("XY").workplane(offset=r0-0.001).ellipse(0.045, 0.020).workplane(offset=0.0035).ellipse(0.040, 0.0185).workplane(offset=0.0035).ellipse(0.028, 0.0140).workplane(offset=0.0030).ellipse(0.013, 0.013).loft(ruled=False)
    e0 = e0.translate((fx, 0, 0)).cut(band(fx-0.06, fx+0.06, lambda x: 0.0, lambda x: c.r_oml(x)))
    A(Part("AVN-FPVF", "Dorsal FPV blister (9 mm proud, 5:1 ramps, 26 mm window)", "AVN", e0, "CFRP", mass_kg=0.02, status="DERIVED", source="avionics_f/G0_package_dims.json fpv_camera: x 1.10 m, window 26 mm, proud 9 mm, ramp 45 mm; shell shape chosen here", layup="printed PA12 or CFRP shell + acrylic window", tol="-", bom="FPV"))
    A(Part("AVN-FPV", "FPV camera module (O4 class, 25 mm, depth 15 mm ASSUMED)", "AVN", cq.Workplane("XY").box(0.025, 0.025, 0.015).translate((fx, 0, r0+0.002)), "VENDOR", mass_kg=0.02, status="ENVELOPE", source="G0_package_dims.json fpv_camera", layup="COTS", tol="-", bom="FPV"))
    return P
