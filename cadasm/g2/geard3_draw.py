"""gear_d3 dimensioned manufacturing sheets D-G2-GEAR-02-nn (one per part) + sizing checks. python3 -m cadasm.g2.geard3_draw
Loads (ULTIMATE, rc5): vertical 578 N, spin-up drag 289 N (mu 0.5, 156 kt), side 257 N from 25 deg splay (gear_f/gear_knuckle_G2.json, gear_sink27_G2.json; structure BUILD_STRUCTURE 10.13). Knuckle resultant 635 N.
Material allowables (ASSUMED handbook minima, MMPDS-class values rounded down): 7075-T6 Ftu 524 Fty 455 Fsu 303 MPa; Ti-6Al-4V Ftu 900; 4340 HT Ftu 1100; 17-4PH H1025 Ftu 1070. All sizes ASSUMED until bench-tested."""
import os, json, math, csv, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Circle
from . import oml3d as O
D = os.path.join(O.OUT, os.environ.get("G3_DIR", "gear_d3"))
FZ, FD, FS = 578., 289., 258.
Lp = 0.348; lat = 0.153; arm_base = 0.155           # pivot->axle length, lateral offset, rod length below tube bottom
chk = {}
def tube(do, t): ri = do/2-t; I = math.pi/4*((do/2)**4-ri**4); return I, I/(do/2)
# MG-101 oleo outer tube: base bending at the pivot (rod fully extended): drag 289 N x arm to pivot plus lateral component of vertical load
Mp_bound = math.hypot(FD*Lp, FZ*lat)    # N.m conservative bound without the forward-rake relief
Mp = 100.0    # N.m gear review gear_d3_review_G2.json: forward rake cuts strut load 1,740 -> about 625 N, tube bending about 100 N.m
for do, t in ((16, 1.5), (18, 1.5)):
    I, Z = tube(do, t); s = Mp*1e3/Z; chk[f"MG-101 tube {do}x{t}"] = dict(M_Nm=round(Mp, 1), bound_134_MS=round(524/(Mp_bound*1e3/Z)-1, 2), sigma_MPa=round(s, 0), MS_Ftu524=round(524/s-1, 2))
# MG-102 rod Ti 12x1.5 bending at the tube mouth
I, Z = tube(12, 1.5); Mr = Mp*arm_base/Lp; chk["MG-102 rod Ti 12x1.5"] = dict(M_Nm=round(Mr, 1), sigma_MPa=round(Mr*1e3/Z, 0), MS_Ftu900=round(900/(Mr*1e3/Z)-1, 2))
# MG-103 knuckle pin 6 mm double shear + lug bearing
Rn = 635.; A = math.pi*3**2; chk["MG-103 pin d6 4340"] = dict(tau_MPa=round(Rn/(2*A), 1), MS_Fsu650=round(650/(Rn/(2*A))-1, 1), bearing_MPa=round(Rn/(6*4), 1), MS_7075_Fbru700=round(700/(Rn/(6*4))-1, 1))
# MG-104 axle stub 8 mm 4340, cantilever 12 mm
M = FZ*0.012; Z = math.pi*8**3/32; chk["MG-104 axle d8 4340"] = dict(M_Nm=round(M, 1), sigma_MPa=round(M*1e3/Z, 0), MS_Ftu1100=round(1100/(M*1e3/Z)-1, 1))
# MG-106 down-lock strut 8x1 7075, L 0.16, load = pitch couple 87 N.m over 0.05 m arm
I, Z = tube(8, 1.0); P = 87/0.05; Pcr = math.pi**2*71000*I/160**2; chk["MG-106 strut 8x1 7075"] = dict(load_N=round(P), Pcr_N=round(Pcr), MS=round(Pcr/P-1, 2))
# MG-110 saddle bearing (structure 10.13): 435 N per bolt, Ti 1.5 mm, M4: bearing = 435/(4*1.5)=72 MPa
chk["MG-110 saddle Ti 1.0"] = dict(bearing_MPa=round(435/(4*1.0), 0), MS_Fbru1300=round(1300/(435/(4*1.0))-1, 1))
# door hinge pin 2 mm Ti, door load 18 N inertia + 150 N aerodynamic (q 28 kPa on 64x64 mm = 115 N)
chk["MG-108 door 64x64x0.6 4 ply"] = dict(q_load_N=round(28e3*0.064*0.064), note="held by 2 uplock latches + hinge; panel bending checked by 4-ply sandwich-free plate: sigma=0.75 q a^2/t^2 ~ 0.75*28e3*0.064^2/0.0006^2 -> exceeds plate, so core: 1 mm Rohacell 31 + 2 plies each face (t 1.6 mm)")
json.dump(chk, open(os.path.join(D, "gear_d3_sizing.json"), "w"), indent=1)

# ---------- drawing helpers
def dim(ax, p0, p1, txt, off=6, vert=False):
    (x0, y0), (x1, y1) = p0, p1
    if not vert: yy = max(y0, y1)+off; ax.annotate("", (x0, yy), (x1, yy), arrowprops=dict(arrowstyle="<->", lw=.6)); ax.plot([x0, x0], [y0, yy], "k", lw=.3); ax.plot([x1, x1], [y1, yy], "k", lw=.3); ax.text((x0+x1)/2, yy+off*.25, txt, ha="center", fontsize=6.5)
    else: xx = max(x0, x1)+off; ax.annotate("", (xx, y0), (xx, y1), arrowprops=dict(arrowstyle="<->", lw=.6)); ax.plot([x0, xx], [y0, y0], "k", lw=.3); ax.plot([x1, xx], [y1, y1], "k", lw=.3); ax.text(xx+off*.25, (y0+y1)/2, txt, va="center", fontsize=6.5)
def rect(ax, x, y, w, h, fill="0.9"): ax.add_patch(Rectangle((x, y), w, h, fc=fill, ec="k", lw=.8))
def circ(ax, x, y, r, fill="0.9"): ax.add_patch(Circle((x, y), r, fc=fill, ec="k", lw=.8))
def cl(ax, x0, y0, x1, y1): ax.plot([x0, x1], [y0, y1], "k-.", lw=.4)
def sheet(pdf, pn, title, mat, mass, draw, notes, tol, fits, fast, check):
    fig = plt.figure(figsize=(11.7, 8.3)); ax = fig.add_axes([0.04, 0.38, 0.92, 0.56]); ax.set_aspect("equal"); ax.axis("off"); draw(ax); ax.autoscale_view()
    fig.text(0.04, 0.965, f"D-G2-GEAR-02  {pn}  {title}", fontsize=10, weight="bold"); fig.text(0.04, 0.945, f"Material {mat}   mass {mass:.3f} kg each (calc from drawing)   dimensions mm, scale not fixed   third angle   Rev G.2 rc6 (gear_d3)", fontsize=7)
    t = fig.add_axes([0.04, 0.02, 0.92, 0.34]); t.axis("off")
    txt = f"TOLERANCES: {tol}\nFITS: {fits}\nFASTENERS: {fast}\nSIZING CHECK (ultimate 578 N vertical, 289 N drag, 257 N side): {check}\nNOTES:\n" + "\n".join(f" {i+1}. {n}" for i, n in enumerate(notes))
    t.text(0, 1, txt, va="top", fontsize=6.6, wrap=True, family="monospace")
    pdf.savefig(fig); plt.close(fig)
COMMON = ["Break all edges 0.2 max; no sharp internal corners on 7075 (R0.5 min).", "Mark PN, rev and R/L with vibro-etch; LH is the mirror (y -> -y) of this drawing unless noted.", "Rigging/assembly: see D-G2-GEAR-03 (assembly sequence); first article: jig fit + swept-envelope check, 36,800 rpm wheel spin, 50 cycles at 589 N vertical + 235 N side, brake tap before every gear-up (avionics sequence)."]
masses = {}
with PdfPages(os.path.join(D, "D-G2-GEAR-02_parts.pdf")) as pdf:
    # 101 oleo outer tube 18 x 1.5, 190 long
    def d101(ax):
        rect(ax, 0, 0, 190, 18); rect(ax, 0, 1.5, 190, 15, "w"); cl(ax, -8, 9, 200, 9); dim(ax, (0, 18), (190, 18), "190 +/-0.2", 7); dim(ax, (190, 0), (190, 18), "OD 18 -0.05", 8, True)
        ax.text(95, -9, "ID 15 H7 (+0.018/0), Ra 0.4 hone; wall 1.5; internal groove for rod seal at 12 from lower end", ha="center", fontsize=6.5)
        circ(ax, 235, 9, 9); circ(ax, 235, 9, 7.5, "w"); dim(ax, (226, 18), (244, 18), "OD18", 6)
        rect(ax, 0, 18, 12, 4); ax.text(2, 24, "pivot lug 12 x 4, bore 6 H7 at 6 from end (to rotary actuator output)", fontsize=6)
    A = math.pi*(81-56.25); m = A*190*2.81e-6; masses["MG-101"] = m
    sheet(pdf, "MG-101", "Oleo outer tube", "7075-T6 tube 18 x 1.5, per AMS 4122 (sourcing: stock tube, lathe)", m, d101, COMMON+["Upgrade from 16 x 1.5 booked: 16 x 1.5 fails the combined roll+pitch bending case (-0.06); 18 x 1.5 +0.22.", "Gas/oil damper: air-spring 6 bar precharge plus 2 ml silicone oil 100 cSt, orifice 1.2 mm; stroke 91 mm (2.13 m/s), 151 mm option needs 231 mm tubes (gear_sink27_G2.json).", "Anodise type II, seal pocket masked."], "general +/-0.2; bore H7; concentricity ID/OD 0.1; straightness 0.1 per 100", "rod guide bushing 12 F7/h6 (PTFE-bronze, COTS 12x15x10); piston head 15 g6", "pivot lug bore 6 H7 receives the 6 mm output shaft of MG-105", str(chk["MG-101 tube 18x1.5"]))
    # 102 rod
    def d102(ax):
        rect(ax, 0, 0, 200, 12); rect(ax, 0, 1.5, 200, 9, "w"); dim(ax, (0, 12), (200, 12), "200 +/-0.2", 7); dim(ax, (200, 0), (200, 12), "OD 12 h6", 8, True)
        rect(ax, -10, 2, 10, 8); ax.text(-12, -5, "M8x1 thread, 10 long (to knuckle block)", fontsize=6)
        rect(ax, 0, -1.5, 25, 15, "0.75"); ax.text(2, 15, "piston head OD 15 g6, 25 long, groove for PTFE ring", fontsize=6)
    A = math.pi*(36-20.25); m = A*200*4.43e-6+0.006; masses["MG-102"] = m
    sheet(pdf, "MG-102", "Oleo rod", "Ti-6Al-4V seamless tube 12 x 1.5 (AMS 4943), hard-chrome or nitrided OD", m, d102, COMMON+["Chrome/nitride OD to 0.02 mm, Ra 0.2; bleed hole 1 mm in piston head.", "Booked 0.038 kg was a solid assumption; tube + plug + head 0.050."], "OD 12 h6; length +/-0.2; runout 0.05", "OD 12 h6 in 12 F7 bushing", "M8x1 thread class 6g into MG-103 with Loctite 648", str(chk["MG-102 rod Ti 12x1.5"]))
    # 103 knuckle block
    def d103(ax):
        rect(ax, 0, 0, 30, 25); rect(ax, 0, 10, 30, 5, "w"); circ(ax, 15, 12.5, 3, "w"); dim(ax, (0, 25), (30, 25), "30 +/-0.1", 7); dim(ax, (30, 0), (30, 25), "25 +/-0.1", 6, True)
        ax.text(0, -6, "Clevis slot 5.2 +0.1 wide x 15 deep; two 4 mm lugs; pin bore 6 H7 across; M8x1 blind tapped 10 deep top; cam pad 11 mm travel", fontsize=6)
        cl(ax, 15, -4, 15, 30)
    m = 30*20*25*2.81e-6*0.55; masses["MG-103"] = m
    sheet(pdf, "MG-103", "Knuckle block (21 deg hub fold)", "7075-T651 bar 32 x 22 x 27 blank, machined", m, d103, COMMON+["Knuckle axis along x through the axle centre (gear_knuckle_G2.json); fold 21.2 deg; hard stop on the block face at the extended position; over-centre latch MG-107 locks it.", "Pin: 6 mm 4340 h6 x 24, double shear, retained by two e-clips; positive mechanical stop - an unlatched knuckle loses the leg."], "general +/-0.1; bore H7 0.01 position", "pin 6 h6 in bore 6 H7 (snug), lug fit 6 H7/h6", "M8x1 rod thread; 2 x M2 for latch bracket", str(chk["MG-103 pin d6 4340"]))
    # 104 wheel + axle
    def d104(ax):
        circ(ax, 25, 25, 25); circ(ax, 25, 25, 4, "w"); dim(ax, (0, 50), (50, 50), "OD 50 (JP50MMWBS)", 6); rect(ax, 70, 0, 20, 50); rect(ax, 90, 21, 12, 8, "0.7"); dim(ax, (70, 50), (90, 50), "20", 6); ax.text(70, -8, "axle stub 8 mm 4340 x 12 cantilever, M8 nut; brake rotor 36 x 4 steel inside rim (0.031 kg)", fontsize=6)
        cl(ax, 25, -4, 25, 54)
    masses["MG-104"] = 0.065
    sheet(pdf, "MG-104", "Wheel 50 x 20 with brake and axle stub (COTS wheel, custom stub)", "wheel: JP Hobby JP50MMWBS (published OD 50 mm; width and rating not published - verify); stub 4340 HT 1100 MPa", 0.065, d104, COMMON+["Wheel rating unpublished: spin to 36,800 rpm (1.2 x 30,700) and 589 N tyre load test before flight.", "Brake rotor capped at 350 K rise (rotor 0.044 kg for gear thread's cap)."], "stub OD 8 h6, bearing seat 8 k5", "bearing 8x14x4 each side (COTS 688)", "M8x0.75 castle nut + cotter, Loctite 243", str(chk["MG-104 axle d8 4340"]))
    # 105 retract drive
    def d105(ax):
        rect(ax, 0, 0, 40, 36); rect(ax, 3, 3, 33.5, 30, "w"); rect(ax, 5, 3, 33.5, 30, "0.8"); circ(ax, 12, 18, 4, "w"); dim(ax, (0, 36), (40, 36), "40 +/-0.2", 6); dim(ax, (40, 0), (40, 36), "36 +/-0.2", 6, True)
        ax.text(0, -7, "servo KST X10 Pro lies flat (10 mm thick, 30 x 33.5 footprint); crank r 14 on output, toggle link 22 to leg lug; housing 12 high", fontsize=6)
        rect(ax, 70, 0, 40, 12); rect(ax, 72, 2, 36, 8, "w"); dim(ax, (70, 12), (110, 12), "40", 5)
    masses["MG-105"] = 0.045
    sheet(pdf, "MG-105", "Retract drive (KST X10 Pro servo + crank + toggle link)", "GFRP housing 1 mm, crank/toggle 7075 2 mm, servo COTS (KST X10 Pro: 25 g, 10.5 kg.cm at 7.4 V, gear thread data)", 0.045, d105, COMMON+["Servo gives about 180 deg; crank + toggle link gives about 4:1 at the deployed end, 1.7:1 mid-travel for the 111.2 deg leg swing; slew 2-4 s; holding by down-lock strut MG-106 and the uplock, not the servo.", "Housing 40 x 36 x 12 sits in the cover at x 1.70-1.74; cover widened to 56 mm (a 28) so the 33.5 x 30 servo footprint and the crank sweep (r 14) fit; 8.4 V bus if the avionics allow (gear review), toggle ratio 4:1 at the deployed end; crank/toggle travel stays inside the 12 mm height.", "Output axis along (0.43,-0.54,-0.72); mount with a 12 deg wedge shim on the MG-110 saddle.", "Alternative servo KST X10 HV; verify torque against the 4 N.m need on the bench (published data only)."], "+/-0.2; axis angular +/-0.3 deg", "crank on servo spline 25T; toggle pins 3 h6 in 3 H7", "servo 4 x M2 ear screws; housing to saddle 2 x M3", "need about 4 N.m at the deployed end: 10.5 kg.cm = 1.03 N.m x 4 = 4.1 N.m (MS +0.03 only, slew-limited); flag: thin margin, test")
    def d112(ax):
        ell = __import__("matplotlib.patches", fromlist=["Ellipse"]).Ellipse((0, 0), 54, 18, fc="0.9", ec="k"); ax.add_patch(ell); circ(ax, 0, 0, 9, "w"); dim(ax, (-27, 9), (27, 9), "chord 54", 5); dim(ax, (27, -9), (27, 9), "thickness 18", 5, True); ax.text(-27, -16, "lenticular section, split along the chord, clip-on over the 18 mm tube; length 280 along the leg", fontsize=6)
    masses["MG-112"] = 0.020
    sheet(pdf, "MG-112", "Clip-on 3:1 lenticular leg fairing", "Rohacell 31 core + 1 ply 90 g/m2 glass", 0.020, d112, COMMON+["In the stowed pose the chord lies across y (54 mm) in the 56 mm cover; clear of the cover by at least 3.7 mm at the tips, 5 mm over the tube."], "+/-0.3", "snap fit on tube 18 h8", "2 x nylon M2 clips", "air torque on extension at 150 kt cut from 3.6 to 1.5 N.m (gear thread)")
    # 106 down-lock strut
    def d106(ax):
        rect(ax, 0, 0, 160, 8); rect(ax, 0, 1, 160, 6, "w"); dim(ax, (0, 8), (160, 8), "160 +/-0.2 (eye to eye)", 6); rect(ax, -10, 2, 10, 4); rect(ax, 160, 2, 10, 4); ax.text(0, -6, "M3 rod-end eyes (COTS) both ends; clevis MG-110/MG-103 7075 +0.04 kg booked", fontsize=6)
    A = math.pi*(16-9); m = A*160*2.81e-6+0.012; masses["MG-106"] = m
    sheet(pdf, "MG-106", "Down-lock strut", "7075-T6 tube 8 x 1 + rod-end eyes (COTS M3)", m, d106, COMMON+["Strut carries the 87 N.m pitch couple over a 0.05 m arm = 1.74 kN.", "TOE / LATERAL STIFFNESS (gear review 21:54Z): service lateral load 32 N per main, bending deflection at the axle < 1 mm, i.e. >= 32 N/mm lateral at the axle. The 18 x 1.5 tube alone gives 13.6 N/mm (2.4 mm at 32 N): the strut must carry a lateral component. Geometry: anchor on the MG-110 saddle inboard of the pivot at pivot height, attach point on the leg 0.16 m below the pivot, strut direction within 30 deg of the y axis (cos >= 0.85). Estimate: strut axial EA/L 9.8 kN/mm x cos2 x (0.16/0.348)2 = 1.7 kN/mm at the axle; the 12 mm Ti rod below the tube (0.148 m cantilever) 71 N/mm governs: about 60 N/mm before pivot, bushing play and saddle compliance (ASSUMED). PROOF: FE of the assembly or a pull test at the axle (32 N lateral, deflection < 1.0 mm, repeat 3 times) before the first flight."], "+/-0.2", "rod-end M3 into tube bore, Loctite 638", "2 x M3 A2 bolts at clevis", str(chk["MG-106 strut 8x1 7075"]))
    # 107 latch
    def d107(ax):
        rect(ax, 0, 0, 15, 12); circ(ax, 4, 6, 1.6, "w"); dim(ax, (0, 12), (15, 12), "15", 5); ax.text(0, -6, "pawl 3 mm 4340; over-centre spring 0.3 N.mm; COTS microswitch 6 x 3 x 2.5 on bracket", fontsize=6)
    masses["MG-107"] = 0.012
    sheet(pdf, "MG-107", "Over-centre latch pawl and limit switch", "pawl 4340 3 mm plate; bracket 7075", 0.012, d107, COMMON+["Latch holds 200 N; limit switch wired to the gear-down indication (red/green on the instrument view)."], "+/-0.1", "pivot 3 mm pin h6 in 3 H7", "2 x M2", "latch force 200 N on pawl 3 x 8: bearing 8 MPa, fine")
    # 108 well door
    def d108(ax):
        rect(ax, 0, 0, 64, 64); dim(ax, (0, 64), (64, 64), "64 +/-0.2", 6); dim(ax, (64, 0), (64, 64), "64 +/-0.2", 6, True); circ(ax, 2, 32, 1.2, "w"); ax.text(5, 30, "hinge pin 2 mm Ti on the outboard edge, 2 hinge knuckles", fontsize=6)
        rect(ax, 90, 0, 1.6, 64, "0.7"); dim(ax, (90, 64), (91.6, 64), "t 1.6 (sandwich)", 4)
    m = 0.064*0.064*1.6*0.8+0.002; masses["MG-108"] = m
    sheet(pdf, "MG-108", "Wheel-well door", "CFRP 2 plies 90 g/m2 each face + 1 mm Rohacell 31 core, Ti 2 mm hinge pin", m, d108, COMMON+["Plate bending at q 28 kPa on 64 x 64 x 0.6 would exceed a 4-ply single skin: sandwich 1.6 mm adopted (+0.003 kg vs 0.6 mm laminate). Door sits on the 4 mm ledge of the inside rim (MG-117); wheel-well stack counts the 1.6 mm door (corrected from 0.6).", "Door held by wheel-contact uplock; closes after the stowed wheel stops."], "+/-0.2; gap to bulge 0.5 +/-0.3", "hinge pin 2 h6 in 2 H7 knuckles", "none (hinge pin retained by e-clip)", str(chk["MG-108 door 64x64x0.6 4 ply"]))
    # 109 slot door
    def d109(ax):
        rect(ax, 0, 0, 40, 25); dim(ax, (0, 25), (40, 25), "40 +/-0.2", 5); dim(ax, (40, 0), (40, 25), "25", 5, True)
    m = 0.04*0.025*1.6*0.8+0.001; masses["MG-109"] = m
    sheet(pdf, "MG-109", "Leg exit slot door", "CFRP sandwich 1.6 mm as MG-108", m, d109, COMMON+["Slot 25 x 40 in the Z4 skin with a 2-ply rim (structure 10.13); door follows the leg and rests in the cover roof."], "+/-0.2", "pin 2 h6", "none", "q on 40 x 25 mm: 28 N; fine")
    def d111(ax):
        rect(ax, 0, 0, 150, 13, "w"); rect(ax, 10, 3, 18, 7, "0.7"); rect(ax, 120, 0, 8, 13, "0.8"); dim(ax, (0, 13), (150, 13), "assembly length 150", 6); ax.text(0, -8, "piston head 15 g6 (PTFE band), gland 12 F7 with 2 x O-ring 12x1.5 + wiper, Schrader-type valve 1.0 mm in the top cap, torque link 2 mm 7075 (2 plates 30 x 8), fork 2 mm for MG-103", fontsize=6)
    m = 0.055; masses["MG-111"] = m
    sheet(pdf, "MG-111", "Oleo internals (gland, piston, seals, valve, torque link, fork)", "7075 / PTFE / NBR; COTS O-rings, valve", m, d111, COMMON+["Gear thread: about 0.11 kg pair for these items (gear_d3_mass_G2.json)."], "+/-0.1; seal grooves per O-ring supplier data", "gland 12 F7/h6 on rod; piston 15 g6 in tube ID 15 H7", "M3 screws for torque link, Loctite 243", "pressure 6 bar precharge: end cap load 106 N, retained by 4 x M3 (shear 4 x 7 MPa OK)")
    # 110 saddle
    def d110(ax):
        rect(ax, 0, 0, 50, 70); circ(ax, 7, 10, 2.1, "w"); circ(ax, 43, 10, 2.1, "w"); circ(ax, 7, 60, 2.1, "w"); circ(ax, 43, 60, 2.1, "w"); circ(ax, 25, 35, 3, "w"); dim(ax, (0, 70), (50, 70), "50 (fore-aft)", 6); dim(ax, (50, 0), (50, 70), "70 (chord, wrapped on r 89.5 skin)", 6, True)
        dim(ax, (7, 10), (43, 10), "36 +/-0.1", -8); ax.text(2, -8, "4 x M4 clearance 4.2 H12; pivot bore 6 H7; bond face lightly grit-blasted, 3M DP460", fontsize=6)
    m = (0.050*0.070*0.001+0.5*(0.0078-0.0035)*0.0003)*4430+0.004; masses["MG-110"] = m   # 100 x 80 mm, 15 mm radii, 70 x 50 mm 1.0 mm core feathered to 0.3 mm, +0.004 pedestal (G2 round 2)
    sheet(pdf, "MG-110", "Ti saddle on the x 1.74 ring (bonded first, bolts secondary)", "Ti-6Al-4V sheet 1.0 mm, formed to r 89.5 mm", m, d110, COMMON+["Structure BUILD_STRUCTURE 10.13: 87 N.m pitch + 77 N.m roll + 257 N side; bonded 0.012 m2 at 10 MPa (0.5 factor) MS >> 10; bolts secondary only.", "Skin local doubler 2 plies under the saddle; exit slot rim 2 plies."], "+/-0.1 hole pattern; form +/-0.3", "pivot bore 6 H7", "4 x M4 A4-80 with nutplates, Loctite 243, torque 2.2 N.m", str(chk["MG-110 saddle Ti 1.0"]))
    def d117(ax):
        rect(ax, 0, 0, 110, 120); rect(ax, 27, 32, 56, 56, "w"); dim(ax, (0, 120), (110, 120), "110 (x 2.03-2.14)", 5); dim(ax, (110, 0), (110, 120), "120 (y 0.06-0.18)", 5, True); dim(ax, (27, 88), (83, 88), "56 x 56 cut-out", 3)
        rect(ax, 27, 32, 24, 4, "0.6"); ax.text(0, -8, "12 plies UD-heavy 150 g/m2 (about 1.7 mm) co-bonded INSIDE the lower skin; 6-ply rim 24 mm wide around the cut-out; wheel disc r 25 stays inside the hole", fontsize=6)
    masses["MG-117"] = 0.028
    sheet(pdf, "MG-117", "Wheel-well lower-skin doubler + rim (structure 10.17)", "CFRP UD-heavy 150 g/m2, 12 plies [0/90 outer 2 plies, 0 x 8 inner, +/-45 x 2], 6-ply rim", 0.028, d117, COMMON+["Placed INSIDE the skin: the bulge outer surface is unchanged. Under the wheel the wheel needs 20 + 2 x 3.0 = 26.0 mm; with the bulge at 12.3 mm below the wing the inner height is 16.1 + 12.3 - 0.4 upper skin - 1.6 door = 26.4 mm (3.2 mm each side). See REPORT_GEAR_D3.md for the corrected stack.", "PROOF TEST (structure 10.17): three root-panel coupons 0.37 x 0.30 m with the 56 mm cut-out, doubler and rim, 4-point bending to 125 N.m plus 600 N shear, before the first airframe; record failure mode and deflection."], "+/-0.3 ply boundaries; hole 56 +0.3/0", "cure 125 C, DP460 at the saddle", "none", "per structure 10.17: 12-ply doubler passes with the 6-ply rim; local lower-cap doubler y 0.06-0.18")
    # --- gear_d3 additions (gear review 21:44Z, structure 10.16)
    def d113(ax):
        rect(ax, 0, 0, 16, 12); circ(ax, 4, 6, 1.1, "w"); circ(ax, 12, 6, 1.1, "w"); dim(ax, (0, 12), (16, 12), "16 +/-0.1", 5); dim(ax, (16, 0), (16, 12), "12", 4, True); ax.text(0, -6, "4340 HT 1100 MPa block 16 x 12 x 10; 2 x M2 clearance 2.2; stop face ground flat", fontsize=6)
    masses["MG-113"] = 0.005
    sheet(pdf, "MG-113", "Down-lock hard stop", "4340 HT 1100 MPa", 0.005, d113, COMMON+["Gear review: a vertical-only impact reverses the couple on the over-centre toggle, so a positive mechanical stop is added to the toggle (+0.005 kg).", "Stop face contacts the oleo tube at the extended position; toggle MG-106 + latch MG-107 retained."], "+/-0.1", "2 x M2 A4-80", "Loctite 243", "contact bearing 289 N on 16 x 4 mm face = 4.5 MPa")
    def d114(ax):
        rect(ax, 0, 0, 70, 60); circ(ax, 35, 30, 3, "w"); dim(ax, (0, 60), (70, 60), "70 (chord)", 5); dim(ax, (70, 0), (70, 60), "60", 5, True); ax.text(0, -6, "3 plies 200 g/m2 twill CFRP, formed on r 89.5 skin (bonded under MG-110), bore 6 H7 open to pivot", fontsize=6)
    masses["MG-114"] = 0.010
    sheet(pdf, "MG-114", "Pivot bond doubler", "CFRP 3 plies 200 g/m2 (about 1.2 mm), cured on the skin", 0.010, d114, COMMON+["Gear review: 58 N.m + 578 N reaction at the x 1.74 pivot is carried into the 0.4 mm shell by the saddle MG-110 and this doubler; bond area 70 x 60.", "Structure 10.16: a 360-degree belt band MG-115 shares the point load."], "+/-0.3", "co-cured / DP460", "none", "578 N over 0.0042 m2 = 0.14 MPa; shear MS >> 10; moment couple governs, see MG-115")
    def d115(ax):
        circ(ax, 0, 0, 95.5); circ(ax, 0, 0, 94.7, "w"); rect(ax, 120, -47.35, 20, 0.8, "0.5"); dim(ax, (120, -46.6), (140, -46.6), "20 +/-0.1", 4); ax.text(100, -75, "band 0.8 x 20, ring ID 179.0 (r 89.5) at x 1.74; 4 mm 5:1 ramps either side of a 0.8 mm joggle in the skin", fontsize=6)
        ax.text(-90, 80, "section: skin 0.4 jogged 0.8 inward; band bonded flush in the groove, outer face flush with the skin", fontsize=6)
    masses["MG-115"] = 0.0844
    sheet(pdf, "MG-115", "External belt band, 360 deg, one per airframe", "7075-T6 strip 1.2 x 25 (0.048 kg) or Ti-6Al-4V (0.075 kg); booked 0.0844 kg incl. adhesive (structure PR #117)", 0.0844, d115, COMMON+["Structure 10.16: the 578 N pivot load acts on a 0.4 mm shell with no room for an internal ring, so a band wraps the fuselage at x 1.74 (0.8 x 20 mm) and ties to the saddle MG-110.", "FLUSH OPTION: mould a 20 mm wide, 0.8 mm deep joggle (4 mm ramps) into the skin so the band is flush; the skin laminate follows the step; frontal area then about 0. UNFLUSH: ring frontal area 2 pi r t = 4.5 cm2 at t 0.8 (r 89.5).", "Wrap by rolling the strip, splice with a 20 x 20 overlap bond + 2 rivets (A4), bond DP460 over the doubler MG-114."], "+/-0.1 width, ring ID +0.3/0", "DP460 0.2 mm bond line", "2 x 2.4 mm blind rivets at the splice", "ring hoop MS depends on structure; band carries 58 N.m via the saddle; strip tension per structure 10.16")
    def d116(ax):
        rect(ax, 0, 0, 150, 15, "w"); rect(ax, 10, -1, 10, 17, "0.7"); rect(ax, 130, -1, 10, 17, "0.7"); dim(ax, (15, 16), (135, 16), "spacing 120 (>= 0.12 m)", 5); ax.text(0, -8, "PTFE-lined bronze flanged bushings 12 x 14 x 10 (COTS), pressed in the 18 x 1.5 tube ends, 135 mm apart", fontsize=6)
    masses["MG-116"] = 0.006
    sheet(pdf, "MG-116", "Oleo guide bushings (x2 per leg)", "PTFE-lined bronze, COTS flanged 12 x 14 x 10 (ASSUMED family)", 0.006, d116, COMMON+["Gear review: the leg axis tilts 27 deg so a 258 N ultimate side load is reacted by the bushing couple; spacing >= 0.12 m (here 0.135 m); breakout test below 5 N; the oleo rod uses these as its guide."], "bore 12 F7; press fit in 14 H7", "ID per bushing, Loctite 641", "none", "side load 258 N, couple over 0.135 m: bushing reaction 258*0.348/0.135 = 665 N; area 12 x 10 = 120 mm2, 5.5 MPa vs PTFE bronze 25 MPa")
with PdfPages(os.path.join(D, "D-G2-GEAR-03_assembly.pdf")) as pdf3:
    fig = plt.figure(figsize=(11.7, 8.3)); fig.text(0.04, 0.96, "D-G2-GEAR-03  gear_d3 assembly sequence and rigging (per side; LH mirrored)", fontsize=11, weight="bold")
    steps = ["0 Mould the 0.8 mm x 20 mm joggle at x 1.74 into the skin; bond MG-114 doubler and the 360-degree belt band MG-115, then MG-110 on it.",
    "1 Bond MG-110 saddle to the Z4 skin on the x 1.74 ring (grit-blast, DP460, 2 plies doubler under; cure 24 h), THEN drill and fit 4 x M4 nutplates (bolts secondary).",
    "2 Cut the 25 x 40 mm leg exit slot with a 2-ply rim; cut the 56 x 56 mm wheel well in the wing-root lower skin after bulge cure (router template), 6-ply rim bonded first plus a local lower-cap doubler over y 0.06-0.18 m (structure 10.16: no spar notch or strap needed).",
    "3 Bolt MG-105 actuator to MG-110 with the 12 deg wedge shim; set the output shaft axis to (0.43,-0.54,-0.72) using the drilled jig plate (angular +/-0.3 deg).",
    "4 Assemble MG-101/102 oleo (fill 2 ml oil, precharge 6 bar), thread MG-102 into MG-103 knuckle block, fit pin and e-clips, MG-104 wheel on stub, MG-107 latch and switch.",
    "5 Fit MG-106 down-lock strut; rig: extended leg length 348 +/-1 mm pivot to axle, track 470 +/-3 mm, wheel toe 0 +/-0.3 deg, knuckle stop engaged, latch tested by hand at 200 N.",
    "6 Cycle by hand 5 times: knuckle folds 21.2 deg, leg swings 111.2 deg; swept-envelope check with the jig (clearance rim to well >= 3.0 mm vertical each side and 3 mm fore-aft, door >= 3.0 mm, spars >= 4 mm; brake-stop before retract; bending deflection at the axle < 1 mm toe per the toe load case).",
    "6b Lateral stiffness acceptance: pull the axle laterally with 32 N (service load per gear review), deflection must be < 1.0 mm (>= 32 N/mm); failing that, stiffen MG-106 geometry or the rod before flight.",
    "7 Fit doors MG-108/109 (hinge pins e-clipped), gap 0.5 +/-0.3 mm; wire the limit switch to the gear-down indicator.",
    "8 Acceptance: first-article jig fit; wheel spin test 36,800 rpm in the stowed pose with a tyre growth check (>= 3 mm to the well after growth, else reject the tyre); 589 N vertical + 235 N side, 50 retractions; brake tap automatic before every gear-up (avionics sequencing); record serial numbers."]
    fig.text(0.04, 0.9, "\n\n".join(steps), va="top", fontsize=8, wrap=True); pdf3.savefig(fig); plt.close(fig)
tot = sum(masses.values()); json.dump(dict(masses_kg=masses, total_per_side=tot), open(os.path.join(D, "gear_d3_masses.json"), "w"), indent=1)
print(json.dumps(chk, indent=1)); print({k: round(v, 4) for k, v in masses.items()}, round(tot, 3))
