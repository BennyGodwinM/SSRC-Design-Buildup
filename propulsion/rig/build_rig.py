"""Builds the thrust-rig + engine-installation package: figures (PNG+PDF), workbook, report HTML, from out/rig.json. Run after rig_calc.py.
Brand: Benny (light mode). Prices: SOURCED = read from vendor/retailer page on 2026-12-21/22; ESTIMATE = typical catalogue/market value, needs a quote."""
import json, os, datetime
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch, Polygon
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
R = json.load(open(os.path.join(HERE, "out/rig.json"))); FIG = os.path.join(HERE, "figs"); DATE = "2026-12-22"
BLUE, AMB, TEAL, COR, VIO, TXT, MUT, BOR = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": MUT, "axes.labelcolor": TXT, "xtick.color": MUT, "ytick.color": MUT, "text.color": TXT, "figure.dpi": 130})
M2I = 39.3701; N2L = 0.224809
def save(fig, name, note):
    fig.text(0.01, 0.005, note, fontsize=6.5, color=MUT, family="monospace"); fig.savefig(f"{FIG}/{name}.png", dpi=130); fig.savefig(f"{FIG}/{name}.pdf"); plt.close(fig)
def dim(ax, x0, y0, x1, y1, txt, off=0.0, horiz=True):
    ax.annotate("", xy=(x0, y0), xytext=(x1, y1), arrowprops=dict(arrowstyle="<->", color=MUT, lw=0.8))
    ax.text((x0+x1)/2+(0 if horiz else off), (y0+y1)/2+(off if horiz else 0), txt, ha="center", va="center", fontsize=7, color=TXT, family="monospace", bbox=dict(fc="white", ec="none", pad=0.5))

# ---------------- FIG 1 stand elevation ----------------
fig, ax = plt.subplots(figsize=(11, 4.6)); ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-10, 150); ax.set_ylim(-12, 56)   # inches
ax.add_patch(Rectangle((-8, -6), 156, 6, fc="#C9CCD2", ec=MUT)); ax.text(70, -3, "concrete pad 6 in min, 3000 psi, 10 x 4 ft", ha="center", fontsize=7, family="monospace")
ax.add_patch(Rectangle((8, 0), 100, 8, fc="#E8EAED", ec=TXT)); ax.text(58, 4, "base frame: 2 x 4x4x1/4 in A500 tube, 8 ft", ha="center", fontsize=7)
for xa in (14, 40, 76, 102): ax.add_patch(Rectangle((xa-1, 0), 2, 1.5, fc=TXT))
ax.text(14, -9.5, "8 x 1/2-13 wedge anchors", fontsize=6.5, family="monospace")
ax.add_patch(Rectangle((14, 8), 70, 2.2, fc=BLUE, ec=TXT)); ax.text(49, 8.7, "guide rails (2) HGR20", ha="center", fontsize=6, color="white")
for xb in (22, 34, 60, 72): ax.add_patch(Rectangle((xb, 10.2), 6, 2.8, fc=AMB, ec=TXT))
ax.add_patch(Rectangle((18, 13), 60, 3, fc="#E8EAED", ec=TXT)); ax.text(66, 14.5, "carriage plate 6061-T6", ha="center", fontsize=6.5)
# engine
ax.add_patch(Rectangle((30, 16), 22, 9.2, fc="#D6D9DF", ec=TXT)); ax.add_patch(Polygon([[52, 16], [60, 18.5], [60, 22.7], [52, 25.2]], fc="#D6D9DF", ec=TXT))
ax.text(41, 20.6, "JetCat P1000-PRO\n11 kg, dia 9.2 in", ha="center", va="center", fontsize=7)
ax.add_patch(Polygon([[30, 16], [24, 17.5], [24, 23.7], [30, 25.2]], fc="#F6F7F9", ec=TXT)); ax.text(22, 27, "bellmouth (A)\nplenum (B)", ha="center", fontsize=6.5)
for xc in (33, 47): ax.add_patch(Rectangle((xc-1.2, 13), 2.4, 3, fc=VIO, ec=TXT))
ax.text(40, 30, "2 split Ti clamp rings + 4 tabs", ha="center", fontsize=6.5, color=VIO)
# load train
ax.add_patch(Rectangle((78, 13), 3, 3, fc=TEAL, ec=TXT)); ax.add_patch(Rectangle((81, 13.6), 12, 1.8, fc=TEAL, ec=TXT)); ax.add_patch(Rectangle((93, 12.7), 6, 3.6, fc=COR, ec=TXT))
ax.text(87, 17.6, "load cells (2, parallel)\nLoadstar RAS1-500S", ha="center", fontsize=6.5)
ax.add_patch(Rectangle((99, 8), 6, 18, fc="#C9CCD2", ec=TXT)); ax.text(102, 28, "reaction post", ha="center", fontsize=6.5)
ax.annotate("", xy=(-9, 21), xytext=(-2, 21), arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.6)); ax.text(-9.5, 24, "air in", fontsize=7, color=BLUE)
ax.annotate("", xy=(78, 21), xytext=(62, 21), arrowprops=dict(arrowstyle="->", color=COR, lw=1.6)); ax.text(64, 24.2, "exhaust jet", fontsize=7, color=COR)
ax.text(66, 18.1, "thrust F", fontsize=7, color=COR)
# blast deflector
ax.add_patch(Rectangle((125, 0), 2, 40, fc="#8A9099", ec=TXT)); ax.text(126, 42, "blast deflector\n1/2 in steel, 4x4 ft, 30 ft aft", ha="center", fontsize=6.5)
ax.add_patch(Rectangle((100, 0), 30, 0.1, fc=TXT))
dim(ax, 112, 0, 112, 20.6, "thrust line\n20.6 in", off=9, horiz=False)
save(fig, "fig1_stand_elevation", f"FIG 1.1  Static thrust stand, side elevation (Phase A/B).  Sources: JetCat S1/S2 (11 kg, 234 mm); HIWIN HG series; Loadstar RAS1.  {DATE}")

# ---------------- FIG 2 plan with exclusion zones ----------------
H = R["hazard"]; fig, ax = plt.subplots(figsize=(10, 4.8)); ax.set_aspect("equal"); ax.set_xlim(-95, 130); ax.set_ylim(-60, 60)
ft = 3.28084
ax.add_patch(Rectangle((0, -2), 8, 4, fc=BLUE, ec=TXT)); ax.text(4, -6, "stand", ha="center", fontsize=7)
th = np.linspace(-np.pi/2, np.pi/2, 60)
for rr, col, lab in ((H["recommended_blast_zone_m"]*ft, COR, "blast zone %d ft (%d m)" % (H["recommended_blast_zone_m"]*ft, H["recommended_blast_zone_m"])),):
    ax.fill_between([0, rr], [-rr*0.18, -rr*0.18-rr*0.0], [rr*0.18, rr*0.18], alpha=0.0)
    ax.add_patch(Polygon([[8, 0], [rr, -rr*0.26], [rr, rr*0.26]], fc=COR, alpha=0.18, ec=COR)); ax.text(rr*0.55, 0, lab, color=COR, fontsize=8, ha="center", family="monospace")
side = H["side_zone_m"]*ft; ax.add_patch(Circle((4, 0), side, fc="none", ec=AMB, ls="--")); ax.text(4, side+2, "keep-out 50 ft (15 m) radius: no persons", color=AMB, ha="center", fontsize=8, family="monospace")
ax.add_patch(Rectangle((-85, -6), 14, 12, fc="#E8EAED", ec=TXT)); ax.text(-78, 0, "control cabin\n(barrier)", ha="center", va="center", fontsize=6.5)
ax.plot([-71, 0], [0, 0], color=TEAL, lw=1.2); ax.text(-62, 2, "hard-wired kill + DAQ, 100 ft cable", fontsize=6.5, color=TEAL)
ax.add_patch(Rectangle((98, -22), 2, 44, fc="#8A9099", ec=TXT)); ax.text(100, 25, "deflector", ha="center", fontsize=7)
ax.add_patch(Rectangle((-30, -40), 14, 6, fc="#F6F7F9", ec=TXT)); ax.text(-23, -37, "fire cart", ha="center", fontsize=6.5)
ax.text(-92, -58, "No wind component aft; keep crosswind < 15 kt (7.7 m/s). Jet decay: 6.2 d x / V (round jet, UNVERIFIED primary).", fontsize=6.5, family="monospace", color=MUT)
ax.set_xlabel("ft aft of stand", fontsize=8); ax.set_ylabel("ft lateral", fontsize=8)
for s in ("top", "right"): ax.spines[s].set_visible(False)
save(fig, "fig2_plan_zones", f"FIG 1.2  Test-site plan view. Jet speed 611 m/s (F/mdot): centreline reaches 15 m/s at {H['x_15ms_m']*ft:.0f} ft ({H['x_15ms_m']:.0f} m), 50 m/s at {H['x_50ms_m']*ft:.0f} ft.  {DATE}")

# ---------------- FIG 3 DAQ / instrumentation schematic ----------------
fig, ax = plt.subplots(figsize=(11, 5.2)); ax.axis("off"); ax.set_xlim(0, 110); ax.set_ylim(0, 52)
def box(x, y, w, h, t, col="#F6F7F9", ec=TXT, fs=7): ax.add_patch(Rectangle((x, y), w, h, fc=col, ec=ec, lw=0.9)); ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=fs)
box(2, 36, 22, 12, "ENGINE\nP1000-PRO + ECU\n(RS-232/CAN telemetry)", "#E8EAED")
box(2, 18, 22, 12, "SENSORS\n2 x load cell\n6 x type K  | 5 x pressure\n1 x accel (3-axis)\nfuel tank scale", "#E8EAED")
box(34, 38, 20, 9, "LJTick-InAmp x3\n(load cell x2, tank cell)\ngain 100", "#FFFFFF")
box(34, 24, 20, 9, "K-type via T7 AIN\n+ CJC (on-board)", "#FFFFFF")
box(34, 10, 20, 9, "0-5 V pressure\nAIN, 24 V loop supply", "#FFFFFF")
box(62, 22, 22, 18, "LabJack T7-Pro\n14 AIN, 24-bit, Ethernet\nPhase A uses all 14;\nPhase B adds 2nd T7", "#DCE8FD", ec=BLUE)
box(90, 28, 18, 12, "Logger PC\nPython + LJM\n50 Hz ECU + 1 kHz thrust", "#FFFFFF")
box(90, 10, 18, 12, "Operator panel\nE-STOP, throttle, valve\n(hard-wired, no PC in kill path)", "#FDE8E4", ec=COR)
box(62, 4, 22, 9, "Fuel cut solenoid NC\n+ ECU kill", "#FDE8E4", ec=COR)
for a, b in (((24, 42), (34, 42)), ((24, 24), (34, 30)), ((24, 22), (34, 16)), ((54, 42), (62, 34)), ((54, 28), (62, 30)), ((54, 14), (62, 26)), ((84, 32), (90, 34)), ((90, 16), (84, 8)), ((24, 38), (90, 36))):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color=MUT, lw=0.8))
ax.text(1, 1, "Kill path: E-STOP -> ECU kill input and fuel solenoid de-energise, independent of PC and DAQ.", fontsize=7, family="monospace", color=COR)
save(fig, "fig3_daq_schematic", f"FIG 1.3  Instrumentation and safety schematic.  LabJack T7-Pro 14 AIN, 24-bit [vendor page, 2026-12-21].  {DATE}")

# ---------------- FIG 4 engine installation section (aft hot section) ----------------
fig, ax = plt.subplots(figsize=(11, 4.4)); ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(60, 112); ax.set_ylim(-11.5, 9)   # x in inches along fuselage (1.75 m face = 68.9 in)
xf, xe, xend = 68.9, 90.6, 110.2     # engine face 1.75 m, exit 2.30 m (tail gap 0.5 m behind engine exit 0.55 m long?) -> Rev E: exit 2.30 m
rc, rj = 4.61, 62.8/25.4
ax.add_patch(Rectangle((xf, -rc), xe-xf, 2*rc, fc="#D6D9DF", ec=TXT, lw=1)); ax.text((xf+xe)/2, 0, "P1000-PRO casing\nr 4.61 in (117 mm)\nL 21.7 in (0.55 m, Rev E CAD;\nvendor table 444 mm: CONFIRM)", ha="center", va="center", fontsize=7)
rs = 125/2/25.4
ax.add_patch(Rectangle((xe, -rs), xend-xe, 2*rs, fc="none", ec=COR, lw=1.6)); ax.text((xe+xend)/2, 0, "jet shroud IN625 0.012 in (0.3 mm)\nID 4.92 in (125 mm), L 19.7 in (0.5 m)\nplume dia 4.4 in (111 mm) max", ha="center", va="center", fontsize=7, color=COR)
rb = rs+0.3/25.4+1/25.4; rbo = rb+4/25.4; rsk = rbo+0.4/25.4
ax.add_patch(Rectangle((xe, rb), xend-xe, 4/25.4, fc=AMB, ec=TXT, lw=0.4)); ax.add_patch(Rectangle((xe, -rb-4/25.4), xend-xe, 4/25.4, fc=AMB, ec=TXT, lw=0.4))
ax.add_patch(Rectangle((xe, rbo), xend-xe, 0.4/25.4*3, fc=BLUE, ec=BLUE)); ax.add_patch(Rectangle((xe, -rbo-0.05), xend-xe, 0.05, fc=BLUE, ec=BLUE))
ax.plot([xf, xf], [-6.6, 6.6], color=TXT, lw=3); ax.text(xf-0.5, 7.2, "firewall\nTi 0.016 in", ha="right", fontsize=7)
for xc in (xf+4, xe-4): ax.add_patch(Rectangle((xc-0.4, rc), 0.8, 1.0, fc=VIO, ec=TXT)); ax.add_patch(Rectangle((xc-0.4, -rc-1.0), 0.8, 1.0, fc=VIO, ec=TXT))
ax.text(xf+4, rc+1.6, "clamp ring 1 + tab", fontsize=6.5, color=VIO, ha="center"); ax.text(xe-4, rc+1.6, "clamp ring 2 + tab", fontsize=6.5, color=VIO, ha="center")
ax.text(xe+9, rbo+1.3, "outer skin: Ti 0.4 mm to x=104 in, IN625 0.4 mm last 6 in;\nblanket 4 mm (amber); 1 mm gap; foil 0.1 mm", ha="center", fontsize=6.5, color=TXT)
dim(ax, xe, -rs-1.5, xend, -rs-1.5, "19.7 in (0.5 m)", off=-0.7)
dim(ax, xf, -rc-2.8, xe, -rc-2.8, "21.7 in", off=-0.7)
ax.annotate("jet", xy=(xend+1.5, 0), xytext=(xend-3, 0), arrowprops=dict(arrowstyle="->", color=COR, lw=2), color=COR, fontsize=8)
ax.text(61, -10.8, "Radial stack at exit: shroud r 2.46 in | gap 0.04 | blanket 0.16 | skin 0.016 | OML r 3.18 in (81 mm). 0.2-0.7 in margin.", fontsize=6.5, family="monospace", color=MUT)
save(fig, "fig4_install_section", f"FIG 2.1  Engine installation, aft hot-section section (not to scale vertically).  Sources: inlet_nozzle/results/cad_dims.json, fuselage Z5/Z6 sizing, rig_calc.py.  {DATE}")

# ---------------- FIG 5 plume vs shroud ----------------
P = R["plume"]; fig, ax = plt.subplots(figsize=(7.4, 3.8)); lab = [f"M{p['M']:.1f}\n{p['h_m']/304.8:.0f} kft" for p in P]
ax.bar(range(len(P)), [p["d_plume_mm"]/25.4 for p in P], color=BLUE, label="fully expanded plume dia"); ax.axhline(R["shroud"]["ID_mm"]/25.4, color=COR, lw=1.8, label="shroud ID 4.92 in (125 mm)")
ax.axhline(R["nozzle"]["d_star_m"]*M2I, color=AMB, ls="--", label="choked throat dia 4.04 in (102.6 mm)")
ax.set_xticks(range(len(P))); ax.set_xticklabels(lab, fontsize=7); ax.set_ylabel("in", family="monospace"); ax.set_ylim(3.5, 5.2); ax.legend(fontsize=7, frameon=False, loc="upper left")
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.grid(axis="y", color=BOR, lw=0.6); save(fig, "fig5_plume_vs_shroud", f"FIG 2.2  Ideal fully-expanded plume diameter vs shroud ID. Deck state (pt5, Tt5, mdot), gamma 1.333; real plume shocks overshoot ~10%; ID is 12% over max.  {DATE}")

# ---------------- FIG 6 decision thresholds ----------------
T = R["thresholds"]; fig, ax = plt.subplots(figsize=(7.4, 3.8)); hs = [t["h_m"]/304.8 for t in T]
ax.plot(hs, [t["TD"] for t in T], color=BLUE, lw=2, marker="o", label="T/D, predicted (deck, installed x0.935, CFD drag)")
ax.axhline(1.0, color=COR, lw=1.4, label="T/D = 1.00 (no dash)"); ax.axhline(1.05, color=AMB, lw=1.2, ls="--", label="T/D = 1.05 (planning floor)")
ax.set_xlabel("altitude, kft", family="monospace"); ax.set_ylabel("T/D at M1.1", family="monospace"); ax.legend(fontsize=7, frameon=False)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.grid(color=BOR, lw=0.6); save(fig, "fig6_TD_thresholds", f"FIG 3.1  M1.1 T/D vs altitude from this thread's deck run with Rev E duct recovery; analysis/revE_perf.json drag.  {DATE}")

# ---------------- workbook ----------------
SRC, EST, ASM = "SOURCED", "ESTIMATE", "ASSUMED"
parts = [  # (id, item, part number, vendor, qty, unit price, status, note, phase)
 ("A01","Load cell, S-beam 500 lbf, 0.02 %","RAS1-500S-S-C","Loadstar via Jameco #2481343",2,499.0,SRC,"Jameco page 2026-12-21; alt Omega LC103B-500 CAD 526.16 (DigiKey)","A"),
 ("A02","Data acquisition, 24-bit, USB/Ethernet","T7-Pro","LabJack",1,850.0,SRC,"labjack.com 2026-12-21","A"),
 ("A03","Load-cell/small-signal amplifier module","LJTick-InAmp","LabJack",3,49.0,EST,"2 cells + 1 tank cell; confirm price","A"),
 ("A04","Linear guide rail 1 m, size 20","HGR20 x 1000 mm","HIWIN",2,180.0,EST,"quote","A"),
 ("A05","Guide block, flanged, size 20","HGH20CA","HIWIN",4,95.0,EST,"C = 17.7 kN (confirm in catalogue)","A"),
 ("A06","Structural tube 4x4x1/4 in A500, 16 ft","A500 Gr B","local steel supplier",1,320.0,EST,"base frame, 2 x 8 ft","A"),
 ("A07","Carriage plate 6061-T6 1/2 in, 12x30 in","6061-T6","local / McMaster",1,160.0,EST,"","A"),
 ("A08","Reaction post + stop (A36)","fab","local",1,150.0,EST,"stop set at 450 lbf of travel","A"),
 ("A09","Wedge anchors 1/2-13 x 4-1/4 in","KB-TZ2","Hilti",8,6.5,EST,"","A"),
 ("A10","Self-aligning rod-end couplers 1/2-20","S-type thread couplers","McMaster-Carr",4,22.0,EST,"load cell ends, 2 per cell","A"),
 ("A11","Split engine clamp rings, Ti-6Al-4V, 2","per drawing D2","fab (water-jet + CNC)",2,420.0,EST,"2 rings, 4 tabs","A"),
 ("A12","Clamp bolts M5 A286 + M6 A286 + nuts","assorted","McMaster-Carr",1,60.0,EST,"","A"),
 ("A13","Thermocouples fine-wire K, 36 AWG, 36 in","5TC-TT-K-36-36","Omega",6,26.0,EST,"nozzle rake x3, face x3","A"),
 ("A14","Shielded aspirated total-temperature probe","custom, 310 SS 1/2 in","fab",1,450.0,EST,"for EGT-offset test (Q2)","A"),
 ("A15","Pressure transducer 0-30 psia, 0-5 V","PX309-030A5V","Omega",5,190.0,EST,"plenum Pt x4, ambient x1","A/B"),
 ("A16","Tri-axial accelerometer 50 g","ADXL-class module / PCB 356A","assorted",1,350.0,EST,"","A"),
 ("A17","Fuel scale cell 50 lb + tank (2 gal)","RAS1-50S + tank","Loadstar / local",1,450.0,EST,"gravimetric fuel check, 0.1 % target","A"),
 ("A18","Fuel line AN-6 PTFE braided 15 ft + fittings","AN-6","Earls / Summit",1,260.0,EST,"dp 2.6 kPa at 3.2 L/min","A"),
 ("A19","Fuel solenoid NC, 3/8 in, 24 V","ASCO 8262-class","ASCO / Grainger",1,160.0,EST,"remote cut, independent of ECU","A"),
 ("A20","Felt clunk / UAT air trap (JetCat spec)","JetCat accessory","JetCat dealer",1,60.0,EST,"S2 requires no filter on suction side","A"),
 ("A21","Blast deflector plate 1/2 in A36, 4x4 ft","A36","local",1,520.0,EST,"","A"),
 ("A22","Fire extinguisher 20 lb ABC + cart","","local",1,230.0,EST,"","A"),
 ("A23","24 V 600 W supply + E-stop + relays","Mean Well SE-600-24","Mean Well",1,210.0,EST,"engine 10-35 V; start 25 A","A"),
 ("A24","Ground cooling fan, 24 in, 3000 cfm","drum fan","Grainger",1,260.0,EST,"engine bay purge on ground runs","A"),
 ("A25","Cameras (2) + 100 ft cable + monitor","","assorted",1,320.0,EST,"","A"),
 ("A26","Hearing, eye protection, signage","","assorted",1,150.0,EST,"","A"),
 ("A27","Calibration: class F dead weights or reference cell service","traceable","Omega/Interface",1,350.0,EST,"5-point 50-450 lbf","A"),
 ("A28","JetCat P1000-PRO turbine, ECU, pumps","P1000-PRO","JetCat dealer",1,13500.0,ASM,"project BOM assumption; get quote and written Mach>0.9 statement","A"),
 ("B00","Second LabJack T7 (AIN expansion for Phase B)","T7","LabJack",1,500.0,EST,"Phase A uses 14 of 14 AIN (2 cells, tank cell, 7 TC, 1 pressure, 3 accel)","B"),
 ("B01","Plenum 20 in dia x 4 ft, 3/16 in steel, rated 40 psig","fab","local",1,1800.0,EST,"stack: honeycomb + 2 screens","B"),
 ("B02","ASME long-radius flow nozzle + meter run (6 in)","ASME MFC-3M","Flowmeter vendor",1,1300.0,EST,"mass flow to 3 kg/s","B"),
 ("B03","Pressure-balanced flow-through coupling / bellows","custom","fab",1,1200.0,EST,"keeps plenum pressure out of load cell","B"),
 ("B04","Dynamic pressure transducers (2) 0-50 psi","XCQ-062-50A","Kulite",2,900.0,EST,"10 kHz, face fluctuation","B"),
 ("B05","Air supply: rental or facility, B2-B5 (50 kW)","TBD","rental",1,8500.0,ASM,"mfg memory assumption; vendor quote needed","B"),
 ("B06","Air supply upgrade for B6-B7 (130 kW)","TBD","facility",1,32000.0,ASM,"mfg memory assumption; optional","B"),
]
wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Parts list"
hdr = ["ID","Item","Part number","Vendor","Qty","Unit $","Ext $","Price basis","Note","Phase"]; ws.append(hdr)
for p in parts: ws.append([p[0],p[1],p[2],p[3],p[4],p[5],None,p[6],p[7],p[8]])
for i in range(2, len(parts)+2): ws[f"G{i}"] = f"=E{i}*F{i}"
n = len(parts)+2
ws[f"F{n}"] = "Phase A"; ws[f"G{n}"] = f'=SUMIF(J2:J{n-1},"A",G2:G{n-1})+SUMIF(J2:J{n-1},"A/B",G2:G{n-1})'
ws[f"F{n+1}"] = "Phase B (excl. 130 kW option)"; ws[f"G{n+1}"] = f'=SUMIF(J2:J{n-1},"B",G2:G{n-1})-G{n-1}'
ws[f"F{n+2}"] = "Phase A excl. engine"; ws[f"G{n+2}"] = f"=G{n}-G{[i for i,p in enumerate(parts, start=2) if p[0]=='A28'][0]}"
ws[f"F{n+3}"] = "Contingency 25 %"; ws[f"G{n+3}"] = f"=0.25*G{n+2}"
for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="2F6FEB")
for col, w in zip("ABCDEFGHIJ", (6, 46, 26, 28, 5, 10, 11, 12, 52, 7)): ws.column_dimensions[col].width = w
ws2 = wb.create_sheet("Data sheet A (static)"); ws2.append(["Run","Date","Ambient p (kPa)","Ambient T (C)","RH %","rpm set","rpm","Thrust L1 (N)","Thrust L2 (N)","Thrust sum (N)","Fuel flow (g/s)","Fuel scale d(m)/dt (g/s)","Air flow bellmouth (kg/s)","ECU EGT (C)","Rake EGT 0/120/240 (C)","Aspirated Tt5 (C)","Casing T (C)","Vib (g)","Tape/kill events","Operator","Notes"])
for r in ("A1-1","A1-2","A1-3","A2-30","A2-50","A2-70","A2-85","A2-100","A3-1..10","A4","A5-0.5bar","A5-0.0bar"): ws2.append([r])
ws3 = wb.create_sheet("Data sheet B (plenum)"); ws3.append(["Run","Flight-equivalent","Plenum pt (kPa)","Plenum Tt (K)","Pred gross (N)","Meas gross (N)","Err %","Pred mdot","Meas mdot","Err %","Pred EGT probe (C)","Meas EGT (C)","Pred fuel (g/s)","Meas fuel (g/s)","Surge events","ECU trim (y/n)","Pass/amber/red"])
rp = json.load(open(os.path.join(ROOT, "propulsion/deck/rig_predictions.json")))["rig"]
for r in rp: ws3.append([r["lab"], f"M{r['M']} {r['h']/304.8:.0f} kft", r["pt"]*101.325, r["Tt"], r["F"], None, None, r["md"], None, None, r["egt"], None, r["mf"]*1000, None])
ws4 = wb.create_sheet("Decision thresholds"); ws4.append(["Altitude (m)","Mach","Drag CFD (N)","Net uninstalled pred (N)","T/D pred","Shortfall to T/D 1.00","Shortfall to T/D 1.05","ECU/EGT cap (C) giving T/D 1.00","EGT cap (C) giving T/D 1.05"])
for t in T: ws4.append([t["h_m"], t["M"], t["D_cfd_N"], t["F_net_uninst_N"], t["TD"], t["shortfall_to_TD1"], t["shortfall_to_TD105"], t["egt_cap_for_TD1_C"], t["egt_cap_for_TD105_C"]])
ws5 = wb.create_sheet("Uncertainty"); ws5.append(["Term","N (1 sigma)"]); [ws5.append([k, v]) for k, v in R["thrust_uncert_N"]["terms"].items()]; ws5.append(["RSS", R["thrust_uncert_N"]["rss"]]); ws5.append(["RSS / 1100 N", R["thrust_uncert_N"]["rss_frac"]])
wb.save(os.path.join(HERE, "SSRC1_RevE_Rig_Workbook.xlsx"))
# totals (python side, for the report)
ext = lambda p: p[4]*p[5]
A = sum(ext(p) for p in parts if p[8] in ("A", "A/B")); Aex = A-13500.0
Bt = sum(ext(p) for p in parts if p[8] == "B" and p[0] != "B06")
json.dump(dict(phaseA=A, phaseA_ex_engine=Aex, phaseB_ex_B06=Bt, B06=32000.0, contingency=0.25*Aex, n_sourced=sum(1 for p in parts if p[6]==SRC), n_parts=len(parts)), open(os.path.join(HERE, "out/costs.json"), "w"), indent=1)
print("A", A, "A ex engine", Aex, "B", Bt)
