"""Landing gear, avionics/servo envelopes, wing root frames, recovery pack. Gear geometry from master components.gear (gear thread, positions NOT re-derived for the E.6 layout);
avionics/servo boxes use the bill-of-mass dimensions and are ENVELOPE status: no thread has defined a packaging layout for them."""
import numpy as np, cadquery as cq
from .geo import Part, band, ring_L, mirror_y
from .p_fuselage import zone_skin

def tube(p0, p1, d):
    p0 = np.array(p0, float); p1 = np.array(p1, float); v = p1-p0; L = np.linalg.norm(v)
    return cq.Workplane(cq.Plane(origin=tuple(p0), xDir=(1, 0, 0) if abs(v[0]) < 0.9*L else (0, 1, 0), normal=tuple(v/L))).circle(d/2).extrude(L)

def wheel(x, y, z, r, w):
    return cq.Workplane("XZ", origin=(x, y+w/2, z)).circle(r).extrude(w)      # axle along y

def _gear_f():
    import json, os
    from .ctx import ROOT
    return json.load(open(os.path.join(ROOT, "gear_f/out/geom_f.json")))["chosen"]

def blister(c, cx, cy, cz, dx, dy, dz, t=0.0006):
    oml = band(cx-dx, cx+dx, lambda x: 0.0, lambda x: c.r_oml(x))
    o = cq.Workplane("XY").box(dx, dy, dz).translate((cx, cy, cz)).cut(oml)
    i = cq.Workplane("XY").box(dx-2*t, dy-2*t, dz-2*t).translate((cx, cy, cz)).cut(oml)
    return o.cut(i)

def gear(c):
    """Rev F retractable gear (gear_f, PR #81, concept H): nose x 0.30 m retracting forward, mains x 2.08 m in external blisters on the wing-root frames, H 0.26 m."""
    import json, os
    from .ctx import ROOT
    st = json.load(open(os.path.join(ROOT, "cadasm", "stations.json"))); g = _gear_f(); P = []; A = P.append
    xm = st["xm_override"] if st["xm_override"] else c.m["cg"]["x_dash_m"]+st["xm_offset_from_cg"]
    xn, H, ym = g["xn"], g["H"], g["ym"]
    src = "gear_f/out/geom_f.json 'chosen' (PR #81): xn %.2f, H %.2f, ym %.2f; main x %.3f = dash CG %.3f + %.3f (cadasm/stations.json, parametric); sizes from concept H" % (xn, H, ym, xm, c.m["cg"]["x_dash_m"], xm-c.m["cg"]["x_dash_m"])
    rw, ww = 0.04125, 0.030; rn, wn = 0.025, 0.020
    zax = -(H-rw); yroot = 0.15
    for i, sg in enumerate((1, -1)):
        s_ = "R" if sg > 0 else "L"
        A(Part("GER-%d01" % (i+1), "Main leg %s (CFRP tube 15 mm OD x 2 mm)" % s_, "GER", tube((xm, sg*yroot, -0.083), (xm, sg*ym, zax), 0.015), "CFRP", status="DERIVED", source=src+"; tube size from concept H", layup="COTS CFRP tube 15 x 2 mm cut to length + end fittings", tol="length +/-0.5 mm", bom="G01"))
        A(Part("GER-%d02" % (i+1), "Main brake wheel %s (82.5 mm)" % s_, "GER", wheel(xm, sg*(ym+ww/2+0.001), zax, rw, ww), "VENDOR", mass_kg=0.14, status="ENVELOPE", source=src+"; wheel+tire+magnetic brake envelope", layup="vendor", tol="-", bom="G03,G04"))
        A(Part("GER-40%d" % (i+1), "Main retract unit %s (JP Hobby ER-150, envelope)" % s_, "GER", cq.Workplane("XY").box(0.075, 0.040, 0.045).translate((xm, sg*yroot, -0.06)), "VENDOR", mass_kg=0.144, status="ENVELOPE", source="gear_f concept H: JPH-ER-150 144 g; box size ASSUMED (no drawing in sources)", layup="vendor", tol="-", bom="G05"))
        A(Part("GER-50%d" % (i+1), "Main gear blister %s (CFRP, 0.30 x 0.10 x 0.09 m)" % s_, "GER", blister(c, xm, sg*(0.12+0.05), -0.07, 0.30, 0.10, 0.09), "CFRP", mass_kg=0.5*0.132, status="ENVELOPE", source="gear_f: external blister on the wing-root frames, shape not published; box chosen here", layup="CFRP 0.6 mm hand layup", tol="-", bom="G06"))
    A(Part("GER-301", "Nose leg (CFRP tube 10 mm, forward-retracting)", "GER", tube((xn, 0, -0.11), (xn, 0, -(H-2*rn)), 0.010), "CFRP", status="DERIVED", source=src, layup="CFRP tube + custom fork", tol="-", bom="G07"))
    A(Part("GER-302", "Nose wheel (50 mm)", "GER", wheel(xn, 0, -(H-rn), rn, wn), "VENDOR", mass_kg=0.05, status="ENVELOPE", source=src, layup="vendor", tol="-", bom="G07"))
    A(Part("GER-403", "Nose retract unit (JP Hobby ER-150, envelope)", "GER", cq.Workplane("XY").box(0.075, 0.040, 0.045).translate((xn, 0, -0.085)), "VENDOR", mass_kg=0.144, status="ENVELOPE", source="gear_f concept H; box size ASSUMED", layup="vendor", tol="-", bom="G08"))
    A(Part("GER-503", "Nose gear bay fairing (x %.2f-%.2f m)" % (g["bay_lo"], g["bay_hi"]), "GER", blister(c, 0.5*(g["bay_lo"]+g["bay_hi"]), 0, -(c.r_oml(xn)+0.0), g["bay_hi"]-g["bay_lo"], 0.045, 0.075), "CFRP", mass_kg=0.04, status="ENVELOPE", source="gear_f bay 0.04-0.34 m; blister shape not published (CFD needed)", layup="CFRP 0.6 mm", tol="-", bom="G09"))
    return P

def wing_root_frames(c):
    P = []; w = c.w; zt = zone_skin(c, "Z4")[0]
    for i, xi in enumerate((w["xi_f"], w["xi_r"])):
        x = c.wing_xle(0.0)+xi*c.wing_c(0.0); gap = c.r_oml(x)-zt-c.r_env(x)
        free = gap-0.0041-0.0003; tf_ = max(min(0.003, free-0.0002), 0.0005); h = tf_
        P.append(Part("WNG-30%d" % (i+1), "Wing root frame %d at x=%.3f m (CFRP, 3 mm)" % (i+1, x), "WNG", ring_L(x, c.r_oml(x)-zt, 0.02, h, tf_), "CFRP", status="DERIVED",
                      source="wing thread: root frames 0.22 kg in the bill (S33); FLANGE-ONLY doubler: the engine-bay annulus leaves only 2-3 mm between the 4 mm blanket and the skin, so a 3 mm frame does not fit; structural adequacy not checked. Wing carry-through bolts/lugs: joints PR #41 geometry not in base", layup="12-ply QI flange + web", tol="+/-0.2 mm", bom="S33"))
    return P

def avionics(c, bom_rows=None):
    """Rev F avionics (avionics_f, PR #78): ventral pod x 0.40-0.92 m 70 mm wide (FC stack 24 mm proud x 0.40-0.62, packs 12 mm proud x 0.62-0.92), canard servos in side pods x 0.70-0.82.
    Item sizes are envelopes (COTS data not all in sources); a box that does not fit its pod+annulus depth is reported by the fit check, not shrunk."""
    import json, os
    from .ctx import ROOT
    pk = json.load(open(os.path.join(ROOT, "avionics_f/out/packaging.json")))["pod"]
    x0, x1, wpod = pk["x0"], pk["x1"], pk["width_mm"]*1e-3; hfc, hpk = pk["h_fc_mm"]*1e-3, pk["h_pack_mm"]*1e-3
    P = []; A = P.append; t = 0.0015
    # pod fairing: shell offset h proud of the OML, belly sector |y| < w/2, x-range per step
    xs = [x0, x0+0.22, x1]; hs = [hfc, hpk]
    for k in range(2):
        xa, xb = xs[k], xs[k+1]; h_ = hs[k]
        sec = lambda w: cq.Workplane("XY").box(xb-xa, w, 0.5).translate((0.5*(xa+xb), 0, -0.25))
        outer = band(xa, xb, lambda x: c.r_oml(x), lambda x: c.r_oml(x)+h_).intersect(sec(wpod))
        inner = band(xa+t, xb-t, lambda x: c.r_oml(x), lambda x: c.r_oml(x)+h_-t).intersect(sec(wpod-2*t))
        A(Part("AVN-POD%d" % (k+1), "Ventral avionics pod %s (CFRP fairing, %.0f mm proud)" % ("fore" if k == 0 else "aft", h_*1e3), "AVN", outer.cut(inner), "CFRP", status="DERIVED",
               source="avionics_f/PACKAGING.md: pod x 0.40-0.92 m, 70 mm wide; 1.5 mm CFRP wall and the 0.22 m split between stepped heights chosen here", layup="CFRP 1.5 mm, bonded to belly skin around the avionics hatch", tol="+/-0.5 mm", bom="Y-pod"))
    def item(pid, nm, x, dx, dy, dz, kg, src, y=0.0, zfloor_h=None):
        h = hfc if x < x0+0.22 else hpk
        zf = -(c.r_oml(x-dx/2)+h)+t          # pod floor inner face at the forward (shallower) end of the box
        bx = cq.Workplane("XY").box(dx, dy, dz).translate((x, y, zf+dz/2))
        A(Part(pid, nm, "AVN", bx, "VENDOR", mass_kg=kg, status="ENVELOPE", source=src, layup="COTS item on pod floor", tol="-", bom=pid))
    S = "avionics_f/PARTS.md + out/packaging.json; box size ASSUMED"
    item("AVN-FC", "Flight controller CubePilot Cube Orange+ Mini + carrier", 0.52, 0.090, 0.050, 0.024, 0.06+0.02, S)
    item("AVN-PKA", "Avionics pack A: 3 x Samsung INR18650-35E", 0.66, 0.068, 0.058, 0.020, 0.3, S)
    item("AVN-PKB", "Avionics pack B: 3 x Samsung INR18650-35E", 0.75, 0.068, 0.058, 0.020, 0.3, S)
    item("AVN-PDB", "Power distribution board", 0.83, 0.050, 0.040, 0.008, 0.035, S)
    item("AVN-ADN", "Air-data node (2x MS5803-14BA)", 0.872, 0.030, 0.025, 0.008, 0.012, S)
    item("AVN-FTS", "Flight-termination board", 0.907, 0.030, 0.030, 0.008, 0.025, S)
    item("AVN-GNA", "GNSS Matek SAM-M10Q-5883 A", 0.45, 0.025, 0.025, 0.008, 0.0075, S, y=0.025)
    item("AVN-RX", "ELRS receivers (3)", 0.47, 0.030, 0.015, 0.006, 0.012, S, y=-0.025)
    # canard servo side pods below the canard root
    xp = c.cn["x_le_root_m"]+json.load(open(os.path.join(ROOT, "cadasm", "stations.json")))["canard_pivot_frac_root_chord"]*c.cn["root_chord_m"]
    for sg in (1, -1):
        y_in = c.r_oml(xp)
        bx = cq.Workplane("XY").box(0.12, 0.04, 0.045).translate((xp, sg*(y_in+0.02), -0.04)).cut(band(0.5, 1.0, lambda x: 0.0, lambda x: c.r_oml(x)))
        A(Part("AVN-SVC%s" % ("R" if sg > 0 else "L"), "Canard servo %s side pod: 9imod BLS-HV70KG-180 (envelope 40 x 20 x 40 mm)" % ("R" if sg > 0 else "L"), "AVN", bx, "VENDOR", mass_kg=0.083+0.03, status="ENVELOPE",
               source="avionics_f PACKAGING: one HV70 per canard panel in side pods x 0.70-0.82 m; pod and servo size chosen here (ASSUMED 120 x 40 x 45 mm pod)", layup="COTS servo + custom CFRP pod", tol="-", bom="SV-C"))
    # wing servos: inboard HV70 and outboard DA15 per side, aft of the pivot spar inside the wing envelope
    for sg in (1, -1):
        for nm, pidk, y, dims, kg in (("Elevon inboard actuator 9imod BLS-HV70KG-180", "SVI", 0.17, (0.040, 0.020, 0.040), 0.083), ("Elevon outboard actuator Volz DA 15-N-12-BLDC-250", "SVO", 0.26, (0.027, 0.013, 0.027), 0.03)):
            xs_ = c.wing_xle(y)+0.50*c.wing_c(y)
            bx = cq.Workplane("XY").box(*dims).translate((xs_, sg*y, 0.0))
            A(Part("AVN-%s%s" % (pidk, "R" if sg > 0 else "L"), "%s %s (envelope)" % (nm, "R" if sg > 0 else "L"), "AVN", bx, "VENDOR", mass_kg=kg, status="ENVELOPE", source="avionics_f PARTS (HV70 83 g, DA 15 30 g); body size ASSUMED, position chosen here at mid-chord", layup="COTS", tol="-", bom=pidk))
    # blow-in doors (4), flush in the cowl
    d = c.m["inlet"]["doors"]
    for k, a in enumerate(d["angles_deg"]):
        ang = np.radians(a); xh = d["x_hinge_m"]
        fl = cq.Workplane("XY").box(d["length_m"], d["width_m"], 0.0008).translate((xh+d["length_m"]/2, 0, d["radial_pos_m"]+0.0004)).rotate((0, 0, 0), (1, 0, 0), a)
        A(Part("INL-20%d" % (k+1), "Blow-in door %d at %d deg (spring flap)" % (k+1, a), "INL", fl, "AL7075", mass_kg=d["mass_total_kg"]/4, status="DERIVED", source="inlet thread PR #27 params_doors.json: 30 x 12 mm, hinge x=0.08 m, r=0.052 m, forward hinge, spring-closed", layup="0.8 mm Al flap + spring", tol="seat gap 0.1 mm", bom="Y91"))
    return P
