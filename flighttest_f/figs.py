"""Figures and results.json for the Rev F.2 assembly sequence and flight-test plan (light brand)."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import mc

HERE = Path(__file__).resolve().parent
FIG = HERE / "figs"; FIG.mkdir(exist_ok=True)
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"
TX, MU, GR = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GR, "axes.labelcolor": MU,
                     "xtick.color": MU, "ytick.color": MU, "text.color": TX, "axes.grid": True,
                     "grid.color": GR, "grid.linewidth": 0.6, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 9})
KG2LB = 2.20462

def foot(fig, txt):
    fig.text(0.01, 0.005, txt, fontsize=6.5, color=MU, family="monospace")

def save(fig, name):
    fig.savefig(FIG / name, dpi=170); plt.close(fig)

def box(ax, x, y, w, h, txt, fc="#F6F7F9", ec=BL, fs=7.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.08", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")

# ---------------------------------------------------------------- budget / stages
B = json.load(open(HERE / "inputs/revF2_budget.json"))
G = {g["name"]: g["kg"] for g in B["groups"]}
TOTAL = B["total_kg"]
FUEL = 5.2
# build stages: (id, label, bill groups added (kg), hold type)
STAGES_A = [
    ("A1", "Receive and weigh parts", 0.0),
    ("A2", "Fuselage shells and bulkheads", G["Fuselage structure"]),
    ("A3", "Engine mount, engine, hot section", G["Engine and installation"]),
    ("A4", "Fuel system (dry)", G["Fuel system and fuel"] - FUEL),
    ("A5", "Wing, canard, tip fins", G["Wing, canard, tip fins"]),
    ("A6", "Retractable gear and chute", G["Landing gear"] + G["Recovery parachute"]),
    ("A7", "Avionics, servos, power, harness", G["Avionics, servos, power, harness"]),
    ("A8", "Joints, patches, paint, other", G["Joints and local patches"] + G["Other"]),
    ("A9", "Weigh, CG, inertia (dry)", 0.0),
]

def stage_fig():
    cum = np.cumsum([s[2] for s in STAGES_A])
    dry_budget = TOTAL - FUEL
    # contingency 0.65 is held back until A9: shown as reserve
    cont = G["Contingency"]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    x = np.arange(len(STAGES_A))
    ax.bar(x, cum * KG2LB, color=BL, width=0.62, label="Cumulative bill mass (lb)")
    ax.fill_between([-0.5, len(x) - 0.5], (dry_budget - cont) * KG2LB, dry_budget * KG2LB, color=AM, alpha=0.25, label="Contingency band (0.65 kg)")
    ax.axhline(dry_budget * KG2LB, color=CO, lw=1.2, ls="--", label=f"Dry bill with contingency {dry_budget*KG2LB:.1f} lb")
    for xi, c in zip(x, cum):
        ax.text(xi, c * KG2LB + 0.4, f"{c*KG2LB:.1f}", ha="center", fontsize=7, family="monospace")
    ax.set_xticks(x); ax.set_xticklabels([s[0] for s in STAGES_A])
    ax.set_ylabel("lb"); ax.set_title("FIG 23.2  Weigh-as-you-build staircase against the Rev F.2 bill", loc="left", fontsize=9, weight="bold")
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    foot(fig, "Source: analysis/revF2_budget.json (bill 27.52 kg, fuel 5.2 kg). Contingency is held back until A9.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig23_2_weigh_staircase.png")
    return cum, dry_budget

def assembly_flow():
    fig, ax = plt.subplots(figsize=(7.4, 4.2)); ax.axis("off"); ax.set_xlim(0, 10.3); ax.set_ylim(0, 6)
    ax.set_title("FIG 23.1  Whole-aircraft assembly flow (hold points marked H)", loc="left", fontsize=9, weight="bold")
    cols = [("Sub-assembly", BL), ("Integration", TE), ("Closure and proof", AM)]
    items = [
        (0.2, 4.5, "Fuselage shells\nand bulkheads\n(Struct. thread)", 0), (2.3, 4.5, "Wing, canard,\ntip fins\n(H1 fit check)", 0),
        (4.4, 4.5, "Gear and chute\nmodules (bench\nT5, T6 first)", 0), (6.5, 4.5, "Avionics pod\nand harness\n(BT-01..10)", 0),
        (8.4, 4.5, "Engine, hot\nsection, rig\n(A0-A5 done)", 0),
        (1.2, 2.7, "Fuselage join\nand engine bay\n(H2)", 1), (3.6, 2.7, "Wing and canard\nattach, fin\nroot (H3)", 1),
        (6.0, 2.7, "Gear retract and\npod installed\n(H4)", 1), (8.2, 2.7, "Systems check,\nfuel leak test\n(H5)", 1),
        (0.8, 0.8, "Weigh, CG, inertia\n(H6)", 2), (3.4, 0.8, "GVT, free-play\n(H7)", 2), (5.7, 0.8, "Static engine\nrun in airframe (H8)", 2),
        (8.2, 0.8, "Ready to taxi\n(Gate G3)", 2),
    ]
    for x, y, t, c in items:
        box(ax, x, y, 1.6, 1.2, t, ec=cols[c][1], fs=6.8)
    arrows = [(1.0, 4.5, 1.9, 3.9), (3.1, 4.5, 4.4, 3.9), (5.2, 4.5, 6.4, 3.9), (7.3, 4.5, 8.8, 3.9),
              (2.8, 3.3, 3.6, 3.3), (5.2, 3.3, 6.0, 3.3), (7.6, 3.3, 8.2, 3.3),
              (9.0, 2.7, 7.3, 2.0), (2.4, 1.4, 3.4, 1.4), (5.0, 1.4, 5.7, 1.4), (7.3, 1.4, 8.2, 1.4)]
    for a in arrows:
        ax.annotate("", xy=(a[2], a[3]), xytext=(a[0], a[1]), arrowprops=dict(arrowstyle="->", color=MU, lw=0.9))
    for i, (n, c) in enumerate(cols):
        ax.text(0.02, 5.75 - 1.8 * i - (0.0 if i == 0 else 0.15), "", fontsize=1)
    ax.text(0.2, 5.85, "SUB-ASSEMBLIES", color=BL, fontsize=7, family="monospace")
    ax.text(0.2, 4.0 + 0.0, "", fontsize=1)
    ax.text(0.2, 4.05, "", fontsize=1)
    ax.text(0.2, 2.3, "INTEGRATION", color=TE, fontsize=7, family="monospace")
    ax.text(0.2, 0.45, "CLOSURE AND PROOF", color=AM, fontsize=7, family="monospace")
    ax.set_ylim(0.3, 6.1)
    save(fig, "fig23_1_assembly_flow.png")

def massprops_fig():
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 3.0))
    # a) 3-point CG scale
    ax = axs[0]; ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_title("a) CG: three scales", fontsize=8, loc="left")
    ax.plot([1, 9], [3, 3], color=TX, lw=5, solid_capstyle="round")
    ax.plot([6.5, 9], [3, 3.5], color=TX, lw=2)
    for x in (1.2, 6.5, 8.3):
        ax.add_patch(Rectangle((x - 0.45, 1.6), 0.9, 0.5, fc=BL))
        ax.plot([x, x], [2.1, 3], color=MU, lw=1)
    ax.text(1.2, 1.2, "nose", ha="center", fontsize=7); ax.text(6.5, 1.2, "main L", ha="center", fontsize=7); ax.text(8.3, 1.2, "main R", ha="center", fontsize=7)
    ax.annotate("", xy=(5.1, 3.8), xytext=(5.1, 5), arrowprops=dict(arrowstyle="->", color=AM)); ax.text(5.1, 5.2, "CG", color=AM, ha="center", fontsize=8)
    ax.text(5, 0.4, "x = (R2 b2 + R3 b3) / W", ha="center", fontsize=7, family="monospace")
    # b) trifilar
    ax = axs[1]; ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_title("b) Iyy, Izz: trifilar", fontsize=8, loc="left")
    ax.plot([2, 8], [5.4, 5.4], color=TX, lw=3)
    for x in (2.5, 5, 7.5):
        ax.plot([x, x + (0 if x == 5 else (-0.3 if x < 5 else 0.3))], [5.4, 1.8], color=MU, lw=0.9)
    ax.add_patch(Rectangle((2, 1.4), 6, 0.4, fc=BL)); ax.add_patch(Rectangle((3, 1.8), 4, 0.5, fc=AM, alpha=0.6))
    ax.text(5, 0.7, "I = m g R² T² / (4π² L)", ha="center", fontsize=7, family="monospace")
    ax.text(5, 3.7, "L", ha="center", fontsize=8)
    # c) bifilar roll swing
    ax = axs[2]; ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_title("c) Ixx: pendulum swing", fontsize=8, loc="left")
    ax.plot([5, 5], [5.5, 5.5], "o", color=TX)
    ax.plot([5, 3.3], [5.5, 1.8], color=MU, lw=1); ax.plot([5, 6.7], [5.5, 1.8], color=MU, lw=1)
    ax.add_patch(Rectangle((2.4, 1.4), 5.2, 0.4, fc=BL, angle=0))
    ax.text(5, 0.7, "I = m g d T² / (4π²) − m d²", ha="center", fontsize=7, family="monospace")
    ax.annotate("", xy=(7.5, 3.2), xytext=(6, 3.2), arrowprops=dict(arrowstyle="<->", color=AM)); ax.text(6.8, 3.5, "swing", color=AM, fontsize=7)
    fig.suptitle("FIG 23.3  Mass-property measurements: CG, pitch/yaw and roll inertia", x=0.01, ha="left", fontsize=9, weight="bold")
    foot(fig, "Method: standard three-scale weighing; trifilar and compound pendulum (Boynton and Wiener, SAWE Paper 3040/2007-type practice).")
    fig.tight_layout(rect=(0, 0.04, 1, 0.93)); save(fig, "fig23_3_massprops.png")

# ---------------------------------------------------------------- test ladder
GATES = ["G0 Bench", "G1 Rig+GVT", "G2 Gear+chute", "G3 Taxi", "G4 First flt", "G5 Handling", "G6 Subsonic", "G7 Transonic", "G8 M1.02", "G9 M1.1 dash", "G10 Boom"]

def ladder_fig():
    fig, ax = plt.subplots(figsize=(7.4, 3.8)); ax.axis("off"); ax.set_xlim(-0.1, 11.2); ax.set_ylim(0, 5.4)
    ax.set_title("FIG 24.1  Integrated test ladder with go/no-go gates", loc="left", fontsize=9, weight="bold")
    names = ["Component\nand avionics\nbench\nBT-01..10", "Thrust rig\nA0-A5, B1-B7\nGVT", "Gear drop,\nretract, chute\ntow T1-T7", "Airframe\nground and\ntaxi", "First flight\n(gear down,\nlow speed)", "Handling,\nSAS, gear\ncycle, chute", "Subsonic\nenvelope\nM0.5-0.8", "Transonic\nM0.85-0.95", "Supersonic\nM1.02 at\n5 km", "Dash M1.1\nbuild-up\n3-5 km", "Boom\nattempt"]
    cols = [BL]*3 + [TE]*1 + [AM]*7
    cols = [BL, BL, BL, TE, AM, AM, AM, AM, CO, CO, CO]
    for i, n in enumerate(names):
        x = i * 1.0
        y = 0.4 + 0.33 * i
        box(ax, x + 0.02, y, 0.86, 1.45, n, ec=cols[i], fs=5.2)
        ax.text(x + 0.49, y + 1.62, f"G{i}", ha="center", fontsize=7, family="monospace", color=cols[i], weight="bold")
        if i < len(names) - 1:
            ax.annotate("", xy=(x + 1.04, y + 0.33 + 0.7), xytext=(x + 0.9, y + 0.7), arrowprops=dict(arrowstyle="->", color=MU, lw=0.8))
    ax.text(0.0, 3.0, "GROUND (G0-G3)", color=BL, fontsize=7, family="monospace")
    ax.text(2.6, 4.3, "FLIGHT, SUBSONIC (G4-G7)", color=AM, fontsize=7, family="monospace")
    ax.text(6.6, 5.05, "SUPERSONIC (G8-G10)", color=CO, fontsize=7, family="monospace")
    foot(fig, "Each gate lists objective, procedure, data, limits, abort criteria in section 24.")
    save(fig, "fig24_1_ladder.png")

def envelope_fig():
    h = np.linspace(0, 6000, 200)
    T = 288.15 - 0.0065 * h; p = 101325 * (T / 288.15) ** 5.2559; rho = p / (287.05 * T); a = np.sqrt(1.4 * 287.05 * T)
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    for qlim, col in ((20e3, TE), (50e3, AM), (75e3, CO)):
        M = np.sqrt(2 * qlim / (1.4 * p))
        ax.plot(M, h * 3.2808 / 1000, color=col, lw=1, ls="--", label=f"q = {qlim/1e3:.0f} kPa ({qlim*0.020885:.0f} psf)")
    steps = [(0.5, 3.0), (0.65, 5.0), (0.8, 10.0), (0.85, 12.0), (0.9, 14.0), (0.95, 14.0), (1.02, 16.4), (1.1, 13.1), (1.1, 16.4), (1.1, 9.8)]
    ax.scatter([s[0] for s in steps], [s[1] for s in steps], color=BL, zorder=5, s=30, label="Planned expansion points")
    for k, s in enumerate(steps):
        ax.annotate(f"{k+1}", s, xytext=(3, 4), textcoords="offset points", fontsize=7, color=BL)
    ax.axvline(1.0, color=MU, lw=0.8); ax.text(1.005, 0.8, "M 1.0", fontsize=7, color=MU)
    ax.axvspan(1.1, 1.2, color=AM, alpha=0.12)
    ax.set_xlim(0.3, 1.25); ax.set_ylim(0, 20)
    ax.set_xlabel("Mach number"); ax.set_ylabel("Altitude (kft)")
    ax.set_title("FIG 24.2  Envelope expansion map: Mach vs altitude with dynamic-pressure lines (ISA)", loc="left", fontsize=9, weight="bold")
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    foot(fig, "ISA. 3-5 km = 9.8-16.4 kft. Points 1-10 are the first-pass steps of section 24.8.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig24_2_envelope.png")

def wind_fig():
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    labs = ["No turbulence", "Light", "Moderate"]; v = [88, 100, 40]
    ax.bar(labs, v, color=[TE, BL, CO], width=0.55)
    for i, x in enumerate(v): ax.text(i, x + 2, f"{x}%", ha="center", fontsize=8, family="monospace")
    ax.axhline(71, color=MU, ls="--", lw=0.9); ax.text(2.45, 72, "all-cases 71 %", fontsize=7, color=MU, ha="right")
    ax.set_ylim(0, 112); ax.set_ylabel("Landings inside sink/offset limits (%)")
    ax.set_title("FIG 24.3  Why moderate turbulence is a no-go: six-DOF landing Monte-Carlo", loc="left", fontsize=9, weight="bold")
    foot(fig, "Source: sixdof/HANDOFF.md, F.1 landing MC, N=48 (PR #80 thread). Hand-typed from the handoff prose; rerun on F.2.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig24_3_wind.png")

def risk_fig(risks):
    fig, ax = plt.subplots(figsize=(6.2, 4.6))
    for i in range(1, 6):
        for j in range(1, 6):
            s = i * j
            c = "#E3F4EF" if s <= 5 else "#FCEFD4" if s <= 12 else "#F8DAD3"
            ax.add_patch(Rectangle((i - 0.5, j - 0.5), 1, 1, fc=c, ec="white"))
    cnt = {}
    for r in risks:
        key = (r["L"], r["C"]); k = cnt.get(key, 0); cnt[key] = k + 1
        ax.text(r["L"] - 0.38 + 0.36 * (k % 3), r["C"] - 0.3 + 0.3 * (k // 3), r["id"], fontsize=6.3, family="monospace", color=TX)
    ax.set_xlim(0.5, 5.5); ax.set_ylim(0.5, 5.5); ax.set_xticks(range(1, 6)); ax.set_yticks(range(1, 6)); ax.grid(False)
    ax.set_xlabel("Likelihood (1 rare to 5 expected)"); ax.set_ylabel("Consequence (1 minor to 5 loss of aircraft or injury)")
    ax.set_title("FIG 24.5  Test-campaign risk matrix (IDs in table 24.9)", loc="left", fontsize=9, weight="bold")
    foot(fig, "Scores are team judgement ASSUMED; see section 24.10 for the Monte-Carlo.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig24_5_risk.png")

def mc_figs():
    base, rows = mc.tornado(3000)
    big = mc.run(12000, seed=11)
    fig, axs = plt.subplots(1, 3, figsize=(7.6, 3.0))
    ax = axs[0]; ax.hist(big["flights"], bins=np.arange(10, 70, 2), color=BL); ax.set_xlabel("Flights flown"); ax.set_title("Flights to finish or end", fontsize=8, loc="left")
    ax = axs[1]; ax.hist(big["weeks"], bins=25, color=TE); ax.set_xlabel("Weeks of flying + rebuild"); ax.set_title("Calendar (flight phase)", fontsize=8, loc="left")
    ax = axs[2]
    ps = [mc.run(4000, airframes=a)["p_success"] * 100 for a in (1, 2, 3, 4, 5)]
    ax.bar([1, 2, 3, 4, 5], ps, color=AM)
    for i, v in enumerate(ps): ax.text(i + 1, v + 2, f"{v:.0f}", ha="center", fontsize=7, family="monospace")
    ax.set_ylim(0, 105); ax.set_xlabel("Airframes built"); ax.set_ylabel("P(Boom attempt flown) %"); ax.set_title("Airframe count", fontsize=8, loc="left")
    fig.suptitle("FIG 24.6  Campaign Monte-Carlo (12,000 campaigns; ASSUMED per-flight rates)", x=0.01, ha="left", fontsize=9, weight="bold")
    foot(fig, "Dash success P from analysis/revF2_mc.json (4 km P_boom). Loss and repeat rates are judgement; see tornado FIG 24.7.")
    fig.tight_layout(rect=(0, 0.04, 1, 0.92)); save(fig, "fig24_6_campaign_mc.png")
    # tornado on P(success)
    fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.2), sharey=True)
    order = sorted(rows, key=lambda r: -abs(r["p_hi"] - r["p_lo"]))
    for ax, (lo, hi, ttl, base_v, unit) in zip(axs, [("p_lo", "p_hi", "P(Boom attempt flown)", base["p_success"], 100), ("w_lo", "w_hi", "Median weeks of flight phase", base["weeks_p50"], 1)]):
        for i, r in enumerate(order[::-1]):
            a, b = r[lo] * unit, r[hi] * unit
            ax.barh(i, a - base_v * unit, left=base_v * unit, color=CO, height=0.6)
            ax.barh(i, b - base_v * unit, left=base_v * unit, color=BL, height=0.6)
        ax.axvline(base_v * unit, color=TX, lw=0.8); ax.set_title(ttl, fontsize=8, loc="left"); ax.set_yticks(range(len(order)))
        ax.set_yticklabels([r["label"] for r in order[::-1]], fontsize=6.3)
    fig.suptitle("FIG 24.7  Sensitivity: red = first bound, blue = second bound of each label", x=0.01, ha="left", fontsize=9, weight="bold")
    foot(fig, "3,000 campaigns per bar, common random seed; base: 2 airframes, 0.35 flyable days/week.")
    fig.tight_layout(rect=(0, 0.04, 1, 0.92)); save(fig, "fig24_7_tornado.png")
    return base, rows, big

def sched_fig(big):
    # gate attrition: share of campaigns that reach each stage
    pass

if __name__ == "__main__":
    cum, drybud = stage_fig(); assembly_flow(); massprops_fig(); ladder_fig(); envelope_fig(); wind_fig()
    from data import RISKS
    risk_fig(RISKS)
    base, rows, big = mc_figs()
    res = dict(stage_cum_kg=list(map(float, cum)), dry_budget_kg=float(drybud), total_kg=float(TOTAL), fuel_kg=FUEL,
               p_dash=mc.load_pdash(), mc=dict(p_success=base["p_success"], flights_p50=base["flights_p50"], flights_p80=base["flights_p80"],
               weeks_p50=base["weeks_p50"], weeks_p80=base["weeks_p80"], losses_mean=base["losses_mean"], p_no_loss=base["p_no_loss"],
               big_p_success=big["p_success"], big_flights_p50=float(np.median(big["flights"])), big_flights_p80=float(np.percentile(big["flights"], 80)),
               big_weeks_p50=float(np.median(big["weeks"])), big_weeks_p80=float(np.percentile(big["weeks"], 80)), big_losses=float(big["losses"].mean()), big_noloss=float((big["losses"] == 0).mean())),
               airframes={str(a): mc.run(4000, airframes=a)["p_success"] for a in (1, 2, 3, 4, 5)},
               tornado=rows, stages=[(s[0], s[1], s[2], s[3]) for s in mc.STAGES])
    json.dump(res, open(HERE / "out/results.json", "w"), indent=1)
    print("ok")
