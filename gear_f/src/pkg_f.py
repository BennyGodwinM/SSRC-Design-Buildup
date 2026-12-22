"""Build-ready package inputs: CAD input JSON, parts list (xlsx), schematic figures, test procedures. SSRC_REV=F PYTHONPATH=src python3 gear_f/src/pkg_f.py"""
import json, os, sys, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch, Polygon, Ellipse
from openpyxl import load_workbook
HERE = os.path.join(os.path.dirname(__file__), ".."); OUT = os.path.join(HERE, "out"); FIG = os.path.join(HERE, "figs")
BL, AM, TE, CO, VI, TX, MU, GR = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"axes.edgecolor": MU, "axes.labelcolor": TX, "xtick.color": MU, "ytick.color": MU})
G0 = os.environ.get('SSRC_REV') == 'G'
H = 0.33 if G0 else 0.31; XM = 1.67 if G0 else 1.72; XN = 0.34 if G0 else 0.30; YM = 0.24; R_W = 0.04125; R_N = 0.025; STROKE = 0.090
cad = dict(_doc="Rev %s gear CAD input. Frame: x aft from nose tip (m), y right, z up from fuselage centerline. Ground plane z = -H. Static ride height shown; strut extended length from pivot to axle 0.24 m; stroke 0.090 m.",
           H=H, ground_z=-H, main=dict(x=XM, y_axle=YM, pivot_y=0.120, pivot_z=-0.060, splay_deg=18.0, wheel_d=0.0825, wheel_w=0.027, axle_z=-H+R_W, strut_extended_len=0.24, stroke=STROKE, retract="ER-200 85 deg, folds inboard-forward into blister",
                                       bay=dict(l=0.39, w=0.092, h=0.042, x_center=XM, y_center=0.155, z_bottom=-0.115)),
           nose=dict(x=XN, y=0.0, wheel_d=0.050, axle_z=-H+R_N, strut_len=H-0.055-R_N, retract="ER-200 unit, forward-retracting", bay=dict(l=0.30, w=0.06, h=0.034, x_lo=XN-0.26, x_hi=XN+0.04)),
           hardpoints=dict(main_bearing_spacing=0.060, main_bolts="2 x M4 A2-70 per bearing", main_frame_doubler="1.5 mm CFRP, 50 x 80 mm at wing-root frame"),
           chute=dict(canister=dict(x_lo=2.05, x_hi=2.30, side="dorsal", od=0.075), hardpoint=dict(x=2.36, z=0.05, side="dorsal", rating_kN=3.0), riser_len_m=1.5, CdA=0.40, note="keep canopy out of the exhaust plume; tailpipe exit at x 2.5"),
           pod=dict(x_lo=0.40, x_hi=0.92, side="ventral", w=0.070, proud=0.024), CG=dict(full=1.434, light=1.574) if G0 else dict(full=1.530, light=1.641))
json.dump(cad, open(os.path.join(HERE, "cad_input.json"), "w"), indent=1)
def foot(ax, t): ax.figure.text(0.01, 0.005, t, fontsize=6.5, color=MU, family="monospace")

# FIG 4.1 main gear install: side and front views
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8), dpi=150, gridspec_kw=dict(width_ratios=[1.2, 1]))
a1.add_patch(Rectangle((1.45, -0.115), 0.55, 0.23, fc="#F6F7F9", ec=MU)); a1.axhline(-H, color=TX, lw=1.2)
px, pz = XM, -0.06; ax_, az_ = XM, -H+R_W
a1.plot([px, ax_], [pz, az_], color=BL, lw=4); a1.add_patch(Circle((ax_, az_), R_W, fc="none", ec=BL, lw=2)); a1.add_patch(Rectangle((XM-0.19, -0.115-0.042), 0.39, 0.042, fc=TE, alpha=0.35))
a1.plot([ax_-0.001, ax_-0.001], [az_, az_+STROKE], color=AM, lw=6, alpha=0.5); a1.text(XM+0.02, az_+0.045, "stroke 90 mm", fontsize=7, color=AM)
a1.annotate("", (XM, -H), (XM, -0.06), arrowprops=dict(arrowstyle="<->", color=MU)); a1.text(XM+0.03, -0.20, "H = %.2f m" % H, fontsize=7, color=MU)
a1.text(XM-0.18, -0.17, "bay 0.39 x 0.092 x 0.042", fontsize=7, color=TE); a1.text(1.47, 0.12, "fuselage Dmax 0.23", fontsize=7, color=MU)
a1.axvline(1.530, color=VI, ls="--", lw=0.8); a1.text(1.53, 0.14, "CG full", fontsize=7, color=VI, ha="center"); a1.axvline(1.641, color=VI, ls="--", lw=0.8); a1.text(1.641, 0.16, "CG light", fontsize=7, color=VI, ha="center")
a1.set_xlim(1.4, 2.05); a1.set_ylim(-0.36, 0.2); a1.set_aspect("equal"); a1.set_xlabel("x, m (side view)"); a1.set_ylabel("z, m")
a2.add_patch(Ellipse((0, 0), 0.23, 0.23, fc="#F6F7F9", ec=MU)); a2.axhline(-H, color=TX, lw=1.2)
for sg in (-1, 1):
    a2.plot([sg*0.12, sg*YM], [-0.06, -H+R_W], color=BL, lw=4); a2.add_patch(Rectangle((sg*YM-0.0135, -H), 0.027, 2*R_W, fc="none", ec=BL, lw=2))
a2.text(0.0, -0.24, "track 0.48 m", fontsize=7, ha="center", color=MU); a2.text(0.15, -0.10, "splay 18 deg", fontsize=7, color=BL)
a2.set_xlim(-0.34, 0.34); a2.set_ylim(-0.36, 0.2); a2.set_aspect("equal"); a2.set_xlabel("y, m (front view)")
foot(a1, "SRC: gear_f/cad_input.json, F.1 CG from reve_f chain; schematic, not a drawing."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig4_main_install.png")); plt.close()

# FIG 5.1 chute install
fig, ax = plt.subplots(figsize=(9, 3.2), dpi=150)
ax.add_patch(Polygon([[0, 0.02], [0.4, 0.09], [1.2, 0.115], [2.0, 0.1], [2.5, 0.06], [2.5, -0.06], [2.0, -0.1], [1.2, -0.115], [0.4, -0.09], [0, -0.02]], fc="#F6F7F9", ec=MU))
ax.add_patch(Rectangle((2.05, 0.085), 0.25, 0.04, fc=TE, alpha=0.6)); ax.text(2.17, 0.15, "canister + door (dorsal)", fontsize=7, color=TE, ha="center")
ax.plot([2.36], [0.06], "s", color=CO); ax.text(2.36, 0.025, "hardpoint\n3 kN eye", fontsize=7, color=CO, ha="center", va="top")
ax.plot([2.36, 3.9], [0.06, 0.28], color=AM, lw=1.5); ax.add_patch(Ellipse((4.1, 0.31), 0.35, 0.28, fc=AM, alpha=0.35, ec=AM)); ax.text(4.1, 0.52, "canopy CdA 0.4 m2", fontsize=7, color=AM, ha="center")
ax.add_patch(Polygon([[2.5, 0.06], [3.3, 0.03], [3.3, -0.03], [2.5, -0.06]], fc=CO, alpha=0.18)); ax.text(2.9, -0.10, "exhaust plume at idle (keep clear)", fontsize=7, color=CO, ha="center")
ax.text(3.15, 0.215, "riser 1.5 m, >= 1,000 lb Spectra", fontsize=7, color=AM)
ax.set_xlim(1.7, 4.6); ax.set_ylim(-0.2, 0.6); ax.set_aspect("equal"); ax.set_xlabel("x, m")
foot(ax, "SRC: gear_f/cad_input.json; schematic. Canopy deployed behind and above the plume."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig5_chute_install.png")); plt.close()

# FIG 6.1 tow test, FIG 6.2 drop rig
fig, ax = plt.subplots(figsize=(9, 2.8), dpi=150)
ax.add_patch(Rectangle((0, 0.0), 1.4, 0.7, fc=GR, ec=MU)); ax.add_patch(Circle((0.3, 0), 0.18, fc=TX)); ax.add_patch(Circle((1.1, 0), 0.18, fc=TX)); ax.text(0.7, 0.35, "truck", ha="center", fontsize=8)
ax.add_patch(Rectangle((1.4, 0.55), 0.12, 0.12, fc=CO)); ax.text(1.46, 0.8, "load cell\n0-5 kN, 100 Hz", fontsize=7, color=CO, ha="center")
ax.plot([1.52, 9.0], [0.61, 0.61], color=MU, lw=1.2); ax.text(5.0, 0.68, "tow line 30 m, 2 kN rated (breaking 5 kN)", fontsize=7, color=MU, ha="center")
ax.add_patch(Rectangle((9.0, 0.5), 0.5, 0.2, fc=TE, alpha=0.6)); ax.text(9.25, 0.85, "mock tail section\n(canister, hardpoint)", fontsize=7, color=TE, ha="center")
ax.plot([9.5, 10.6], [0.61, 0.9], color=AM, lw=1.5); ax.add_patch(Ellipse((10.8, 0.95), 0.4, 0.5, fc=AM, alpha=0.35, ec=AM)); ax.text(10.8, 1.35, "canopy", fontsize=7, color=AM, ha="center")
ax.text(5, -0.35, "Tow vehicle 25 -> 40 -> 55 mph; q scales with V^2: 55 mph = 0.25 x q at 110 kt", fontsize=7, color=MU, ha="center")
ax.set_xlim(-0.3, 11.5); ax.set_ylim(-0.6, 1.6); ax.axis("off"); foot(ax, "FIG 6.1 chute tow test layout (schematic).")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig6_tow_test.png")); plt.close()
fig, ax = plt.subplots(figsize=(5.6, 4.6), dpi=150)
ax.add_patch(Rectangle((-0.5, 0), 1.0, 0.04, fc=TX)); ax.plot([-0.45, -0.45], [0.04, 1.6], color=MU, lw=3); ax.plot([0.45, 0.45], [0.04, 1.6], color=MU, lw=3); ax.text(0.0, 1.62, "guide rails", fontsize=7, ha="center", color=MU)
ax.add_patch(Rectangle((-0.3, 0.9), 0.6, 0.18, fc=BL, alpha=0.5)); ax.text(0.0, 1.0, "drop mass 11.5 kg (half of 22.9 kg)", fontsize=7, ha="center")
ax.plot([0, 0], [0.9, 0.26], color=BL, lw=5); ax.add_patch(Circle((0, 0.10), 0.06, fc="none", ec=BL, lw=2))
ax.add_patch(Rectangle((-0.04, 0.04), 0.08, 0.02, fc=CO)); ax.text(0.2, 0.05, "load plate (force)", fontsize=7, color=CO)
ax.annotate("", (0.38, 0.9), (0.38, 0.2), arrowprops=dict(arrowstyle="<->", color=AM)); ax.text(0.40, 0.55, "drop h = 0.231 m\n(2.13 m/s)", fontsize=7, color=AM)
ax.text(0.0, 0.62, "linear pot / paint ring: stroke", fontsize=7, color=TE, ha="center"); ax.text(-0.45, -0.1, "accelerometer on drop mass (1 kHz)", fontsize=7, color=MU)
ax.set_xlim(-0.8, 0.9); ax.set_ylim(-0.2, 1.75); ax.axis("off"); foot(ax, "FIG 6.2 single-leg drop rig (schematic).")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig7_drop_rig.png")); plt.close()

# parts list sheet
wb = load_workbook(os.path.join(HERE, "SSRC1_RevF_Gear_Workbook.xlsx")); 
if "Parts" in wb.sheetnames: del wb["Parts"]
ws = wb.create_sheet("Parts"); ws.append(["Item", "Qty", "Part no.", "Source", "Unit mass g", "Unit price USD", "Status"])
rows = [("Electric retract unit, 15 mm, 85 deg, 30 kg", 3, "JPH-ER-200-15mmL(O)85", "fanjetsusa.com", 234, 179.99, "price and mass from vendor page"),
        ("Retract controller + brake module", 1, "ER-150JP (ER-200 V1-D)", "gator-rc.com", 50, None, "price RFQ"),
        ("Main brake wheel 82.5 mm with magnetic brake", 2, "from JPH-EROLEB-150-FT-F-16-1/7 class", "turbines-rc.com", 140, None, "buy as spares from vendor; mass ASSUMED; RFQ"),
        ("Nose wheel 50 mm", 1, "RFQ", "JP Hobby dealer", 25, None, "RFQ"),
        ("Drag chute canopy, bag, pilot chute (kit class)", 1, "Fruity Chutes fixed-wing recovery bundle (range from $402.27)", "shop.fruitychutes.com", 100, 402.27, "canopy size for CdA 0.4 m2 and 105 kt rating NOT verified"),
        ("Riser, 1,000 lb Spectra webbing, 1.5 m, plus 3 kN eye", 1, "generic", "any rigging supplier", 40, None, "RFQ"),
        ("Release servo 12-16 g digital", 1, "generic", "any hobby supplier", 20, None, "RFQ"),
        ("Main oleo strut 90 mm stroke (custom: 7075 tube and rod)", 2, "custom, drawing from cad_input.json", "hobby lathe/mill", 118, None, "7075 stock RFQ; seals/valve COTS RFQ"),
        ("Brake rotors, steel, 0.065 kg total", 2, "custom", "hobby lathe", 32, None, "custom"),
        ("Nose fork, mount brackets, canister, doors", 1, "custom", "hobby mill / 3D print PA-CF / layup", 0, None, "custom, masses in mass_f.json")]
for r in rows: ws.append(list(r))
wb.save(os.path.join(HERE, "SSRC1_RevF_Gear_Workbook.xlsx")); print("ok")
