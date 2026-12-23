"""Dimensioned drawings (round 2 item 6, first two): D-G2-WELL-01 wheel well / ribs / doubler plan, D-G2-PIVOT-01 pivot station section + saddle + band.
SSRC_REV=G2E SSRC_SKIN=... G3_DIR=gear_d3b G3_SO=0.008 python3 -m cadasm.g2.g2_dims -> out/oml3d/gear_d3b/D-G2-WELL-01.pdf, D-G2-PIVOT-01.pdf (and merged D-G2-DIMS.pdf)"""
import os, numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, FancyBboxPatch
from ..sheet import Sheet, View, table, INK, MUTED, BLUE, AMBER, BORDER, SURF, IN
from ..ctx import Ctx
from . import oml3d as O
from .geard3_kin import P as PIV, We, Ws, le, Rb
c = Ctx(refresh_master=False); ph = c.params_hash if hasattr(c, "params_hash") else "g2e"
OUTD = os.path.join(O.OUT, os.environ.get("G3_DIR", "gear_d3b")); mm = 1e-3
S = IN*1.0   # 1:1 (paper inch per metre)
def circ(v, r, u0=0, v0=0, **k):
    t = np.linspace(0, 2*np.pi, 200); v.lines([np.c_[u0+r*np.cos(t), v0+r*np.sin(t)]], **k)
def rrect(v, u0, v0, w, h, r, **k):
    t = np.linspace(0, np.pi/2, 12); pts = []
    for (cu, cv, a0) in ((u0+w/2-r, v0+h/2-r, 0), (u0-w/2+r, v0+h/2-r, 90), (u0-w/2+r, v0-h/2+r, 180), (u0+w/2-r, v0-h/2+r, 270)):
        a = np.radians(a0)+t; pts += list(np.c_[cu+r*np.cos(a), cv+r*np.sin(a)])
    pts.append(pts[0]); v.lines([np.array(pts)], **k)
sheets = []
# ---------------- WELL
sh = Sheet("D-G2-WELL-01", "Wing-root wheel well: plan at the lower skin", "B", ph, (1, 2), subtitle="gear_d3b: 56 mm round hole, foam pocket, notched ribs, 12-ply doubler; x aft (right), y outboard (up)")
sh.set_scale("1:1"); v = View(sh, 8.3, 6.3, S)   # model origin u = x-2.085, v = y-0.115 -> paper (5.2, 1.7)
xle = c.wing_xle; cc = c.wing_c
def xs(y, xi): return xle(y)+xi*cc(y)
yy = np.array([0.06, 0.18])
for xi, nm in ((0.30, "30 % spar web"), (0.62, "62 % spar web")):
    v.lines([np.c_[[xs(y, xi)-2.085 for y in yy], yy-0.115]], color=MUTED, lw=0.8, ls="--"); v.text(xs(yy[1], xi)-2.085, yy[1]-0.115+0.008, nm, size=5.5, color=MUTED)
for y, nm, lw in ((0.12, "root rib y 0.120 (3 mm), NOTCHED to the well", 1.1), (0.132, "hinge rib y 0.132 (NOTCHED)", 0.8)):
    xa, xb = xs(y, 0.30)-2.085, xs(y, 0.62)-2.085
    v.lines([np.c_[[xa, -0.028-0.002], [y-0.115]*2]], color=INK, lw=lw); v.lines([np.c_[[0.028+0.002, xb], [y-0.115]*2]], color=INK, lw=lw)
    v.text(xb+0.004, y-0.115, nm, size=5.5, ha="left")
v.lines([np.c_[[-0.12, 0.12], [-0.005, -0.005]]], color=AMBER, lw=0.6, ls="-.")
circ(v, 0.028, color=INK, lw=1.4); circ(v, 0.028+0.024, color=BLUE, lw=0.7, ls="--")
v.lines([np.array([[-0.055, -0.060], [0.055, -0.060], [0.055, 0.060], [-0.055, 0.060], [-0.055, -0.060]])], color=BLUE, lw=0.7)
v.text(0, 0, "WELL\nd 56 mm", size=6.5)
v.text(-0.052, -0.058, "12-ply doubler 110 x 120 inside the skin\n(MG-117), hole d 56 + 6-ply rim 24 mm", size=5.2, color=BLUE, ha="left", va="top")
v.dim((-0.028, 0.0), (0.028, 0.0), 0.38, "d 56 mm (2.20 in)", side=-1)
v.dim((-0.055, -0.062), (0.055, -0.062), 0.45, "doubler 110 mm (4.33 in)", side=-1)
v.dim((0.062, -0.060), (0.062, 0.060), 0.35, "120 mm (4.72 in)", side=-1)
sp = np.array([xs(0.143, 0.30)-2.085, 0.143-0.115]); 
v.text(sp[0]-0.012, sp[1]+0.012, "round well clears the\n30 % spar web by 2.3 mm\n(a square 56 hole clips it)", size=5.2, ha="right")
rows = [("Well centre", "x 2.0850 m (82.09 in), y 0.1150 m (4.53 in), d 56 mm"), ("Wheel", "50 x 20 mm flat, axle vertical, 3 mm under the upper inner skin"), ("Lower skin hole", "d 56 mm; 12-ply UD-heavy doubler MG-117 inside the skin, 6-ply 24 mm rim (structure 10.17)"),
        ("Foam WNG-141/241", "pocket d 56 through the lower skin to the upper inner skin, 6.99 cm3 removed (square) / less (round)"), ("Ribs WNG-131/132", "notched to the well outline; rib stays on both sides (structure WELL_FE_REPORT: do not delete)"),
        ("Bulge", "12.3 mm blended 30 mm, covers the well, door MG-108 64 x 64 x 1.6 mm CFRP sandwich"), ("Status", "geometry from the CAD solids; doubler ply schedule and rim from structure (ASSUMED until the FE report is final)")]
table(sh, 0.6, 3.0, rows, [1.4, 6.8], title="WELL DATA", size=5.4)
sheets.append(sh)
# ---------------- PIVOT
sh = Sheet("D-G2-PIVOT-01", "Gear pivot station x 1.74 m: section, saddle, band", "B", ph, (2, 2), subtitle="gear_d3b: pivot stands 8 mm off the skin; section looking aft, y right, z up; scale 1:1")
sh.set_scale("1:1"); v = View(sh, 3.4, 6.2, S)
x0 = 1.74; rs, rb_, re_ = c.r_oml(x0), c.r_env(x0)+0.0041, c.r_env(x0)
for r, col, lw in ((rs, INK, 1.2), (rb_, AMBER, 0.8), (re_, MUTED, 0.8)): 
    t = np.linspace(-np.pi/2-0.6, np.pi/2+0.2, 160); v.lines([np.c_[r*np.cos(t), r*np.sin(t)]], color=col, lw=lw)
v.text(0.0, 0.0, "engine axis", size=5, color=MUTED); v.lines([np.array([[-0.004, 0], [0.004, 0]]), np.array([[0, -0.004], [0, 0.004]])], color=MUTED, lw=0.5)
pu, pv = PIV[1], PIV[2]; circ(v, 0.009, pu, pv, color=BLUE, lw=1.0); v.text(pu+0.012, pv, "pivot P\ny %.1f z %.1f mm" % (pu*1e3, pv*1e3), size=5.2, ha="left", color=BLUE)
sk = np.array([pu, pv])/np.hypot(pu, pv)*rs
v.dim(tuple(sk), (pu, pv), 0.3, "standoff 8 mm", side=1)
v.dim((rs*0.0+0.0, -rs*0+0.0), (0.0, 0.0), 0.0)
th = np.arctan2(pv, pu); v.dim((re_*np.cos(th), re_*np.sin(th)), (rb_*np.cos(th), rb_*np.sin(th)), 0.5, "blanket 4.1 mm", side=-1)
v.dim((rb_*np.cos(th+0.1), rb_*np.sin(th+0.1)), (rs*np.cos(th+0.1), rs*np.sin(th+0.1)), 0.55, "gap %.1f mm" % ((rs-rb_)*1e3), side=-1)
v.text(-0.02, -rs-0.012, "OML r %.1f mm | blanket r %.1f | casing r %.1f" % (rs*1e3, rb_*1e3, re_*1e3), size=5.2, va="top")
vs_ = View(sh, 12.6, 7.4, S)   # saddle plan 1:1
rrect(vs_, 0, 0, 0.100, 0.080, 0.015, color=INK, lw=1.0); rrect(vs_, 0, 0, 0.070, 0.050, 0.015, color=BLUE, lw=0.7, ls="--")
vs_.dim((-0.050, -0.040), (0.050, -0.040), 0.3, "100 mm (3.94 in)", side=-1); vs_.dim((0.050, -0.040), (0.050, 0.040), 0.3, "80 mm (3.15 in)", side=-1)
vs_.text(0, 0, "MG-110 Ti saddle\ncore 70 x 50 x 1.0 mm\nfeathered to 0.3 mm at the edge\n15 mm corner radii", size=5.2)
vs_.text(0, 0.052, "plan on the skin at x %.3f m, y %.1f mm (dotted R = 15 mm)" % (x0, pu*1e3), size=5.0, color=MUTED)
rows = [("Pivot P", "x %.4f, y %.4f, z %.4f m (stands 8 mm off the skin through a formed Ti hat pedestal)" % tuple(PIV)), ("Axle extended", "x %.3f y %.3f z %.4f m; track %.3f m" % (We[0], We[1], We[2], 2*We[1])), ("Wheel stowed", "x %.3f y %.3f z %.3f m (between the spars)" % tuple(Ws)),
        ("Saddle MG-110", "Ti-6Al-4V, 100 x 80 mm, R15 corners, 1.0 mm core 70 x 50 feathered to 0.3 mm (thickness ASSUMED, structure to size); mass 0.030 kg each side from the solid"), ("Belt band MG-115", "1.2 x 25 mm, 360 deg at x 1.74 m, r %.1f mm inner, 7075-T6 or Ti (structure PR #117); 0.084 kg per airframe" % (rs*1e3)),
        ("Drive housing MG-105", "KST X10 Pro, housing 40 x 36 x 12 mm set tangent on the skin, about 14 mm blister inside the 15-17.7 mm leg cover"), ("Clearance", "all MG parts outside casing + blanket: 0.00 cm3 overlap (was 10.6 cm3 at standoff 0)")]
table(sh, 8.6, 4.5, rows, [1.4, 6.6], title="PIVOT DATA", size=5.2)
sheets.append(sh)
for s in sheets:
    s.fig.savefig(os.path.join(OUTD, s.num+".pdf")); print(s.num)
with PdfPages(os.path.join(OUTD, "D-G2-DIMS.pdf")) as pdf:
    for s in sheets: pdf.savefig(s.fig)
