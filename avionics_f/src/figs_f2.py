"""Wiring and layout pictures for Rev F.2 (benny-brand light). python3 avionics_f/src/figs_f2.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FIG = os.path.join(ROOT, "avionics_f", "figs"); os.makedirs(FIG, exist_ok=True)
BL, AM, TE, CO, VI, TX, MU, BD = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
def box(ax, x, y, w, h, t, c=BL, fc="#F6F7F9", fs=7.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.08", fc=fc, ec=c, lw=1.2)); ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=fs, color=TX)
def arrow(ax, x0, y0, x1, y1, c=MU, lw=1.2, ls="-"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-", color=c, lw=lw, ls=ls))
def foot(fig, s): fig.text(0.01, 0.008, s, fontsize=6.5, family="monospace", color=MU)
# ---- FIG 4: power tree ----
fig, ax = plt.subplots(figsize=(9, 5)); ax.set_xlim(0, 18); ax.set_ylim(0, 10); ax.axis("off")
box(ax, 0.3, 6.6, 2.6, 1.2, "Pack A\n3S1P Molicel P42A\n9.0-12.6 V, 38.9 Wh", BL); box(ax, 0.3, 3.6, 2.6, 1.2, "Pack B\n3S1P P42A (or P28A)\nbackup", BL)
box(ax, 4.2, 4.9, 2.6, 2.2, "PDB\nideal-diode OR\nfuses, V/I sense\nground umbilical in", AM); arrow(ax, 2.9, 7.2, 4.2, 6.7, BL); arrow(ax, 2.9, 4.2, 4.2, 5.3, BL)
box(ax, 8.2, 8.0, 3.0, 1.1, "12 V servo bus\n4 x HV70, 2 x DA 15-N, chute door", TE); box(ax, 8.2, 6.4, 3.0, 1.1, "5.3 V BEC x2 (Pololu D24V22F5)\nCube POWER1/POWER2, GNSS, RX", TE)
box(ax, 8.2, 4.8, 3.0, 1.1, "12 V video rail\nDJI O4 Air Unit Pro (7.4-26.4 V)", TE); box(ax, 8.2, 3.2, 3.0, 1.1, "8 V buck, 10 A class (to select)\nER-200 controller (7.4-8.4 V)", TE)
for y in (8.55, 6.95, 5.35, 3.75): arrow(ax, 6.8, 6.0, 8.2, y, MU)
box(ax, 12.6, 8.0, 3.0, 1.1, "HV70 x4: canard L/R, inboard elevon L/R\nDA 15-N x2 outboard, DA 15-N chute door", VI); box(ax, 12.6, 6.4, 3.0, 1.1, "FC, 2 x GNSS, 3 x ELRS RX, air-data nodes, FTS", VI)
box(ax, 12.6, 4.8, 3.0, 1.1, "FPV air unit (9 W ASSUMED)", VI); box(ax, 12.6, 3.2, 3.0, 1.1, "3 x JP Hobby ER-200 retracts + brake module", VI)
for y in (8.55, 6.95, 5.35, 3.75): arrow(ax, 11.2, y, 12.6, y, MU)
box(ax, 4.2, 0.6, 4.4, 1.5, "Engine supply (option D)\n4S1P Molicel P42A, 14.8 V, 51.8 Wh\nJetCat P1000-PRO ECU + starter 10-35 V", CO); box(ax, 9.6, 0.6, 5.0, 1.5, "Option E2 (F.2 bill): ECU on the 3S avionics packs\nHIGH risk: 3S sags under the 10 V ECU/starter floor", CO, fc="#FFFFFF")
ax.text(0.3, 9.4, "FIG 4.1  Power tree, Rev F.2 (blue packs, amber distribution, teal rails, violet loads, coral engine)", fontsize=8.5, weight="bold"); foot(fig, "Sources: HV70 listing; DJI O4 specs; JetCat P1000-PRO sheet V1.2 (10-35 V); JP Hobby ER-200 controller 7.4-8.4 V (Gator RC).")
fig.savefig(os.path.join(FIG, "fig4_power_tree.png"), dpi=170, bbox_inches="tight"); plt.close(fig)
# ---- FIG 5: signal / wiring block diagram ----
fig, ax = plt.subplots(figsize=(9, 5.6)); ax.set_xlim(0, 18); ax.set_ylim(0, 11); ax.axis("off")
box(ax, 6.0, 4.2, 6.0, 2.6, "CubePilot Cube Orange+ (Mini carrier)\nMAIN OUT 1-8 PWM | AUX 1-6\nCAN1 | CAN2 | GPS1/2 | TELEM1/2\nSERIAL4 MSP | RC IN | I2C | ADC1/2", AM)
L = [("GNSS A, B\nSAM-M10Q (UART)", 0.3, 9.3, "GPS1/GPS2"), ("Air-data nodes x2\n+ CAN gyros (DroneCAN)", 0.3, 7.2, "CAN1"), ("ELRS 900 x2 / 2.4 GHz\n(CRSF, MAVLink telem)", 0.3, 5.1, "RC IN, TELEM1"), ("DJI O4 Air Unit Pro\n(MSP DisplayPort)", 0.3, 3.0, "SERIAL4"), ("Canard encoders x2\n(AS5600, I2C)", 0.3, 0.9, "I2C")]
for t, x, y, p in L:
    box(ax, x, y, 4.0, 1.2, t, BL); arrow(ax, 4.3, y+0.6, 6.0, 5.5, MU); ax.text(5.5, y+0.9 if y > 5 else y+0.2, p, fontsize=6.5, color=MU, ha="center")
R = [("Canard servos L, R\nHV70 (PWM 1, 2)", 13.7, 9.3, "MAIN 1-2"), ("Inboard elevons L, R\nHV70 (PWM 3, 4)", 13.7, 7.7, "MAIN 3-4"), ("Outboard elevons L, R\nDA 15-N + POS FB", 13.7, 6.1, "MAIN 5-6, ADC1/2"), ("Engine ECU\nthrottle, kill, RS-232", 13.7, 4.5, "MAIN 7-8, TELEM2"), ("Retract controller (3 ch)\n+ brake", 13.7, 2.9, "AUX 1-3"), ("Chute door servo\nDA 15-N (tail)", 13.7, 1.3, "AUX 4")]
for t, x, y, p in R:
    box(ax, x, y, 4.0, 1.1, t, VI); arrow(ax, 12.0, 5.5, 13.7, y+0.55, MU); ax.text(12.9, y+0.75, p, fontsize=6.5, color=MU, ha="center")
box(ax, 6.0, 1.0, 6.0, 1.4, "FTS board (Arduino Pro Mini + MOSFETs)\nwatchdog heartbeat from AUX 5\ncuts engine, closes valve, fires chute", CO); arrow(ax, 9.0, 2.4, 9.0, 4.2, CO, ls="--")
ax.text(0.3, 10.7, "FIG 5.1  Signal wiring, Rev F.2 (all signal runs listed in WIRING.md with wire gauge and length)", fontsize=8.5, weight="bold"); foot(fig, "Pin assignments: avionics_f/WIRING.md, workbook sheet Pins. Wing-root micro-D connectors carry servo power and PWM.")
fig.savefig(os.path.join(FIG, "fig5_signal_wiring.png"), dpi=170, bbox_inches="tight"); plt.close(fig)
# ---- FIG 6: side-view placement (schematic profile scaled from the E.6 master to 2.5 m) ----
fig, ax = plt.subplots(figsize=(10, 3.8)); ax.set_xlim(-0.05, 2.6); ax.set_ylim(-0.30, 0.24); ax.set_aspect("equal"); ax.axis("off")
import numpy as np
m = json.load(open(os.path.join(ROOT, "geom", "ssrc_master.json"))); st = np.array(m["fuselage"]["stations"]); sc = 2.5/st[-1, 0]
xs = st[:, 0]*sc; rs = st[:, 1]
ax.fill_between(xs, -rs, rs, color="#F6F7F9", ec=TX, lw=1.0)
def blk(x0, x1, z0, z1, c, t, fs=6.5, dy=0.0):
    ax.add_patch(Rectangle((x0, z0), x1-x0, z1-z0, fc=c, ec=TX, lw=0.8, alpha=0.9)); ax.text((x0+x1)/2, (z0+z1)/2+dy, t, ha="center", va="center", fontsize=fs)
blk(0.04, 0.34, -0.09, -0.04, "#BFD4FA", "nose gear bay"); blk(0.40, 0.62, -0.115, -0.065, AM, "FC", fs=6.5); blk(0.62, 0.92, -0.105, -0.065, BL, "packs A/B", fs=6.5)
ax.annotate("avionics pod x 0.40-0.92\n(FC 24 mm, packs 15 mm proud)", xy=(0.66, -0.115), xytext=(0.75, -0.24), fontsize=7, arrowprops=dict(arrowstyle="-", color=MU))
blk(1.08, 1.17, 0.10, 0.13, TE, "O4", fs=6); ax.annotate("dorsal FPV fairing x 1.08-1.17\n(lens 0.25 m aft of canard TE)", xy=(1.12, 0.13), xytext=(1.25, 0.19), fontsize=7, arrowprops=dict(arrowstyle="-", color=MU))
blk(0.44, 0.50, 0.075, 0.095, TE, "GNSS", fs=5.5); ax.add_patch(Polygon([[0.554, 0.0], [0.832, 0.0], [0.80, 0.02]], fc=VI, ec=TX, lw=0.6)); ax.text(0.69, 0.045, "canard 0.068 m2", fontsize=6.5, ha="center")
blk(1.65, 1.80, -0.09, -0.04, "#BFD4FA", "mains"); blk(2.25, 2.35, -0.02, 0.02, CO, "chute\ndoor", fs=5.5); ax.text(2.0, 0.15, "wing, elevon servos x 2.3", fontsize=6.5, ha="center", color=MU)
fig.text(0.01, 0.97, "FIG 6.1  Equipment placement, Rev F.2 side view (schematic profile scaled to 2.5 m; stations from PR #74, PR #81)", fontsize=8.5, weight="bold", va="top"); foot(fig, "Positions: bill rows (Y01-Y24), gear PR #81 nose bay x 0.04-0.34, pod x 0.40-0.92; profile scaled from the E.6 master, not the F.2 loft.")
fig.savefig(os.path.join(FIG, "fig6_layout_side.png"), dpi=170, bbox_inches="tight"); plt.close(fig)
# ---- FIG 7: harness routing top view ----
fig, ax = plt.subplots(figsize=(10, 4)); ax.set_xlim(-0.05, 2.6); ax.set_ylim(-0.5, 0.5); ax.set_aspect("equal"); ax.axis("off")
ax.fill_between(xs, -rs, rs, color="#F6F7F9", ec=TX, lw=1.0)
ax.add_patch(Polygon([[1.64, 0.12], [2.28, 0.12], [2.28, 0.44], [1.9, 0.44]], fc="#FFFFFF", ec=TX)); ax.add_patch(Polygon([[1.64, -0.12], [2.28, -0.12], [2.28, -0.44], [1.9, -0.44]], fc="#FFFFFF", ec=TX))
for sg in (1, -1):
    ax.plot([0.9, 1.0, 2.0, 2.3], [-0.0, sg*0.09, sg*0.10, sg*0.15], color=BL, lw=1.4); ax.plot([0.9, 1.0, 2.1, 2.3], [0, sg*0.085, sg*0.095, sg*0.27], color=BL, lw=1.0)
    ax.scatter([2.3, 2.3], [sg*0.15, sg*0.27], c=VI, s=22, zorder=3); ax.plot([0.7, 0.7], [0, sg*0.07], color=VI, lw=2.0)
ax.plot([0.9, 2.35], [0, 0], color=CO, lw=1.2, ls="--"); ax.scatter([2.35], [0], c=CO, s=22); ax.text(2.37, 0.03, "chute door servo", fontsize=6.5, color=CO)
ax.text(0.93, -0.06, "PDB / pod", fontsize=6.5); ax.text(2.0, 0.2, "wing-root micro-D J30/J31", fontsize=6.5, ha="center", color=BL)
ax.text(0.7, 0.115, "canard servos (side pods)", fontsize=6.5, color=VI, ha="center")
fig.text(0.01, 0.97, "FIG 7.1  Harness routing, Rev F.2 top view (blue servo trunks and PWM, red chute line, violet canard side-pod servos)", fontsize=8.5, weight="bold", va="top"); foot(fig, "Schematic. Run lengths in WIRING.md scale to 2.5 m (x 0.893). Wing planform schematic only.")
fig.savefig(os.path.join(FIG, "fig7_harness_routing.png"), dpi=170, bbox_inches="tight"); plt.close(fig)
print("ok")
