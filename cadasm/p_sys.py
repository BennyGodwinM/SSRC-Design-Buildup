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

def gear(c):
    g = c.m["components"]["gear"]; P = []; A = P.append; src = "master components.gear (gear thread PR #22, cad/gear/gear_geometry.json); positions as published for the E.3 layout, NOT re-derived for E.6 (engine 0.2 m forward)"
    for i, leg in enumerate(g["main_legs"]):
        s = "R" if leg["axle"][1] > 0 else "L"
        A(Part("GER-%d01" % (i+1), "Main leg %s (CFRP tube d 12 mm)" % s, "GER", tube(leg["root"], leg["axle"], 0.012), "CFRP", status="DERIVED", source=src+"; tube diameter chosen here", layup="filament-wound CFRP tube, 2 mm wall, Al lug ends", tol="+/-0.2 mm length, lug bores H7", bom="G01"))
        wm = g["wheel_main"]
        A(Part("GER-%d02" % (i+1), "Main wheel %s (3.9 in, 100 x 30 mm)" % s, "GER", wheel(wm["x"], leg["axle"][1], wm["z"], wm["r"], wm["w"]), "VENDOR", mass_kg=0.5*(0.49+0.35)*0.45359237, status="ENVELOPE", source=src+"; wheel+tire+brake envelope", layup="vendor", tol="-", bom="G03,G04"))
    wn = g["wheel_nose"]
    A(Part("GER-301", "Nose leg (CFRP tube d 10 mm)", "GER", tube((wn["x"], 0, -0.06), (wn["x"], 0, wn["z"]), 0.010), "CFRP", status="DERIVED", source=src, layup="CFRP tube", tol="-", bom="G07"))
    A(Part("GER-302", "Nose wheel (r 40 mm, w 28 mm)", "GER", wheel(wn["x"], 0, wn["z"], wn["r"], wn["w"]), "VENDOR", mass_kg=0.2, status="ENVELOPE", source=src, layup="vendor", tol="-", bom="G07"))
    mr = g["mount_ring"]
    A(Part("GER-401", "Main gear mount ring / bulkhead (Al 7075)", "GER", band(mr["x"]-mr["t"]/2, mr["x"]+mr["t"]/2, lambda x: mr["r_in"], lambda x: mr["r_out"]), "AL7075", status="DEFINED", source=src, layup="Al 7075-T6 machined, 4 lugs", tol="bore +/-0.05 mm", bom="G10"))
    xm = g["summary"]["xm"]
    for i, sg in enumerate((1, -1)):
        A(Part("GER-50%d" % (i+1), "Main gear bay fairing %s (CFRP, 0.45 x 0.10 x 0.04 m)" % ("R" if sg > 0 else "L"), "GER", cq.Workplane("XY").box(0.45, 0.10, 0.04).translate((xm, sg*0.24, -0.10)), "CFRP", mass_kg=0.5*0.44*0.45359237*2/3, status="ENVELOPE", source="bill of mass G06 dims; no bay geometry published", layup="CFRP 0.6 mm skins", tol="-", bom="G06"))
    A(Part("GER-503", "Nose gear bay fairing (CFRP, 0.30 x 0.08 x 0.04 m)", "GER", cq.Workplane("XY").box(0.30, 0.08, 0.04).translate((wn["x"], 0, -0.10)), "CFRP", mass_kg=0.44/3*0.45359237, status="ENVELOPE", source="bill of mass G09 dims", layup="CFRP", tol="-", bom="G09"))
    return P

def wing_root_frames(c):
    P = []; w = c.w; zt = zone_skin(c, "Z4")[0]
    for i, xi in enumerate((w["xi_f"], w["xi_r"])):
        x = c.wing_xle(0.0)+xi*c.wing_c(0.0); gap = c.r_oml(x)-zt-c.r_env(x)
        h = max(gap-0.0045-0.0005, 0.002)
        P.append(Part("WNG-30%d" % (i+1), "Wing root frame %d at x=%.3f m (CFRP, 3 mm)" % (i+1, x), "WNG", ring_L(x, c.r_oml(x)-zt, 0.02, h, 0.003), "CFRP", status="DERIVED",
                      source="wing thread: root frames 0.22 kg in the bill (S33); section chosen here, depth limited by the 8 mm engine-bay annulus. Wing carry-through bolts/lugs: joints PR #41 geometry not in base", layup="12-ply QI flange + web", tol="+/-0.2 mm", bom="S33"))
    return P

def avionics(c, bom_rows):
    """ENVELOPE boxes from bill-of-mass rows: belly tray in Z2 for the electronics, wing servos in the wing, rest at BOM x. fit = free radial gap vs box height."""
    P = []; A = P.append
    mapping = {"Y10": "FCC", "Y12": "GNSS", "Y13": "AIR", "Y14": "PIT", "Y15": "RX", "Y17": "FTS", "Y18": "DCDC", "Y19": "PDB", "Y06": "PACK", "Y24": "GYR", "Y23": "ENC"}
    zskin = {z: zone_skin(c, z)[0] for z in ("Z1", "Z2", "Z3", "Z4")}
    for r in bom_rows:
        i = r["id"]
        if i in mapping or i in ("Y01a", "Y01b", "Y02a", "Y02b", "Y04", "Y20", "Y21", "Y91", "P02", "P03", "P04", "P05", "Y16"):
            dx, dy, dz = r["dims"] if r["shape"] == "BOX" else (0.04, 0.04, 0.04)
            x, y = r["x"], r["y"]
            if i in ("Y01a", "Y01b", "Y02a", "Y02b"): zc = 0.0
            elif i in ("Y20", "Y21"): zc = 0.0
            elif i.startswith("P0") or i == "Y16": zc = -(c.r_env(x)+0.0003+dz/2) if i.startswith("P0") else (c.r_oml(x)-dz/2-0.002)
            elif i == "Y04": zc = 0.0
            else: zc = -(c.r_env(x)+0.0003+dz/2)        # belly tray just outside the duct
            if i in ("Y91",): continue
            bx = cq.Workplane("XY").box(dx, dy, dz).translate((x, y, zc))
            x_ = x; gap = c.r_oml(x_)-0.002-c.r_env(x_)
            A(Part("AVN-%s" % i, "%s" % r["name"][:60], "AVN", bx, "VENDOR", mass_kg=r["kg"], status="ENVELOPE", source="bill of mass %s (%s); box %.0f x %.0f x %.0f mm; no packaging layout exists, belly tray position chosen here" % (i, r["status"], dx*1e3, dy*1e3, dz*1e3),
                   layup="vendor/COTS item on 2 mm CFRP tray", tol="-", bom=i))
    # blow-in doors (4), flush in the cowl
    d = c.m["inlet"]["doors"]
    for k, a in enumerate(d["angles_deg"]):
        ang = np.radians(a); xh = d["x_hinge_m"]
        fl = cq.Workplane("XY").box(d["length_m"], d["width_m"], 0.0008).translate((xh+d["length_m"]/2, 0, d["radial_pos_m"]+0.0004)).rotate((0, 0, 0), (1, 0, 0), a)
        A(Part("INL-20%d" % (k+1), "Blow-in door %d at %d deg (spring flap)" % (k+1, a), "INL", fl, "AL7075", mass_kg=d["mass_total_kg"]/4, status="DERIVED", source="inlet thread PR #27 params_doors.json: 30 x 12 mm, hinge x=0.08 m, r=0.052 m, forward hinge, spring-closed", layup="0.8 mm Al flap + spring", tol="seat gap 0.1 mm", bom="Y91"))
    return P
