"""Figures for the avionics chapter (benny-brand light palette). Run after analysis.py."""
import json, sys, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
sys.path.insert(0, "/home/user/repo/avionics/src")
R = json.load(open("/home/user/repo/avionics/out/avionics.json")); OUT = "/home/user/repo/avionics/out/"
INK, MUT, BL, AM, TE, CO, VI, BD = "#0B0C0E", "#5B6068", "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": BD, "axes.labelcolor": INK, "xtick.color": MUT, "ytick.color": MUT, "axes.spines.top": False, "axes.spines.right": False})
def foot(fig, t): fig.text(0.01, 0.005, t, fontsize=6.5, family="monospace", color=MUT, va="bottom")
LB = 0.45359237; FT = 3.28084

# FIG 1 wiring / architecture
fig, ax = plt.subplots(figsize=(10, 6.4)); ax.set_xlim(0, 100); ax.set_ylim(0, 64); ax.axis("off")
def box(x, y, w, h, t, c=BL, fc="#F6F7F9", fs=7):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=1.0", fc=fc, ec=c, lw=1.2)); ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=fs, color=INK)
def pl(pts, c=INK, ls="-", lw=1.2): ax.plot([p[0] for p in pts], [p[1] for p in pts], c=c, ls=ls, lw=lw, solid_joinstyle="round")
box(1, 44, 18, 10, "PACK A\n7S1P Molicel P28A\n25.2 V, 72 Wh", AM); box(1, 28, 18, 10, "PACK B\n7S1P Molicel P28A\n25.2 V, 72 Wh", AM)
box(25, 34, 17, 14, "PDB\nideal-diode A/B OR\nfuses, V and I sense\n25.2 V servo bus", AM)
pl([(19, 49), (22, 49), (22, 44), (25, 44)], AM, lw=2); pl([(19, 33), (22, 33), (22, 38), (25, 38)], AM, lw=2)
box(25, 53, 17, 7, "DC-DC A to 5.3 V", AM, fs=6.5); box(25, 20, 17, 7, "DC-DC B to 5.3 V", AM, fs=6.5)
pl([(33.5, 48), (33.5, 53)], AM); pl([(33.5, 34), (33.5, 27)], AM)
box(50, 38, 20, 16, "FLIGHT COMPUTER\nCube Orange+, ArduPlane\n400 Hz loop, 3 IMUs, 2 baros\nIOMCU failsafe\nSAS gain schedule on Mach, q", BL, "#EAF1FE")
pl([(42, 56.5), (46, 56.5), (46, 52), (50, 52)], AM); pl([(42, 23.5), (47.5, 23.5), (47.5, 40), (50, 40)], AM)
box(50, 22, 20, 10, "GNSS x2 (ZED-F9P)\nDroneCAN, 20 Hz", TE); pl([(60, 32), (60, 38)], TE)
box(50, 7.5, 20, 10, "AIR-DATA NODE x2\nMS5803 abs x2 + low-speed diff.\nDroneCAN", TE); pl([(56, 17.5), (56, 22)], TE, lw=1.0); pl([(66, 17.5), (66, 22)], TE, lw=1.0)
box(76, 7.5, 22, 10, "PITOT-STATIC PROBES A, B\nside of fuselage ahead of canard\n(inlet occupies the nose)", TE); pl([(70, 12.5), (76, 12.5)], TE, "--")
box(76, 44, 22, 12, "RF LINKS\nELRS 900 MHz RX x2 (diversity)\nELRS 2.4 GHz RX (backup)\nMAVLink telemetry down", VI); pl([(70, 49), (76, 49)], VI)
box(76, 26, 22, 12, "FTS BOARD (independent)\nwatchdog + own RX channel\nfuel valve close, chute fire", CO)
pl([(87, 44), (87, 38)], VI, "--"); pl([(70, 43), (73, 43), (73, 31), (76, 31)], CO, "--"); pl([(42, 40), (44, 40), (44, 30), (48, 30), (48, 21), (73, 21), (73, 29), (76, 29)], AM, lw=0.9)
ax.text(76.5, 22.5, "FTS power: diode-OR from A/B", fontsize=6, color=AM, family="monospace")
# actuator bus
pl([(50, 46), (45, 46), (45, 4.5), (3, 4.5)], BL, lw=1.4); pl([(25, 36), (21, 36), (21, 5.5), (3, 5.5)], AM, lw=1.2); ax.text(3.5, 7, "25.2 V servo power", fontsize=6, color=AM, family="monospace"); ax.text(3.5, 2.6, "", fontsize=1)
for x, t in ((1, "CANARD\nVolz DA 26\n5.0 N m pk"), (13.5, "CANARD SENSOR\nangle encoder"), (26, "ELEVON IN L,R\nDA 26 x2\n5.0 N m pk"), (38.5, "ELEVON OUT L,R\nDA 15-N-12 x2 (12 V)\n0.6 N m pk")):
    box(x, -2, 11.5, 6.5, t, BL, fs=6); 
ax.set_ylim(-3.5, 64)
ax.text(2, 62, "Power 25.2 V nominal (21-29.4 V); logic 5.3 V. Servo commands: PWM now, RS-485/CAN where offered.", fontsize=6.5, color=MUT, family="monospace")
ax.set_title("FIG 1  Avionics, power and actuation architecture (Rev E)", loc="left", fontsize=9, color=INK)
foot(fig, "Source: avionics/src/figs.py. Amber = power, blue = control, teal = sensing, violet = RF, red dashed = termination path."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(OUT+"fig1_architecture.png", dpi=150); plt.close(fig)

# FIG 2 hinge moment authority vs q
fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
ax = axs[0]
for a, c in zip(R["actuators"], (BL, AM, AM, TE)):
    if a["surface"] == "Elevon R": continue
    q = [x["q"]/1000*0.14504 for x in a["auth"]]; d = [x["dmax"] for x in a["auth"]]; o = np.argsort(q)
    ax.plot(np.array(q)[o], np.array(d)[o], "o-", color=c, label=a["surface"].replace(" L", ""), lw=1.6, ms=4)
ax.axhline(3.0, color=MUT, ls=":", lw=0.8); ax.text(0.2, 3.3, "canard design deflection 3 deg", fontsize=6.5, color=MUT)
ax.set_yscale("log"); ax.set_xlabel("dynamic pressure, psi  (1 psi = 6.9 kPa)"); ax.set_ylabel("max holdable deflection, deg"); ax.set_title("FIG 2.1  Servo authority falls as 1/q", loc="left", fontsize=8.5); ax.legend(frameon=False, fontsize=7); ax.grid(color=BD, lw=0.5)
ax = axs[1]
sc = R["canard"]["pivot_scan"]; ax.plot([s["p"] for s in sc], [s["T"]*8.85 for s in sc], color=BL, lw=2)
ax.axvline(R["canard"]["pivot_opt"], color=AM, ls="--"); ax.text(R["canard"]["pivot_opt"]+0.005, max(s["T"] for s in sc)*8.85*0.93, "optimum %.2f MAC" % R["canard"]["pivot_opt"], fontsize=7, color=AM)
ax.set_xlabel("canard pivot, fraction of MAC"); ax.set_ylabel("worst mission hinge moment, lbf in"); ax.set_title("FIG 2.2  Canard pivot placement", loc="left", fontsize=8.5); ax.grid(color=BD, lw=0.5)
foot(fig, "Source: avionics/src/hinge.py. Load = q CNa delta S_ctrl x arm; cp +/-0.07 MAC; peak-torque factor 1.25; CNa from stability._cla_surface (ASSUMED +/-30 %)."); fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(OUT+"fig2_hinge.png", dpi=150); plt.close(fig)

# FIG 3 air data
fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
ax = axs[0]
M = np.array([r["M"] for r in R["air"]["4000.0"]]); ax.plot(M, [r["pt_kPa"]*0.14504 for r in R["air"]["4000.0"]], color=BL, lw=2, label="4 km"); ax.plot(M, [r["pt_kPa"]*0.14504 for r in R["air"]["0.0"]], color=AM, lw=2, label="sea level")
ax.axhline(14e2*0.14504, color=CO, ls=":"); ax.set_ylim(0, 45); ax.text(0.32, 36.5, "sensor limit 203 psi (14 bar), off scale", color=CO, fontsize=6.5)
ax.axvline(1.0, color=MUT, lw=0.6); ax.set_xlabel("Mach"); ax.set_ylabel("probe pressure, psi abs"); ax.set_title("FIG 3.1  Pitot pressure behind the bow shock", loc="left", fontsize=8.5); ax.legend(frameon=False); ax.grid(color=BD, lw=0.5)
ax = axs[1]
import analysis as A
for sf, c in ((0.005, TE), (0.01, BL), (0.02, CO)):
    rows = A.air_data(4000.0, np.arange(0.9, 1.31, 0.02), static_frac=sf); ax.plot([r["M"] for r in rows], [r["sigM"] for r in rows], color=c, lw=2, label="static error %.1f %%" % (sf*100))
ax.axvline(1.02, color=MUT, lw=0.6); ax.set_xlabel("Mach"); ax.set_ylabel("1-sigma Mach error (from sensors)"); ax.set_title("FIG 3.2  Indicated-Mach uncertainty at 4 km", loc="left", fontsize=8.5); ax.legend(frameon=False); ax.grid(color=BD, lw=0.5)
foot(fig, "Source: analysis.py air_data(); Rayleigh pitot formula (NACA TR 1135 eq. 100); MS5803-14BA 0.2 mbar resolution, +/-2 mbar total accuracy ASSUMED; static error is the dominant term (ASSUMED, needs CFD + flight cal)."); fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(OUT+"fig3_airdata.png", dpi=150); plt.close(fig)

# FIG 4 mass vs allocation
m = R["mass"]; fig, ax = plt.subplots(figsize=(6.5, 3.2))
av = m["avionics"]/LB*LB; items = [("Avionics + power\n(allocated 1.10 kg)", m["alloc"]["avionics"], m["avionics"]), ("Actuation incl. linkage\n(allocated %.2f kg)" % (m["alloc"]["servos"]+m["alloc"]["elevon_hw"]+m["alloc"]["canard_servo"]), m["alloc"]["servos"]+m["alloc"]["elevon_hw"]+m["alloc"]["canard_servo"], m["actuation"])]
x = np.arange(2); ax.bar(x-0.18, [i[1]*2.20462 for i in items], 0.34, color=BD, label="Rev E allocation"); ax.bar(x+0.18, [i[2]*2.20462 for i in items], 0.34, color=BL, label="this design")
for i, it in enumerate(items): ax.text(i+0.18, it[2]*2.20462+0.04, "%.2f lb" % (it[2]*2.20462), ha="center", fontsize=7, color=INK); ax.text(i-0.18, it[1]*2.20462+0.04, "%.2f lb" % (it[1]*2.20462), ha="center", fontsize=7, color=MUT)
ax.set_xticks(x); ax.set_xticklabels([i[0] for i in items], fontsize=7); ax.set_ylabel("mass, lb"); ax.legend(frameon=False, fontsize=7); ax.set_title("FIG 4  Mass against the Rev E allocation", loc="left", fontsize=8.5)
foot(fig, "Source: analysis.py BOM. Net +%.3f lb (+%.3f kg) of the 0.302 kg (0.666 lb) Rev E margin." % (m["delta"]*2.20462, m["delta"])); fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(OUT+"fig4_mass.png", dpi=150); plt.close(fig)
print("figs ok")
