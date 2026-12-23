"""Round 3 dimensioned sheets (benny-brand Sheet/View primitives): MR1 duct, outboard elevon linkage, gear parts MG-101..117, tip fin, engine mounts, afterburner mounts.
SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json python3 -m cadasm.g2.g2_dims3  ->  cadasm/g2/out/dims3/*.pdf and SSRC1_RevG2_Dimensioned_Sheets.pdf
All sizes marked ASSUMED are workshop choices made here (no vendor drawing or structure sizing exists); every other number is read from the CAD context or the cited report."""
import os, json, numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from ..sheet import Sheet, View, table, INK, MUTED, BLUE, AMBER, BORDER, SURF, IN
from ..ctx import Ctx
from . import mr1
from .geard3_kin import P as PIV, Rb
c = Ctx(refresh_master=False); ph = getattr(c, "params_hash", "g2e")
OUTD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "dims3"); os.makedirs(OUTD, exist_ok=True)
mm = 1e-3; sheets = []
def rect(v, u0, v0, u1, v1, **k): v.lines([np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1], [u0, v0]])], **k)
def circ(v, r, u0=0.0, v0=0.0, **k):
    t = np.linspace(0, 2*np.pi, 160); v.lines([np.c_[u0+r*np.cos(t), v0+r*np.sin(t)]], **k)
def rrect(v, w, h, r, u0=0.0, v0=0.0, **k):
    t = np.linspace(0, np.pi/2, 10); pts = []
    for (cu, cv, a0) in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        a = np.radians(a0)+t; pts += list(np.c_[u0+cu+r*np.cos(a), v0+cv+r*np.sin(a)])
    pts.append(pts[0]); v.lines([np.array(pts)], **k)
import textwrap
def cell(sh, col, row, pn, title, m, specs, scale_lbl=None):
    """cell 5.3 x 4.4 in on a B sheet; m = paper/real magnification of the main view (1:n drawn as m = 1/n)"""
    ox = 0.45+col*5.45; oy = 10.0-row*4.5
    sh.ax.text(ox, oy+0.1, "%s  %s" % (pn, title), fontsize=6.6, fontfamily="DejaVu Sans Mono", color=BLUE, va="bottom")
    sh.ax.text(ox+5.3, oy+0.1, "scale %s" % (scale_lbl or ("%g:1" % round(m, 2) if m >= 1 else "1:%g" % round(1/m, 2))), fontsize=5.4, fontfamily="DejaVu Sans Mono", color=MUTED, va="bottom", ha="right")
    sh.ax.plot([ox, ox+5.3], [oy+0.06, oy+0.06], color=BORDER, lw=0.6)
    txt = "\n".join(textwrap.fill(par, 118) for par in specs.split("\n"))
    sh.ax.text(ox, oy-3.25, txt, fontsize=4.8, fontfamily="DejaVu Sans Mono", color=INK, va="top", linespacing=1.3)
    return View(sh, ox+2.65, oy-1.65, IN*m)
def sheet(no, title, sub, n, tot):
    sh = Sheet(no, title, "B", ph, (n, tot), subtitle=sub); sheets.append(sh); return sh
def mm_(x): return "%.1f mm (%.3f in)" % (x*1e3, x*IN)
def wtable(sh, x, y, rows, w0, w1, title=None, size=4.9, chars=None):
    """label/value rows with wrapped values; returns the bottom y"""
    chars = chars or int(w1/0.048)
    if title: sh.ax.text(x, y+0.05, title, fontsize=6.2, fontfamily="DejaVu Sans Mono", color=BLUE, va="bottom")
    for k, t in rows:
        lines = textwrap.wrap(t, chars) or [""]; hgt = 0.105*len(lines)+0.06
        sh.ax.text(x+0.04, y-0.04, k, fontsize=size, fontfamily="DejaVu Sans Mono", color=MUTED, va="top")
        sh.ax.text(x+w0, y-0.04, "\n".join(lines), fontsize=size, fontfamily="DejaVu Sans Mono", color=INK, va="top", linespacing=1.3)
        y -= hgt; sh.ax.plot([x, x+w0+w1], [y, y], color=BORDER, lw=0.4)
    return y
FLAG = "ASSUMED = workshop size chosen here; confirm at first article."

# ====================================================== gear parts sheets (MG-101..117)
rb = Rb(1.74); rows_mass = {}
def g_tube(sh, col, row):
    s = 0.6; v = cell(sh, col, row, "MG-101", "Oleo outer tube 18 x 1.5, 7075-T6", s, "Material 7075-T6 tube 18 x 1.5 (stock), bore honed 15 H8 x 160 long; top lug: cross hole d5 H7 at 8 mm (ASSUMED);\nbushing seats d15 H7 pair spacing 135 mm (gear review: >= 120 mm); mass 0.0415 kg each side (CAD solid).\nTol: length +/-0.2, bore concentric 0.05, anodise sulphuric 10 um. Load: strut 625 N, bending about 100 N.m (gear thread).\nBuild: cut stock, bore, hone, drill lug, 2 bushing seats, anodise. " + FLAG, "1:1.67 (end view 2:1)")
    L, od, idd = 0.18, 0.018, 0.015; u0 = -L/2
    rect(v, u0, -od/2, u0+L, od/2, color=INK, lw=1.0); v.lines([np.array([[u0, -idd/2], [u0+L, -idd/2]]), np.array([[u0, idd/2], [u0+L, idd/2]])], color=MUTED, lw=0.6, ls="--")
    for ub in (0.005, 0.140): rect(v, u0+ub, -idd/2-0.0008, u0+ub+0.008, idd/2+0.0008, color=AMBER, lw=0.6, ls="-.")
    circ(v, 0.0025, u0+0.008, 0.0, color=INK, lw=0.7)
    v.dim((u0, -od/2), (u0+L, -od/2), 0.28, "180 mm (7.087 in)", side=-1); v.dim((u0+0.005, od/2), (u0+0.140, od/2), 0.25, "bushing spacing 135 mm (5.315 in)", side=1)
    ve = View(sh, v.ox+1.9, v.oy-1.0, IN*1.5); circ(ve, od/2, 0, 0, color=INK, lw=1.0); circ(ve, idd/2, 0, 0, color=INK, lw=0.7, ls="--")
    ve.dim((-od/2, -od/2-0.0), (od/2, -od/2), 0.22, "OD 18 (0.709)", side=-1); ve.dim((-idd/2, idd/2), (idd/2, idd/2), 0.22, "ID 15 (0.591)", side=1)
def g_rod(sh, col, row):
    s = 0.6; v = cell(sh, col, row, "MG-102", "Oleo rod d12, Ti-6Al-4V or 17-4PH", s, "Material Ti-6Al-4V bar or 17-4PH H1025; d12 g6 ground, Ra 0.2 um on the sliding 120 mm, chamfer 0.5; lower end M8 x 1 thread 12 mm for the knuckle block.\nMass 0.038 kg each side (CAD solid, as aluminium: Ti rod is lighter, steel heavier; true mass checked at the weigh-in). Stroke 0.09 m (gear thread).\nTol: length +/-0.1, straightness 0.05/100. " + FLAG)
    L = 0.158; u0 = -L/2; rect(v, u0, -0.006, u0+L, 0.006, color=INK, lw=1.0); rect(v, u0+L-0.012, -0.004, u0+L, 0.004, color=MUTED, lw=0.6, ls="--")
    v.lines([np.array([[u0+0.003, -0.006], [u0, -0.0035]]), np.array([[u0+0.003, 0.006], [u0, 0.0035]])], color=INK, lw=0.7)
    v.dim((u0, -0.006), (u0+L, -0.006), 0.28, "158 mm (6.220 in)", side=-1); v.dim((u0+L+0.0, -0.006), (u0+L, 0.006), 0.35, "d12 g6 (0.472)", side=1)
    v.dim((u0+L-0.012, 0.004), (u0+L, 0.004), 0.2, "M8 x 1, 12 mm", side=1)
def g_knuckle(sh, col, row):
    s = 1.6; v = cell(sh, col, row, "MG-103", "Knuckle block + 5 mm pin, 7075-T6", s, "Material 7075-T6 plate 25 mm; pin 5 mm hardened steel, double shear; block 30 x 20 x 25 mm (CAD box); pin bore d5 H7 on the hub-fold axis (x through the axle),\nrod thread M8 x 1 blind 12 mm. Mass 0.025 kg each side. Tol +/-0.05 on bore centres, perpendicularity 0.05. Hub fold angle 21.2 deg (REPORT_GEAR_D3.md). " + FLAG)
    rect(v, -0.015, -0.0125, 0.015, 0.0125, color=INK, lw=1.0); circ(v, 0.0025, 0.0, 0.0, color=BLUE, lw=0.8); circ(v, 0.004, 0.0, -0.0125+0.0, color=MUTED, lw=0.6, ls="--")
    v.dim((-0.015, -0.0125), (0.015, -0.0125), 0.28, "30 mm (1.181 in)", side=-1); v.dim((0.015, -0.0125), (0.015, 0.0125), 0.28, "25 mm (0.984 in)", side=-1); v.text(0.0, 0.007, "pin d5 H7\nthickness 20 mm", size=4.6, color=BLUE)
def g_hub(sh, col, row):
    s = 1.2; v = cell(sh, col, row, "MG-104", "Hub / axle stub + 50 x 20 mm wheel", s, "COTS wheel JP Hobby JP50MMWBS 50 mm with brake (test 36,800 rpm; rating unpublished); axle stub d6 x 20 (7075, ASSUMED), pressed in the knuckle fork.\nMass 0.065 kg each side. Stowed pose: hub folds 21.2 deg and the wheel lies flat between the spars at x 2.085 m (axle vertical). Track 0.46-0.48 m, tyre width 20 mm.")
    circ(v, 0.025, -0.0, 0.0, color=INK, lw=1.0); circ(v, 0.003, 0.0, 0.0, color=MUTED, lw=0.7); circ(v, 0.012, 0.0, 0.0, color=MUTED, lw=0.6, ls="--")
    v.dim((-0.025, -0.025), (0.025, -0.025), 0.28, "wheel d50 (1.969 in)", side=-1); vs = View(sh, v.ox+1.9, v.oy, IN*1.2); rect(vs, -0.010, -0.025, 0.010, 0.025, color=INK, lw=1.0); vs.dim((-0.010, 0.025), (0.010, 0.025), 0.25, "w 20 (0.787)", side=1)
def g_drive(sh, col, row):
    s = 1.8; v = cell(sh, col, row, "MG-105", "Retract drive: KST X10 Pro + housing 40 x 36 x 12", s, "KST X10 Pro 30 x 10 x 33.5, 25 g (robu.in datasheet), crank + toggle link, housing CFRP 40 x 36 x 12 set tangent on the skin at x 1.70 m outside the OML\n(8 mm standoff, REPORT_PIVOT.md); gear brake tap then retract: Lua sequence in G2_RC6_AVIONICS.md. Torque 4.1 N.m vs 4 N.m needed: BENCH TEST (gear_f). Mass 0.045 kg each side.")
    rrect(v, 0.040, 0.036, 0.004, color=INK, lw=1.0); rect(v, -0.0165, -0.015, 0.0165, 0.015, color=BLUE, lw=0.8); v.text(0, 0, "X10 30 x 33.5", size=4.6, color=BLUE)
    v.dim((-0.020, -0.018), (0.020, -0.018), 0.28, "40 mm (1.575 in)", side=-1); v.dim((0.020, -0.018), (0.020, 0.018), 0.28, "36 mm (1.417 in)", side=-1)
def g_strut(sh, col, row):
    s = 0.6; v = cell(sh, col, row, "MG-106", "Down-lock strut d8 + 7075 clevis", s, "Strut tube 8 x 1 (7075-T6) 160 mm eye-to-eye, 2 clevis ends d3 pin (4 x 6 x 3 mm, ASSUMED), offset 20 mm OUTBOARD of the leg axis (stowed pose cleared the engine casing).\nOver-centre toggle held by MG-107 latch; hard stop MG-113 takes the vertical-impact couple. Mass 0.040 kg each side. Tol +/-0.1 on eye centres.")
    L = 0.16; rect(v, -L/2, -0.004, L/2, 0.004, color=INK, lw=1.0); circ(v, 0.0015, -L/2+0.003, 0.0, color=BLUE, lw=0.7); circ(v, 0.0015, L/2-0.003, 0.0, color=BLUE, lw=0.7)
    v.dim((-L/2, -0.004), (L/2, -0.004), 0.28, "160 mm (6.299 in)", side=-1); v.dim((-L/2+0.003, 0.004), (L/2-0.003, 0.004), 0.25, "eye pitch 154 mm", side=1)
def g_pawl(sh, col, row):
    s = 2.5; v = cell(sh, col, row, "MG-107 / MG-113", "Latch pawl 15 x 12 x 8 / hard stop 16 x 12 x 10", s, "MG-107 pawl: 7075 or 4340, 2 mm pivot pin, micro limit switch COTS (down-lock signal to GPIO); mass 0.012 kg. MG-113 hard stop: 4340 block 16 x 12 x 10 + 2 x M2 on the knuckle,\ntakes the reversed vertical-impact couple (gear review, +0.005 kg). Both sit at the knuckle, 60-45 mm above the axle along the leg. Tol +/-0.05.")
    rect(v, -0.0185, -0.006, -0.0035, 0.006, color=INK, lw=1.0); rect(v, 0.0035, -0.005, 0.0195, 0.005, color=INK, lw=1.0)
    v.dim((-0.0185, -0.006), (-0.0035, -0.006), 0.28, "15 (0.591)", side=-1); v.dim((0.0035, -0.005), (0.0195, -0.005), 0.28, "16 (0.630)", side=-1); v.dim((0.0195, -0.005), (0.0195, 0.005), 0.3, "10 (0.394)", side=-1); v.dim((-0.0185, -0.006), (-0.0185, 0.006), 0.3, "12 (0.472)", side=1)
def g_doors(sh, col, row):
    s = 0.9; v = cell(sh, col, row, "MG-108 / MG-109", "Well door 64 x 64 x 1.6 / slot door 40 x 25 x 1.6", s, "Sandwich 1.6 mm: 2 plies 0.14 mm + 1 mm Rohacell 71 each face (as sheet MG-108); MG-108 sits 3 mm under the wing lower skin, 56 mm well, 4 mm lip all round;\nMG-109 curved to the skin radius 96.6 mm at x 1.74 m. Masses 0.0075 / 0.003 kg each side. Door actuation: leg-driven link (no servo). Tol +/-0.2. Corner radius 6 mm (ASSUMED).")
    v.ox -= 1.0
    rrect(v, 0.064, 0.064, 0.006, -0.0, 0.0, color=INK, lw=1.0); circ(v, 0.028, 0, 0, color=MUTED, lw=0.6, ls="--")
    v.dim((-0.032, -0.032), (0.032, -0.032), 0.28, "64 mm (2.520 in)", side=-1)
    vd = View(sh, v.ox+2.7, v.oy, IN*0.9); rrect(vd, 0.040, 0.025, 0.004, color=INK, lw=1.0); vd.dim((-0.020, -0.0125), (0.020, -0.0125), 0.22, "40 (1.575)", side=-1); vd.dim((0.020, -0.0125), (0.020, 0.0125), 0.22, "25 (0.984)", side=-1)
def g_saddle(sh, col, row):
    s = 0.8; v = cell(sh, col, row, "MG-110", "Ti-6Al-4V saddle 100 x 80, R15, feathered", s, "Ti-6Al-4V sheet 1.5 mm core 70 x 50 feathered to 0.3 mm over the outer 15 mm; 4 x R15 corners; formed hat pedestal 50 x 40 base, 8 mm tall (stand-off over skin and blanket); bonded (AF 163-2 class) bolts secondary.\nStructure basis FIN_PIVOT_REPORT (PR #117): MS > +2.0 on Ftu 950 MPa; saddle about 0.045 kg per side, pedestal 0.006 (CAD solid with 1.5 mm core, see report). Tol +/-0.1; flatness to skin radius R96.6.")
    rrect(v, 0.100, 0.080, 0.015, color=INK, lw=1.0); rrect(v, 0.070, 0.050, 0.015, color=BLUE, lw=0.7, ls="--"); rrect(v, 0.050, 0.040, 0.01, color=AMBER, lw=0.7, ls="-.")
    v.dim((-0.050, -0.040), (0.050, -0.040), 0.28, "100 mm (3.937 in)", side=-1); v.dim((0.050, -0.040), (0.050, 0.040), 0.3, "80 mm (3.150 in)", side=-1); v.text(0, 0, "pedestal 50 x 40\ncore 70 x 50, R15", size=4.6)
def g_internals(sh, col, row):
    s = 0.7; v = cell(sh, col, row, "MG-111 / MG-116", "Oleo internals (piston, gland, seals) / guide bushings x2", s, "Inside tube MG-101: piston d12 (MG-102), gland d15 x 12 with O-ring + PTFE rod seal (COTS, 12 x 1.5 class), Schrader-type gas valve d1.0, torque link 2 mm 7075 plate; gas charge for 2.1 kg all-up at 2.7 m/s sink (gear_f/gear_sink27_G2.json).\nMG-116: 2 PTFE-lined bronze bushings OD 15 x ID 12 x 8 long (ASSUMED), spacing 135 mm, break-out < 5 N. Masses 0.055 / 0.006 kg each side.")
    rect(v, -0.075, -0.0075, 0.075, 0.0075, color=INK, lw=0.9); rect(v, -0.0, -0.006, 0.075, 0.006, color=MUTED, lw=0.7, ls="--")
    for ub in (-0.0675, 0.0675): rect(v, ub-0.004, -0.0075, ub+0.004, 0.0075, color=AMBER, lw=0.8)
    v.dim((-0.0675, 0.0075), (0.0675, 0.0075), 0.3, "bushing pitch 135 (5.315)", side=1); v.dim((-0.075, -0.0075), (0.075, -0.0075), 0.3, "tube bore 15 x 150 (5.906)", side=-1)
def g_fair(sh, col, row):
    s = 0.4; v = cell(sh, col, row, "MG-112", "Clip-on 3:1 lenticular leg fairing 54 x 18", s, "Foam core + 1 ply glass 0.05 mm, snap-on over the oleo tube; section 54 chord x 18 thick (3:1 lenticular), 280 mm long (x P+0.02 to P+0.30); cuts 150 kt extension air torque 3.6 -> 1.5 N.m.\nMass 0.020 kg each side. Mandatory in the extended pose (gear review). Tol +/-0.3. " + FLAG, "1:2.5 (section 2:1)")
    L = 0.28; rect(v, -L/2, -0.009, L/2, 0.009, color=INK, lw=0.9); v.dim((-L/2, -0.009), (L/2, -0.009), 0.3, "280 mm (11.024 in)", side=-1)
    vs = View(sh, v.ox, v.oy-1.05, IN*2.0); t = np.linspace(0, np.pi, 40); vs.lines([np.c_[0.027*np.cos(t), 0.009*np.sin(t)], np.c_[0.027*np.cos(t), -0.009*np.sin(t)]], color=INK, lw=1.0)
    vs.dim((-0.027, 0.0), (0.027, 0.0), 0.5, "chord 54 (2.126)", side=1); vs.dim((0.0, -0.009), (0.0, 0.009), 0.12, "t 18 (0.709)", side=1)
def g_doubler(sh, col, row):
    s = 0.8; v = cell(sh, col, row, "MG-114", "Pivot bond doubler 100 x 80, 6 plies tapering to 3", s, "Structure PR #117 pivotfe2: 6-ply CFRP doubler (0.14 mm plies), tapered to 3 plies over the outer 8 mm, bonded under the saddle on the skin inside surface (R96.6 shell). CAD solid = 1.2 mm\nplaceholder (mass 0.010 kg each side). Lay-up [45/-45/0]s; tol +/-0.2. 18-ply option NOT booked (pending servo holding-torque bench test).")
    rrect(v, 0.100, 0.080, 0.015, color=INK, lw=1.0); rrect(v, 0.084, 0.064, 0.012, color=MUTED, lw=0.6, ls="--"); v.dim((-0.050, -0.040), (0.050, -0.040), 0.28, "100 mm (3.937 in)", side=-1); v.dim((0.050, -0.040), (0.050, 0.040), 0.3, "80 mm (3.150 in)", side=-1)
    v.dim((0.042, 0.032), (0.050, 0.032), 0.12, "8 taper", side=1)
def g_band(sh, col, row):
    s = 0.4; v = cell(sh, col, row, "MG-115", "Belt band 360 deg, x 1.74 m, 1.2 x 25 mm", s, "7075-T6 (Fty 455 MPa) or Ti-6Al-4V, 1.2 x 25 mm strip rolled to ID %.1f mm (r %.1f) around the OML at x 1.74 m; ONE per airframe, 0.084 kg; one lap joint with 2 x M3 on 2 tabs\n(ASSUMED). Structure PR #117: 0.8 x 20 FAILS (513 MPa); 1.2 x 25 gives 386/369 MPa (MS +0.18/+0.23 on yield), 1.6 x 25 gives +0.7. Bond to skin with a 0.3 mm film adhesive. Tol ID +/-0.2." % (2*rb*1e3, rb*1e3), "1:2.5 (section 2:1)")
    circ(v, rb, 0, 0, color=INK, lw=1.0); circ(v, rb+0.0012, 0, 0, color=INK, lw=0.6); v.dim((-rb, 0), (rb, 0), 0.0, "ID %.1f (%.3f in)" % (2*rb*1e3, 2*rb*IN), side=1)
    vs = View(sh, v.ox+1.0, v.oy-1.25, IN*2.0); rect(vs, 0, 0, 0.025, 0.0012, color=INK, lw=0.9); vs.dim((0, 0), (0.025, 0), 0.2, "25 (0.984)", side=-1); vs.dim((0.025, 0), (0.025, 0.0012), 0.2, "1.2 (0.047)", side=-1)
def g_well(sh, col, row):
    s = 0.7; v = cell(sh, col, row, "MG-117", "Well lower-skin doubler 110 x 120, 12 plies", s, "Structure 10.17: 12-ply UD-heavy doubler INSIDE the lower skin x 2.03-2.14 m, y 0.06-0.18 m; hole d56 + 6-ply rim 24 mm wide; booked 0.049 kg per side, 3-coupon proof gate\n(see D-G2-WELL-01 for the plan). Rib 1 moved y 0.12 -> 0.15 m or notched. Mass 0.028 kg each side in CAD (larger than the booked 0.049/2: see mass report). Tol +/-0.3.")
    rect(v, -0.055, -0.060, 0.055, 0.060, color=INK, lw=1.0); circ(v, 0.028, 0, 0, color=INK, lw=0.9); circ(v, 0.052, 0, 0, color=BLUE, lw=0.7, ls="--")
    v.dim((-0.055, -0.060), (0.055, -0.060), 0.28, "110 mm (4.331 in)", side=-1); v.dim((0.055, -0.060), (0.055, 0.060), 0.28, "120 mm (4.724 in)", side=-1); v.text(0, 0, "d56", size=5)
GEAR = [[g_tube, g_rod, g_knuckle, g_hub, g_drive, g_strut], [g_pawl, g_doors, g_saddle, g_internals, g_fair, g_doubler], [g_band, g_well]]
for i, grp in enumerate(GEAR):
    sh = sheet("D-G2-MG-%02d" % (i+1), "Gear parts, dimensioned (%d of %d)" % (i+1, len(GEAR)), "gear_d3 wing-root main gear: see REPORT_GEAR_D3.md, REPORT_PIVOT.md; sizes ASSUMED unless the cell cites a report", i+1, len(GEAR))
    for k, fn in enumerate(grp): fn(sh, k % 3, k//3)

# ====================================================== MR1 duct sheet
d = mr1.design(c); x_in, x_out = d["x_in"], d["x_out"]
sh = sheet("D-G2-MR1-01", "Inlet duct + tank inner wall (MR1)", "duct is the fuel tank inner wall: 2-ply shell, 0.05 mm fuel-side skim, %d omega rings + 5 tank bulkheads; section through the axis" % len(d["rings"]), 1, 1)
m = 0.26; v = View(sh, 1.0, 8.6, IN*m)
xs = np.linspace(0.0, x_out+0.05, 120); re = np.array([c.r_env(x) for x in xs]); ro = np.array([c.r_oml(x) for x in xs])
v.lines([np.c_[xs, ro], np.c_[xs, re]], color=INK, lw=0.9); v.lines([np.c_[xs, -ro], np.c_[xs, -re]], color=INK, lw=0.9)
for b in d["bulkheads"]: v.lines([np.array([[b, c.r_env(b)], [b, c.r_oml(b)]]), np.array([[b, -c.r_env(b)], [b, -c.r_oml(b)]])], color=AMBER, lw=1.4)
for r_ in d["rings"]: v.lines([np.array([[r_, c.r_env(r_)-0.006], [r_, c.r_env(r_)+0.006]]), np.array([[r_, -c.r_env(r_)+0.006], [r_, -c.r_env(r_)-0.006]])], color=BLUE, lw=1.6)
v.lines([np.array([[x_in, 0], [x_in, c.r_env(x_in)]]), np.array([[x_out, 0], [x_out, c.r_env(x_out)]])], color=MUTED, lw=0.5, ls="--")
v.text(0.55, c.r_oml(0.55)+0.022, "tank annulus 8-12 mm, fuel between duct and skin (rings drawn oversize)", size=5, color=AMBER, ha="left"); v.text(0.7, 0.0, "gas path (duct)", size=5.5, color=MUTED)
v.dim((x_in, -c.r_oml(x_in)-0.002), (x_out, -c.r_oml(x_out)-0.002), 0.35, "MR1 shell x %.2f-%.3f m, %.0f mm (%.1f in)" % (x_in, x_out, (x_out-x_in)*1e3, (x_out-x_in)*IN), side=-1)
v.dim((0.08, c.r_oml(0.08)), (c.x_face-0.08, c.r_oml(c.x_face-0.08)), 0.3, "tank x 0.08-%.3f m" % (c.x_face-0.08), side=1)
# wall build-up detail at 6:1 (section through a ring)
vd = View(sh, 3.6, 1.7, IN*3.0); r0 = 0.0; tshell = mr1.T_SHELL
rect(vd, -0.015, -0.0003, 0.015, 0.0, color=INK, lw=0.0); vd.fill(np.array([[-0.015, 0], [0.015, 0], [0.015, tshell], [-0.015, tshell]]), fc="#9AA3B2", ec=INK, lw=0.5)
vd.fill(np.array([[-0.015, tshell], [0.015, tshell], [0.015, tshell+mr1.T_COAT], [-0.015, tshell+mr1.T_COAT]]), fc=AMBER, ec=INK, lw=0.3)
hat = [(-0.015, tshell), (-0.007, tshell), (-0.004, tshell+0.003), (0.004, tshell+0.003), (0.007, tshell), (0.015, tshell)]
vd.lines([np.array(hat)], color=BLUE, lw=1.8); vd.lines([np.array([[-0.015, 0.012], [0.015, 0.012]])], color=INK, lw=0.8); vd.text(0, 0.0135, "OML skin 1.48 mm (sandwich)", size=4.6)
vd.dim((-0.015, 0), (-0.015, tshell), 0.25, "duct shell 0.28 mm (0.011 in)", side=-1); vd.dim((0.017, 0), (0.017, 0.003+tshell), 0.2, "hat 3 mm", side=1); vd.dim((-0.015, -0.001), (0.015, -0.001), 0.3, "ring 30 mm developed (1.18 in)", side=-1)
vd.text(0, -0.0065, "section through an omega ring, 3:1: gas path below, fuel above", size=4.6, color=MUTED)
rows = [("Shell INL-102", "2 plies 0.14 mm 0/90 weave = 0.28 mm, area %.3f m2 (%.2f ft2), %.3f kg" % (d["area_m2"], d["area_m2"]*10.764, d["m_shell"])),
        ("Fuel skim INL-103", "epoxy 0.05 mm on the fuel side (weave is not fuel-tight), %.3f kg (ASSUMED, leak coupon first)" % d["m_coat"]),
        ("Omega rings INL-104..%d" % (103+len(d["rings"])), "x = " + ", ".join("%.3f" % r for r in d["rings"]) + " m; 2-ply hat 8 flange x 3 high; %.3f kg total" % d["m_rings"]),
        ("Bulkheads FUL-110..114", "x = " + ", ".join("%.3f" % b for b in d["bulkheads"]) + " m (act as ring supports in the collapse check)"),
        ("Collapse check", "Windenburg per bay, knock-down 0.8, E 45 GPa, 1.5 x fuel head at 5 g, duct pressure credited 0: worst ratio %.2f" % d["min_margin"]),
        ("Mass vs bill", "CAD duct group %.3f kg (shell + skim + rings) vs bill S21 0.132 + T10 0.035 = 0.167: +%.3f kg. MR1 deletes the inner bladder film: F01 -%.3f kg in CAD (bill F01 unchanged at 0.442) -> net %+.3f kg" % (d["m_shell"]+d["m_coat"]+d["m_rings"], d["m_shell"]+d["m_coat"]+d["m_rings"]-0.167, d["m_inner_film_saved"], d["m_shell"]+d["m_coat"]+d["m_rings"]-0.167-d["m_inner_film_saved"])),
        ("Build", "wrap 2 plies on a wash-out printed mandrel, cure, brush the skim, bond the omega rings, leak test a 20 kPa water coupon BEFORE the first article, then mate the 4 bladders (outer film only); bulkhead slots pass fuel."),
        ("Open", "weave porosity and the 0.05 mm skim are not coupon-proven; duct internal pressure not credited; if the skim fails, the F01 credit is lost (+%.3f kg)" % d["m_inner_film_saved"])]
wtable(sh, 0.5, 5.9, rows, 1.7, 9.5, title="MR1 DATA")
bays = d["bays"]; table(sh, 12.2, 5.6, [("%.3f-%.3f" % (b["x0"], b["x1"]), "%.0f" % (b["D"]*1e3), "%.0f" % (b["L"]*1e3), "%.1f" % (b["p_cr"]/1e3), "%.1f" % (b["p_req"]/1e3), "%.2f" % (b["p_cr"]/b["p_req"])) for b in bays], [1.0, .5, .5, .75, .8, .5], hdr=("bay x m", "D mm", "L mm", "p_cr kPa", "p_req kPa", "ratio"), size=4.8, rh=0.2, title="COLLAPSE BAYS")

# ====================================================== elevon linkage sheet
sh = sheet("D-G2-ELV-01", "Elevon servos and linkage, right wing", "both X10 at y 0.150 (flush); outboard panel driven through the torsion box; replaces the round-2 y 0.185 bay (1.9 mm bulge, rod through the fin slot)", 1, 1)
m = 0.95; S = IN*m
def X(y, xi): return c.wing_xle(y)+xi*c.wing_c(y)
def clipx(xy, lo=2.14, hi=2.335):
    ok = (xy[:, 1] >= lo) & (xy[:, 1] <= hi); return xy[ok]
v = View(sh, 0.9-0.12*S, 1.5+2.335*S, S)    # u = y, v = -x : paper y = oy + v*S
def L_(y_, x_): return np.c_[y_, -np.asarray(x_)]
ys = np.linspace(0.12, 0.2828, 40)
for xi, col, lw, ls_ in ((1.0, INK, 1.1, "-"), (0.30, MUTED, 0.7, "--"), (0.62, MUTED, 0.9, "--"), (0.75, BLUE, 0.8, "-.")):
    xx_ = np.array([X(y, xi) for y in ys]); ok = (xx_ >= 2.14) & (xx_ <= 2.335)
    if ok.sum() > 1: v.lines([L_(ys[ok], xx_[ok])], color=col, lw=lw, ls=ls_)
for yr in c.w["ribs"]:
    xa = max(X(yr, 0.30), 2.14); v.lines([np.array([[yr, -xa], [yr, -X(yr, 1.0)]])], color=BORDER, lw=1.0)
v.lines([np.array([[0.12, -2.14], [0.2828, -2.14]])], color=BORDER, lw=0.4, ls=":"); v.text(0.205, -2.14+0.004, "plan cut at x 2.14 m", size=4.2, color=MUTED)
f0 = c.tipfins[1]; fy = abs(f0["y_station_m"]); fx0 = f0["x_le_root_m"]
rect(v, fy-0.003, -2.335, fy+0.003, -fx0, color=AMBER, lw=1.2); v.text(fy+0.02, -fx0-0.045, "tip fin 6 mm", size=4.6, color=AMBER, ha="left")
xi_ = X(0.150, 0.62)-0.003-0.01675; xo_ = xi_-0.0365
for xc, nm in ((xi_, "SVI X10"), (xo_, "SVO X10")): rect(v, 0.135, -(xc+0.01675), 0.165, -(xc-0.01675), color=BLUE, lw=1.1); v.text(0.150, -xc, nm, size=4.6, color=BLUE)
yb = 0.234; xb = X(yb, 0.46); yh = 0.2475
v.lines([np.array([[0.165, -xo_], [yb, -xb]])], color=INK, lw=1.5); rect(v, yb-0.007, -(xb+0.007), yb+0.007, -(xb-0.007), color=INK, lw=1.0); v.text(yb-0.012, -xb+0.016, "bellcrank", size=4.5)
v.lines([np.array([[yh, -xb], [yh, -X(yh, 0.75)]])], color=INK, lw=1.5); v.lines([np.array([[0.150, -(xi_-0.01675)], [0.150, -X(0.150, 0.75)]])], color=INK, lw=1.5)
v.text(0.152, -X(0.150, 0.75)-0.012, "SVI rod 3:1 to the inboard panel", size=4.5, ha="left"); v.text(yh+0.004, -X(yh, 0.75)-0.012, "SVO chordwise rod 1.5:1,\nhorn y 0.2475", size=4.5, ha="left")
v.dim((0.165, -xo_+0.022), (yb, -xo_+0.022), 0.0, "spanwise rod 1.5 mm, %.0f mm (%.2f in)" % ((yb-0.165)*1e3, (yb-0.165)*IN), side=1)
v.dim((0.150-0.015, -xi_-0.026), (0.150-0.015, -xo_+0.0), 0.0, None, side=1)
v.text(0.123, -X(0.123, 0.30)-0.004, "30 % spar", size=4.4, color=MUTED, ha="left"); v.text(0.125, -X(0.125, 0.62)-0.012, "62 % spar", size=4.4, color=MUTED, ha="left"); v.text(0.125, -X(0.125, 0.75)-0.012, "hinge line 75 %", size=4.4, color=BLUE, ha="left"); v.text(0.125, -X(0.125, 1.0)-0.012, "trailing edge", size=4.4, ha="left")
sh.ax.text(0.9, 1.45, "plan view right wing, 1:1 (x aft is down the page, y outboard to the right), panels y 0.12-0.214 and 0.228-0.274", fontsize=5, fontfamily="DejaVu Sans Mono", color=MUTED)
sec = [(yy, c.wing_c(yy)) for yy in (0.150, 0.185, 0.234)]
rows = [("Why SVO moved", "y 0.185 inner height 8.6 mm < X10 10 mm: needs a 1.9 mm bulge on one face and a rod through the 14 mm fin slot (fin 6 mm thick, 16-ply patch): unproven. y 0.150 gives 11.1 mm inner height at x/c 0.62: flush, 1.1 mm margin."),
        ("Inner heights", "; ".join("y %.3f: chord %.0f mm, t %.1f mm at x/c 0.55, inner %.1f mm" % (yy, ch*1e3, 4*0.04*ch*0.55*0.45*1e3, 4*0.04*ch*0.55*0.45*1e3-1.6) for yy, ch in sec)),
        ("Route", "SVO shaft along x, arm swings in the y-z plane; 1.5 mm steel rod runs spanwise at x/c 0.46 through d4 holes in ribs y 0.202/0.214/0.228, then a 14 x 14 x 2.5 mm Al 7075 bellcrank (vertical axis, 1:1) between ribs 0.228 and 0.240, then a 1.5 mm rod aft through a 4 x 6 slot in the rear spar web to a horn on the outboard panel at y 0.2475 (between the pins at 0.240 and 0.262)."),
        ("Torque", "outboard panel span 0.046 m, chord ~0.14 m: hinge moment ~ S x c about 0.04 of the inboard panel (inboard need 1.99 N.m at 28 kPa, avionics G2_RC6): ~0.1 N.m (ASSUMED scaling) against 0.75 N.m available at 1.5:1. Stroke 5 deg x 18 mm horn = 1.6 mm rod = +/-7.5 deg of a 12 mm arm."),
        ("Mass", "rod 0.0015 + chordwise rod 0.0010 + bellcrank 0.0012 kg per side; round-2 SVO rod 0.002 deleted: net about +0.002 kg per side; no skin bulge, no drag blister (round-2 bulge was about 1 cm2)."),
        ("Open", "free play over a 70 mm rod (bench BT-06 weigh and slop check), rib hole stress concentration (structure), servo pair heat soak (BT-05), bellcrank clearance: inner height only 4.9 mm at y 0.234.")]
wtable(sh, 8.6, 9.5, rows, 1.1, 6.9, title="ELEVON DATA")

# ====================================================== fin sheet
f = c.tipfins[1]; cr, ct, h = f["root_chord_m"], f["tip_chord_m"], f["height_m"]
sh = sheet("D-G2-FIN-01", "Tip fin FIN-101/201 and root patch WNG-511/521", "235 mm straight up fin, no rudder (rc7); patch per structure FIN_PIVOT_REPORT (PR #117)", 1, 1)
m = 0.85; v = View(sh, 1.2, 1.6, IN*m)
v.lines([np.array([[0, 0], [cr, 0], [ct, h], [0, h], [0, 0]])], color=INK, lw=1.2)
v.lines([np.array([[0.34*cr, 0.0], [cr, 0.0], [cr, 0.012], [0.34*cr, 0.012], [0.34*cr, 0.0]])], color=BLUE, lw=1.4); v.text(0.67*cr, 0.022, "16-ply patch on the wing skin\naft of x/c 0.34", size=4.6, color=BLUE)
v.dim((0, 0), (cr, 0), 0.4, "root chord %.1f mm (%.3f in)" % (cr*1e3, cr*IN), side=-1); v.dim((0, h), (ct, h), 0.3, "tip chord %.1f mm (%.3f in)" % (ct*1e3, ct*IN), side=1); v.dim((0, 0), (0, h), 0.5, "height %.0f mm (%.2f in)" % (h*1e3, h*IN), side=1)
v.text(0.45*cr, 0.5*h, "area %.4f m2 (%.1f in2)\nt/c 3.0 %%, LE sweep 0 deg\ntaper 0.40" % (f["area_m2"], f["area_m2"]*1550.0), size=5.2)
sh.ax.text(1.2, 1.35, "side view, scale 1:%.2g" % (1/m), fontsize=5, fontfamily="DejaVu Sans Mono", color=MUTED)
vs = View(sh, 8.6, 8.2, IN*1.0); xi = np.linspace(0, 1, 40); half = 0.5*4*0.03*cr*xi*(1-xi); vs.lines([np.c_[xi*cr, half], np.c_[xi*cr, -half]], color=INK, lw=1.1)
vs.lines([np.c_[xi*cr, np.maximum(half-f["skin_mm"]*1e-3, 0)], np.c_[xi*cr, -np.maximum(half-f["skin_mm"]*1e-3, 0)]], color=MUTED, lw=0.5, ls="--")
vs.dim((0, -0.005), (cr, -0.005), 0.4, "root section chord %.1f mm (%.3f in), 1:1" % (cr*1e3, cr*IN), side=-1); vs.dim((0.5*cr, -0.5*0.03*cr), (0.5*cr, 0.5*0.03*cr), 0.2, "t %.1f mm" % (0.03*cr*1e3), side=1)
rows = [("Skins FIN-x01", "%.1f mm CFRP per face (12 plies x 0.125 mm, params skin_mm) over Rohacell 71 core (FIN-x02); solid root fitting through the wing (variant b); CAD 0.0997 kg + foam 0.0021 per fin" % f["skin_mm"]),
        ("Station / base", "y %.4f m, x_le root %.4f m (%.2f in), straight up (no cant); fixed surface (rudders deleted rc7)" % (abs(f["y_station_m"]), f["x_le_root_m"], f["x_le_root_m"]*IN)),
        ("Patch WNG-511/521", "16-ply CFRP QI inside the wing upper skin, x %.3f-%.3f m (aft of x/c 0.34 of the fin root), y 0.15-0.25 m; 8-ply cap strips; fin moment arm 0.80 (structure rc7 basis)" % (f["x_le_root_m"]+0.34*cr, f["x_le_root_m"]+cr)),
        ("Loads", "root bending 17.1 N.m windward at M1.05, 3 deg sideslip, q 28 kPa (CFD); ultimate used 56 N.m; fin zone added mass 0; swept 235 mm (T7) conditional; SAS sideslip limiter"),
        ("Tolerances / build", "OML +/-0.2 mm; toe/cant +/-0.1 deg; root face flatness 0.1 mm; TE >= 0.4 mm. Two half skins vacuum bagged on a male mould, foam core, root plug bonded through the wing slot y 0.214-0.228 (slot 14 mm, fin 6 mm).")]
wtable(sh, 8.4, 6.0, rows, 1.3, 7.0, title="FIN DATA")

# ====================================================== engine mount sheet
xf = c.x_face; strap = (0.148, 0.238); mE = 1.4; rm = 0.097
sh = sheet("D-G2-ENG-01", "Engine mount rings PRP-102/103 at the datasheet strap stations", "P550-PRO: body d175, straps 12 mm wide at 148 and 238 mm from the front (datasheet V1.1, read by eye); hat rings bonded inside the skin", 1, 1)
v = View(sh, 1.0-0.05*IN*mE, 6.7, IN*mE)
xs = np.linspace(xf+0.05, xf+0.30, 60)
v.lines([np.c_[xs-xf, [c.r_oml(x)-rm for x in xs]], np.c_[xs-xf, [c.r_oml(x)-0.00148-rm for x in xs]], np.c_[xs-xf, [c.r_env(x)-rm for x in xs]], np.c_[xs-xf, [c.r_env(x)+0.0041-rm for x in xs]]], color=INK, lw=0.8)
v.text(0.28, c.r_env(xf+0.28)-rm-0.0035, "casing + 4.1 mm blanket", size=4.6, color=MUTED); v.text(0.28, c.r_oml(xf+0.28)-rm+0.0035, "OML skin 1.48 mm", size=4.6, color=MUTED)
hs = []
for st in strap:
    xr = xf+st; r0 = c.r_oml(xr)-0.00148; hh = r0-(c.r_env(xr)+0.0046); hs.append(hh)
    pth = [(st-0.012, r0-rm), (st-0.006, r0-rm), (st-0.006, r0-hh-rm), (st+0.006, r0-hh-rm), (st+0.006, r0-rm), (st+0.012, r0-rm)]
    v.lines([np.array(pth)], color=BLUE, lw=1.8); v.dim((st+0.006, r0-hh-rm), (st+0.006, r0-rm), 0.35, "h %.1f mm" % (hh*1e3), side=-1)
    v.dim((st-0.012, r0-rm), (st+0.012, r0-rm), 0.35, "24 mm (0.945 in) bonded", side=1); v.text(st, c.r_env(xr)-rm-0.0085, "strap 12 mm, x %.3f m" % xr, size=4.8, color=AMBER)
v.dim((strap[0], c.r_env(xf+strap[0])-rm-0.0125), (strap[1], c.r_env(xf+strap[1])-rm-0.0125), 0.0, "strap pitch 90 mm (3.543 in)", side=-1)
sh.ax.text(1.0, 6.0, "section through the axis, radial scale exaggerated by none: 1.4:1, r offset by 97 mm", fontsize=5, fontfamily="DejaVu Sans Mono", color=MUTED)
rows = [("Ring PRP-102 / 103", "Ti-6Al-4V sheet 0.8 mm formed hat ring: flanges 6 mm each side bonded inside the skin (24 mm), walls 6 mm apart (12 mm crown), crown at r_env + 4.6 mm (clears the 4 mm blanket); depth h = %.1f / %.1f mm" % tuple(hh*1e3 for hh in hs)),
        ("Why moved", "round-2 rings sat at xf+0.06/+0.30 (x 1.493 / 1.733), not at the engine's own strap stations; ring 2 was also under the gear band (CAD mass 0.0001 kg, no usable depth). Datasheet straps: x %.3f and %.3f m." % (xf+strap[0], xf+strap[1])),
        ("Strap interface", "2 x M3 per strap through 12 x 3 slits in the blanket into the crown (nutplate 2 per ring). Vendor bracket height 216/230 mm (datasheet, by eye) vs inner skin radius %.1f / %.1f mm at the strap stations: the 230 mm bracket does NOT fit at strap 2 -> custom low-profile straps 12 x 0.8 Ti with 4 tabs at +/-45 deg (ASSUMED)." % tuple((c.r_oml(xf+st)-0.00148)*1e3 for st in strap)),
        ("Masses", "bill T02 0.20 + T03 0.06 kg (rings + tabs); CAD hat rings about 0.03 kg each from the solids; remainder is tabs, nutplates and straps (not modelled): reconcile at the weigh-in."),
        ("Open", "vendor drawing (strap height, hole pattern) needed; 550 N thrust + 5 g side loads through 2 rings (structure check); casing growth 0.5 mm radial.")]
wtable(sh, 0.6, 4.6, rows, 1.5, 12.5, title="ENGINE MOUNT DATA")

# ====================================================== afterburner mounts sheet
sh = sheet("D-G2-ABM-01", "Afterburner module ABM-1 mounts (M1 flange adapter, M11 brackets, slide mount)", "127 mm liner, flange at x 1.85 m; build pack 10_MODULE_BUILD.md; tail skin 75.6 mm = ZERO radial margin", 1, 1)
m = 0.45; v = View(sh, 1.0, 7.0, IN*m); x0_ = 1.85
xs = np.linspace(x0_, 2.57, 120); v.lines([np.c_[xs-x0_, [c.r_oml(x) for x in xs]], np.c_[xs-x0_, -np.array([c.r_oml(x) for x in xs])]], color=INK, lw=0.9)
prof = [(0, 0.052), (0.15, 0.0635), (0.55, 0.0635), (0.72, 0.045)]; xp_ = np.array([q[0] for q in prof]); rp_ = np.array([q[1] for q in prof])
xx = np.linspace(0, 0.72, 60); rl = np.interp(xx, xp_, rp_); v.lines([np.c_[xx, rl], np.c_[xx, -rl], np.c_[xx, rl+0.0112], np.c_[xx, -rl-0.0112]], color=MUTED, lw=0.7)
for xr_, nm in ((0.17, "H1 fixed"), (0.48, "H2 slide")):
    x = x0_+xr_; rr_ = float(np.interp(xr_, xp_, rp_))+0.0112; v.lines([np.array([[xr_, rr_], [xr_, c.r_oml(x)]]), np.array([[xr_, -rr_], [xr_, -c.r_oml(x)]])], color=BLUE, lw=2.0); v.text(xr_, c.r_oml(x)+0.012, nm, size=5.2, color=BLUE)
v.lines([np.array([[0, -0.1], [0, 0.1]])], color=AMBER, lw=1.5); v.text(0.0, 0.112, "flange plane x 1.850 m", size=5, color=AMBER)
v.dim((0, -0.098), (0.72, -0.098), 0.3, "module length 720 mm (28.35 in), exit x %.2f m" % (x0_+0.72), side=-1); v.dim((0.0, 0.052), (0.0, -0.052), 0.45, "d104 gas path (ASSUMED)", side=1)
v.dim((0.17, c.r_oml(x0_+0.17)), (0.17, -c.r_oml(x0_+0.17)), 0.0, None, side=1)
sh.ax.text(1.0, 4.9, "section through the axis at 0.45:1; module = 63.5 mm liner radius + 0.5 mm wall + 11.2 mm insulation stack = 75.2 mm vs skin 75.6 mm", fontsize=5, fontfamily="DejaVu Sans Mono", color=MUTED)
rows = [("M1 adapter + V-band", "IN625 or 321 SS machined ring 4 mm, gas path d104 (ASSUMED, confirm on the engine), V-band clamp to the P550 tail flange; tail pipe shortened to the flange per datasheet; 0.10 kg (build pack M1)"),
        ("M11 H1 (fixed)", "2 mm Ti-6Al-4V bracket: 4 tabs 6 x 11.2 x 2 mm at 90 deg, welded to the liner through a 0.8 mm IN625 doubler ring 20 mm wide at x_rel 170 mm; tabs cross the 11.2 mm insulation stack through slits and bolt (2 x M3 each) to a Ti ring frame 8 mm wide bonded to the 0.3 mm Ti skin"),
        ("M11 H2 (slide)", "same ring frame at x_rel 480 mm with a slotted tab (slot 4 x 12 mm for about 0.7 mm axial growth per metre at a 1000 K liner), 4 tabs"),
        ("Radial fit", "skin 75.6 mm over x 2.05-2.30 m, module 75.2 mm: 0.4 mm; CAD tail grown 5.3 mm (gear_d3b_cadskin_tail); tabs are the only metal path from the hot liner to the skin: conduction check pending (Gate A thermocouples)"),
        ("Mass", "build pack M11 0.20 kg (2 hardpoints), M1 0.10 kg; the ABM-1 module and its mounts are NOT in the CAD part set (envelope only: engine exit plane, tail skin and the interference check carry the 5.3 mm growth)."),
        ("Open", "flange bolt pattern and gas-path ID unpublished; hardpoint loads (550 N reheat thrust + nozzle load) not sized; hot clearance after growth; no overlap with the gear band at x 1.74 (forward of the flange).")]
wtable(sh, 0.6, 4.3, rows, 1.5, 12.5, title="AFTERBURNER MOUNT DATA")

for sh_ in sheets: sh_.fig.savefig(os.path.join(OUTD, sh_.num+".pdf")); print(sh_.num)
with PdfPages(os.path.join(OUTD, "SSRC1_RevG2_Dimensioned_Sheets.pdf")) as pdf:
    for sh_ in sheets: pdf.savefig(sh_.fig)
json.dump(dict(mr1={k: v_ for k, v_ in d.items() if k != "bays"}), open(os.path.join(OUTD, "mr1_summary.json"), "w"), indent=1, default=float)
