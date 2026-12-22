"""Build figures, workbook, HTML report and chapter.json from mission/out/results.json. python3 mission/report.py"""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sm_table import SMTable
from mission_model import isa
D = json.load(open(os.path.join(HERE, "out", "results.json"))); FIG = os.path.join(HERE, "figs"); os.makedirs(FIG, exist_ok=True)
KG, M2FT, KM2MI, N2LBF = 2.2046226, 3.28084, 0.621371, 0.2248089
BLUE, AMB, TEAL, COR, VIO = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"; INK, MUT, HAIR = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": HAIR, "axes.grid": True, "grid.color": HAIR, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 130, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT, "text.color": INK})
def foot(fig, t): fig.text(0.01, 0.005, t, fontsize=6.5, color=MUT, family="DejaVu Sans Mono")
def lb(k): return k*KG
base = D["baseline"]; L = np.array([[r[1], r[2], r[3], r[4], r[5], r[6]] for r in D["baseline_log"]]); sm = SMTable()
SRC = "Source: mission/mission_model.py (P1000 deck, Rev E drag, massprops dry 23.18 kg). Baseline: 15,000 ft dash... "
# FIG 1 profile
fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.4)); t = L[:, 0]
ax[0].plot(t, L[:, 2]*M2FT/1000, c=BLUE, lw=2); ax[0].set_xlabel("time [s]"); ax[0].set_ylabel("altitude [kft]")
a2 = ax[0].twinx(); a2.plot(t, L[:, 4], c=AMB, lw=1.6); a2.set_ylabel("Mach"); a2.grid(False); a2.spines["right"].set_visible(True)
for p in base["phases"]:
    if p["phase"] in ("climb", "accel", "dash", "decel", "descent"): ax[0].axvline(p["t_start"], c=HAIR, lw=0.8); ax[0].text(p["t_start"]+1, 0.4, p["phase"], fontsize=6.5, rotation=90, color=MUT)
ax[0].set_title("FIG 1.1  Altitude and Mach vs time (baseline 13,100 ft dash)", fontsize=8.5, loc="left")
ax[1].plot(L[:, 1]/1000*KM2MI, L[:, 2]*M2FT/1000, c=BLUE, lw=2); ax[1].set_xlabel("ground distance flown [mi]"); ax[1].set_ylabel("altitude [kft]"); ax[1].set_title("FIG 1.2  Profile (orbit climb distance not drawn)", fontsize=8.5, loc="left")
foot(fig, "Source: mission/mission_model.py baseline, 4 km dash, 45 deg climb cap, 90 s ground idle, M1.1 for 10 s."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(f"{FIG}/fig1_profile.png"); plt.close()
# FIG 2 fuel by phase
ph = [p for p in base["phases"] if p["phase"] != "landing"]; names = ["ground idle/start", "takeoff roll", "climb", "transonic accel", "dash", "decel", "idle descent + pattern"]
fig, ax = plt.subplots(figsize=(8, 3.2)); vals = [lb(p["fuel_kg"]) for p in ph]; cols = [MUT, MUT, BLUE, BLUE, AMB, TEAL, VIO]
b = ax.barh(names[::-1], vals[::-1], color=cols[::-1]); [ax.text(v+0.05, i, "%.2f lb (%.2f kg) | %.0f s" % (v, v/KG, ph[::-1][i]["t_s"]), va="center", fontsize=7.5) for i, v in enumerate(vals[::-1])]
ax.set_xlabel("fuel [lb]"); ax.set_xlim(0, 3.4); ax.set_title("FIG 2.1  Fuel by phase, baseline (total %.2f lb = %.2f kg)" % (lb(base["run"]["burn_kg"]), base["run"]["burn_kg"]), fontsize=8.5, loc="left")
foot(fig, "Source: mission_model.py. Idle = 550 ml/min (JetCat P1000 datasheet), ASSUMED scaling with airflow in flight."); fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f"{FIG}/fig2_fuel_phases.png"); plt.close()
# FIG 3 min fuel
T = [r for r in D["min_fuel_table"] if r["policy"] == "B" and r["floor"] == 0.0]
fig, ax = plt.subplots(figsize=(8, 3.5)); w = 0.26
for i, (tg, c) in enumerate(((45, TEAL), (90, BLUE), (150, COR))):
    v = [lb(max(r["F_mission"], r["F_stab"])) for r in T if r["t_ground"] == tg]; x = np.arange(3)+(i-1)*w
    ax.bar(x, v, w, color=c, label="%d s ground idle" % tg); [ax.text(xx, vv+0.1, "%.1f" % vv, ha="center", fontsize=7) for xx, vv in zip(x, v)]
ax.axhline(lb(3.3), c=INK, ls="--", lw=1); ax.text(-0.45, lb(3.3)-0.5, "3.3 kg (7.3 lb)", fontsize=7, ha="left"); ax.axhline(lb(3.7), c=AMB, ls="--", lw=1); ax.text(-0.45, lb(3.7)+0.15, "3.7 kg (8.2 lb) current", fontsize=7, ha="left", color="#A85F00")
ax.set_xticks(range(3)); ax.set_xticklabels(["13,100 ft (4 km)", "16,400 ft (5 km)", "19,700 ft (6 km)"]); ax.set_ylabel("minimum fuel load [lb]"); ax.set_ylim(0, 12); ax.legend(frameon=False, fontsize=7, ncol=3, loc="upper center")
ax.set_title("FIG 3.1  Minimum fuel load: mission + reserve B (0.10 kg unusable + 60 s idle) or SM >= 0 floor, whichever is larger", fontsize=8, loc="left")
foot(fig, "Source: mission/study.py; M1.1 dash 10 s, takeoff mass = dry 23.18 kg + load; SM from committed cfd_pitch_cal."); fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f"{FIG}/fig3_min_fuel.png"); plt.close()
# FIG 4 stability
fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.4)); Ms = sm.d["Ms"]
for f, c in ((0.8, COR), (1.6, AMB), (2.4, TEAL), (3.2, BLUE)): ax[0].plot(Ms[3:], [sm.sm(f, M) for M in Ms[3:]], c=c, lw=1.8, label="%.1f kg (%.1f lb) on board" % (f, lb(f)))
ax[0].axhline(0, c=INK, lw=0.8); ax[0].set_xlabel("Mach"); ax[0].set_ylabel("static margin [% MAC]"); ax[0].legend(frameon=False, fontsize=6.5); ax[0].set_title("FIG 4.1  SM vs Mach and fuel (model, 13,100 ft)", fontsize=8.5, loc="left")
st = D["stab_vs_cal"]; x = [r["offset_pts"] for r in st]; y = [lb(r["F_stab"]) for r in st]; ax[1].plot(x, y, "o-", c=BLUE, lw=2); ax[1].axhline(lb(D["baseline"]["run"]["burn_at_dash"]+0), c=AMB, ls="--", lw=1)
ax[1].set_xlabel("calibration offset on SM [points]"); ax[1].set_ylabel("fuel load for SM >= 0 [lb]"); ax[1].set_title("FIG 4.2  Stability floor vs pitch-calibration offset", fontsize=8.5, loc="left")
foot(fig, "Source: mission/sm_table.py (reve.RevE.pitch). Offset 0 = committed calibration; 1.0 kg = scan lower bound."); fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f"{FIG}/fig4_stability.png"); plt.close()
# FIG 5 tornado at 5 km
S = [r for r in D["sensitivity"] if r["h"] == 5000.0]; ref = [r for r in S if r["param"] == "thrust x" and r["value"] == 1.0][0]; ref_F = max(ref["F_mission"], ref["F_stab"])
fig, ax = plt.subplots(figsize=(8, 3.8)); rows = []
for p in ("thrust x", "drag x", "gamma_max", "M_dash", "t_dash", "descent idle", "idle fuel x", "dry mass kg"):
    vs = [(r["value"], (r["F_min"] if r["ok"] else np.nan)) for r in S if r["param"] == p]
    vv = [v for v in vs if v[1] == v[1]]; lo = min(v[1] for v in vv)-ref_F; hi = max(v[1] for v in vv)-ref_F; fail = [v[0] for v in vs if v[1] != v[1]]
    rows.append((p, lo, hi, fail, "%s..%s" % (min(v[0] for v in vs), max(v[0] for v in vs))))
rows.sort(key=lambda r: r[2]-r[1])
for i, (p, lo, hi, fail, rng) in enumerate(rows): ax.barh(i, lb(hi)-lb(lo), left=lb(lo), color=BLUE); ax.text(lb(hi)+0.05, i, "%s%s" % (rng, ("  cannot reach M1.1 at %s" % fail) if fail else ""), va="center", fontsize=6.5)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows]); ax.axvline(0, c=INK, lw=0.8); ax.set_xlabel("change in minimum fuel load vs 16,400 ft baseline [lb]"); ax.set_xlim(-1.5, 3.5)
ax.set_title("FIG 5.1  Sensitivity of minimum fuel (baseline %.2f lb = %.2f kg)" % (lb(ref_F), ref_F), fontsize=8.5, loc="left")
foot(fig, "Source: mission/study.py sensitivity table. Thrust < 0.95x or drag > 1.1x: no transonic acceleration to M1.1 at 5 km."); fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f"{FIG}/fig5_sensitivity.png"); plt.close()
# FIG 6 MC
fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.4)); mcs = {}
for h, c in (("4000", BLUE), ("5000", TEAL)):
    rows = D["mc"][h]; n = len(rows); ok = [r for r in rows if r["ok"]]; req = np.sort([max(r["F_B"], r["F_0"]) for r in ok]); mcs[h] = dict(n=n, reach=len(ok)/n, req=req)
    Fg = np.linspace(3, 7, 80); ax[0].plot(Fg*KG, [(req <= F).sum()/n for F in Fg], c=c, lw=2, label="%s ft dash" % ("13,100" if h == "4000" else "16,400"))
ax[0].set_xlabel("fuel load [lb]"); ax[0].set_ylabel("P(dash to M1.1 completes with reserve, SM >= 0)"); ax[0].legend(frameon=False, fontsize=7); ax[0].set_ylim(0, 1); ax[0].set_title("FIG 6.1  Success probability vs fuel load", fontsize=8.5, loc="left")
for h, c in (("4000", BLUE), ("5000", TEAL)):
    rows = D["mc"][h]; kt = np.array([r["kt"] for r in rows]); kd = np.array([r["kd"] for r in rows]); okm = np.array([r["ok"] for r in rows])
    ax[1].scatter(kt[okm], kd[okm], s=6, c=c, alpha=0.6); ax[1].scatter(kt[~okm], kd[~okm], s=8, c=COR, marker="x", alpha=0.7)
ax[1].set_xlabel("thrust multiplier"); ax[1].set_ylabel("drag multiplier"); ax[1].set_title("FIG 6.2  Cannot reach M1.1 (x) vs can (dots)", fontsize=8.5, loc="left")
foot(fig, "Source: mission/study.py MC, N=250 per altitude: thrust N(1,0.06), drag lognormal 12 %, mass N(1,0.02), idle fuel lognormal 15 %, ground idle U(45,150) s."); fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f"{FIG}/fig6_montecarlo.png"); plt.close()
# summary numbers
run = base["run"]; MC = {h: dict(reach=mcs[h]["reach"], p50=float(np.percentile(mcs[h]["req"], 50)), p80=float(np.percentile(mcs[h]["req"], 80)), p95=float(np.percentile(mcs[h]["req"], 95)),
     P_37=float((mcs[h]["req"] <= 3.7).sum()/mcs[h]["n"]), P_42=float((mcs[h]["req"] <= 4.2).sum()/mcs[h]["n"]), P_47=float((mcs[h]["req"] <= 4.7).sum()/mcs[h]["n"]), P_57=float((mcs[h]["req"] <= 5.7).sum()/mcs[h]["n"])) for h in mcs}
R = dict(MC=MC, run=run); json.dump(R, open(os.path.join(HERE, "out", "summary.json"), "w"), indent=1, default=float); print(json.dumps(MC, indent=1))
