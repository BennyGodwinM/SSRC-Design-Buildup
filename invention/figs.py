"""Figures for the Rev G report (benny-brand light palette, hairline grid, filled bars). Run: python3 invention/figs.py"""
import os, json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = os.path.join(ROOT, "invention", "out"); F = os.path.join(ROOT, "invention", "figs")
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"; TX, MU, GR = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GR, "axes.labelcolor": MU, "xtick.color": MU, "ytick.color": MU, "text.color": TX, "axes.grid": True, "grid.color": GR, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9, "legend.frameon": False})
def save(fig, n, note):
    fig.text(0.0, -0.06, note, fontsize=6.5, color=MU, ha="left", va="top", wrap=True); fig.savefig(os.path.join(F, n), dpi=160, bbox_inches="tight"); plt.close(fig)
d = json.load(open(os.path.join(O, "dash_alt.json"))); g = json.load(open(os.path.join(O, "rev_g.json"))); v = json.load(open(os.path.join(O, "validate.json"))); ea = json.load(open(os.path.join(O, "engine_alt.json"))); es = json.load(open(os.path.join(O, "engine_spec.json")))
# FIG1
fig, ax = plt.subplots(figsize=(6.4, 3.4)); HS = d["HS"]
for M, c in zip((1.02, 1.05, 1.1, 1.2), (TE, VI, BL, AM)): ax.plot([h/1000*3.281 for h in HS], [d["P"][f"{M}_{h}"] for h in HS], "-o", color=c, label=f"M {M}", lw=2, ms=4)
ax.set_xlabel("dash altitude, kft MSL (km: 3 to 10)"); ax.set_ylabel("P(T/D >= 1)"); ax.set_ylim(0, 1.03); ax.legend(loc="lower right", ncol=2)
for h in (4000, 8000): ax.axvline(h/1000*3.281, color=GR, lw=0.8)
save(fig, "fig1_pdash.png", "Source: P1000 deck x 400-sample wide-prior MC (propulsion/weight/engine_uncertainty), Rev F.2 chain drag x N(1,0.06). 4 km M1.1: 34 % (engine_survey: 35 %).")
# FIG2 lapse
fig, ax = plt.subplots(figsize=(5.4, 3.0)); lab = ["4->6 km", "4->8 km", "4->10 km"]; deck = [.878, .753, .622]; t7 = [.859, .733, .619]; t8 = [.841, .701, .578]; x = np.arange(3)
ax.bar(x-0.27, deck, 0.27, color=BL, label="P1000 deck (median)"); ax.bar(x, t7, 0.27, color=TE, label="textbook lapse rho^0.7"); ax.bar(x+0.27, t8, 0.27, color=AM, label="rho^0.8")
ax.set_xticks(x); ax.set_xticklabels(lab); ax.set_ylabel("thrust ratio F(h)/F(4 km), M1.1"); ax.set_ylim(0.4, 1.0); ax.legend(loc="upper right")
save(fig, "fig2_lapse.png", "Deck sits 2-3 % above rho^0.7 and between rho^0.7 and rho^0.8 limits; chain drag ratio equals the static-pressure ratio within 0.5 %.")
# FIG3 fuel ladder
fig, ax = plt.subplots(figsize=(6.4, 3.2)); F2 = 5.2; names = ["F.2 tank", "+8 km climb", "ground idle\n90->40 s", "reserve\n60->30 s", "engine off\nin glide", "load\nmargin", "Rev G tank"]
fu = g["fuel"]; sg = fu["save_A"]; vals = None
tank = fu["A"]["mean"]; cur = F2; xs = []; 
steps = [("F.2 tank", F2, "t"), ("8 km\nclimb", fu["alt_only"]["mean"]-F2, "d"), ("ground idle\n90->40 s", -(fu["alt_only"]["mean"]-fu["ground"]["mean"]-0.22), "d"), ("reserve\n60->30 s", -0.22, "d"), ("engine off,\nrelight 2 km", -sg, "d"), ("Rev G tank\n(policy A)", tank, "t"), ("dead-stick\n(policy B)", fu["B"]["mean"], "t")]
cur = 0
for i, (n_, val, k) in enumerate(steps):
    if k == "t": ax.bar(i, val, color=BL); ax.text(i, val+0.05, f"{val:.2f}", ha="center", fontsize=8); cur = val
    else: ax.bar(i, val, bottom=cur, color=(CO if val > 0 else TE)); ax.text(i, max(cur, cur+val)+0.05, f"{val:+.2f}", ha="center", fontsize=8); cur += val
ax.set_xticks(range(len(steps))); ax.set_xticklabels([s[0] for s in steps], fontsize=7.5); ax.set_ylabel("fuel tank, kg"); ax.set_ylim(3.0, 6.0)
save(fig, "fig3_fuel.png", "Mission-model burn, six-DOF need 5.0-5.4 kg (PR #80), idle flow 5.8-7.3 g/s (550 mL/min at SL), return idle 170-230 s, idle from relight to stop h/17.5 + 10-25 s. Means shown; policy A P10-P90 4.2-4.7 kg, policy B 3.4-4.0 kg.")
# FIG4 glide
fig, ax = plt.subplots(figsize=(5.6, 3.1)); hs = ["4000", "7000", "9000"]; xs = np.arange(3)
for k, (tag, c) in enumerate((("clean", BL), ("windmill0.4", AM), ("windmill0.8", CO))): ax.bar(xs+(k-1)*0.27, [v["V2_glide"][h][tag]["range_km_to_1km"] for h in hs], 0.27, color=c, label=tag)
for x_, need in zip(xs, (12.9, 15.5, 18.1)): ax.hlines(need, x_-0.42, x_+0.42, colors=TX, linestyles="--", lw=1.2)
ax.set_xticks(xs); ax.set_xticklabels(["4 km", "7 km", "9 km"]); ax.set_ylabel("still-air glide range to 1 km, km"); ax.legend(loc="upper left"); ax.text(1.0, 36, "dashed = outbound track flown (mission model)", fontsize=7, color=MU)
save(fig, "fig4_glide.png", "Rev F.2 aero polar at 23 kg, best-glide Mach per altitude; windmill drag area = k x 0.0077 m2 (inlet capture), k ASSUMED 0.2-0.8. A 15 m/s headwind removes about 15 %.")
# FIG5 MTOW cdf
fig, ax = plt.subplots(figsize=(6.2, 3.3)); mb = np.sort(np.load(os.path.join(O, "mtow_base.npy")).astype(float)); mg = np.sort(np.load(os.path.join(O, "mtow_G.npy")).astype(float)); mgb = np.sort(np.load(os.path.join(O, "mtow_GB.npy")).astype(float)); y = np.linspace(0, 1, len(mg))
ax.plot(mb, y, color=MU, lw=2, label="F.2 baseline"); ax.plot(mg, y, color=BL, lw=2.2, label="Rev G relight (policy A), P1000"); ax.plot(mgb, y, color=VI, lw=2.2, label="Rev G dead-stick (policy B), P1000")
for dm, c in ((1.0, AM), (2.0, TE)): ax.plot(np.sort(mgb-1.07*dm), y, color=c, lw=1.8, label=f"dead-stick, engine group -{dm:.0f} kg")
ax.axvline(25.0, color=CO, lw=1.2); ax.text(25.03, 0.03, "25.0 kg (55.1 lb)", color=CO, fontsize=8); ax.set_xlabel("MTOW as built, kg"); ax.set_ylabel("cumulative probability"); ax.legend(loc="lower right"); ax.set_xlim(22.5, 29.5)
save(fig, "fig5_cdf.png", "40,000-sample Monte-Carlo. Growth draw triangular(-0.35,0.15,1.5) kg (project MC P50 27.8/P80 28.4), spiral 1.04-1.12, lever probabilities in Table 6.1 (ASSUMED). Policy B = engine never relit.")
# FIG6 levers
fig, ax = plt.subplots(figsize=(6.2, 3.4)); lv = sorted(g["levers"], key=lambda r: r["E_kg"]); ax.barh([l["id"]+(" (tracker)" if l["src"]=="tracker" else "") for l in lv], [-l["E_kg"] for l in lv], color=[TE if l["E_kg"]<0 else CO for l in lv])
ax.set_xlabel("expected saving, kg (probability-weighted, spiral applied)"); ax.invert_yaxis()
save(fig, "fig6_levers.png", "Fuel-side levers (engine off 0.6 kg relit / 1.2 kg dead-stick, ground idle, reserve, tank hardware 0.09) are not shown. hal is a mandatory addition.")
# FIG7 engine spec
fig, ax = plt.subplots(figsize=(6.0, 3.3)); r = [x for x in es["rows"] if x["M"] == 1.1]; hk = [x["h"]/1000 for x in r]
for k, c in (("F_P50", AM), ("F_P80", BL), ("F_P90", VI)): ax.plot(hk, [x[k] for x in r], "-o", color=c, ms=4, lw=2, label=k.replace("F_P", "P(dash) = ")+" %")
ax.axhline(1100, color=MU, lw=1, ls="--"); ax.text(4.05, 1115, "P1000 1,100 N (11 kg)", fontsize=7, color=MU); ax2 = ax.twinx(); ax2.set_ylim(np.array(ax.get_ylim())/100.0); ax2.set_ylabel("bare engine mass at 100 N/kg, kg", color=MU); ax2.grid(False)
ax.set_xlabel("dash altitude, km"); ax.set_ylabel("static thrust needed, N (P1000 scaling), M1.1"); ax.legend(loc="upper right")
save(fig, "fig7_enginespec.png", "Required thrust = 1100 N x k, k from the wide-prior MC. MTOW<=25.0 kg at P50/P80/P90 needs bare engine <= %.1f / %.1f / %.1f kg." % (es["engine_mass_max_P50"], es["engine_mass_max_P80"], es["engine_mass_max_P90"]))
dm = json.load(open(os.path.join(O, "dash_mach.json")))
fig, ax = plt.subplots(figsize=(6.2, 3.3)); Hk = [4000, 5000, 6000, 7000, 8000, 9000]
for k, M, c, ls in (("k1.0", 1.1, BL, "-"), ("k1.0", 1.05, VI, "-"), ("k1.12", 1.1, AM, "--"), ("k1.12", 1.05, TE, "--")): ax.plot([h/1000 for h in Hk], [dm[k][f"{M}_{h}"]["P"] for h in Hk], ls, marker="o", ms=4, color=c, lw=2, label=("P1000" if k == "k1.0" else "P1000 uprate x1.12")+f", M{M}")
ax.axvline(6.0, color=MU, lw=0.8); ax.text(4.05, 0.12, "vertical line: 6,000 m relight limit", fontsize=7, color=MU); ax.set_xlabel("dash altitude, km"); ax.set_ylabel("P(T/D >= 1)"); ax.legend(loc="center right", fontsize=7); ax.set_ylim(0, 1.03)
save(fig, "fig8_mach_uprate.png", "Uprate factor 1.12 is inferred from PR #92 (34 -> 78 % at 4 km); not measured. Wide thrust prior, chain drag x N(1,0.06).")
fig, ax = plt.subplots(figsize=(5.4, 3.0)); rv = g["fuel"]["relight_vs_altitude"]; ks = list(rv); ax.bar([f"{int(k)/1000:g} km" for k in ks], [rv[k] for k in ks], color=BL); ax.set_ylabel("engine-off saving, kg"); ax.set_xlabel("relight altitude (AGL)")
save(fig, "fig9_relight.png", "Idle descent at 17.5 m/s (the six-DOF's 4 km in 230 s) plus 17.5 s landing roll; baseline return idle 170-230 s; idle flow 5.8-7.3 g/s. Relight at 3 km or above saves nothing.")
print("figs ok")
