"""Drawing set generator: numbered sheets -> out/drawings/*.pdf + combined PDF with bookmarks. Views by OCC hidden-line removal and plane sections of the real solids."""
import os, json, time, datetime
import numpy as np, cadquery as cq
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from .sheet import *
from .hlr import project

GROUP_NAMES = dict(FUS="Fuselage structure", INL="Inlet and duct", PRP="Propulsion installation and hot section", WNG="Wing", CAN="Canard", FIN="Tip fins", GER="Landing gear", FUL="Fuel system", AVN="Avionics, servos and power")
ASM_NO = dict(FUS="D-110", INL="D-120", PRP="D-130", FUL="D-140", WNG="D-150", CAN="D-160", FIN="D-170", GER="D-180", AVN="D-190")

def fmt_m(v): return "%.2f in (%.0f mm)" % (v*IN, v*1e3)

def plane_sections(parts, axis, val, ids=None):
    """Return [(part, [Nx3x2 triangle arrays])] of the section of each part by the plane axis=val. Section coordinates: axis 'y' -> (x, z); axis 'x' -> (y, z)."""
    out = []
    n = {"x": (1, 0, 0), "y": (0, 1, 0)}[axis]; ia = {"x": 0, "y": 1}[axis]
    for p in parts:
        bb = p.bbox()
        if not (bb[ia] <= val <= bb[ia+3]): continue
        base = [0, 0, 0]; base[ia] = val
        pl = cq.Face.makePlane(8, 8, basePnt=tuple(base), dir=n)
        try: r = p.solid().intersect(pl)
        except Exception: continue
        tris = []
        for f in r.Faces():
            try: v, t = f.tessellate(0.00025, 0.3)
            except Exception: continue
            if len(v) == 0: continue
            V = np.array([[q.x, q.y, q.z] for q in v]); 
            if axis == "y": uv = V[:, [0, 2]]
            else: uv = V[:, [1, 2]]
            for a, b, c_ in t: tris.append(uv[[a, b, c_]])
        if tris: out.append((p, tris))
    return out

def draw_sections(v, secs, lw=0.25):
    for p, tris in secs:
        pc = PolyCollection([v_.P_ for v_ in []] if False else [np.c_[v.ox+t[:, 0]*v.s, v.oy+t[:, 1]*v.s] for t in tris], facecolors=GRP.get(p.group, "#999"), edgecolors=GRP.get(p.group, "#999"), linewidths=lw, zorder=3, alpha=0.9)
        v.sh.ax.add_collection(pc)

def extents(polys):
    a = np.vstack(polys); return a.min(0), a.max(0)

def info_table(sh, p, x, y, w=5.2):
    rows = [("PART NO", p.pid), ("NAME", p.name[:62]), ("MATERIAL", "%s (%.0f kg/m3)" % (p.mat, p.rho_eq or MATS_RHO(p.mat))), ("MASS", lb_kg(p.mass())), ("VOLUME", "%.1f cm3" % (p.volume()*1e6)),
            ("SOURCING", ("%s %s" % (p.sourcing, p.pn))[:80]), ("PROCESS", p.process[:80]), ("PROCESS (cont.)", p.process[80:160]), ("COTS ALTERNATIVE" if p.alt else "", p.alt[:80]), ("GEOMETRY", p.status), ("BILL OF MASS", p.bom or "-"), ("TOLERANCES", p.tol[:70] or "-"), ("LAYUP / CONSTRUCTION", ""), ("", p.layup[:78]), ("", p.layup[78:156]), ("SOURCE", ""), ("", p.source[:78]), ("", p.source[78:156]), ("", p.source[156:234])]
    cy = y
    for k, vtxt in rows:
        if not k and not vtxt: continue
        sh.ax.text(x, cy, k, fontsize=5.2, fontfamily=MONO, color=MUTED, va="top"); sh.ax.text(x+1.35, cy, vtxt, fontsize=5.6, fontfamily=MONO, color=INK, va="top"); cy -= 0.145
    return cy

def MATS_RHO(m):
    from .geo import MATS; return MATS[m][0]

def draw_part_sheet(p, num, no, twin, params_hash, shname_total):
    sh = Sheet(num, "%s  %s" % (p.pid, p.name), "A", params_hash, shname_total, subtitle=GROUP_NAMES.get(p.group, ""))
    shp = p.solid(); bb = p.bbox(); L, Wd, Hh = bb[3]-bb[0], bb[4]-bb[1], bb[5]-bb[2]
    revolved = p.pid.startswith(("FUS-1", "INL-10", "PRP-1", "FUL-1", "GER-401", "PRP-12"))
    Wd_a = sh.W-1.0; Hd_a = sh.H-0.3-0.55-0.2-2.55-0.25    # drawing area above the table
    gapw = 0.9
    needW = L*1.0+(Wd)*1.0; needH = (Wd+Hh) if not revolved else (2*Hh)
    s_max = min((Wd_a-gapw-1.4)/max(L+Wd, 1e-3), (Hd_a-gapw-0.5)/max(needH, 1e-3), 40.0)
    s, lab = nice_scale(max(s_max, 0.05)); sh.set_scale(lab)
    vis = {}
    for vw in ("top", "side", "front"): 
        try: vis[vw] = project(shp, vw, n=14)
        except Exception as e: vis[vw] = ([], [])
    x0 = 0.3+0.6; ytop = sh.H-0.3-0.55-0.5
    # side view (u=x, v=z): placed top-left if revolved else under the top view
    def place(vw, ox, oy):
        v = View(sh, ox, oy, s); vs, hd = vis[vw]
        (None if revolved else v.lines(hd, color=MUTED, lw=0.25, ls=(0, (2, 2)), z=2)); v.lines(vs, color=INK, lw=0.4)
        return v
    if revolved:
        oy_side = ytop-Hh*s-0.2-bb[5]*s+0.0
        vs = place("side", x0-bb[0]*s, ytop-bb[5]*s)
        vf = place("front", x0+L*s+gapw+(-bb[1]*s), ytop-bb[5]*s)
        vs.dim((bb[0], bb[2]), (bb[3], bb[2]), 0.28, "L = "+fmt_m(L)); vs.dim((bb[3], bb[2]), (bb[3], bb[5]), 0.3, "H = "+fmt_m(Hh), side=-1)
        vf.dim((bb[1], bb[2]), (bb[4], bb[2]), 0.28, "W = "+fmt_m(Wd)); 
        vs.text((bb[0]+bb[3])/2, bb[5]+0.0, "SIDE", color=BLUE, va="bottom", size=6); vf.text((bb[1]+bb[4])/2, bb[5], "FRONT (looking aft)", color=BLUE, va="bottom", size=6)
    else:
        vt = place("top", x0-bb[0]*s, ytop-bb[4]*s)
        vs = place("side", x0-bb[0]*s, ytop-Wd*s-gapw-bb[5]*s)
        vf = place("front", x0+L*s+gapw-bb[1]*s, ytop-bb[5]*s)
        vt.dim((bb[0], bb[1]), (bb[3], bb[1]), 0.26, "L = "+fmt_m(L)); vt.dim((bb[3], bb[1]), (bb[3], bb[4]), 0.3, "W = "+fmt_m(Wd), side=-1)
        vs.dim((bb[3], bb[2]), (bb[3], bb[5]), 0.3, "H = "+fmt_m(Hh), side=-1)
        vt.text((bb[0]+bb[3])/2, bb[4], "TOP", color=BLUE, va="bottom", size=6); vs.text((bb[0]+bb[3])/2, bb[5], "SIDE", color=BLUE, va="bottom", size=6); vf.text((bb[1]+bb[4])/2, bb[5], "FRONT", color=BLUE, va="bottom", size=6)
    info_table(sh, p, 0.5, 2.7)
    if twin: sh.ax.text(sh.W-0.5, 2.7, twin, fontsize=6, fontfamily=MONO, color=AMBER, ha="right", va="top")
    sh.ax.text(sh.W-0.5, 2.5, "Position: x %.3f..%.3f m  y %.3f..%.3f m  z %.3f..%.3f m (body axes, nose = 0)" % (bb[0], bb[3], bb[1], bb[4], bb[2], bb[5]), fontsize=5, fontfamily=MONO, color=MUTED, ha="right", va="top")
    return sh

def save(sh, path):
    sh.fig.savefig(path, format="pdf"); plt.close(sh.fig)

# ---------------------------------------------------------------------------------------------- assembly-level sheets
def sheet_ga(c, parts, ph, nt, no):
    sh = Sheet(no, "General arrangement", "B", ph, nt, subtitle="Side, top and front views of the airframe, %s (canard-delta, single engine, tip fins)" % ("Rev G.2 rc6" if c.isG2 else "Rev E.6")); L = c.L
    W, Hh = sh.W, sh.H
    spanw = c.w["semi"]*2; hfin_up = max([f["height_m"] for f in c.tipfins]+[0.2]); 
    s, lab = nice_scale(min((W-1.6)/L, 5.0)); sh.set_scale(lab)
    ox = 0.8; ys = Hh-1.9
    xs = np.linspace(0, L, 200); r = np.array([c.r_oml(x) for x in xs]); rd = np.array([c.r_env(x) for x in xs])
    # side view
    v = View(sh, ox, ys, s)
    v.sh.ax.plot(ox+xs*s, ys+r*s, color=INK, lw=0.8); v.sh.ax.plot(ox+xs*s, ys-r*s, color=INK, lw=0.8)
    v.sh.ax.plot(ox+xs*s, ys+rd*s, color=MUTED, lw=0.4, ls="--"); v.sh.ax.plot(ox+xs*s, ys-rd*s, color=MUTED, lw=0.4, ls="--")
    # engine, wing root lens, canard, fins, gear in side view from parts bboxes
    for p in parts:
        bb = p.bbox()
        if p.pid.startswith(("PRP-101",)): v.fill(np.array([[bb[0], -c.r_cas], [bb[3], -c.r_cas*0.7], [bb[3], c.r_cas*0.7], [bb[0], c.r_cas]]), "#F4D6CF", alpha=0.6)
    for p in parts:
        if p.pid.startswith(("FIN-")) and p.pid.endswith("01"):
            vs_, hd = project(p.solid(), "side", 14); v.lines(vs_, color=GRP["FIN"], lw=0.7)
        if p.pid.startswith(("WNG-111", "CAN-101", "GER-")): 
            vs_, hd = project(p.solid(), "side", 14); v.lines(vs_, color=GRP.get(p.group), lw=0.6)
    v.dim((0, -c.r_oml(L/2)-0.02), (L, -c.r_oml(L/2)-0.02), 0.45, "OVERALL LENGTH "+fmt_m(L))
    for x, lbl in ((c.w["x0"], "wing LE root"), (c.w["x0"]+c.w["cr"], "wing TE"), (c.cn["x_le_root_m"], "canard LE"), (c.x_face, "engine face"), (c.x_exit, "nozzle exit")):
        v.sh.ax.plot([ox+x*s]*2, [ys-0.9, ys+0.75], color=BORDER, lw=0.5, zorder=1); v.text(x, 0.75/s-0.0, "%s\nx=%.2f in" % (lbl, x*IN), size=5, color=MUTED, va="bottom")
    v.text(L/2, 0.7/s+0.25/s, "SIDE VIEW", color=BLUE, size=7)
    # top view
    yt = ys-1.9; vt = View(sh, ox, yt, s)
    vt.sh.ax.plot(ox+xs*s, yt+r*s, color=INK, lw=0.8); vt.sh.ax.plot(ox+xs*s, yt-r*s, color=INK, lw=0.8)
    for p in parts:
        if p.pid.startswith(("WNG-111", "WNG-211", "WNG-17", "WNG-27", "CAN-101", "CAN-201", "WNG-151", "WNG-251")):
            vs_, hd = project(p.solid(), "top", 14); vt.lines(vs_, color=GRP.get(p.group), lw=0.6)
        if p.pid.startswith("FIN-") and p.pid.endswith("01"):
            vs_, hd = project(p.solid(), "top", 14); vt.lines(vs_, color=GRP["FIN"], lw=0.6)
        if p.pid.startswith("GER-") and "wheel" in p.name.lower():
            vs_, hd = project(p.solid(), "top", 14); vt.lines(vs_, color=GRP["GER"], lw=0.6)
    sp = c.w["semi"]; vt.dim((c.w["x0"]+c.w["cr"]+0.05, -sp), (c.w["x0"]+c.w["cr"]+0.05, sp), 0.45, "WING SPAN "+fmt_m(2*sp), side=-1)
    vt.dim((c.cn["x_le_root_m"]-0.02, -c.cn["semi_m"]), (c.cn["x_le_root_m"]-0.02, c.cn["semi_m"]), 0.45, "CANARD SPAN "+fmt_m(2*c.cn["semi_m"]), side=1)
    vt.dim((c.w["x0"], 0.0-0.0), (c.w["x0"]+c.w["cr"], 0.0), 0.3, "ROOT CHORD "+fmt_m(c.w["cr"]), side=1)
    vt.text(L/2, 0.45/s, "TOP VIEW", color=BLUE, size=7)
    # front view
    xf_ = W-3.2; yf = Hh-4.2; vf = View(sh, xf_, yf, s*1.0)
    th = np.linspace(0, 2*np.pi, 80); R = c.r_oml(1.9)
    sh.ax.plot(xf_+R*np.cos(th)*s, yf+R*np.sin(th)*s, color=INK, lw=0.8)
    for p in parts:
        if p.pid.startswith(("WNG-111", "WNG-211", "CAN-101", "CAN-201", "GER-")) or (p.pid.startswith("FIN-") and p.pid.endswith("01")):
            vs_, hd = project(p.solid(), "front", 14); vf.lines(vs_, color=GRP.get(p.group), lw=0.6)
    hmax = max(f["height_m"] for f in c.tipfins); 
    vf.dim((-sp, -0.27), (sp, -0.27), 0.0+0.3, "SPAN "+fmt_m(2*sp), side=-1)
    vf.text(0, 0.36, "FRONT VIEW", color=BLUE, size=7)
    # key data table
    rows = [("Length", fmt_m(L)), ("Wing area", "%.3f m2 (%.2f ft2)" % (c.w["area"], c.w["area"]*10.7639)), ("Wing span", fmt_m(2*sp)), ("Canard area", "%.3f m2" % c.cn["area_m2"]),
            ("Tip fins", "%d, height up %.0f mm, down %.0f mm" % (len(c.tipfins), max(f["height_m"] for f in c.tipfins)*1e3, min(f["height_m"] for f in c.tipfins)*1e3)),
            ("Engine", ("JetCat P550 + ABM-1 afterburner module, face x=%.3f m" if c.isG2 else "JetCat P1000-PRO, face x=%.3f m") % c.x_face), ("Design Mach / alt", ("1.05 / 8000 m (rc6 dash point; master file still says %.2f / %.0f m, Rev E basis)" if c.isG2 else "%.1f / %.0f m") % (c.m["design_mach"], c.m["design_altitude_m"])), ("Dash CG (master)", ("x = %.3f m (Rev E master value, NOT rc6: see rc6_cg_curve.csv)" if c.isG2 else "x = %.3f m") % c.m["cg"]["x_dash_m"]), ("MTOW rule", "25.0 kg (Boom 3.1)")]
    table(sh, 0.6, 2.1, rows, [1.4, 3.4], hdr=("ITEM", "VALUE"), title="TBL D-001.1  KEY DIMENSIONS")
    return sh

def sheet_inboard(c, parts, ph, nt, no):
    sh = Sheet(no, "Inboard profile (section y = 0)", "B", ph, nt, subtitle="Centreline section of every part crossed by the plane; off-axis items shown as dashed bounding boxes")
    L = c.L; s, lab = nice_scale((sh.W-1.4)/L); sh.set_scale(lab); ox = 0.7; oy = sh.H/2+0.2; v = View(sh, ox, oy, s)
    secs = plane_sections(parts, "y", 0.0); draw_sections(v, secs)
    cut = {p.pid for p, _ in secs}
    for p in parts:
        if p.pid in cut: continue
        bb = p.bbox()
        if p.group in ("WNG", "FIN", "CAN", "GER", "AVN"):
            v.lines([np.array([[bb[0], bb[2]], [bb[3], bb[2]], [bb[3], bb[5]], [bb[0], bb[5]], [bb[0], bb[2]]])], color=GRP.get(p.group), lw=0.35, ls=(0, (2, 2)), z=2)
    xs = np.linspace(0, L, 200); r = np.array([c.r_oml(x) for x in xs])
    for zn, x0, x1 in c.zones():
        sh.ax.plot([ox+x0*s]*2, [oy-0.8, oy+0.8], color=BORDER, lw=0.5, zorder=1); v.text((x0+x1)/2, 0.85/s, zn, color=BLUE, size=6)
    v.dim((0, -0.16), (L, -0.16), 0.5, "FUSELAGE LENGTH "+fmt_m(L))
    for x0, x1, lab_ in ((0.30, c.x_face-0.15, "fuel bay"), (c.x_face, c.x_exit, "engine")):
        v.dim((x0, 0.135), (x1, 0.135), 0.25, "%s %s" % (lab_, fmt_m(x1-x0)), side=-1)
    # legend
    lx = 0.7; ly = 1.7
    for k, (g, nm) in enumerate(GROUP_NAMES.items()):
        sh.ax.add_patch(plt.Rectangle((lx+(k % 5)*3.2, ly-(k//5)*0.22), 0.14, 0.1, fc=GRP[g], ec="none")); sh.ax.text(lx+(k % 5)*3.2+0.2, ly+0.05-(k//5)*0.22, "%s  %s" % (g, nm), fontsize=5.5, fontfamily=MONO, va="center")
    sh.ax.text(0.7, 1.0, "FINDING: in the avionics bays and the fuel annulus the free radial gap between duct and skin is only 0.4-0.5 in (11-13 mm); the avionics envelopes (batteries 50 mm, flight computer 30 mm tall) cannot sit there. See D-007.", fontsize=6, fontfamily=MONO, color=AMBER)
    return sh

def sheet_stations(c, parts, ph, nt, no, xs, part_no):
    sh = Sheet(no, "Station cuts %d/2" % part_no, "B", ph, nt, subtitle="Sections normal to the x axis, looking aft; free annulus = OML skin to duct or engine casing"); sh.set_scale("1:2")
    s = IN/2; cols = 2; k = 0
    for x in xs:
        ox = 3.2+(k % cols)*7.8; oy = sh.H-3.3-(k//cols)*4.1
        v = View(sh, ox, oy, s); secs = plane_sections(parts, "x", x); draw_sections(v, secs, lw=0.4)
        R = c.r_oml(x); rd = c.r_env(x); sk = None
        v.dim((-R, 0), (R, 0), 0.0+0.001, None, side=-1) if False else None
        v.dim((-R, -R), (R, -R), 0.2, "OML dia "+fmt_m(2*R)); v.dim((rd, 0), (rd, 0.0001), 0.0001, "") if False else None
        v.dim((0, 0), (R, 0), 0.0, "") if False else None
        v.dim((-rd, rd*0.0), (rd, 0.0), 0.0 if False else 0.0001, "") if False else None
        sh.ax.text(ox+R*s+0.15, oy+R*s-0.05, "STA x = %.3f m (%.1f in)\nOML r %.1f mm\nduct/casing r %.1f mm\nfree gap %.1f mm" % (x, x*IN, R*1e3, rd*1e3, (R-rd)*1e3), fontsize=5.5, fontfamily=MONO, va="top")
        names = sorted({p.pid.split("-")[0] for p, _ in secs}); sh.ax.text(ox, oy-R*s-0.55, "cut: "+", ".join(sorted({p.pid for p, _ in secs})[:9]), fontsize=4.6, fontfamily=MONO, color=MUTED, ha="center")
        k += 1
    return sh

def sheet_text(no, title, ph, nt, lines, size="A", subtitle="", cols=None):
    sh = Sheet(no, title, size, ph, nt, subtitle=subtitle); y = sh.H-1.2
    for ln in lines:
        sh.ax.text(0.6, y, ln, fontsize=6.2, fontfamily=MONO, color=INK, va="top"); y -= 0.17
        if y < 1.5: break
    return sh

def sheet_assembly(c, parts, grp, no, ph, nt):
    sel = [p for p in parts if p.group == grp]; sh = Sheet(no, "Assembly: " + GROUP_NAMES[grp], "B", ph, nt, subtitle="%d parts; views by hidden-line removal of the solids, parts list below" % len(sel))
    comp = cq.Compound.makeCompound([p.solid() for p in sel]); bb = comp.BoundingBox(); L, Wd, Hh = bb.xlen, bb.ylen, bb.zlen
    s_max = min((sh.W-1.6)/(L+Wd+0.4), (sh.H-5.8)/(Wd+Hh+0.3)); s, lab = nice_scale(max(s_max, 0.05)); sh.set_scale(lab)
    ox = 0.8-bb.xmin*s; ytop = sh.H-1.2
    res = {}
    for vw in ("top", "side", "front"):
        try: res[vw] = project(comp, vw, n=10)
        except Exception: res[vw] = ([], [])
    def draw(vw, ox_, oy_):
        v = View(sh, ox_, oy_, s); v.lines(res[vw][1][:400], color=MUTED, lw=0.15, ls=(0, (2, 2)), z=2); v.lines(res[vw][0], color=GRP[grp], lw=0.45); return v
    vt = draw("top", ox, ytop-bb.ymax*s); vs = draw("side", ox, ytop-Wd*s-0.7-bb.zmax*s); vf = draw("front", 0.8+L*s+0.9-bb.ymin*s, ytop-bb.zmax*s)
    vt.dim((bb.xmin, bb.ymin), (bb.xmax, bb.ymin), 0.25, "L "+fmt_m(L)); vt.dim((bb.xmax, bb.ymin), (bb.xmax, bb.ymax), 0.3, "W "+fmt_m(Wd), side=-1)
    vs.dim((bb.xmax, bb.zmin), (bb.xmax, bb.zmax), 0.3, "H "+fmt_m(Hh), side=-1)
    vt.text((bb.xmin+bb.xmax)/2, bb.ymax, "TOP", color=BLUE, va="bottom", size=6); vs.text((bb.xmin+bb.xmax)/2, bb.zmax, "SIDE", color=BLUE, va="bottom", size=6); vf.text((bb.ymin+bb.ymax)/2, bb.zmax, "FRONT", color=BLUE, va="bottom", size=6)
    rows = []
    for p in sel:
        rows.append((p.pid, p.name[:42], p.mat, "%.3f" % p.mass(), p.sourcing[:5]+(" *" if p.alt else "")))
    # fit table in two columns if long
    rowsA = rows[:26]; rowsB = rows[26:52]
    table(sh, 0.5, 3.0, rowsA, [0.75, 3.2, 1.0, 0.55, 0.8], hdr=("ITEM", "DESCRIPTION", "MATERIAL", "kg", "SOURCE"), size=5.0, rh=0.105, title="TBL %s.1  PARTS LIST (%d)" % (no, len(rows)))
    if rowsB: table(sh, 6.7, 3.0, rowsB, [0.75, 3.2, 1.0, 0.55, 0.8], hdr=("ITEM", "DESCRIPTION", "MATERIAL", "kg", "SOURCE"), size=5.0, rh=0.105)
    sh.ax.text(sh.W-0.5, 3.0, "TOTAL %s" % lb_kg(sum(p.mass() for p in sel)), fontsize=6.5, fontfamily=MONO, color=BLUE, ha="right", va="bottom")
    return sh

# ---------------------------------------------------------------------------------------------- driver
def geometry_gaps(c, parts):
    """Parts with no workstream-defined geometry or that do not fit: (item, finding). Fit test uses the free radial gap between skin and duct/engine."""
    out = []
    gap_z2 = np.mean([c.r_oml(x)-c.r_env(x) for x in np.linspace(0.35, 1.0, 20)])
    for p in parts:
        if p.group == "AVN" and p.status == "ENVELOPE":
            bb = p.bbox(); dz = bb[5]-bb[2]
            if p.pid.startswith(("AVN-Y01", "AVN-Y02")):
                x = 0.5*(bb[0]+bb[3]); y = 0.5*(bb[1]+bb[4]); th = 4*c.w["tc"]*c.wing_c(abs(y))*0.5*0.5*0.5 if False else 4*c.w["tc"]*c.wing_c(abs(y))*0.25
                if dz > th: out.append((p.pid, "servo box %.0f mm tall in a wing section %.0f mm thick at that station" % (dz*1e3, th*1e3)))
            elif p.pid.startswith(("AVN-P0", "AVN-Y16", "AVN-Y2")): pass
            else:
                x = 0.5*(bb[0]+bb[3]); g = c.r_oml(x)-c.r_env(x)
                if dz > g-0.003: out.append((p.pid, "box %.0f x %.0f x %.0f mm needs %.0f mm radial depth, free annulus is %.0f mm (skin and duct wall removed)" % ((bb[3]-bb[0])*1e3, (bb[4]-bb[1])*1e3, dz*1e3, dz*1e3, (g-0.0015-0.0003)*1e3)))
    return out

def build_all(c, parts, mc, inter, out):
    t0 = time.time(); dd = os.path.join(out, "drawings"); os.makedirs(dd, exist_ok=True)
    ph = c.params_hash; today = datetime.date.today().isoformat()
    by = {p.pid: p for p in parts}
    # part sheet list with twin dedupe
    plist = []
    for p in parts:
        if p.group == "AVN": continue
        if p.pid.startswith("WNG-2"): continue          # left wing parts are mirror images of WNG-1xx
        twin = None
        if p.pid.startswith("WNG-1"): twin = "L hand: WNG-2%s is the mirror image (same drawing, opposite hand)" % p.pid[5:]
        if p.pid in ("CAN-201", "CAN-202", "CAN-203"): continue
        if p.pid.startswith("CAN-1"): twin = "L hand: CAN-2%s is the mirror image" % p.pid[5:]
        if p.pid.startswith("GER-") and p.pid[4] == "2": continue
        if p.pid.startswith("FIN-") : twin = "4 tip fins: up R/L and down R/L are separate parts (see parts list D-170)"
        if p.pid.startswith("GER-1") and p.pid[5:] in ("01", "02"): twin = "R hand; GER-2%s is the L hand mirror" % p.pid[5:]
        plist.append((p, twin))
    asm_groups = list(GROUP_NAMES)
    fixed = [("D-000", "Drawing index and tree"), ("D-001", "General arrangement"), ("D-002", "Three-view"), ("D-003", "Inboard profile"), ("D-004", "Station cuts 1/2"), ("D-005", "Station cuts 2/2"),
             ("D-006", "Mass, CG and bill-of-mass reconciliation"), ("D-007", "Geometry gaps, fit findings and interference register"), ("D-008", "COTS and custom parts register")]
    sheets = list(fixed)+[(ASM_NO[g], "Assembly: "+GROUP_NAMES[g]) for g in asm_groups]
    pnums = {}
    for i, (p, tw) in enumerate(plist):
        pnums[p.pid] = "D-%d" % (200+i); sheets.append((pnums[p.pid], "%s %s" % (p.pid, p.name)))
    nt = len(sheets); idx = {no: i+1 for i, (no, _) in enumerate(sheets)}; files = []
    def put(sh, no, title): 
        path = os.path.join(dd, "%s.pdf" % no); save(sh, path); files.append((no, title, path))
    # index
    lines = ["DRAWING TREE", "", "D-0xx  Layout and analysis sheets", "D-1xx  Assembly drawings (one per system)", "D-2xx  Detail drawings (one per part number; left-hand parts are mirror images)", "",
             "Part-number scheme  GGG-NNN:  FUS fuselage, INL inlet, PRP propulsion, FUL fuel, WNG wing, CAN canard, FIN fins, GER gear, AVN avionics (envelopes only, see D-007)", "", "No.      Sheet   Title"]
    for no, tt in sheets: lines.append("%-8s %-7s %s" % (no, "%d/%d" % (idx[no], nt), tt[:100]))
    sh = Sheet("D-000", "Drawing index and tree", "A", ph, (1, nt), subtitle="Master %s, master \"%s\", params file %s, generated %s" % (ph, c.m.get("name", "?"), c.m.get("params_file", "?"), today))
    ypos = sh.H-1.15
    for ln in lines:
        sh.ax.text(0.6, ypos, ln, fontsize=5.4, fontfamily=MONO, color=INK if not ln.startswith(("D-0", "D-1", "D-2")) or ln.startswith(("D-0xx", "D-1xx", "D-2xx")) else INK, va="top"); ypos -= 0.125
        if ypos < 1.5: break
    put(sh, "D-000", "Drawing index"); 
    # a continuation of the index for long lists
    if ypos < 1.5:
        rest = lines[int((sh.H-1.15-1.5)/0.125):]
    sh = sheet_ga(c, parts, ph, (idx["D-001"], nt), "D-001"); put(sh, "D-001", "General arrangement")
    # three view: HLR of exterior solids
    ext = [p for p in parts if (p.pid.startswith(("FUS-10", "FIN-")) and not p.pid.endswith("02")) or p.pid in ("WNG-111", "WNG-211", "CAN-101", "CAN-201") or p.pid.startswith(("GER-1", "GER-3", "GER-5"))]
    sh = Sheet("D-002", "Three-view", "B", ph, (idx["D-002"], nt), subtitle="Hidden-line projection of the exterior solids (outer skins, canard, tip fins, gear)"); comp = cq.Compound.makeCompound([p.solid() for p in ext])
    bb = comp.BoundingBox(); s, lab = nice_scale(min((sh.W-1.6)/(bb.xlen+bb.ylen+0.5), (sh.H-2.4)/(bb.ylen+bb.zlen+0.6)*1.0)); sh.set_scale(lab)
    top, side, front = (project(comp, vw, n=14) for vw in ("top", "side", "front"))
    ox = 0.8-bb.xmin*s; ytop = sh.H-1.2
    for (vis, hid), (nm, ox_, oy_, ex) in ((top, ("TOP", ox, ytop-bb.ymax*s, None)), (side, ("SIDE", ox, ytop-bb.ylen*s-0.9-bb.zmax*s, None)), (front, ("FRONT", 0.8+bb.xlen*s+1.0-bb.ymin*s, ytop-bb.zmax*s, None))):
        v = View(sh, ox_, oy_, s); v.lines(vis, color=INK, lw=0.3)
        v.text(0.0 if nm == "FRONT" else (bb.xmin+bb.xmax)/2, (bb.zmax+0.02) if nm != "TOP" else bb.ymax+0.02, nm+" VIEW", color=BLUE, va="bottom", size=7)
        if nm == "TOP": v.dim((bb.xmin, bb.ymin), (bb.xmax, bb.ymin), 0.3, "L "+fmt_m(bb.xlen)); v.dim((bb.xmax, bb.ymin), (bb.xmax, bb.ymax), 0.3, "W "+fmt_m(bb.ylen), side=-1)
        if nm == "SIDE": v.dim((bb.xmax, bb.zmin), (bb.xmax, bb.zmax), 0.3, "H "+fmt_m(bb.zlen), side=-1)
    put(sh, "D-002", "Three-view")
    sh = sheet_inboard(c, parts, ph, (idx["D-003"], nt), "D-003"); put(sh, "D-003", "Inboard profile")
    xs_all = [0.12, c.cn['x_le_root_m']+0.14, 0.90, c.x_face-0.12, c.x_face+0.10, c.w['x0']+0.35*c.w['cr'], c.x_exit-0.10, c.L-0.10]
    sh = sheet_stations(c, parts, ph, (idx["D-004"], nt), "D-004", xs_all[:4], 1); put(sh, "D-004", "Station cuts 1/2")
    sh = sheet_stations(c, parts, ph, (idx["D-005"], nt), "D-005", xs_all[4:], 2); put(sh, "D-005", "Station cuts 2/2")
    # D-006 mass
    ln = ["TBL D-006.1  CAD MASS vs UNIFIED BILL OF MASS (src/ssrc/massprops/bom.py), kg", "", "%-46s %9s %9s %9s %8s %8s" % ("group", "CAD", "BOM", "CAD-BOM", "CAD x", "BOM x")]
    for r in mc["rows"]: ln.append("%-46s %9.3f %9.3f %+9.3f %8.3f %8.3f" % (r["group"][:46], r["cad_kg"], r["bom_kg"], r["delta_kg"], r["cad_x"], r["bom_x"]))
    ln += ["", "%-46s %9.3f %9.3f" % ("modelled total", mc["cad_modelled_kg"], mc["bom_modelled_kg"]), "%-46s %9.3f" % ("BOM rows with no CAD geometry (listed below)", mc["unmodelled_kg"]),
           "%-46s %9.3f   x_cg %.3f m" % ("CAD + unmodelled rows (dry, no fuel, no contingency)", mc["cad_plus_unmod_kg"], mc["cad_plus_unmod_x"]), "%-46s %9.3f   x_cg %.3f m" % ("Bill of mass dry (no fuel, no contingency)", mc["bom_dry_kg"], mc["bom_dry_x"]),
           "%-46s %9.3f" % ("Bill of mass total with 4.5 kg fuel and contingency", mc["bom_total_kg"]), "", "BOM rows with no CAD geometry:"]
    for i, n, k in mc["unmodelled"]: ln.append("  %-5s %-92s %7.3f" % (i, n[:92], k))
    try:
        bj = json.load(open(os.path.join(os.path.dirname(os.path.dirname(out)), "analysis", "revF_budget.json"))); gm = {g["name"]: g["kg"] for g in bj["groups"]}
        mp = [("Engine and installation", ["PRP"]), ("Fuel system and fuel", ["FUL"]), ("Fuselage structure", ["FUS", "INL"]), ("Wing, canard, tip fins", ["WNG", "CAN", "FIN"]), ("Landing gear", ["GER"]), ("Avionics, servos, power, harness", ["AVN"])]
        ln += ["", "TBL D-006.2  CAD vs REV F.1 MASS BUDGET (analysis/revF_budget.json, docs/revF/MASS_BUDGET.md), kg; fuel itself (4.5 kg) is in the budget row, not in CAD", "", "%-40s %9s %9s %9s" % ("subsystem", "CAD", "budget", "CAD-bud")]
        for nm, gs in mp:
            cm = sum(p.mass() for p in parts if p.group in gs); ln.append("%-40s %9.3f %9.3f %+9.3f" % (nm, cm, gm.get(nm, 0.0), cm-gm.get(nm, 0.0)))
        ln += ["", "Budget total %.2f kg includes joints/patches %.2f, contingency %.2f and other %.2f kg that have no CAD solids." % (bj["total_kg"], gm.get("Joints and local patches", 0), gm.get("Contingency", 0), gm.get("Other", 0))]
    except Exception as e: ln += ["", "Rev F budget table unavailable: %s" % e]
    ln += ["", "CAD masses are volume x density of the modelled solids (sandwich shells use equivalent density); vendor items and envelopes carry the bill-of-mass value."]
    sh = sheet_text("D-006", "Mass, CG and bill-of-mass reconciliation", ph, (idx["D-006"], nt), ln); put(sh, "D-006", "Mass reconciliation")
    # D-007 findings
    gaps = geometry_gaps(c, parts); big = sorted([i for i in inter if i[2] > 5e-7], key=lambda r: -r[2])
    ln = ["TBL D-007.1  PARTS WITH NO DEFINED GEOMETRY (ENVELOPE status) or placeholder shape", ""]
    for p in parts:
        if p.status == "ENVELOPE" and p.group != "AVN": ln.append("  %-8s %-60s %s" % (p.pid, p.name[:60], p.source[:90]))
    ln += ["  (none)   dorsal FPV fairing + FPV unit (avionics PR #78 update): no dimensions in any source; not modelled", "  (none)   hardpoints, wing-root bolts and lugs, joints PR #41 hardware, longerons, fuel hopper and feed line, shock units: no geometry published",
           "  (none)   Rev F.1 gear station: main x derived from CG + offset in cadasm/stations.json (rotation fix still moving)"]
    ln += ["  AVN-*    avionics, servo, battery and power boxes (%d): sizes from the bill of mass; no thread has defined a packaging layout" % len([p for p in parts if p.group == "AVN"]), "",
           "TBL D-007.2  FIT FINDINGS (envelopes that do not fit the airframe as drawn)", ""]
    for pid, t in gaps: ln.append("  %-9s %s" % (pid, t[:150]))
    ln += ["", "TBL D-007.3  SOLID INTERFERENCES above 0.5 cm3 (%d pairs tested by bounding box, %d with volume > 2 mm3)" % (len(inter) and 0 or 0, len(inter)), ""]
    for a, b, v in big[:60]: ln.append("  %-9s x %-9s %8.2f cm3   %s | %s" % (a, b, v*1e6, by[a].name[:34], by[b].name[:34]))
    sh = sheet_text("D-007", "Geometry gaps, fit findings and interference register", ph, (idx["D-007"], nt), ln, size="B"); put(sh, "D-007", "Gaps and interference")
    import csv
    with open(os.path.join(out, "cots_register.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["part", "name", "sourcing", "vendor_pn", "process", "cots_alternative_to_evaluate", "material", "mass_kg", "geometry_status"])
        for p in parts: w.writerow([p.pid, p.name, p.sourcing, p.pn, p.process, p.alt, p.mat, round(p.mass(), 4), p.status])
    nC = sum(p.sourcing == "COTS" for p in parts); nS = sum(p.sourcing == "STOCK" for p in parts); nX = sum(p.sourcing == "CUSTOM" for p in parts)
    mC = sum(p.mass() for p in parts if p.sourcing == "COTS"); mT = sum(p.mass() for p in parts)
    ln = ["TBL D-008.1  SOURCING SUMMARY (Benny rule: COTS first)  COTS %d parts (%.2f kg of %.2f kg modelled), STOCK-CUT %d, CUSTOM %d" % (nC, mC, mT, nS, nX), "",
          "CUSTOM parts with a COTS alternative to evaluate before building:"]
    for p in parts:
        if p.sourcing == "CUSTOM" and p.alt and p.alt != "none": ln.append("  %-8s %-46s -> %s" % (p.pid, p.name[:46], p.alt[:120]))
    ln += ["", "COTS parts with vendor part number (PN 'not in sources' means order-time lookup is open):"]
    for p in parts:
        if p.sourcing == "COTS": ln.append("  %-8s %-44s %s" % (p.pid, p.name[:44], p.pn[:100]))
    ln += ["", "Full register with process per part: cadasm/out/cots_register.csv. Reference shop: structlight/DFM.md (no autoclave, 5-axis, RF welder or vacuum furnace)."]
    sh = sheet_text("D-008", "COTS and custom parts register", ph, (idx["D-008"], nt), ln, size="B"); put(sh, "D-008", "COTS register")
    for g in asm_groups:
        sh = sheet_assembly(c, parts, g, ASM_NO[g], ph, (idx[ASM_NO[g]], nt)); put(sh, ASM_NO[g], "Assembly: "+GROUP_NAMES[g])
    for p, tw in plist:
        no = pnums[p.pid]
        try: sh = draw_part_sheet(p, no, no, tw, ph, (idx[no], nt)); put(sh, no, "%s %s" % (p.pid, p.name))
        except Exception as e: print("part sheet failed", p.pid, e); plt.close("all")
    # combined pdf
    from pypdf import PdfWriter
    wr = PdfWriter()
    for no, title, path in sorted(files):
        n0 = len(wr.pages); wr.append(path); wr.add_outline_item("%s  %s" % (no, title), n0)
    with open(os.path.join(out, ("SSRC1_RevG2_Drawing_Set.pdf" if os.environ.get("SSRC_REV", "").startswith("G2") else "SSRC1_RevE_Drawing_Set.pdf")), "wb") as f: wr.write(f)
    json.dump([dict(no=n, title=t) for n, t, _ in sorted(files)], open(os.path.join(out, "drawing_index.json"), "w"), indent=1)
    print("drawings", len(files), "sheets, %.0f s" % (time.time()-t0))
