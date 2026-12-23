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

def _gin():
    import json, os
    from .ctx import ROOT
    return json.load(open(os.path.join(ROOT, "cadasm", "inputs", "gear_cad_input.json")))

def blister(c, cx, cy, cz, dx, dy, dz, t=0.0006):
    oml = band(cx-dx, cx+dx, lambda x: 0.0, lambda x: c.r_oml(x))
    o = cq.Workplane("XY").box(dx, dy, dz).translate((cx, cy, cz)).cut(oml)
    i = cq.Workplane("XY").box(dx-2*t, dy-2*t, dz-2*t).translate((cx, cy, cz)).cut(oml)
    return o.cut(i)

def gear(c):
    """Rev F.2 gear from cadasm/inputs/gear_cad_input.json (gear thread, PR #81 / project file gear_f/cad_input.json): ER-200 retracts, 90 mm stroke struts, blisters, chute canister and hardpoint.
    cadasm/stations.json may override the main-gear x (rotation fix still moving)."""
    import json, os
    from .ctx import ROOT
    st = json.load(open(os.path.join(ROOT, "cadasm", "stations.json"))); g = _gin(); m, n = g["main"], g["nose"]; P = []; A = P.append
    xm = st["xm_override"] if st["xm_override"] else m["x"]; src = "gear thread cad_input.json (H %.2f m, main x %.2f m, nose x %.2f m)" % (g["H"], xm, n["x"])
    rw, ww = m["wheel_d"]/2, m["wheel_w"]; rn = n["wheel_d"]/2; bay = m["bay"]
    for i, sg in enumerate((1, -1)):
        s_ = "R" if sg > 0 else "L"
        piv = (xm, sg*m["pivot_y"], m["pivot_z"]); axl = (xm, sg*m["y_axle"], m["axle_z"])
        A(Part("GER-%d01" % (i+1), "Main strut %s (90 mm oleo, extended %.0f mm, splay %.0f deg)" % (s_, m["strut_extended_len"]*1e3, m["splay_deg"]), "GER", tube(piv, axl, 0.016), "AL7075", mass_kg=0.09, status="DEFINED", source=src+"; 90 mm custom oleo strut (tube 16 mm OD envelope)", layup="Al/steel oleo, gas-oil damper", tol="stroke 90 mm +/-1", bom="G01,G02"))
        A(Part("GER-%d02" % (i+1), "Main brake wheel %s (82.5 mm)" % s_, "GER", wheel(xm, sg*(m["y_axle"]+ww/2+0.001), m["axle_z"], rw, ww), "VENDOR", mass_kg=0.14, status="ENVELOPE", source=src, layup="vendor", tol="-", bom="G03,G04"))
        A(Part("GER-40%d" % (i+1), "Main retract unit %s (JP Hobby ER-200, envelope)" % s_, "GER", cq.Workplane("XY").box(0.09, 0.045, 0.05).translate((xm, sg*(m["pivot_y"]+0.02), m["pivot_z"]+0.02)), "VENDOR", mass_kg=0.18, status="ENVELOPE", source="ER-200: 85 deg, folds inboard-forward; body size ASSUMED (no drawing in sources)", layup="vendor", tol="-", bom="G05"))
        A(Part("GER-50%d" % (i+1), "Main gear blister %s (CFRP, %.0f x %.0f x %.0f mm)" % (s_, bay["l"]*1e3, bay["w"]*1e3, bay["h"]*1e3), "GER", blister(c, bay["x_center"] if not st["xm_override"] else xm, sg*bay["y_center"], bay["z_bottom"]+bay["h"]/2, bay["l"], bay["w"], bay["h"]), "CFRP", mass_kg=0.066, status="DEFINED", source=src+"; bay box from gear thread", layup="CFRP 0.6 mm hand layup", tol="-", bom="G06"))
        A(Part("GER-60%d" % (i+1), "Main gear hardpoint doubler %s (1.5 mm CFRP, 50 x 80 mm)" % s_, "GER", cq.Workplane("XY").box(0.002, 0.05, 0.08).translate((xm-0.02, 0, 0)).translate((0, sg*0, 0)) if False else cq.Workplane("XY").box(0.05, 0.002, 0.08).translate((xm, sg*(c.r_oml(xm)-0.004), -0.05)), "CFRP", status="DERIVED", source=src+"; doubler 50 x 80 x 1.5 mm at the wing-root frame, bearing spacing 60 mm, 2 x M4 per bearing; position chosen here", layup="1.5 mm CFRP, bonded to root frame", tol="-", bom="G10"))
    if c.isG:
        from . import p_g0
        P = [q for q in P if not q.pid.startswith("GER-50")]
        if c.isG2:
            from . import p_g2
            return [q for q in P if not q.pid.startswith(("GER-1", "GER-2", "GER-40", "GER-60"))]+p_g2.main_gear_d3(c)+p_g0.nose_gear(c)+p_g2.chute_A(c, g)
        return P+p_g0.main_fairings(c)+p_g0.nose_gear(c)+_chute_G(c, g)
    A(Part("GER-301", "Nose strut (CFRP, %.0f mm)" % (n["strut_len"]*1e3), "GER", tube((n["x"], 0, -0.09), (n["x"], 0, n["axle_z"]), 0.010), "CFRP", status="DERIVED", source=src, layup="CFRP tube + custom fork", tol="-", bom="G07"))
    A(Part("GER-302", "Nose wheel (50 mm)", "GER", wheel(n["x"], 0, n["axle_z"], rn, 0.02), "VENDOR", mass_kg=0.05, status="ENVELOPE", source=src, layup="vendor", tol="-", bom="G07"))
    A(Part("GER-403", "Nose retract unit (JP Hobby ER-200, envelope)", "GER", cq.Workplane("XY").box(0.09, 0.045, 0.05).translate((n["x"]+0.01, 0, -0.085)), "VENDOR", mass_kg=0.18, status="ENVELOPE", source="ER-200, forward-retracting; size ASSUMED", layup="vendor", tol="-", bom="G08"))
    nb = n["bay"]
    A(Part("GER-503", "Nose gear bay fairing (x %.2f-%.2f m)" % (nb["x_lo"], nb["x_hi"]), "GER", blister(c, 0.5*(nb["x_lo"]+nb["x_hi"]), 0, -(c.r_oml(n["x"])+nb["h"]/2-0.01), nb["x_hi"]-nb["x_lo"], nb["w"], nb["h"]+0.02), "CFRP", mass_kg=0.04, status="DEFINED", source=src+"; bay l/w/h from the gear thread (blister in the inlet lip shock zone: CFD needed)", layup="CFRP 0.6 mm", tol="-", bom="G09"))
    P_chute = None
    # drag chute: dorsal canister and tail hardpoint
    ch = g["chute"]; cn = ch["canister"]; xm_ = 0.5*(cn["x_lo"]+cn["x_hi"]); zc = c.r_oml(xm_)+cn["od"]/2-0.015
    can = cq.Workplane("YZ", origin=(cn["x_lo"], 0, zc)).circle(cn["od"]/2).extrude(cn["x_hi"]-cn["x_lo"]).cut(band(cn["x_lo"]-0.01, cn["x_hi"]+0.01, lambda x: 0.0, lambda x: c.r_oml(x)))
    A(Part("GER-701", "Drag-chute canister (dorsal, OD %.0f mm, %.0f mm long)" % (cn["od"]*1e3, (cn["x_hi"]-cn["x_lo"])*1e3), "GER", can, "CFRP", mass_kg=0.15, status="DEFINED", source="gear thread cad_input chute.canister; CdA %.1f m2, riser %.1f m; canopy must stay out of the plume" % (ch["CdA"], ch["riser_len_m"]), layup="CFRP tube 1 mm + end cap", tol="-", bom="Y20,Y21"))
    hp = ch["hardpoint"]
    A(Part("GER-702", "Chute tail hardpoint (Ti lug, %.1f kN)" % hp["rating_kN"], "GER", cq.Workplane("XY").box(0.03, 0.02, 0.012).translate((hp["x"], 0, hp["z"])), "TI64", status="DERIVED", source="gear thread chute.hardpoint x %.2f m z %.2f m, rating 3 kN; lug size chosen here" % (hp["x"], hp["z"]), layup="machined Ti-6Al-4V lug, bonded and riveted to the aft tube frame", tol="-", bom="Y21"))
    return P

def _chute_G(c, g):
    P = []; A = P.append; ch = g["chute"]; cn = ch["canister"]; xm_ = 0.5*(cn["x_lo"]+cn["x_hi"]); zc = c.r_oml(xm_)+cn["od"]/2-0.015
    can = cq.Workplane("YZ", origin=(cn["x_lo"], 0, zc)).circle(cn["od"]/2).extrude(cn["x_hi"]-cn["x_lo"]).cut(band(cn["x_lo"]-0.01, cn["x_hi"]+0.01, lambda x: 0.0, lambda x: c.r_oml(x)))
    A(Part("GER-701", "Drag-chute canister (dorsal, OD %.0f mm, %.0f mm long)" % (cn["od"]*1e3, (cn["x_hi"]-cn["x_lo"])*1e3), "GER", can, "CFRP", mass_kg=0.15, status="DEFINED", source="gear thread chute.canister; 0.31 m2 canopy in G.0; canopy must stay out of the plume", layup="CFRP tube 1 mm + end cap", tol="-", bom="Y20,Y21"))
    hp = ch["hardpoint"]
    A(Part("GER-702", "Chute tail hardpoint (Ti lug, %.1f kN)" % hp["rating_kN"], "GER", cq.Workplane("XY").box(0.03, 0.02, 0.012).translate((hp["x"], 0, hp["z"])), "TI64", status="DERIVED", source="gear thread chute.hardpoint x %.2f m z %.2f m; lug size chosen here" % (hp["x"], hp["z"]), layup="machined Ti-6Al-4V lug, bonded and riveted to the aft tube frame", tol="-", bom="Y21"))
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
    if c.isG2:
        from . import p_g2, p_g0
        return p_g2.servos(c, _svos(c))+p_g2.avionics(c)+p_g0.reheat(c)
    if c.isG:
        from . import p_g0
        return _svos(c)+p_g0.avionics_swell(c)+p_g0.reheat(c)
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
    item("AVN-FC", "Flight controller CubePilot Cube Orange+ Mini + carrier", 0.495, 0.090, 0.050, 0.024, 0.06+0.02, S)
    item("AVN-PDB", "Power distribution board", 0.57, 0.050, 0.040, 0.008, 0.035, S)
    item("AVN-ADN", "Air-data node (2x MS5803-14BA)", 0.61, 0.030, 0.025, 0.008, 0.012, S, y=0.02)
    item("AVN-FTS", "Flight-termination board", 0.61, 0.030, 0.025, 0.008, 0.025, S, y=-0.02)
    item("AVN-PKA", "Avionics pack A: 3 x Molicel INR21700-P42A (3S1P)", 0.665, 0.075, 0.068, 0.0235, 0.243, S)
    item("AVN-PKB", "Avionics pack B: 3 x Molicel INR21700-P42A (3S1P)", 0.75, 0.075, 0.068, 0.0235, 0.243, S)
    item("AVN-PKE", "Engine pack: 4 x Molicel INR21700-P42A (4S1P, option D), 2x2", 0.835, 0.072, 0.046, 0.046, 0.32, S)
    item("AVN-GNA", "GNSS Matek SAM-M10Q-5883 A", 0.45, 0.025, 0.025, 0.008, 0.0075, S, y=0.025)
    item("AVN-RX", "ELRS receivers (3)", 0.47, 0.030, 0.015, 0.006, 0.012, S, y=-0.025)
    # dorsal FPV: DJI O4 Air Unit Pro in a dorsal fairing at x 0.95 (camera dz 0.133 m above the axis, avionics_f/out/fpv.json)
    fx = 0.95; fz = 0.133
    A(Part("AVN-FPV", "FPV unit DJI O4 Air Unit Pro (envelope 40 x 32 x 20 mm)", "AVN", cq.Workplane("XY").box(0.04, 0.032, 0.02).translate((fx, 0, fz-0.012)), "VENDOR", mass_kg=0.04, status="ENVELOPE", source="avionics_f/out/fpv.json camera x 0.95 m, 0.133 m above the axis; unit size ASSUMED", layup="COTS", tol="-", bom="FPV"))
    A(Part("AVN-FPVF", "Dorsal FPV fairing (CFRP/PA12 shell)", "AVN", blister(c, fx, 0.0, 0.5*(c.r_oml(fx)+fz), 0.12, 0.045, (fz-c.r_oml(fx))*2+0.02), "CFRP", mass_kg=0.04, status="ENVELOPE", source="PR #78 update: dorsal fairing 25 N drag; no dimensions published, shape chosen here", layup="printed or layup shell", tol="-", bom="FPV"))
    return P+_svos(c)

def _svos(c):
    import json, os
    from .ctx import ROOT
    P = []; A = P.append; t = 0.0015
    # chute-door servo (Volz DA 15) at the tail beside the canister
    A(Part("AVN-SVD", "Chute-door actuator Volz DA 15-N-12-BLDC-250 (envelope)", "AVN", cq.Workplane("XY").box(0.027, 0.013, 0.027).translate((2.30, 0.0, 0.04)), "VENDOR", mass_kg=0.03, status="ENVELOPE", source="avionics PARTS_F2: third DA 15 drives the chute door; position chosen here", layup="COTS", tol="-", bom="SV-2"))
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
