"""Collect parts, export STEP per part and the full assembly."""
import os, json
import cadquery as cq
from . import p_fuselage, p_aero, p_sys
from .ctx import ROOT
from .geo import Part
G3_DIR_BRACE = os.path.join(ROOT, 'cadasm', 'g2', 'out', 'oml3d', os.environ.get('G3_DIR', 'gear_rc8'), 'brace3')

OUT = os.path.join(ROOT, "cadasm", "out_g2" if os.environ.get("SSRC_REV", "").startswith("G2") else "out")
COLORS = dict(FUS=(0.82, 0.84, 0.88), INL=(0.45, 0.55, 0.75), PRP=(0.85, 0.35, 0.2), WNG=(0.31, 0.55, 1.0), CAN=(0.17, 0.77, 0.66), FIN=(0.61, 0.53, 0.96), GER=(0.35, 0.35, 0.38), FUL=(0.96, 0.65, 0.14), AVN=(0.94, 0.4, 0.3))

def bom_rows():
    from ssrc.reve import load_E
    from ssrc.massprops import bom as B
    return B.build(load_E())

def _safe_cut(a, b, tol=2e-5, name=""):
    """cut with a fuzzy tolerance and validate the result (spline solids gave invalid shapes with the plain cut); keeps the input and warns if the cut is not usable"""
    v0 = a.val().Volume()
    for kw in (dict(tol=tol), dict(tol=1e-4), {}):
        try:
            r = a.cut(b, **kw)
            if r.vals() and r.val().isValid() and 0.5*v0 < r.val().Volume() <= v0*1.0000001: return r
        except Exception: pass
    print("WARNING: cut of %s not usable, part kept uncut" % name); return a

def _cut_any(a, b, name=""):
    """like _safe_cut but accepts a result that keeps any positive volume (the pad-up can lose more than half of itself to the hardware)"""
    for kw in (dict(tol=2e-5), dict(tol=1e-4), {}):
        try:
            r = a.cut(b, **kw)
            if r.vals() and r.val().isValid() and 0 < r.val().Volume() <= a.val().Volume()*1.0000001: return r
        except Exception: pass
    print("WARNING: cut of %s not usable, part kept uncut" % name); return a

def all_parts(c, timing=None):
    import time
    parts = []
    for name, fn in (("fuselage", lambda: p_fuselage.build(c)), ("wing", lambda: p_aero.wing(c)), ("canard", lambda: p_aero.canard(c)), ("fins", lambda: (__import__("cadasm.p_g2", fromlist=["x"]).fins_g2(c) if c.isG2 else p_aero.fins(c))),
                     ("gear", lambda: p_sys.gear(c)), ("wing root frames", lambda: p_sys.wing_root_frames(c)), ("avionics", lambda: p_sys.avionics(c))):
        t = time.time(); parts += fn()
        if timing is not None: timing[name] = round(time.time()-t, 1)
    # design intent: foam is pocketed for the wing servos
    servos = [p for p in parts if p.pid.startswith(("AVN-SVI", "AVN-SVO"))]
    for p in parts:
        if p.pid.startswith(("WNG-141", "WNG-241", "WNG-180", "WNG-280")):
            for sv in servos:
                if (p.pid[4] == "1") == (sv.pid[-1] == "R"): p.shape = p.shape.cut(sv.shape)
    if c.isG2:   # wing-root wheel well (gear_d3): 56 mm round hole in the lower skin, pocket in the foam, notch in the ribs at y 0.12 and 0.132 (G2_RIB_MODE=notch) -- or ribs moved (see REPORT_RIB_WELL.md)
        import cadquery as cq
        for sg, h in ((1, "1"), (-1, "2")):
            well = cq.Workplane("XY").circle(0.028).extrude((0.035 if os.environ.get("G3_FIXES", "1") == "1" else 0.038) if os.environ.get("G3_RC8") == "1" else 0.030).translate((2.085, sg*0.115, -0.030))   # round 56 mm: a 56 x 56 square corner clips the 30 % spar web (0.15 cm3), the round hole clears it by 2.3 mm
            for p in parts:
                if p.pid.startswith("WNG-%s11" % h) or p.pid.startswith("WNG-%s12" % h) or p.pid.startswith("WNG-%s41" % h) or (p.pid.startswith("WNG-%s3" % h) and p.pid[-1] in "12"):
                    tgt = well if not p.pid.startswith("WNG-%s3" % h) else well.translate((0, 0, 0.030))   # ribs: notch full height
                    p.shape = p.shape.cut(tgt)
    if c.isG2 and os.environ.get("G3_RC8") == "1" and os.environ.get("G3_FIXES", "1") == "1":   # PR 152 sec 5 interference fixes, applied as geometry (this thread, 2027-01-01)
        def _grow(sh, g, axes=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
            r = sh
            for a in axes:
                for sgn in (-1, 1): r = r.union(sh.translate((a[0]*g*sgn, a[1]*g*sgn, a[2]*g*sgn)))
            return r
        byid = {p.pid: p for p in parts}; newpads = []
        for sd in ("R", "L"):
            dbl = byid["GER-114"+sd]; wh = byid["GER-104"+sd]; wd = byid["GER-117"+sd]; h = "1" if sd == "R" else "2"
            byid["PRP-111"].shape = byid["PRP-111"].shape.cut(_grow(dbl.shape, 0.0003))                      # 1) blanket relief pocket under the 100 x 80 doubler, 0.3 mm gap
            rib = byid["WNG-%s31" % h]; rib.shape = rib.shape.cut(_grow(wh.shape, 0.001, ((1, 0, 0), (0, 0, 1))))   # 2) notch the wing root rib around the stowed wheel + 1.0 mm (leaves a 2 mm class cap; structure to approve)
            # 3) well doubler GER-117 re-seated on the wing lower skin inner face (cadasm/g2/rc8/doubler.py; the old flat plate sat 9-11 mm below the skin), then the hardware, rib and foam are cut around it
            from .g2.rc8 import doubler as _db
            wd.shape = _db.doubler(c, 1 if sd == "R" else -1)
            for hw in ("GER-103", "GER-102", "GER-107"): wd.shape = _safe_cut(wd.shape, _grow(byid[hw+sd].shape, 0.0003), name=wd.pid+" vs "+hw)      # hardware keeps its place, the doubler is notched (structure to check the notches)      # mass stays at the booked 0.028 kg (incl. the 6-ply rim)
            cutter = _db.doubler(c, 1 if sd == "R" else -1, ts=0.00075-0.0006, t=0.0016+0.0006)      # 0.6 mm deeper than the doubler so no face of the cutter lies within tolerance of the skin-facing faces of the foam/rib
            rib.shape = _safe_cut(rib.shape, cutter, name=rib.pid)
            if os.environ.get("G3_RIBWELL", "1") == "1":   # structure PR 149 sec 14.1: the rib lower return flange must land wholly on the 6-ply rim, so the root rib is cut by the well cylinder (r 28.5 mm) over its full height, not only above z 0 (the lower half used to run to the wheel envelope, inside the hole)
                rib.shape = _safe_cut(rib.shape, cq.Workplane("XY").circle(0.0285).extrude(0.10).translate((2.085, (1 if sd == "R" else -1)*0.115, -0.05)), name=rib.pid+" well")
            if os.environ.get("G3_PADUP", "1") == "1":   # local 6-ply pad-up over the front sector of the well rim (notches within 12 mm of the well edge), cut around hardware, ribs, foam
                pu = _db.padup(c, 1 if sd == "R" else -1)
                for hw in ("GER-103", "GER-102", "GER-104", "GER-105"):   # GER-107 does not touch the pad (0.0 mm3; its 0.3 mm grown copy made the boolean fail)
                    if hw+sd in byid: pu = _cut_any(pu, _grow(byid[hw+sd].shape, 0.0003), name="pad vs "+hw)
                for q in (rib, byid["WNG-%s32" % h], byid["WNG-%s21" % h]): pu = _cut_any(pu, q.shape, name="pad vs "+q.pid)
                newpads.append(Part("GER-117P"+sd, "Well doubler local pad-up %s (6 plies, 0.75 mm, front sector r 28-40 mm, az 135-240 deg)" % sd, "GER", pu, "CFRP_QI", mass_kg=0.0009*1.0, status="DEFINED", source="structure PR 149 sec 14.1: pad-up where the GER-102/103/107 notches come within 12 mm of the well edge (+0.0003 kg per notch, 3 notches); cadasm/g2/rc8/doubler.padup", layup="6 plies QI 0.125 mm, same hot film as the doubler", tol="+/-0.2 mm", bom="S22"))
                byid["WNG-%s41" % h].shape = _safe_cut(byid["WNG-%s41" % h].shape, pu, name="foam vs pad")
            for wp in ("WNG-%s21" % h, "WNG-%s32" % h): byid[wp].shape = _safe_cut(byid[wp].shape, cutter, name=wp)      # front spar web and rib 2 also stand on the doubler          # rib stands on the doubler (its lower return flange lands on the doubler rim)
            for pid in (("WNG-%s41" % h,) if os.environ.get("G3_FOAMCUT", "1") == "1" else ()):
                print("foam", pid, byid[pid].shape.val().isValid(), round(byid[pid].shape.val().Volume()*1e6, 2), flush=True); byid[pid].shape = _safe_cut(byid[pid].shape, cutter, name=pid)
    parts += newpads if 'newpads' in dir() else []
    if c.isG2 and os.environ.get("G3_RC8") == "1" and os.environ.get("G3_FIXES", "1") == "1":   # rc8 close-out (this thread): root-rib return flanges, pad insert cut from the fuselage core
        from .g2.rc8 import ribflange
        byid = {p.pid: p for p in parts}; new = []
        for sd in ("R", "L"):
            h = "1" if sd == "R" else "2"; fl = ribflange.flanges(byid["WNG-%s31" % h].shape, 1 if sd == "R" else -1, h)
            for pid, nm, sh, kg, info in fl:
                new.append(Part(pid, nm, "WNG", sh, "CFRP_QI", mass_kg=kg, status="DEFINED", source="structure PR 149 sec 13: 6-ply C/L return flange, 8 mm wide, 0.75 mm, bonded to both skins and onto the well doubler rim; cadasm/g2/rc8/ribflange.py "+info,
                                layup="6 plies x 0.125 mm folded from the rib web laminate, film adhesive to both skins", tol="+/-0.2 mm", bom="S22"))
            for p in parts:
                if p.pid.startswith("WNG-%s41" % h):
                    for q in new:
                        if q.pid.endswith(sd): p.shape = p.shape.cut(q.shape)
            for q in new:
                if q.pid.endswith(sd): q.shape = q.shape.cut(byid["GER-103"+sd].shape)      # flange keeps off the wheel knuckle block (0.06 cm3 overlap in the first build)
                if q.pid.endswith(sd):
                    for pu in parts:
                        if pu.pid == "GER-117P"+sd: pu.shape = _cut_any(pu.shape, q.shape, name="pad vs flange")      # the pad-up stops at the rib flanges
        parts += new
        ins = os.path.join(G3_DIR_BRACE, "BRC-502_insert_R.step")
        if os.path.exists(ins):
            for sd in ("R", "L"):
                sh = cq.importers.importStep(ins).val(); sh = sh.mirror("XZ") if sd == "L" else sh; sh = cq.Workplane("XY").add(sh.scale(1.0/1000.0))
                for p in parts:
                    if p.pid.startswith("FUS-") and p.shape.val().BoundingBox().xmax > 1.7:
                        try: p.shape = p.shape.cut(sh)
                        except Exception: pass
        for q in parts:      # the anchor clevis base is bonded into the pad zone: the body shell parts are cut around it (0.81 cm3 overlap of PR 159, this thread)
            if q.pid.startswith("GER-B302"):
                for p in parts:
                    if p.pid.startswith("FUS-") and p.shape.val().BoundingBox().xmax > 1.7:
                        try: p.shape = p.shape.cut(q.shape)
                        except Exception: pass
    if c.isG2 and getattr(c, "chute_cut", None) is not None:
        for p in parts:
            if p.pid.startswith("FUS-1"): p.shape = p.shape.cut(c.chute_cut)
        _cs = [q.shape for q in parts if q.pid in ("FUS-404", "GER-701")]
        for p in parts:
            if p.pid.startswith("FUL-1"):
                for q in _cs: p.shape = p.shape.cut(q)    # fuel bags re-cut around the chute pack and its rim frame
    if c.isG2:   # rear spar web slots for the elevon pushrods
        for p in parts:
            if p.pid.startswith(("WNG-122", "WNG-222")):
                for q in parts:
                    if q.pid.startswith(("AVN-PRI", "AVN-PRC")) and q.pid[-1] == ("R" if p.pid[4] == "1" else "L"):
                        b = q.shape.val().BoundingBox(); slot = cq.Workplane("XY").box(0.004, 0.006, 0.004).translate((0.5*(b.xmin+b.xmax)-0.0 if False else b.xmin+0.004, 0.5*(b.ymin+b.ymax), 0.0))
                        p.shape = p.shape.cut(slot)
    if c.isG2:   # round 3: spanwise outboard-elevon rod runs through lightening holes in the box ribs (never through the fin)
        for q in [q for q in parts if q.pid.startswith("AVN-PRS")]:
            b = q.shape.val().BoundingBox(); hole = cq.Workplane("XY").box(0.004, b.ymax-b.ymin, 0.004).translate((0.5*(b.xmin+b.xmax), 0.5*(b.ymin+b.ymax), 0.0))
            for p in parts:
                if p.pid.startswith(("WNG-13", "WNG-23")) and (p.pid[4] == "1") == (q.pid[-1] == "R"):
                    try: p.shape = p.shape.cut(hole)
                    except Exception: pass
    shafts = {p.pid[4]: p for p in parts if p.pid.startswith("CAN-") and p.pid.endswith("03")}
    for p in parts:
        if p.pid.startswith("CAN-") and p.pid.endswith("02") and p.pid[4] in shafts: p.shape = p.shape.cut(shafts[p.pid[4]].shape)
    if c.isG:
        import cadquery as cq
        sw = [p for p in parts if p.pid in ("AVN-FC", "AVN-PDB", "AVN-ADN", "AVN-FTS", "AVN-GNA", "AVN-RX", "AVN-PKA", "AVN-PKB", "AVN-PKE", "AVN-VTX")]
        d = c.swell["door"]; strip = cq.Workplane("XY").box(d["x1"]-d["x0"], d["w"]+0.004, 0.2).translate((0.5*(d["x0"]+d["x1"]), 0, -0.1))
        v0 = sum(p.volume() for p in parts if p.pid.startswith("FUL-10"))
        cutter = strip
        for b in sw: cutter = cutter.union(b.shape.faces(">X").workplane().rect(0.001, 0.001).extrude(0.0001) if False else b.shape)
        for p in parts:
            if p.pid.startswith("FUL-11"): p.shape = p.shape.cut(cutter)          # bulkhead notches for the avionics boxes and the nose-gear bay (design intent)
            if p.pid.startswith("FUL-10"):
                p.shape = p.shape.cut(cutter)
                for q in parts:
                    if q.pid in ("FUS-401", "FUS-402", "FUS-403"): p.shape = p.shape.cut(q.shape)
        v1 = sum(p.volume() for p in parts if p.pid.startswith("FUL-10"))
        # usable fuel volume: bag volume minus 3 % unusable (ASSUMED), Jet-A 0.80 kg/L
        _fp = [p for p in parts if p.pid.startswith("FUL-10")]; _cx = sum(p.volume()*p.shape.val().Center().x for p in _fp)/sum(p.volume() for p in _fp)
        c.g0_fuel = dict(centroid_x_m_full_bag=_cx, bag_annulus_L_before_cuts=v0*1e3, bag_annulus_L_after_cuts=v1*1e3, usable_L=v1*1e3*0.97, kg_jetA=v1*1e3*0.97*0.80, kg_needed=c.P.get("fuel_kg", 5.5))
    from . import cots; cots.annotate(parts)
    ids = [p.pid for p in parts]; assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    return parts

def export_step(parts, outdir=None):
    d = os.path.join(outdir or OUT, "step"); os.makedirs(d, exist_ok=True)
    asm = cq.Assembly(name="SSRC1_RevE_airframe")
    for p in parts:
        cq.exporters.export(p.shape, os.path.join(d, "%s.step" % p.pid))
        asm.add(p.shape, name="%s %s" % (p.pid, p.name), color=cq.Color(*COLORS.get(p.group, (0.5, 0.5, 0.5))))
    asm.save(os.path.join(d, "SSRC1_RevE_assembly.step"))
    return d
