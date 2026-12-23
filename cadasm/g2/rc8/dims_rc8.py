"""rc8 dimensioned sheets (benny-brand Sheet/View primitives): D-RC8-GEAR-01 (changed gear hardware), D-RC8-SHELL-01 (fairing sections with the stowed hardware), D-RC8-SHELL-02 (shell, doors, ribs, masses, clearances).
SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json G3_DIR=gear_rc8 G3_RC8=1 G3_SO=0.007 python3 -m cadasm.g2.rc8.dims_rc8 -> cadasm/g2/out/dims_rc8/*.pdf + SSRC1_RevG2_rc8_Sheets.pdf. Every size not from a part sheet is ASSUMED."""
import os, json, textwrap, numpy as np, trimesh
from matplotlib.backends.backend_pdf import PdfPages
from ...sheet import Sheet, View, table, INK, MUTED, BLUE, AMBER, BORDER, SURF, IN
from . import shell as SHL
from .meshutil import *
OUTD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "dims_rc8"); os.makedirs(OUTD, exist_ok=True)
sj = json.load(open(os.path.join(SHL.SH, "shell.json"))); kin = json.load(open(os.path.join(SHL.OUT, "gear_d3_kin.json")))
sheets = []
def sheet(no, title, sub, n, tot):
    sh = Sheet(no, title, "B", "rc8", (n, tot), subtitle=sub); sheets.append(sh); return sh
def rect(v, u0, v0, u1, v1, **k): v.lines([np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1], [u0, v0]])], **k)
def circ(v, r, u0=0.0, v0=0.0, **k):
    t = np.linspace(0, 2*np.pi, 160); v.lines([np.c_[u0+r*np.cos(t), v0+r*np.sin(t)]], **k)
def cell(sh, col, row, pn, title, m, specs):
    ox = 0.45+col*5.45; oy = 10.0-row*4.5
    sh.ax.text(ox, oy+0.1, "%s  %s" % (pn, title), fontsize=6.6, fontfamily="DejaVu Sans Mono", color=BLUE, va="bottom")
    sh.ax.text(ox+5.3, oy+0.1, "scale %s" % ("%g:1" % round(m, 2) if m >= 1 else "1:%g" % round(1/m, 2)), fontsize=5.4, fontfamily="DejaVu Sans Mono", color=MUTED, va="bottom", ha="right")
    sh.ax.plot([ox, ox+5.3], [oy+0.06, oy+0.06], color=BORDER, lw=0.6)
    sh.ax.text(ox, oy-3.25, "\n".join(textwrap.fill(par, 118) for par in specs.split("\n")), fontsize=4.8, fontfamily="DejaVu Sans Mono", color=INK, va="top", linespacing=1.3)
    return View(sh, ox+2.65, oy-1.65, IN*m)
# ---------------------------------------------------------------- D-RC8-GEAR-01
def g_tube(sh, c, r):
    v = cell(sh, c, r, "MG-101", "Oleo outer tube 16 x 1.5, bore 13, 7075-T6", 0.5, "rc8 (structure PR #124 sec 7.4): 7075-T6 drawn tube 16 x 1.5 (stock), bore 13 mm, L 265 mm, constant section (step to 15 x 1 withdrawn). Top end: cross hole d4 H7 at the pivot (pin MG-118), tube end stays 16 mm.\nGland insert (MG-111) in the lower 20 mm; two guide bushings spaced >= 120 mm (MG-116). Mass 0.051 kg each (18 x 1.5 was 0.058). MS +0.60 side load strut credited, +0.08 plain cantilever V+D: strut load path is a CONDITION.\nProof 100 N.m both planes + 830 N lateral at the axle; axle stiffness > 40 N/mm (test).")
    L = 0.265; u0 = -L/2; rect(v, u0, -0.008, u0+L, 0.008, color=INK, lw=1.0); v.lines([np.array([[u0, -0.0065], [u0+L, -0.0065]]), np.array([[u0, 0.0065], [u0+L, 0.0065]])], color=MUTED, lw=0.6, ls="--")
    circ(v, 0.002, u0+0.01, 0.0, color=BLUE, lw=0.7); rect(v, u0+L-0.02, -0.0065, u0+L, 0.0065, color=AMBER, lw=0.6, ls="-.")
    v.dim((u0, -0.008), (u0+L, -0.008), 0.3, "265 mm (10.433 in)", side=-1); v.dim((u0+L, -0.008), (u0+L, 0.008), 0.3, "OD 16 (0.630)", side=-1); v.dim((u0+L-0.02, 0.008), (u0+L, 0.008), 0.2, "gland 20 (0.787)", side=1)
    ve = View(sh, v.ox, v.oy+0.8, IN*1.5); circ(ve, 0.008, 0, 0, color=INK, lw=1.0); circ(ve, 0.0065, 0, 0, color=MUTED, lw=0.7, ls="--"); ve.dim((-0.0065, 0), (0.0065, 0), 0.3, "bore 13 (0.512)", side=1)
def g_rod(sh, c, r):
    v = cell(sh, c, r, "MG-102 / MG-111", "Rod 10 mm solid Ti-6Al-4V + gland insert + piston band", 0.6, "10 mm solid Ti-6Al-4V (structure sec 7.2: 1.5 mm radial fits a 10 mm rod seal + 1.2 mm PTFE-bronze bushing in the gland insert; no boss). Rod bending MS +0.77 side case, buckling Pcr 13.8 kN. Gas preload about 2.0 MPa (290 psi).\nCAD STACK: rod 0.158 m long (stroke + guide + fork seat) = 0.055 kg solid; booked 0.026 kg corresponds to 0.075 m of solid rod. UNRECONCILED +0.029 kg per leg (+0.058 pair): see REPORT_RC8_PART_SET.md mass table. ASSUMED: rod length, gland insert 20 mm, piston band 15 mm.")
    L = 0.158; u0 = -L/2; rect(v, u0, -0.005, u0+L, 0.005, color=INK, lw=1.0); rect(v, u0, -0.0065, u0+0.015, 0.0065, color=AMBER, lw=0.7, ls="-.")
    v.dim((u0, -0.005), (u0+L, -0.005), 0.3, "158 mm (6.220 in)", side=-1); v.dim((u0+L, -0.005), (u0+L, 0.005), 0.3, "d10 g6 (0.394)", side=-1); v.dim((u0, 0.0065), (u0+0.015, 0.0065), 0.2, "piston band 15", side=1)
def g_strut(sh, c, r):
    v = cell(sh, c, r, "MG-106", "Down-lock strut 8 x 1, 7075-T6 + clevis", 0.55, "Carries 830 N transverse and about 1.2 kN axial (structure sec 7.1), Pcr 3.76 kN (8 x 1), node on the leg at s 0.209 m (0.4 L from the axle). CAD: tube 8 x 1, 209 mm pivot-to-node, offset 12.5 mm OUTBOARD of the leg axis (rc6 20 mm\nput the stowed strut 0.9 cm3 outside the d3h6 shell; 12.5 = tube r8 + strut r4 + 0.5 mm). Line of action, body anchor and fold are ASSUMED (gear thread). Hard stop MG-113 and latch MG-107 hold the same 0.83 kN.\nMass 0.040 kg as booked.")
    L = 0.209; rect(v, -L/2, -0.004, L/2, 0.004, color=INK, lw=1.0); rect(v, -L/2, -0.003, L/2, 0.003, color=MUTED, lw=0.5, ls="--"); circ(v, 0.002, -L/2+0.004, 0, color=BLUE, lw=0.7); circ(v, 0.002, L/2-0.004, 0, color=BLUE, lw=0.7)
    v.dim((-L/2, -0.004), (L/2, -0.004), 0.3, "209 mm (8.228 in)", side=-1); v.dim((L/2, -0.004), (L/2, 0.004), 0.3, "OD 8 x 1 (0.315)", side=-1)
def g_ped(sh, c, r):
    v = cell(sh, c, r, "MG-119 / MG-118", "Pedestal U-channel walls (Ti-6Al-4V 1 mm), lug bosses, pin 4 mm", 1.6, "Structure sec 1: footprint 50 x 50 mm, 8 mm to the pin (7 mm here: the d3h6 fairing was drawn around a pivot axis 7 mm over the skin; 8 mm needs 1 mm more roof). Two Ti-6Al-4V walls 1 mm (17 mm apart: 16 mm tube + 0.5 mm each\nside), normal to the skew axis (113 deg to the body axis), following the skin; lug boss R3.0 x 3 mm each (structure sec 8 option 1 radius 3.0: lug MS +2.3); pin 4 mm hardened, double shear. R5 ears hit the shell: the skew axis tilts one lug 1.9 mm higher radially.\nWall shape ASSUMED. Saddle MG-110 (100 x 80, feathered, bonded) below; mass from the solid x 4430 kg/m3.")
    rect(v, -0.025, -0.0085, 0.025, 0.0085, color=INK, lw=1.0); rect(v, -0.025, -0.0095, 0.025, -0.0075, color=BLUE, lw=0.5)
    circ(v, 0.0, 0.0, 0.0, color=MUTED, lw=0.5); rect(v, -0.002, -0.012, 0.002, 0.012, color=AMBER, lw=0.8)
    v.dim((-0.025, -0.0085), (0.025, -0.0085), 0.3, "50 mm (1.969 in)", side=-1); v.dim((0.0, -0.0085), (0.0, 0.0085), 0.0, "17 mm gap", side=1)
    v.text(0.0, 0.0165, "plan: walls at +/-8.5 mm, pin 4 mm", size=4.6, color=BLUE)
# ---------------------------------------------------------------- D-RC8-SHELL-01  sections
def sections(R, xs):
    F, I, body, wing, H = R["Fm"], R["I"], R["body"], R["wing"], R["hw"]
    outs = {}
    Ft = from_man(F); It = from_man(I)
    for x in xs:
        d = {}
        for nm, t in (("outer", Ft), ("inner", It), ("body", load_solid("BODY_OML", SHL.FOLDER))):
            s = t.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
            d[nm] = [] if s is None else [np.c_[p[:, 1], p[:, 2]]/1000 for p in s.discrete]
        hw = []
        for pn, m in H.items():
            s = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
            if s is not None: hw += [np.c_[p[:, 1], p[:, 2]]/1000 for p in s.discrete]
        d["hw"] = hw; outs[x] = d
    return outs
def clip(p, u0=-0.058, u1=0.058, v0=-0.050, v1=0.040):
    ok = (p[:, 0] >= u0) & (p[:, 0] <= u1) & (p[:, 1] >= v0) & (p[:, 1] <= v1); runs = []; cur = []
    for q, k in zip(p, ok):
        if k: cur.append(q)
        elif cur: runs.append(np.array(cur)); cur = []
    if cur: runs.append(np.array(cur))
    return [r for r in runs if len(r) > 1]
def build_shell_sheets(R):
    xs = [1500, 1740, 1900, 2020, 2085, 2240]
    S = sections(R, xs); sh = sheet("D-RC8-SHELL-01", "Gear fairing d3h6: sections with the stowed hardware", "outer = CFD surface (d3h6), inner = 1.4 mm sandwich; right side, view from aft; y outboard, z up; hardware = stowed pose with hub fold", 1, 2)
    notes = {1500: "forward growth; no hardware yet; shell on the body", 1740: "pivot: pedestal walls, housing, tube top; the fairing is deepest over the pedestal", 1900: "tube under the roof near the wing LE crossing (x = 1.6745 + 2.04 y)", 2020: "tube end, hub block, strut end", 2085: "wheel 50 x 20 stowed (axle vertical), wheel door below; fairing bulge", 2240: "closure onto the wing lower surface; rib 2.24"}
    for k, x in enumerate(xs):
        v = cell(sh, k % 3, k//3, "x %.3f m" % (x/1000), "section", 0.85, notes[x]+".\nBlack = outer surface, blue = inner surface of the shell (1.4 mm), grey = body OML, amber = stowed hardware. Clearances are tabulated on D-RC8-SHELL-02. Hardware sizes ASSUMED where marked on D-RC8-GEAR-01.")
        yc, zc = 0.095, -0.030; sft = lambda p: p-np.array([yc, zc]); cl = lambda L: [q for p in L for q in clip(sft(p))]
        v.lines(cl(S[x]["body"]), color=MUTED, lw=0.7); v.lines(cl(S[x]["outer"]), color=INK, lw=1.1); v.lines(cl(S[x]["inner"]), color=BLUE, lw=0.7); v.lines(cl(S[x]["hw"]), color=AMBER, lw=0.8)
        v.text(0.0, -0.047, "window y 37-153 mm, z -80..+10 mm (y inboard to the left)", size=4.4, color=MUTED)
def build_part_sheet(R):
    sh = sheet("D-RC8-SHELL-02", "Shell, doors, ribs: parts, masses, clearances", "sandwich 1 ply + 1.0 mm Rohacell 71 + 1 ply = 1.4 mm, 0.51 kg/m2 (structure PR #124 sec 3); doors cut from the shell; ribs 0.5 mm CFRP at 0.20 m pitch", 2, 2)
    rows = []; P = sj["pair"]
    for nm, lab in (("shell", "Shell (exposed OML, both sides)"), ("door_wheel", "Wheel door 66 x 66 (cut from shell)"), ("door_slot", "Leg slot door (swept 20 mm tube path)")):
        rows.append((lab, "%.1f cm2 per side" % sj["R"][nm]["area_cm2"], "%.4f kg pair" % (sj["R"][nm]["kg"]+sj["L"][nm]["kg"])))
    for k in sorted(sj["R"]):
        if k.startswith("rib_"): rows.append(("Rib x %.2f m" % (int(k[4:])/1000), "%.0f mm3 per side" % sj["R"][k]["vol_mm3"], "%.4f kg pair" % (sj["R"][k]["kg"]+sj["L"][k]["kg"])))
    rows.append(("Edge flange 8 mm (adhesive 0.30 kg/m2)", "edge %.2f m per side" % (sj["R"]["edge_len_mm"]/1000), "%.4f kg pair" % P["flange_kg"]))
    rows.append(("TOTAL fairing shell package", "", "%.4f kg pair (CAD ref 0.108)" % P["total_kg"]))
    table(sh, 0.5, 9.4, rows, [3.6, 1.7, 1.9], hdr=("item", "size", "mass"), title="mass of the fairing parts")
    g = sj["R"]["gap_mm"]; grows = [(k, "-" if v is None else "%.2f" % v, "ok" if (v is not None and v >= 1.0) else "BELOW 1.0 mm gap rule") for k, v in sorted(g.items())]
    table(sh, 0.5, 6.2, grows, [1.6, 2.4, 3.2], hdr=("part", "gap to shell inner surface, mm", "verdict"), title="clearance of the stowed hardware to the shell inner surface (surface samples, outside body and wing)")
    sh.ax.text(0.5, 3.6, "\n".join(textwrap.fill(t, 150) for t in ["MG-110 saddle (100 x 80, 0.3-1.5 mm proud) lies up to 31 mm outside the teardrop: a feathered step in the boundary layer that no CFD has seen (same issue as the band MG-115).",
        "Pivot axis: the d3h6 fairing was drawn around a pivot axis 7 mm over the skin (G4.PV = P - 1 mm), structure assumed 8 mm. This part set uses 7 mm; the tube then sits tangent to the skin (blanket gap 1.9 mm lost).",
        "Shell is the sewn mesh of the d3h6 STL (knife-edge end at x 2.310 m closed with a fan, volume nil): STEP is faceted, not a drawing-grade surface. A lofted STEP of the final shape is still to be made by the CAD thread that owns the fairing."]), fontsize=5.4, fontfamily="DejaVu Sans Mono", color=INK, va="top", linespacing=1.4)
if __name__ == "__main__":
    s1 = sheet("D-RC8-GEAR-01", "rc8 gear hardware changes (structure PR #124 secs 6-8)", "dimensions in mm (in); ASSUMED = workshop size chosen here, confirm at first article", 1, 2)
    for i, fn in enumerate((g_tube, g_rod, g_strut, g_ped)): fn(s1, i % 3, i//3)
    R = SHL.run("R", with_ribs=False); build_shell_sheets(R); build_part_sheet(R)
    for s_ in sheets: s_.fig.savefig(os.path.join(OUTD, s_.num+".pdf")); print(s_.num)
    with PdfPages(os.path.join(OUTD, "SSRC1_RevG2_rc8_Sheets.pdf")) as pdf:
        for s_ in sheets: pdf.savefig(s_.fig)
