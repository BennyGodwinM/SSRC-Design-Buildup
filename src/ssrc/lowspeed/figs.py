import os, json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ..design import ROOT
D = os.path.join(ROOT, "lowspeed", "figs"); os.makedirs(D, exist_ok=True)
BG, FG, ACC, ACC2 = "#0b0d10", "#e6e8eb", "#4c8dff", "#f2a65a"
plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG, "axes.edgecolor": "#555", "axes.labelcolor": FG, "xtick.color": FG, "ytick.color": FG, "text.color": FG, "axes.grid": True, "grid.color": "#2a2f36", "font.size": 10})
R = json.load(open(os.path.join(ROOT, "analysis", "lowspeed", "lowspeed_results.json"))); P = json.load(open(os.path.join(ROOT, "analysis", "lowspeed", "lowspeed_perf.json")))
st = R["states"]["landing_15pct"]
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
for env, col in (("air", ACC), ("ige", ACC2)):
    r = [x for x in st["trim"] if x["env"] == env and x["alpha"] <= 18]; ax[0].plot([x["alpha"] for x in r], [x["CL_potential"] for x in r], "o-", c=col, label={"air": "free air", "ige": "ground effect h = 0.82 ft (0.25 m)"}[env])
    ax[1].plot([x["alpha"] for x in r], [x["dc_deg"] for x in r], "o-", c=col, label=env)
ax[0].set_xlabel("alpha (deg)"); ax[0].set_ylabel("trimmed CL (VLM, canard + wing)"); ax[0].legend(); ax[1].set_xlabel("alpha (deg)"); ax[1].set_ylabel("canard incidence to trim (deg)"); ax[1].legend()
fig.suptitle("Rev E, landing state (15 % fuel): VLM trim (valid alpha <= 18 deg)"); fig.tight_layout(); fig.savefig(os.path.join(D, "trim_vlm.png"), dpi=140)
fig, ax = plt.subplots(figsize=(6, 4))
for nm, col in (("takeoff_full", ACC), ("landing_15pct", ACC2)):
    pc = P[nm]["air"]; ax.plot(pc["alpha"], pc["CL"], c=col, label=nm)
ax.axvline(12, c="#888", ls="--"); ax.text(12.5, 0.1, "scrape limit 12 deg (ASSUMED)", rotation=90, color="#aaa"); ax.axvline(35, c="#c66", ls="--"); ax.text(33.5, 0.1, "vortex breakdown ~35 deg", rotation=90, color="#c88")
ax.set_xlabel("alpha (deg)"); ax.set_ylabel("trimmed CL incl. Polhamus vortex lift"); ax.legend(); fig.tight_layout(); fig.savefig(os.path.join(D, "cl_alpha.png"), dpi=140)
fig, ax = plt.subplots(figsize=(6, 4)); sens = P["sens"]
for c, col in ((0.0, ACC), (0.8, ACC2)):
    xs = [12, 15, 20]; ys = [sens[f"alim{a}.0_chute{c}"]["landing_15pct"]["landing_roll_brake_m"]*3.2808 for a in xs]; ax.plot(xs, ys, "o-", c=col, label=f"chute CdS {c} m2 ({c*10.764:.1f} ft2)")
ax.set_xlabel("max landing attitude (deg)"); ax.set_ylabel("landing roll (ft)"); ax.legend(); fig.tight_layout(); fig.savefig(os.path.join(D, "landing_roll.png"), dpi=140)
dv = json.load(open(os.path.join(ROOT, "analysis", "lowspeed", "dust_vs_vlm.json"))); z = [x for x in dv if x["dc"] == 0]
fig, ax = plt.subplots(1, 2, figsize=(10, 4)); al = [x["alpha"] for x in z]
ax[0].plot(al, [x["vlm_CL"] for x in z], "o-", c=ACC, label="VLM (flat wake)"); ax[0].plot(al, [x["dust_CL"] for x in z], "s-", c=ACC2, label="DUST 0.7 (free wake, vortex lattice)"); ax[0].set_xlabel("alpha (deg)"); ax[0].set_ylabel("CL, wing + canard (no body)"); ax[0].legend()
ax[1].plot(al, [x["vlm_Cm"] for x in z], "o-", c=ACC, label="VLM"); ax[1].plot(al, [x["dust_My_coef"] for x in z], "s-", c=ACC2, label="DUST"); ax[1].set_xlabel("alpha (deg)"); ax[1].set_ylabel("Cm about landing CG (no body)"); ax[1].legend()
fig.suptitle("Rev E, V = 99 kt (51 m/s), 15 % fuel CG: DUST vs VLM"); fig.tight_layout(); fig.savefig(os.path.join(D, "dust_vs_vlm.png"), dpi=140)
