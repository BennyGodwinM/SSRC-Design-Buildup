"""Rev G study: operability table, independent lapse check, tornado, cost/schedule for the best route, figures.  python3 customengine/run_revg.py -> out/revg_study.json"""
import json, math, os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "propulsion", "customengine"): sys.path.insert(0, os.path.join(ROOT, p))
import revg
from revg import evaluate, CAND, P, HS
from ssrc.engine import Engine
from ssrc.atmos import isa
from p1000_deck import P1000, duct_revE
LB = 2.20462; BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"; INK, MUT, HAIR = "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": HAIR, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT, "axes.grid": True, "grid.color": HAIR, "grid.linewidth": .6, "axes.axisbelow": True, "figure.dpi": 140, "axes.spines.top": False, "axes.spines.right": False, "text.color": INK})
O = {}
# ---- independent lapse check: deck vs generic cycle (src/ssrc/engine.py) vs density^0.7, relative to 4 km ----
gen = Engine("x", 1100, 1.65e-3*1100, 12.5, .234, .55, 0.14, pr0=4.0); hs = (4000, 6000, 7000, 8000, 9000, 10000)
F4g = gen.perf(1.1, 4000, install=1.0)[0]; F4d = float(np.nanmedian(P["Fd_1.1_4000"])); rho4 = float(isa(4000)[2])
lap = []
for h in hs:
    key = f"1.1_{h}"; lap.append(dict(h=h, deck=float(np.nanmedian(P["Fd_"+key]))/F4d, deck_re=float(np.nanmedian(P["Fd_"+key]))*revg.re_ratio(key)/F4d, generic=gen.perf(1.1, h, install=1.0)[0]/F4g, rho07=(float(isa(h)[2])/rho4)**0.7, rho10=(float(isa(h)[2])/rho4)**1.0, drag_chain=revg.DA["D"][key]/revg.DA["D"]["1.1_4000"], p_ratio=float(isa(h)[1])/float(isa(4000)[1]), RNI=float(np.nanmedian(P["rni_"+key]))))
O["lapse"] = lap
for l in lap: print("lapse h %5d deck %.3f deck+Re %.3f generic cycle %.3f rho^0.7 %.3f | drag chain %.3f p-ratio %.3f RNI %.2f" % (l["h"], l["deck"], l["deck_re"], l["generic"], l["rho07"], l["drag_chain"], l["p_ratio"], l["RNI"]))
# ---- operability: combustor loading, working line, Reynolds, relight ----
e0 = P1000(duct=duct_revE); st0 = e0._state(e0.T4_static, 0, 0, 1.0); p3_0 = st0["pt2"]*st0["PR"]; T3_0 = st0["Tt3"]; md0 = st0["md"]
def loading(md, p3, T3): return md/((p3/101325.0)**1.75*math.exp(T3/300.0))
th0 = loading(md0, p3_0, T3_0); thv = None; ops = []
for key in ("0.9_10000", "1.1_4000", "1.1_7000", "1.1_8000", "1.1_9000", "1.1_10000", "1.02_9000"):
    g = lambda n: float(np.nanmedian(P[f"{n}_{key}"])); th = loading(g("md"), g("p3"), g("T3"))
    ops.append(dict(cond=key, p3_kPa=g("p3")/1e3, T3=g("T3"), T4=g("T4"), Tt2=g("Tt2"), T4_over_Tt2=g("T4")/g("Tt2"), PR=g("PR"), n=g("n"), Nc=g("Nc"), RNI=g("rni"), egt_limited=float(np.nanmean(P[f"lim_{key}"])), loading_vs_SL_static=th/th0, f_over_stoich=None, pt2_kPa=None))
    ops[-1]["fuel_air"] = g("mf")/g("md")
vend = [o for o in ops if o["cond"] == "0.9_10000"][0]["loading_vs_SL_static"]
for o in ops: o["loading_vs_vendor_envelope"] = o["loading_vs_SL_static"]/vend
O["ops"] = ops; O["ops_SL"] = dict(p3_kPa=p3_0/1e3, T3=T3_0, T4=float(e0.T4_static), T4_over_Tt2=float(e0.T4_static/st0["Tt2"]))
print("SL static p3 %.0f kPa T3 %.0f K T4/Tt2 %.2f" % (p3_0/1e3, T3_0, e0.T4_static/st0["Tt2"]))
for o in ops: print("%-10s p3 %4.0f kPa T4/Tt2 %.2f n %.3f Nc %.3f RNI %.2f EGTlim %.2f loading vs SL %.2f vs vendor M0.9/10km %.2f f %.4f" % (o["cond"], o["p3_kPa"], o["T4_over_Tt2"], o["n"], o["Nc"], o["RNI"], o["egt_limited"], o["loading_vs_SL_static"], o["loading_vs_vendor_envelope"], o["fuel_air"]))
# ---- candidate table ----
res = [evaluate(c) for c in CAND]; O["cands"] = res
BEST = next(c for c in CAND if c["id"] == "G6_2000_4"); b = evaluate(BEST)
# ---- tornado on best route ----
TOR = [("Reynolds-index loss: none / full extrapolation", dict(re_weight=0.0), dict(re_weight=1.0)), ("Reheat thrust gain x0.7 / x1.2", dict(rh_scale=0.7), dict(rh_scale=1.2)), ("Rating gain realised 50 % / 100 %", dict(rating_scale=0.5), dict(rating_scale=1.0)),
       ("Rating thrust slope k 2.0 / 4.5", dict(k_slope=(2.0, 2.0, 2.0)), dict(k_slope=(4.5, 4.5, 4.5))), ("Installed thrust x0.93 / x1.07", dict(thrust_scale=0.93), dict(thrust_scale=1.07)), ("Drag x1.10 / x0.90", dict(drag_scale=1.10), dict(drag_scale=0.90)),
       ("Drag sigma 0.10 / 0.03", dict(drag_sigma=0.10), dict(drag_sigma=0.03)), ("Dash duration 40 s / 12 s", dict(td=40.0), dict(td=12.0)), ("Engine-group mass x1.15 / x0.90", dict(mass_scale=1.15), dict(mass_scale=0.90)),
       ("Cruise fuel 3.14 -> 3.8 / 2.8 kg", dict(cruise_kg=3.8), dict(cruise_kg=2.8)), ("Mass spiral 1.25 / 1.05", dict(spiral=1.25), dict(spiral=1.05))]
tor = []
for nm, lo, hi in TOR:
    a = evaluate(BEST, Q=lo); c_ = evaluate(BEST, Q=hi); tor.append(dict(name=nm, m_lo=a["mtow"]-b["mtow"], m_hi=c_["mtow"]-b["mtow"], p_lo=a["p"]["1.1_9000"]-b["p"]["1.1_9000"], p_hi=c_["p"]["1.1_9000"]-b["p"]["1.1_9000"]))
tor.sort(key=lambda t: -(abs(t["p_lo"])+abs(t["p_hi"])+abs(t["m_lo"])*0.2+abs(t["m_hi"])*0.2)); O["tornado"] = tor
for t in tor: print("  %-48s dM %+.2f/%+.2f dP9 %+.2f/%+.2f" % (t["name"], t["m_lo"], t["m_hi"], t["p_lo"], t["p_hi"]))
# ---- cost / schedule (same WBS as run_study) ----
rng = np.random.default_rng(31); NS = 5000; PROD = 3*20*0.75
def T(lo, m, hi): return rng.triangular(lo, m, hi, NS)
WBS = {"reheat": ((500, 850, 1500), (14e3, 24e3, 45e3)), "rating_ctrl": ((350, 700, 1400), (6e3, 12e3, 25e3)), "alt_test": ((250, 450, 900), (10e3, 20e3, 40e3)), "engine_buy": ((40, 60, 100), (7e3, 12e3, 20e3)), "lite": ((100, 200, 450), (2e3, 5e3, 9e3)),
       "relight_glide": ((120, 250, 500), (1e3, 3e3, 8e3)), "containment": ((150, 300, 600), (4e3, 9e3, 18e3)), "custom_core": ((5600, 9000, 16000), (1.2e5, 2.2e5, 4.0e5))}
PLAN = {"P550 + dash reheat (no rating)": ["reheat", "alt_test", "engine_buy", "relight_glide"], "P550 + dash reheat + 2-4 % rating": ["reheat", "rating_ctrl", "containment", "alt_test", "engine_buy", "relight_glide"],
        "Nike or 2xTJ40 + 1400 K reheat": ["reheat", "alt_test", "engine_buy", "relight_glide"], "P1000 stock + lite": ["lite", "engine_buy", "relight_glide"], "Custom 0.85 core + rating": ["custom_core", "rating_ctrl", "containment", "alt_test", "relight_glide"]}
cost = {}
for k, ts in PLAN.items():
    h = sum(T(*WBS[t][0]) for t in ts); u = sum(T(*WBS[t][1]) for t in ts); rw = rng.lognormal(0, 0.25, NS); h = h*rw; u = u*rw**0.8; lead = 6 if "Custom" not in k else 10; mo = (h/PROD+lead)/4.345
    cost[k] = dict(hours=[float(np.percentile(h, q)) for q in (10, 50, 90)], usd=[float(np.percentile(u, q)) for q in (10, 50, 90)], months=[float(np.percentile(mo, q)) for q in (10, 50, 90)])
    print("%-36s h %6.0f  $ %7.0f  months P50 %.1f P90 %.1f" % (k, cost[k]["hours"][1], cost[k]["usd"][1], cost[k]["months"][1], cost[k]["months"][2]))
O["cost"] = cost; O["best"] = b
json.dump(O, open(os.path.join(HERE, "out", "revg_study.json"), "w"), indent=1, default=float)
# ---- figures ----
R = {r["id"]: r for r in res}
fig, ax = plt.subplots(figsize=(8.6, 5.2))
for r in res:
    i = r["id"]; x = r["mtow"]*LB; y = r["p"]["1.1_9000"]*100
    col = AM if i in ("G6_2000_4",) else (BL if i.startswith("G6") else (VI if i.startswith("C") else (TE if i in ("G4r1400", "G3r1400", "G3b") else MUT)))
    ax.scatter(x, y, s=60, color=col, zorder=3)
    if i in ("G0", "G1", "G3", "G3b", "G3r1400", "G4", "G4r1400", "G5", "G6_2000_0", "G6_2000_2", "G6_2000_4", "G6_1800_4", "G10", "C85r", "C80r", "G7"): ax.annotate(i.replace("G6_", "P550+RH "), (x, y), xytext=(4, 4), textcoords="offset points", fontsize=7)
ax.axvline(25*LB, color=CO, ls="--", lw=1.2); ax.axhline(80, color=TE, ls="--", lw=1.2); ax.set_xlabel("Rev G nominal MTOW, lb"); ax.set_ylabel("P(T/D >= 1) at Mach 1.1, 29,500 ft (9 km), %"); ax.set_xlim(40, 68); ax.set_ylim(-3, 105)
ax.set_title("FIG R1.1  Rev G engine map: dash at 9 km, tank 4.1 kg class, engine-off glide", loc="left", fontsize=9); fig.text(0.01, 0.005, "Baseline MTOW distribution from PR #91 (P1000, all levers, P50 25.78 kg). Gold = P550 + 2000 K dash reheat with 2-4 % rating; blue = other P550 reheat; violet = custom cores.", fontsize=6.5, color=MUT)
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(HERE, "figs", "figR1_map.png")); plt.close(fig)
fig, axs = plt.subplots(1, 2, figsize=(9.4, 4.0)); x = [l["h"]/1000 for l in lap]
for k, col, lab in (("deck", BL, "PR #82 deck"), ("deck_re", AM, "deck + Reynolds index"), ("generic", TE, "generic cycle (src/ssrc/engine.py)"), ("rho07", MUT, "density^0.7")): axs[0].plot(x, [l[k] for l in lap], marker="o", color=col, label=lab, lw=2)
axs[0].set_xlabel("altitude, km"); axs[0].set_ylabel("thrust at M1.1 relative to 4 km"); axs[0].legend(frameon=False, fontsize=7); axs[0].set_title("FIG R2.1  Thrust lapse, three methods", loc="left", fontsize=9)
axs[1].plot(x, [l["drag_chain"] for l in lap], marker="o", color=CO, lw=2, label="drag (Rev F.2 chain)"); axs[1].plot(x, [l["p_ratio"] for l in lap], marker="o", color=MUT, lw=2, label="static pressure ratio"); axs[1].plot(x, [l["deck"] for l in lap], marker="o", color=BL, lw=2, label="thrust, deck")
axs[1].set_xlabel("altitude, km"); axs[1].legend(frameon=False, fontsize=7); axs[1].set_title("FIG R2.2  Drag falls faster than thrust", loc="left", fontsize=9)
fig.text(0.01, 0.005, "Second method = independent generic cycle, same Mach and altitude, no deck calibration shared. Reynolds exponent 0.4 beyond 8 km is ASSUMED extrapolation.", fontsize=6.5, color=MUT); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(os.path.join(HERE, "figs", "figR2_lapse.png")); plt.close(fig)
fig, axs = plt.subplots(1, 2, figsize=(10, 4.2)); Tt = tor[::-1]; y = np.arange(len(Tt))
axs[0].barh(y, [t["p_lo"]*100 for t in Tt], color=BL); axs[0].barh(y, [t["p_hi"]*100 for t in Tt], color=AM); axs[0].set_yticks(y); axs[0].set_yticklabels([t["name"] for t in Tt], fontsize=7); axs[0].set_xlabel("change in P(dash, 9 km), points (blue = first value)")
axs[1].barh(y, [t["m_lo"]*LB for t in Tt], color=BL); axs[1].barh(y, [t["m_hi"]*LB for t in Tt], color=AM); axs[1].set_yticks([]); axs[1].set_xlabel("change in MTOW, lb")
axs[0].set_title("FIG R3.1  Best route: dash probability sensitivity", loc="left", fontsize=9); axs[1].set_title("FIG R3.2  mass sensitivity", loc="left", fontsize=9); fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "figR3_tornado.png")); plt.close(fig)
fig, axs = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
for ax, h in zip(axs, (8000, 9000, 10000)):
    Z = np.array([[R[f"G6_{T_}_{int(o*100)}"]["p"][f"1.1_{h}"]*100 for o in (0.0, 0.02, 0.04)] for T_ in (1550, 1800, 2000)])
    im = ax.imshow(Z, cmap="Blues", vmin=0, vmax=100, aspect="auto"); ax.set_xticks(range(3)); ax.set_xticklabels(["0", "2 %", "4 %"]); ax.set_yticks(range(3)); ax.set_yticklabels(["1550 K", "1800 K", "2000 K"]); ax.set_xlabel("dash rating"); ax.set_title(f"{h//1000} km", fontsize=9, loc="left"); ax.grid(False)
    for i in range(3):
        for j in range(3): ax.text(j, i, f"{Z[i,j]:.0f}", ha="center", va="center", fontsize=9, color=INK if Z[i, j] < 60 else "white")
axs[0].set_ylabel("reheat Tt7"); fig.suptitle("FIG R4.1  JetCat P550 dash probability (%) vs reheat temperature and rating", x=0.01, ha="left", fontsize=9); fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "figR4_p550.png")); plt.close(fig)
print("done")
