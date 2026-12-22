"""Figures (benny-brand light palette).  python3 customengine/figs.py"""
import json, os, sys, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyBboxPatch
HERE = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.path.join(HERE, "out", "results.json"))); V = json.load(open(os.path.join(HERE, "out", "validation.json"))); PR = json.load(open(os.path.join(HERE, "out", "prelim.json")))
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"; INK, MUT, HAIR = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": HAIR, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT, "axes.grid": True, "grid.color": HAIR, "grid.linewidth": .6, "axes.axisbelow": True, "figure.dpi": 140, "axes.spines.top": False, "axes.spines.right": False, "text.color": INK})
def foot(fig, t): fig.text(0.01, 0.005, t, fontsize=6.5, color=MUT, ha="left", va="bottom")
LB = 2.20462
# FIG 1
fig, ax = plt.subplots(figsize=(8.4, 5.2)); cs = R["concepts"]
for c in cs:
    x = c["mtow"]*LB; y = c["p"]["1.1_4000"]*100; nm = c["name"].split()[0]
    col = AM if nm in ("A", "B") else (BL if nm.startswith(("8", "9")) else (CO if nm in ("4", "5", "6", "11") else MUT))
    ax.scatter(x, y, s=80, color=col, zorder=3); ax.annotate(nm, (x, y), xytext=(5, 4), textcoords="offset points", fontsize=8, color=INK)
ax.axvline(25*LB, color=CO, lw=1.2, ls="--"); ax.axhline(80, color=TE, lw=1.2, ls="--"); ax.text(25*LB+0.3, 3, "Boom cap 25 kg (55.1 lb)", color=CO, fontsize=8, rotation=90, va="bottom"); ax.text(52.4, 82, "P(dash) = 80 %", color=TE, fontsize=8)
ax.set_xlabel("Nominal MTOW, lb (F.2 bill + 1.12 x change)"); ax.set_ylabel("P(T/D >= 1) at Mach 1.1, 13,100 ft, %"); ax.set_xlim(48, 68); ax.set_ylim(-3, 105)
ax.set_title("FIG 1.1  Concept map: only concept A is under the 25 kg cap with P(dash) above 80 %", loc="left", fontsize=9, color=INK)
foot(fig, "400 engine-uncertainty draws (PR #82), drag N(1, 0.06) x CFD drag; ids as in Table 3.1. Gold = lead, blue = COTS core + ramjet, red = rule/mass-penalty."); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(HERE, "figs", "fig1_map.png")); plt.close(fig)
# FIG 2 family
fam = R["family"]; fig, axs = plt.subplots(1, 2, figsize=(9, 4))
for ob, col in ((0.0, MUT), (0.03, BL), (0.05, AM)):
    d = [f for f in fam if f["ob"] == ob]; s = [f["s"] for f in d]
    axs[0].plot(s, [f["mtow"]*LB for f in d], color=col, lw=2, label=f"dash rating +{int(ob*100)} % rpm"); axs[1].plot(s, [f["P4"]*100 for f in d], color=col, lw=2)
axs[0].axhline(25*LB, color=CO, ls="--", lw=1); axs[1].axhline(80, color=TE, ls="--", lw=1)
for a in axs: a.axvline(0.62, color=INK, lw=0.8, ls=":"); a.set_xlabel("Core size s (static thrust / 1,100 N)")
axs[0].set_ylabel("Nominal MTOW, lb"); axs[1].set_ylabel("P(dash), Mach 1.1 at 13,100 ft, %"); axs[0].legend(frameon=False, fontsize=8)
axs[0].set_title("FIG 2.1  MTOW vs core size", loc="left", fontsize=9); axs[1].set_title("FIG 2.2  Dash probability vs core size", loc="left", fontsize=9)
axs[0].annotate("A: s = 0.62", (0.62, 24.7*LB), xytext=(0.66, 51.0), fontsize=8, arrowprops=dict(arrowstyle="-", color=MUT))
foot(fig, "All points include 2000 K dash reheat (20 s). Mass: JetCat-line scaling m = 11 s^1.10 kg. Thrust: P1000 deck draws x s x lapse N(0.98, 0.03)."); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(HERE, "figs", "fig2_family.png")); plt.close(fig)
# FIG 3 tornado
fig, axs = plt.subplots(1, 2, figsize=(10, 4.4)); T = R["tornado"][::-1]
y = np.arange(len(T))
axs[0].barh(y, [t["mtow_lo"]*LB for t in T], color=BL); axs[0].barh(y, [t["mtow_hi"]*LB for t in T], color=AM); axs[0].set_yticks(y); axs[0].set_yticklabels([t["name"] for t in T], fontsize=7); axs[0].set_xlabel("change in MTOW, lb (blue = first value, gold = second)")
axs[1].barh(y, [t["p_lo"]*100 for t in T], color=BL); axs[1].barh(y, [t["p_hi"]*100 for t in T], color=AM); axs[1].set_yticks([]); axs[1].set_xlabel("change in P(dash 4 km), percentage points")
axs[0].set_title("FIG 3.1  Lead concept A: mass sensitivity", loc="left", fontsize=9); axs[1].set_title("FIG 3.2  dash probability sensitivity", loc="left", fontsize=9)
foot(fig, "One factor at a time on the 400-draw Monte-Carlo, seed fixed. Nominal A: 54.4 lb, P(dash 4 km) 93 %."); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(HERE, "figs", "fig3_tornado.png")); plt.close(fig)
# FIG 4 validation
fig, axs = plt.subplots(2, 2, figsize=(9.4, 6.6))
a = axs[0, 0]; v1 = V["V1"]; a.bar([0, 1], [v1["J85_GE_5"]["published"]]*2 if False else [v1["J85_GE_5"]["published"], v1["TJ90"]["published"]], width=0.35, color=MUT, label="published static")
a.bar([0.4, 1.4], [v1["J85_GE_5"]["model_mid"], 0.5*(v1["TJ90"]["model_min"]+v1["TJ90"]["model_max"])], width=0.35, color=BL, label="model (core state ranges)")
a.errorbar([0.4, 1.4], [v1["J85_GE_5"]["model_mid"], 0.5*(v1["TJ90"]["model_min"]+v1["TJ90"]["model_max"])], yerr=[[v1["J85_GE_5"]["model_mid"]-v1["J85_GE_5"]["model_min"], 0.5*(v1["TJ90"]["model_max"]-v1["TJ90"]["model_min"])], [v1["J85_GE_5"]["model_max"]-v1["J85_GE_5"]["model_mid"], 0.5*(v1["TJ90"]["model_max"]-v1["TJ90"]["model_min"])]], fmt="none", ecolor=INK, capsize=3)
a.set_xticks([0.2, 1.2]); a.set_xticklabels(["J85-GE-5\n3,850/2,680 lbf", "M-DOT TJ-90\n150/95.2 lbf"], fontsize=8); a.set_ylabel("reheat thrust ratio"); a.set_ylim(1, 1.7); a.legend(frameon=False, fontsize=7); a.set_title("V1  Reheat ratio vs published", loc="left", fontsize=9)
a = axs[0, 1]; Tb = V["V3"]["table"]; F = np.array([t[1] for t in Tb]); m = np.array([t[2] for t in Tb]); a.loglog(F, m, "o", color=BL); xs = np.logspace(math.log10(200), math.log10(1600), 20)
a.loglog(xs, 11*(xs/1100)**1.10, color=AM, lw=2, label="model m = 11 (F/1100)^1.10"); a.set_xlabel("static thrust, N"); a.set_ylabel("mass incl. accessories, kg"); a.legend(frameon=False, fontsize=7); a.set_title("V3  Published engines: mass vs thrust", loc="left", fontsize=9)
a.scatter([682], [11*0.62**1.10], color=CO, zorder=4); a.annotate("A core 6.5 kg", (682, 6.5), xytext=(300, 9), fontsize=7)
a = axs[1, 0]; v2 = V["V2"]; x = np.arange(len(v2)); a.bar(x-0.2, [r["closed_form"]/1e3/0.01 for r in v2], 0.4, color=MUT, label="closed form (ideal)"); a.bar(x+0.2, [r["real"]/1e3/0.01 for r in v2], 0.4, color=BL, label="numeric, real losses")
a.set_xticks(x); a.set_xticklabels([f"M{r['M']}\n{r['h']//1000} km\n{r['Tt4']} K" for r in v2], fontsize=7); a.set_ylabel("net thrust per capture area, kN/m2"); a.legend(frameon=False, fontsize=7); a.set_title("V2  Ramjet: closed form vs numeric (loss-free diff <1.4 %)", loc="left", fontsize=8)
a = axs[1, 1]; n = np.linspace(1.0, 1.10, 20)
a.plot((n-1)*100, (n**2.57-1)*100, color=MUT, lw=2, label="JetCat P550 curve, F ~ n^2.57"); a.plot((n-1)*100, (n**3.0-1)*100, color=BL, lw=2, label="k = 3.0 (used)"); a.plot((n-1)*100, (n**3.5-1)*100, color=AM, lw=2, label="k = 3.5 (upper)")
a.plot((n-1)*100, (n**5.5-1)*100, color=CO, lw=1.5, ls="--", label="deck local slope ~5.5 (not used)"); a.set_xlabel("corrected speed increase, %"); a.set_ylabel("thrust gain, %"); a.legend(frameon=False, fontsize=7); a.set_title("V4  Thrust vs speed (J33 water datum: +17 % at dTt2 32 K)", loc="left", fontsize=8)
foot(fig, "Sources: Wikipedia GE J85 and Water injection; DTIC ADA263727 (via docs/research); JetCat 2024 PRO table, PBS brochure 24-01, AMT, KingTech, Swiwin listings (engine_survey/ENGINE_SURVEY.md)."); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(HERE, "figs", "fig4_validation.png")); plt.close(fig)
# FIG 5 cost / time
fig, axs = plt.subplots(1, 2, figsize=(10, 4.6)); cst = R["cost"]; ks = list(cst.keys()); y = np.arange(len(ks))[::-1]
for i, k in enumerate(ks):
    u = cst[k]["usd"]; axs[0].barh(y[i], u[1]/1e3, color=AM if k.startswith("A") else BL); axs[0].plot([u[0]/1e3, u[2]/1e3], [y[i]]*2, color=INK, lw=1)
    t = cst[k]["months"]; axs[1].barh(y[i], t[1], color=AM if k.startswith("A") else BL); axs[1].plot([t[0], t[2]], [y[i]]*2, color=INK, lw=1)
axs[0].set_yticks(y); axs[0].set_yticklabels(ks, fontsize=7); axs[1].set_yticks([]); axs[0].set_xlabel("cost, $k (P50, whisker P10-P90)"); axs[1].set_xlabel("months from go (P50, whisker P10-P90)"); axs[1].axvline(48, color=CO, ls="--", lw=1); axs[1].text(49, 0.2, "31 Dec 2030", color=CO, fontsize=8)
axs[0].set_title("FIG 5.1  Engine-programme cost", loc="left", fontsize=9); axs[1].set_title("FIG 5.2  Time to flight-ready engine", loc="left", fontsize=9)
foot(fig, "Team of 3 at 20 h/week each, 75 % productive. WBS triangular hours and costs, rework factor lognormal, 5,000 draws. Excludes airframe. ASSUMED task sizes."); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(HERE, "figs", "fig5_cost.png")); plt.close(fig)
# FIG 6 T/D vs Mach 4 km
fig, ax = plt.subplots(figsize=(7.6, 4.4)); Ms = [1.02, 1.1, 1.2]; sel = {"0": ("P1000 dry baseline", MUT), "2": ("P1000 + dash uprate", VI), "8b": ("COTS P550 + ramjet 0.005 m2", BL), "A": ("A  custom core + reheat + rating", AM)}
for c in R["concepts"]:
    nm = c["name"].split()[0]
    if nm in sel:
        td = c["td"]; p10 = [td[k][0] for k in ("1.02_4000", "1.1_4000", "1.2_4000")]; p50 = [td[k][1] for k in ("1.02_4000", "1.1_4000", "1.2_4000")]; p90 = [td[k][2] for k in ("1.02_4000", "1.1_4000", "1.2_4000")]
        ax.plot(Ms, p50, color=sel[nm][1], lw=2, marker="o", label=sel[nm][0]); ax.fill_between(Ms, p10, p90, color=sel[nm][1], alpha=0.15)
ax.axhline(1.0, color=CO, ls="--", lw=1); ax.set_xlabel("Mach"); ax.set_ylabel("installed thrust / CFD drag (P10-P50-P90)"); ax.legend(frameon=False, fontsize=8); ax.set_title("FIG 6.1  T/D at 13,100 ft", loc="left", fontsize=9)
foot(fig, "Drag from analysis/revE_perf.json (as PR #74/#82); excludes ~-0.03 T/D for F.2 externals (pod, gear blisters)."); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(HERE, "figs", "fig6_td.png")); plt.close(fig)
# FIG 7 mass ladder
fig, ax = plt.subplots(figsize=(8, 4)); names = ["F.2 bill", "core 11.0 -> 6.5", "install 1.34 -> 1.06", "reheat module", "fuel 5.2 -> 5.8", "spiral 12 %", "lead A"]
base = 27.52; it = R["base"]["items"]; dcore = list(it.values())[0]-11.0; dinst = list(it.values())[1]-1.34; drh = [v for k, v in it.items() if "reheat" in k][0]; dfuel = R["base"]["fuel"]-5.2; sp = 0.12*(dcore+dinst+drh+dfuel)
steps = [dcore, dinst, drh, dfuel, sp]; cum = base; xs = [0]; ax.bar(0, base*LB, color=MUT)
for i, d in enumerate(steps, 1):
    ax.bar(i, d*LB, bottom=cum*LB, color=(TE if d < 0 else CO)); ax.text(i, (cum+max(d, 0))*LB+0.4, f"{d*LB:+.1f} lb", ha="center", fontsize=8); cum += d
ax.bar(6, cum*LB, color=AM); ax.text(6, cum*LB+0.4, f"{cum*LB:.1f} lb\n({cum:.2f} kg)", ha="center", fontsize=8); ax.text(0, base*LB+0.4, f"{base*LB:.1f} lb", ha="center", fontsize=8)
ax.axhline(25*LB, color=CO, ls="--", lw=1); ax.set_ylim(45, 66); ax.set_xticks(range(7)); ax.set_xticklabels(names, fontsize=7); ax.set_ylabel("MTOW, lb"); ax.set_title("FIG 7.1  Mass ladder, lead concept A vs F.2", loc="left", fontsize=9)
foot(fig, "Engine-group and fuel changes from concepts.py; spiral factor 1.12 (CLOSURE_STUDY sec. 4)."); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(HERE, "figs", "fig7_ladder.png")); plt.close(fig)
# FIG 8 layout sketch (to scale, metres, side view of the aft 2.0 m)
fig, ax = plt.subplots(figsize=(10, 3.6)); ax.set_aspect("equal"); ax.grid(False)
def box(x, w, r, col, lab=None, a=1.0, ec=INK):
    ax.add_patch(Rectangle((x, -r), w, 2*r, fc=col, ec=ec, lw=0.8, alpha=a))
    if lab: ax.text(x+w/2, 0, lab, ha="center", va="center", fontsize=7, rotation=0)
# fuselage skin outline: radius 0.162 m
ax.add_patch(Polygon([[-1.0, 0.162], [1.0, 0.162], [1.12, 0.07], [1.12, -0.07], [1.0, -0.162], [-1.0, -0.162]], fc="white", ec=INK, lw=1.2))
ax.add_patch(Polygon([[-1.0, 0.05], [-0.5, 0.092], [-0.5, -0.092], [-1.0, -0.05]], fc="#D6E4FF", ec=INK, lw=0.8)); ax.text(-0.75, 0, "inlet duct\n(diffuser)", ha="center", fontsize=7)
box(-0.50, 0.42, 0.092, "#FFE2B0", "custom core\n0.62 scale\nD 184 mm"); box(-0.08, 0.51, 0.095, "#D6F0EA", "dash reheat\nliner + ceramic")
ax.add_patch(Polygon([[0.43, 0.095], [0.79, 0.07], [0.79, -0.07], [0.43, -0.095]], fc="#F7D3CC", ec=INK, lw=0.8)); ax.text(0.62, 0, "variable\nnozzle", ha="center", fontsize=7)
ax.add_patch(Rectangle((-0.5, 0.098), 1.0, 0.055, fc="#EEF1F6", ec=HAIR)); ax.add_patch(Rectangle((-0.5, -0.153), 1.0, 0.055, fc="#EEF1F6", ec=HAIR)); ax.text(0.0, 0.126, "fuel annulus (5.8 kg Jet A, ~7.4 L needed vs ~4.2 L in F.1 -> tank volume grows with shell bump / forward tank)", ha="center", fontsize=6.5, color=MUT)
ax.annotate("", xy=(0.79, -0.21), xytext=(-0.5, -0.21), arrowprops=dict(arrowstyle="<->", color=MUT)); ax.text(0.15, -0.245, "engine + reheat + nozzle 1.29 m", ha="center", fontsize=7, color=MUT)
ax.annotate("", xy=(-0.08, 0.2), xytext=(-0.5, 0.2), arrowprops=dict(arrowstyle="<->", color=MUT)); ax.text(-0.29, 0.215, "core 0.42 m", ha="center", fontsize=7, color=MUT)
ax.set_xlim(-1.05, 1.2); ax.set_ylim(-0.3, 0.3); ax.set_xlabel("x, m (aft section of the F.2 fuselage; nose to the left)"); ax.set_yticks([]); ax.set_title("FIG 8.1  Lead concept layout (to scale), side view", loc="left", fontsize=9)
foot(fig, "Scale-down of the PR #82 reheat module; nozzle throat area x1.59 in reheat. Positions ASSUMED; tail gap and CG to be rechecked in CAD."); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(HERE, "figs", "fig8_layout.png")); plt.close(fig)
print("figs ok")
