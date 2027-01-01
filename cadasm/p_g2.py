"""Rev G.2 (rc6, SSRC_REV=G2E) parts: wing-root main gear gear_d3 (stowed pose, flight configuration), layout L avionics (flat boards in the annulus, cells in the dorsal spine),
X10 servo set, elevon servo behind the 62 % spar, straight 235 mm up fins with rudders and aft-only 16-ply patch, chute option A (dorsal flat pack).
Sources: cadasm/g2 (REPORT_GEAR_D3.md, out/oml3d/gear_d3/mech STEP, REPORT_G2_PACKAGING.md), avionics_f/G2_AVIONICS_FIRM.md, G0_package_dims.json layout L, docs/revG/REV_G2_RC6.md. Sizes marked ASSUMED are chosen here."""
import os, json, numpy as np, cadquery as cq
from .geo import Part, band
from .ctx import ROOT
from . import p_sys

G3 = os.path.join(ROOT, "cadasm", "g2", "out", "oml3d", os.environ.get("G3_DIR", "gear_d3b"))
G3F = os.path.join(ROOT, "cadasm", "g2", "out", "oml3d", os.environ.get("G3_FAIR", os.environ.get("G3_DIR", "gear_d3b")))   # main-gear fairing OML (gear_d3c_cadskin / gear_d3d_cadskin after the CFD choice)
MM = 1000.0

def _imp(path):
    return cq.importers.importStep(path).val()

RC8 = os.environ.get("G3_RC8") == "1"

def main_gear_rc8(c):
    """rc8 gear (REV_G2_RC8_GEAR.md): hardware solids from out/oml3d/gear_rc8/mech (geard3_parts with G3_RC8=1; pivot 7 mm over the skin = d3h6 fairing basis), stowed with the hub knuckle fold, LH = y-mirror of the posed RH part;
    fairing as sandwich shell + wheel door + leg slot door + 5 ribs per side from out/oml3d/gear_rc8/shell (cadasm/g2/rc8/shell.py, d3h6 outer surface, G3_FAIR_SRC switches to h6b)."""
    from .g2.rc8.pose import stow
    rows = list(__import__("csv").DictReader(open(os.path.join(G3, "gear_d3_parts.csv")))); out = []
    SHD = os.path.join(G3, "shell"); sj = json.load(open(os.path.join(SHD, "shell.json")))
    for r in rows:
        pn = r["pn"]
        if pn in ("MG-108", "MG-109") or (pn == "MG-106" and os.environ.get("G3_BRACE3") == "1"): continue           # replaced by the shell doors below (cut from the shell)
        if pn == "MG-101" and os.environ.get("G3_STUB") == "1":
            for nm, dn, mat, suf in (("MG-101S", 4.43e-6, "TI64", "Ti-6Al-4V root stub 160 mm s 10-170, 16 OD x 13 bore, integral fork, plus external sleeve 17.6 OD s 170-195 (annealed bar; stub.json)"), ("MG-101T", 2.81e-6, "AL7075", "7075-T6 tube 16 x 1.5 from s 195 mm, end turned down to 14.6 OD over s 170-195 bonded inside the sleeve")):
                for sd in ("R", "L"):
                    sh = stow(_imp(os.path.join(G3, "mech", nm+".step")), "MG-101", sd); kg = sh.Volume()*dn; sh = cq.Workplane("XY").add(sh.scale(1.0/MM))
                    out.append(Part("GER-%s%s" % (nm[3:], sd), "rc8 gear %s %s (%s)" % (nm, suf, sd), "GER", sh, mat, mass_kg=kg, status="DEFINED", source="side-load PR 155 sec 7 via cadasm/g2/rc8/lock/stub_rc8.py", layup="hot-rated film adhesive lap, 0.1 mm bond line", tol="see sheet", bom="G-d3"))
            continue
        for sd in (("R",) if pn == "MG-115" else ("R", "L")):
            sh = _imp(os.path.join(G3, "mech", pn+".step")); sh = stow(sh, pn, sd)
            sh = cq.Workplane("XY").add(sh.scale(1.0/MM)); src = r["sourcing"]; m = float(r["mass_kg_each_side_ASSUMED"]); cots = src.startswith("COTS")
            out.append(Part("GER-%s%s" % (pn[3:], "" if pn == "MG-115" else sd), "rc8 gear %s %s%s" % (pn, r["description"][:70], "" if pn == "MG-115" else " (%s)" % sd), "GER", sh, "VENDOR" if cots else "AL7075",
                            mass_kg=m, status="ENVELOPE" if cots else "DEFINED", source="cadasm/g2 rc8 geard3_parts (structure PR #124 sec 1,7,8; REV_G2_RC8_GEAR.md); stowed pose with hub fold; sizes ASSUMED unless a part sheet says otherwise", layup=r["process_or_COTS_note"][:120], tol="see sheet", bom="G-d3"))
    if os.environ.get("G3_BRACE3") == "1":
        BD = os.path.join(G3, "brace3"); dens = {"BRC-101": 2.81e-6, "BRC-102": 2.81e-6, "BRC-301": 2.81e-6, "BRC-302": 4.43e-6, "BRC-303": 4.43e-6, "BRC-304": 7.8e-6, "BRC-401": 7.8e-6, "BRC-403": 2.81e-6, "BRC-404": 4.43e-6, "BRC-405": 4.43e-6, "BRC-501": 1.55e-6, "BRC-402": 1.0e-6, "BRC-406": 1.0e-6, "BRC-407": 1.0e-6, "BRC-502": 0.7e-6, "BRC-503": 1.55e-6}
        EXPL = {"BRC-402": 0.0016, "BRC-406": 0.0005, "BRC-407": 0.0008}     # PR 154 sec 7 masses: sleeve+cable+take-up spring (295 mm run, 0.0016), 3 clamps, detent torsion spring
        names = {"BRC-101": "Brace link 1, 8 x 1 7075-T6 tube", "BRC-102": "Brace link 2, 8 x 1 7075-T6 tube", "BRC-201": "RBC SM4 rod end 14 deg (COTS)", "BRC-301": "Elbow fork on link 2", "BRC-302": "Anchor clevis (Ti, bonded to pad)", "BRC-303": "Collar clevis (Ti, clamped on the leg tube)",
                 "BRC-304": "4 mm 17-4PH clevis pin", "BRC-401": "Bistable leaf spring (ASSUMED)", "BRC-403": "Unlock horn r8 on the retract servo + 2 mm pin (ASSUMED position, housing envelope only)", "BRC-404": "Elbow over-centre stop block (Ti, 4 x 3 x 2 mm)", "BRC-405": "Unlock tab on link 2 at the elbow, 8 x 3 x 1.5 Ti, hole at r 10 from the elbow pin", "BRC-402": "Unlock Bowden sleeve 2.5 OD (PTFE-lined) + 1.0 mm cable + 25 mm take-up spring, servo horn to elbow tab", "BRC-406": "Sleeve clamps x3 (body B0, link 1, end fitting at the elbow)", "BRC-407": "Elbow detent torsion spring 0.8 mm wire, 6 OD, 0.25 N m within 6 deg of straight", "BRC-502": "Brace anchor pad potted solid insert 100 x 42, 1.0 deep, 8 mm feather (replaces Rohacell under the pad)", "BRC-503": "Brace anchor pad extra 2 plies on the open 10 mm side", "BRC-501": "Brace anchor pad 100 x 42 mm 8-ply CFRP, A 0 mm off-centre along its length, at the 42 mm edge across it (fairing is 45 mm wide there)"}
        for fn in sorted(os.listdir(BD)):
            if not fn.startswith("BRC-") or (not fn.endswith("_stowed_R.step") and not fn.startswith(("BRC-501", "BRC-502", "BRC-503", "BRC-403"))): continue
            pid = fn.split("_")[0]; key = pid[:7]; 
            for sd in ("R", "L"):
                sh = _imp(os.path.join(BD, fn)); sh = sh.mirror("XZ") if sd == "L" else sh; vol = sh.Volume()
                kg = 0.009 if key == "BRC-201" else (EXPL[key] if key in EXPL else vol*dens[key]); sh = cq.Workplane("XY").add(sh.scale(1.0/MM))
                p = Part("GER-B%s%s" % (pid[4:], sd), names[key]+" %s (%s)" % (pid[7:], sd), "GER", sh, "VENDOR" if key in ("BRC-201", "BRC-402") else ("TI64" if key in ("BRC-302", "BRC-303", "BRC-404", "BRC-405") else ("CFRP" if key in ("BRC-502",) else ("CFRP_QI" if key == "BRC-503" else ("STEEL" if key == "BRC-407" else "AL7075")))), mass_kg=kg, status="ENVELOPE" if key == "BRC-201" else "DEFINED", source="cadasm/g2/rc8/lock/brace3_export.py (PR 154 down-lock: clevis + RBC SM4 at three joints, stowed pose)", layup="see REPORT_RC8_BRACE3.md", tol="see sheet", bom="G-d3"); out.append(p)
    def mesh_solid(fn):
        s = cq.importers.importStep(fn).val(); return cq.Workplane("XY").add(s.scale(1.0/MM))
    for sd in ("R", "L"):
        n = 1 if sd == "R" else 2; pairk = sj[sd]
        def add(pid, name, stem, kg, layup="", src=""):
            f = os.path.join(SHD, "%s_%s.step" % (stem, sd))
            if not os.path.exists(f): return
            p = Part(pid, name+" (%s)" % sd, "GER", mesh_solid(f), "CFRP", mass_kg=kg, status="DEFINED", source=src or "cadasm/g2/rc8/shell.py from the d3h6 outer surface", layup=layup, tol="+/-0.5 mm on the outer surface", bom="G-d3"); p.skip_occ = True; out.append(p)
        add("GER-51%d" % n, "Gear fairing sandwich shell 1.4 mm (1 ply + 1 mm Rohacell 71 + 1 ply), exposed d3h6 OML, 8 mm bonded edge flange (flange mass included)", "shell", pairk["shell"]["kg"]+pairk["flange_kg"], layup="CFRP 1 ply + 1.0 mm Rohacell 71 + 1 ply in a printed mould, 8 mm bonded flange (hot-rated film adhesive), four M2 nutplates into the saddle flange/band on the removable forward segment")
        add("GER-53%d" % n, "Wheel door 66 x 66 mm cut from the shell (sandwich 1.4 mm, hinged on the aft edge; replaces MG-108)", "door_wheel", pairk["door_wheel"]["kg"], layup="same sandwich as the shell")
        add("GER-54%d" % n, "Leg slot door cut from the shell along the swept 20 mm tube path (sandwich 1.4 mm; replaces MG-109)", "door_slot", pairk["door_slot"]["kg"], layup="same sandwich; hinge and release ASSUMED (gear thread)")
        for k in sorted(pairk):
            if k.startswith("rib_"):
                xr = int(k[4:]); idx = [1500, 1700, 1900, 2100, 2240].index(xr)+1
                add("GER-52%d%s" % (idx, sd), "Fairing rib at x %.2f m, 0.5 mm CFRP plate (2 plies), cut around the stowed hardware" % (xr/1000), k, pairk[k]["kg"], layup="2 plies woven 0.25 mm, bonded to the shell inner skin", src="panel flutter: rib pitch 0.2 m (structure PR #124 sec 3)")
    return out

def main_gear_d3(c):
    if RC8: return main_gear_rc8(c)
    """gear_d3 mechanism parts in the STOWED (flight) pose, from the STEP files of cadasm/g2/geard3_parts.py, plus the root bulge/leg cover OML solids. R hand from mech/, L hand from mech/LH."""
    from .g2 import geard3_kin as K
    masses = json.load(open(os.path.join(G3, "gear_d3_masses.json")))["masses_kg"]  # unused (kept)
    rows = list(__import__("csv").DictReader(open(os.path.join(G3, "gear_d3_parts.csv"))))
    fixed = ("MG-105", "MG-108", "MG-109", "MG-110", "MG-114", "MG-115", "MG-117")
    P = np.array(K.P)*MM; ax = cq.Vector(*K.kk); th = float(np.degrees(K.Th))
    def pose(s, moving):
        if not moving: return s
        s = s.moved(cq.Location(cq.Vector(*(-P)))); s = s.rotate(cq.Vector(0, 0, 0), ax, th); return s.moved(cq.Location(cq.Vector(*P)))
    out = []
    for r in rows:
        pn = r["pn"]; side_list = [("R", os.path.join(G3, "mech", pn+".step"))]
        if pn != "MG-115": side_list.append(("L", os.path.join(G3, "mech", "LH", pn+"_L.step")))
        for sd, f in side_list:
            sh = _imp(f); sh = pose(sh, pn not in fixed)
            sh = cq.Workplane("XY").add(sh.scale(1.0/MM) if False else sh)
            # STEP files are in mm; the CAD model works in m
            sh = cq.Workplane("XY").add(sh.val().scale(1.0/MM))
            src = r["sourcing"]; m = float(r["mass_kg_each_side_ASSUMED"])
            cots = src.startswith("COTS")
            out.append(Part("GER-%s%s" % (pn[3:], "" if pn == "MG-115" else ("R" if sd == "R" else "L")), "gear_d3 %s %s%s" % (pn, r["description"][:64], "" if pn == "MG-115" else " (%s)" % sd), "GER", sh, "VENDOR" if cots else "AL7075",
                            mass_kg=m, status="ENVELOPE" if cots else "DEFINED", source="cadasm/g2 REPORT_GEAR_D3.md, sheet D-G2-GEAR-02 %s; stowed pose; sizes ASSUMED, gear review accepted with changes 21:44Z" % pn, layup=r["process_or_COTS_note"][:120], tol="see sheet", bom="G-d3"))
    # OML solids: root bulge + leg cover (loft), one per side
    for sd, nm in (("R", "MAINGEAR_FAIRING_R"), ("L", "MAINGEAR_FAIRING_L")):
        sh = cq.Workplane("XY").add(_imp(os.path.join(G3F, nm+".step")).scale(1.0/MM))
        body = band(1.6, 2.4, lambda x: 0.0, lambda x: c.r_oml(x))
        out.append(Part("GER-51%s" % ("1" if sd == "R" else "2"), "Wheel-well bulge + leg cover %s (CFRP 0.6 mm shell loft, 12.3 mm bulge)" % sd, "GER", sh.cut(body), "CFRP", mass_kg=0.038, status="DEFINED",
                        source="cadasm/g2/geard3.py (b_bulge 0.0123, 30 mm blends); modelled as the solid loft outside the body, shell 0.6 mm in the mass", layup="CFRP 0.6 mm in a printed mould; 6-ply rim + 12-ply doubler inside (MG-117)", tol="+/-0.5 mm", bom="G-d3"))
    return out

def chute_A(c, g):
    """Chute option A (REPORT_G2_PACKAGING sec chute burial): flat pack 70 x 18 x 220 mm sunk in the dorsal annulus at x 1.04-1.26 m, 9.8 mm proud blister."""
    A = []; x0, x1 = 1.04, 1.26; xm = 0.5*(x0+x1); r = c.r_oml(xm); proud = 0.00977
    pack = cq.Workplane("XY").box(x1-x0, 0.070, 0.018).translate((xm, 0, r+proud-0.009-0.0015))
    A.append(Part("GER-701", "Drag-chute flat pack 70 x 18 x 220 mm (dorsal, option A)", "GER", pack, "CFRP", mass_kg=0.15, status="DEFINED", source="REPORT_G2_PACKAGING.md chute option A (area 5.4 cm2, +0.19 N); canopy 0.22 m2 class, pack volume ASSUMED 0.28 L", layup="PA12/CFRP flat housing 1 mm + door; chute door servo AVN-SVD", tol="-", bom="Y20,Y21"))
    bl = p_sys.blister(c, xm, 0.0, r+proud/2-0.0015, x1-x0+0.02, 0.080, proud+0.003)
    A.append(Part("GER-703", "Chute hatch door / blister fairing (CFRP 0.6 mm, 9.8 mm proud, 5:1 ramps, hinged at its forward edge x 1.03 m)", "GER", bl, "CFRP", mass_kg=0.03, status="DEFINED", source="REPORT_G2_PACKAGING.md option A", layup="CFRP 0.6 mm", tol="+/-0.5 mm", bom="Y20"))
    # hatch: opening in the shell 232 x 82 mm (pack + 6 mm each side), CFRP box rim frame bonded inside the skin, two 3 mm hinge pins at the forward edge, door released by the X10 door servo (AVN-SVD)
    hx0, hx1, hw = x0-0.006, x1+0.006, 0.082
    c.chute_cut = cq.Workplane("XY").box(hx1-hx0, hw, 0.1, centered=(False, True, False)).translate((hx0, 0, r-0.03))
    inner = cq.Workplane("XY").box(hx1-hx0-0.002, hw-0.002, 0.030).translate((0.5*(hx0+hx1), 0, r-0.012))
    outer = cq.Workplane("XY").box(hx1-hx0, hw, 0.026).translate((0.5*(hx0+hx1), 0, r-0.012))
    frame = outer.cut(inner).cut(cq.Workplane("XY").box(0.5, 0.5, 0.2).translate((0.5*(hx0+hx1), 0, r+0.075)))
    frame = frame.intersect(cq.Workplane("XY").box(0.5, 0.5, 0.03).translate((0.5*(hx0+hx1), 0, r-0.0115)))
    A.append(Part("FUS-404", "Chute hatch rim frame 232 x 82 mm, 1.0 mm CFRP box wall, bonded inside the shell", "FUS", frame, "CFRP_QI", mass_kg=0.014, status="DEFINED", source="G2 round 2 item 3: opening for the option A pack (REPORT_HATCH_BAY.md)", layup="2 plies +/-45 woven 0.25 mm over a 3D-printed form, 6 mm bond flange, then 3 plies local shell doubler", tol="+/-0.3 mm", bom="Y20"))
    for k, yy in enumerate((-0.030, 0.030)):
        A.append(Part("GER-70%d" % (4+k), "Chute door hinge pin 3 x 18 mm (A2 steel, COTS dowel), forward edge", "GER", cq.Workplane("YZ").circle(0.0015).extrude(0.018).translate((x0-0.010, yy-0.009, r+0.0015)), "STEEL", mass_kg=0.001, status="DEFINED", source="G2 round 2 item 3", layup="ISO 2338 dowel 3 x 18", tol="-", bom="Y20"))
    hp = g["chute"]["hardpoint"]
    A.append(Part("GER-702", "Chute tail hardpoint (Ti lug, %.1f kN)" % hp["rating_kN"], "GER", cq.Workplane("XY").box(0.03, 0.02, 0.012).translate((hp["x"], 0, hp["z"])), "TI64", status="DERIVED", source="gear thread chute.hardpoint (G.0 position kept; verify against the 2.57 m tail)", layup="machined Ti-6Al-4V lug", tol="-", bom="Y21"))
    return A

def servos(c, base):
    """X10 Pro servo set (avionics G2_AVIONICS_FIRM sec 1; G2 round 2 item 4, round 3 item 2): both elevon servos of a side sit in FIXED bays ahead of the 62 % spar at y 0.150 (inner height 11.1 mm, flush), staggered in chord.
    SVI drives the inboard panel by a chordwise rod through the rear spar web (3:1). SVO (shaft along x, arm swings in the y-z plane) drives the OUTBOARD panel (y 0.228-0.274, 1.5:1) by a spanwise 1.5 mm rod run inside the torsion
    box ahead of the rear spar (through the rib lightening holes at y 0.202/0.214/0.228, never through the fin), a vertical-axis bellcrank at y 0.234 in the box (inner height 4.7 mm) and a short chordwise rod through the rear spar web to a horn at y 0.2475.
    Replaces the round-2 SVO at y 0.185 (inner 8.6 mm, 1.9 mm bulge and a rod through the fin slot, UNPROVEN); see cadasm/g2/REPORT_ELEVON_SERVO.md."""
    out = [p for p in base if not p.pid.startswith(("AVN-SVI", "AVN-SVO", "AVN-BAYI", "AVN-BAYO", "AVN-PRI", "AVN-PRO"))]
    for sg in (1, -1):
        h = "R" if sg > 0 else "L"
        for pk, y, lever, dx in (("SVI", 0.150, "3:1", 0.0), ("SVO", 0.150, "1.5:1", -0.0365)):
            xr = c.wing_xle(y)+0.62*c.wing_c(y); xs = xr-0.003-0.01675+dx; xh = c.wing_xle(y)+c.w["xi_piv"]*c.wing_c(y)
            bx = cq.Workplane("XY").box(0.0335, 0.030, 0.010).translate((xs, sg*y, 0.0))
            out.append(Part("AVN-%s%s" % (pk, h), "Elevon %s actuator KST X10 Pro 30 x 10 x 33.5 mm (lever %s) %s, fixed bay ahead of the 62 %% spar" % ("inboard" if pk == "SVI" else "outboard", lever, h), "AVN", bx, "VENDOR", mass_kg=0.025, status="ENVELOPE",
                            source="avionics_f/G2_AVIONICS_FIRM.md (X10 Pro 25 g, 1.13 N.m at 8.4 V); bay at x %.3f m y %.3f m (G2 round 3 item 2)" % (xs, y), layup="COTS", tol="-", bom="SV-E"))
            bay = cq.Workplane("XY").box(0.0355, 0.032, 0.0116).translate((xs, sg*y, 0.0)).cut(cq.Workplane("XY").box(0.0335, 0.030, 0.0101).translate((xs, sg*y, 0.0)))
            out.append(Part("AVN-BAY%s%s" % (pk[2], h), "Elevon servo bay frame %s %s (0.5 mm CFRP, 4 plies, bonded to the rear spar web and the skins)" % (pk[2:], h), "AVN", bay, "CFRP_QI", mass_kg=0.002, status="DEFINED", source="G2 round 2 item 4", layup="2 plies +/-45 woven, 0.25 mm, 5 mm flanges", tol="+/-0.2 mm", bom="SV-E"))
            if pk == "SVI":
                L = xh-xr+0.004
                rod = cq.Workplane("XY").box(L, 0.0015, 0.0015).translate((xr-0.004+L/2, sg*y, 0.0))
                out.append(Part("AVN-PR%s%s" % (pk[2], h), "Elevon pushrod 1.5 mm CFRP/steel, %.0f mm, through a 4 x 6 mm slot in the rear spar web, clevis to the panel horn" % (L*1e3), "AVN", rod, "STEEL", mass_kg=0.002, status="DEFINED", source="G2 round 2 item 4", layup="1.5 mm steel rod + 2 clevis (COTS)", tol="-", bom="SV-E"))
        # outboard linkage (round 3 item 2): spanwise rod in the box, bellcrank at y 0.234, chordwise rod to the outboard horn at y 0.2475
        yb, yh = 0.234, 0.2475; xb = c.wing_xle(yb)+0.46*c.wing_c(yb); xrr = c.wing_xle(yh)+0.62*c.wing_c(yh); xhh = c.wing_xle(yh)+c.w["xi_piv"]*c.wing_c(yh)
        xs0 = c.wing_xle(0.150)+0.62*c.wing_c(0.150)-0.003-0.01675-0.0365; ya = 0.150+0.015+0.004
        rs = cq.Workplane("XY").box(0.0015, yb-ya, 0.0015).translate((xb, sg*(ya+yb)/2, 0.0))
        out.append(Part("AVN-PRS%s" % h, "Outboard elevon spanwise rod 1.5 mm, %.0f mm, inside the torsion box through rib holes y 0.202/0.214/0.228 (never through the fin)" % ((yb-ya)*1e3), "AVN", rs, "STEEL", mass_kg=0.0015, status="DEFINED", source="G2 round 3 item 2; REPORT_ELEVON_SERVO.md", layup="1.5 mm steel rod, 2 ball links (COTS)", tol="-", bom="SV-E"))
        bc = cq.Workplane("XY").box(0.014, 0.014, 0.0025).translate((xb, sg*yb, 0.0))
        out.append(Part("AVN-BCR%s" % h, "Outboard elevon bellcrank (vertical axis, 2.5 mm Al 7075 plate, 1:1) %s, in the box between ribs y 0.228 and 0.240" % h, "AVN", bc, "AL7075", status="DEFINED", source="G2 round 3 item 2: inner height 4.7 mm at y 0.234, plate 2.5 mm", layup="waterjet/mill from 2.5 mm 7075-T6 plate, 3 mm pivot bushing", tol="+/-0.05 mm on pivot and ball-link holes", bom="SV-E"))
        Lh = xhh-xb+0.004
        rc = cq.Workplane("XY").box(Lh, 0.0015, 0.0015).translate((xb+Lh/2-0.002, sg*yh, 0.0))
        out.append(Part("AVN-PRC%s" % h, "Outboard elevon chordwise rod 1.5 mm, %.0f mm, through a 4 x 6 mm slot in the rear spar web at y 0.2475, clevis to the panel horn" % (Lh*1e3), "AVN", rc, "STEEL", mass_kg=0.001, status="DEFINED", source="G2 round 3 item 2", layup="1.5 mm steel rod + clevis (COTS)", tol="-", bom="SV-E"))
        yb_ = 0.150-0.024; xs = c.wing_xle(0.150)+0.62*c.wing_c(0.150)-0.020
        out.append(Part("AVN-HSH%s" % h, "Servo foil heat shield %s (0.1 mm Al foil over 1 mm aerogel, 60 x 30 mm)" % h, "AVN", cq.Workplane("XY").box(0.060, 0.0012, 0.030).translate((xs, sg*yb_, 0.0)), "BLANKET", mass_kg=0.005, status="DERIVED",
                        source="docs/revG/REV_G2_RC6.md: +0.01 kg heat shield for the servos; hot liner x 1.85-2.5 m", layup="Al foil + aerogel strip", tol="-", bom="SV-E"))
    return out

def avionics(c):
    """Layout L (G0_package_dims.json min_frontal_layout_L): flat boards x 0.20-0.50 in the annulus, 10 cells end to end in a 28 mm dorsal spine x 0.20-0.98 m (16.5 mm proud), FPV window x 1.10 m (9 mm proud)."""
    from . import p_g0
    P = []; A = P.append; S = "avionics_f/G0_package_dims.json layout L + G2_AVIONICS_FIRM.md; box sizes ASSUMED"
    boards = [("AVN-FC", "Flight controller flat 36 x 36 x 5 mm (Matek H743-SLIM class)", 0.35, 0, 0.036, 0.036, 0.005, 0.014), ("AVN-PDB", "Power distribution board", 0.26, 50, 0.050, 0.030, 0.006, 0.035),
              ("AVN-ADN", "Air-data node (2x MS5803-14BA)", 0.43, 50, 0.030, 0.025, 0.006, 0.012), ("AVN-FTS", "Flight-termination board", 0.43, -50, 0.030, 0.025, 0.006, 0.025),
              ("AVN-GNA", "GNSS Matek SAM-M10Q flat", 0.30, 95, 0.025, 0.025, 0.006, 0.0075), ("AVN-RX", "ELRS receivers (3) flat", 0.30, -95, 0.030, 0.015, 0.006, 0.012)]
    fit = []
    for pid, nm, x, az, dx, dt, dr, kg in boards:
        p, (cr, lim) = p_g0._box_az(c, pid, nm, x, az, dx, dt, dr, kg, S, hdr=0.0); A(p); fit.append(dict(pid=pid, x=x, az=az, corner_r_mm=cr*1e3, oml_limit_mm=lim*1e3, margin_mm=(lim-cr)*1e3))
    c.g0_avfit = fit
    # cells: 21700 d 21.7 x 70 mm along x, dorsal spine, 10 cells: A 3S (0-2), B 3S (3-5), engine pack 4S (6-9)
    rc = 0.01085; L = 0.070-0.001
    packs = [("AVN-PKA", "Avionics pack A: 3 x Molicel INR21700-P42A (3S1P), spine", range(0, 3), 0.243), ("AVN-PKB", "Avionics pack B: 3 x Molicel INR21700-P28A (3S1P), spine", range(3, 6), 0.243-0.079), ("AVN-PKE", "Engine pack 4 x Molicel INR21700-P28A (4S1P), spine", range(6, 10), 0.32)]
    for pid, nm, ks, kg in packs:
        sol = None
        for k in ks:
            x0 = 0.22+0.07*k; xm = x0+0.035; zc = c.r_oml(xm)+0.0165-0.002-rc
            cyl = cq.Workplane("YZ", origin=(x0, 0, zc)).circle(rc).extrude(L); sol = cyl if sol is None else sol.union(cyl)
        A(Part(pid, nm, "AVN", sol, "VENDOR", mass_kg=kg, status="ENVELOPE", source=S+"; spine cells x 0.22-0.92 m", layup="COTS cells in printed holders with fire barrier", tol="-", bom=pid))
    xs0, xs1 = 0.20, 0.98; xm = 0.5*(xs0+xs1); zm = c.r_oml(xm)
    spine = p_sys.blister(c, xm, 0.0, zm+0.0165/2-0.0015, xs1-xs0+0.1, 0.028, 0.0165+0.003)
    A(Part("AVN-SPN", "Dorsal spine fairing (28 mm wide, 16.5 mm proud, 5:1 ramps, glass 1 mm)", "AVN", spine, "CFRP", mass_kg=0.02, status="DERIVED", source="G0_package_dims.json dorsal_spine (spine skin glass +0.02 kg)", layup="glass 0.6-1 mm", tol="+/-0.5 mm", bom="Y-spn"))
    fx = 0.99; r0 = c.r_oml(fx)   # moved from 1.10 m: the chute flat pack (option A) occupies x 1.04-1.26 m dorsal; camera 0.11 m forward (flag to avionics)
    e0 = cq.Workplane("XY").workplane(offset=r0-0.001).ellipse(0.045, 0.020).workplane(offset=0.0035).ellipse(0.040, 0.0185).workplane(offset=0.0035).ellipse(0.028, 0.0140).workplane(offset=0.0030).ellipse(0.013, 0.013).loft(ruled=False)
    e0 = e0.translate((fx, 0, 0)).cut(band(fx-0.06, fx+0.06, lambda x: 0.0, lambda x: c.r_oml(x)))
    A(Part("AVN-FPVF", "Dorsal FPV blister (9 mm proud, 5:1 ramps, 26 mm window)", "AVN", e0, "CFRP", mass_kg=0.02, status="DERIVED", source="G0_package_dims.json fpv_camera", layup="CFRP/PA12 shell", tol="+/-0.5 mm", bom="FPV"))
    A(Part("AVN-FPV", "FPV camera module (O4 class, 25 x 25 x 15 mm)", "AVN", cq.Workplane("XY").box(0.025, 0.025, 0.015).translate((fx, 0, r0+0.002)), "VENDOR", mass_kg=0.02, status="ENVELOPE", source="G0_package_dims.json fpv_camera", layup="COTS", tol="-", bom="FPV"))
    A(Part("AVN-VTX", "Video transmitter unit (O4 class)", "AVN", cq.Workplane("XY").box(0.040, 0.032, 0.012).translate((0.955, 0, c.r_oml(0.955)+0.0165-0.012)), "VENDOR", mass_kg=0.032, status="ENVELOPE", source="placed under the spine end, x 0.955 m (ASSUMED; x 0.88 collided with the engine pack)", layup="COTS", tol="-", bom="FPV"))
    return P

def fins_g2(c):
    """Straight 235 mm up fins (p_aero.fins with the rc6 override in ctx), rudders = aft 32 % chord split off the skins and foam, and the aft-only 16-ply patch on the wing from y 0.15 m (structure rc6)."""
    from . import p_aero
    P = p_aero.fins(c); out = []; A = out.append
    for i, f in enumerate(c.tipfins):
        h = f["height_m"]; cr_ = f["root_chord_m"]; ct_ = f["tip_chord_m"]; xr = f["x_le_root_m"]; ys = f["y_station_m"]; 
        # owner decision rc7 (PR #114): rudders, rudder servos, linkages and the fin-root blister deleted; the fins are fixed surfaces (no FIN-x03/x04 parts)
        # aft-only 16-ply patch under the fin root on the wing upper skin: x from 34 % of the fin root chord (structure FIN_PIVOT_REPORT basis) to the TE, y 0.15 m to the fin station + 0.03 m
        xa = xr+0.34*cr_; xb = xr+cr_; y0, y1 = 0.15, abs(ys)+0.03; sgn = f["side"]; ht = 0.5*c.w["tc"]*c.wing_c(0.5*(y0+y1))
        pt = cq.Workplane("XY").box(xb-xa, y1-y0, 0.002).translate((0.5*(xa+xb), sgn*0.5*(y0+y1), ht-0.0006-0.001))
        A(Part("WNG-5%d1" % (i+1), "Fin-root patch 16 plies (CFRP, aft of 34 %% fin chord, y %.2f-%.2f m) %s" % (y0, y1, "L" if sgn < 0 else "R"), "WNG", pt, "CFRP_QI", status="DERIVED", source="docs/revG/REV_G2_RC6.md: aft-only 16-ply patch from y 0.15 m (+0.044 kg both); extents chosen here",
               layup="16 plies x 0.125 mm co-bonded inside the upper skin", tol="-", bom="S35"))
    return P+out
