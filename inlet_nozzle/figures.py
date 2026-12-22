import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = lambda n: json.load(open(os.path.join(H, "results", n)))
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"; MUT = "#5B6068"; BOR = "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": BOR, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT, "axes.grid": True, "grid.color": BOR, "grid.linewidth": 0.5, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9})
OUT = os.path.join(H, "figs"); os.makedirs(OUT, exist_ok=True)
def save(fig, nm, note):
    import textwrap; note = textwrap.fill(note, 120)
    fig.text(0.01, 0.005, note, fontsize=6.5, color=MUT, family="DejaVu Sans Mono"); fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig(os.path.join(OUT, nm), dpi=160); plt.close(fig)
ia = R("inlet_analysis.json")
# 1 recovery
fig, ax = plt.subplots(figsize=(6.4, 3.6)); M = [r["M"] for r in ia["recovery"]]
ax.plot(M, [r["normal"] for r in ia["recovery"]], color=BL, lw=2, label="pitot (normal shock)"); ax.plot(M, [r["mil5008"] for r in ia["recovery"]], color=AM, lw=2, ls="--", label="MIL-E-5008B fit (model)")
for dd, c in ((10, TE), (14, VI)):
    pts = [(r["M"], r[f"cone{dd}"]["pt"]) for r in ia["recovery"] if r.get(f"cone{dd}")]
    if pts: ax.plot(*zip(*pts), color=c, lw=2, marker="o", ms=3, label=f"{dd} deg half-angle cone spike + terminal shock")
ax.set_xlabel("Mach number"); ax.set_ylabel("total-pressure recovery"); ax.legend(fontsize=7.5, frameon=False); ax.set_ylim(0.97, 1.002)
save(fig, "fig_recovery.png", "FIG 1.4  Recovery vs Mach. Normal-shock relations; Taylor-Maccoll cone, isentropic compression neglected. Cone attached only M>=1.05.")
# 2 capture map
cm = ia["capture_map"]; fig, ax = plt.subplots(1, 2, figsize=(9, 3.5))
for h, c in ((0, BL), (3000, AM), (5000, TE), (6000, VI)):
    rr = [r for r in cm if r["h"] == h and r["M"] > 0]
    ax[0].plot([r["M"] for r in rr], [r["throat_M"] for r in rr], color=c, lw=2, label=f"{h/0.3048:,.0f} ft" if h else "sea level")
    ax[1].plot([r["M"] for r in rr if r["M"] >= 0.5], [r["A0_over_Ac"] for r in rr if r["M"] >= 0.5], color=c, lw=2)
ax[0].axhline(0.6, color=CO, ls=":"); ax[0].text(0.05, 0.61, "0.6 target", fontsize=7, color=CO); ax[0].set_xlabel("flight Mach"); ax[0].set_ylabel("throat Mach (1 = choked)"); ax[0].legend(fontsize=7.5, frameon=False)
ax[1].axhline(1.0, color=CO, ls=":"); ax[1].set_xlabel("flight Mach"); ax[1].set_ylabel("A0/Ac (engine demand / capture)"); ax[1].set_ylim(0.8, 1.15)
save(fig, "fig_capture.png", "FIG 1.5  Left: throat Mach at the Rev E capture area (r 1.93 in). Right: stream-tube/capture ratio, <1 means spillage. Engine demand from ssrc cycle model (MIL recovery).")
# 3 duct design
dr = R("duct_design.json"); fig, ax = plt.subplots(figsize=(6.4, 3.6))
for L0, c in ((0.03, BL), (0.2, AM)):
    rr = sorted([r for r in dr if r["M"] == 1.1 and r["h"] == 3000 and r["L0"] == L0 and r["r_end"] == 0.117], key=lambda r: r["half_angle"])
    ax.plot([r["half_angle"] for r in rr], [r["loss_pct"] for r in rr], color=c, lw=2, marker="o", label=f"constant-area throat {L0*39.37:.1f} in")
ax.axhline(1.5, color=CO, ls=":"); ax.text(1.5, 1.58, "1.5 % assumed in engine model", fontsize=7, color=CO); ax.set_xlabel("diffuser half-angle [deg]"); ax.set_ylabel("duct total-pressure loss [%]"); ax.legend(fontsize=7.5, frameon=False); ax.set_ylim(0, 5.5)
save(fig, "fig_duct.png", "FIG 1.6  Duct loss at M1.1, 10,000 ft: wall friction marched on engine mass flow + diffusion loss (effectiveness 0.92 up to 3 deg, assumed).")
# 4 nozzle
nz = R("nozzle_analysis.json"); fig, ax = plt.subplots(figsize=(6.4, 3.6)); ARs = [1.05, 1.1, 1.2, 1.3, 1.45]
for r, c in zip([x for x in nz if x["point"] in ("SL M0.3", "3 km M0.9", "3 km M1.1", "5 km M1.1", "5 km M1.2")], (BL, AM, TE, VI, CO)):
    ax.plot(ARs, [100*(r[f"F_cd_{a}"]/r["F_conv"]-1) for a in ARs], color=c, lw=2, label=r["point"].replace("km", "km").replace("SL", "sea level"))
ax.axhline(0, color=MUT, lw=0.8); ax.set_xlabel("exit/throat area ratio of a fixed C-D nozzle"); ax.set_ylabel("installed thrust vs convergent [%]"); ax.legend(fontsize=7.5, frameon=False)
save(fig, "fig_nozzle.png", "FIG 1.7  Fixed C-D nozzle thrust change. Cycle-model nozzle entry state, gamma 1.333, Cv 0.985; separation at pe/p0<0.4 (assumed). NPR only 3-4.")
# 5 thermal
th = R("thermal.json"); fig, ax = plt.subplots(figsize=(6.4, 3.6))
for key, c, ls in (("casing_zone", BL, "-"), ("tailpipe", AM, "-")):
    rows = [r for r in th[key]["rows"] if r["gap_mm"] == 2.0]; ax.plot([r["t_ins_mm"] for r in rows], [(r["T_skin"]-273.15)*1.8+32 for r in rows], color=c, ls=ls, lw=2, label=key.replace("_", " ")+" flight (M1.1, 16,400 ft)")
    g = th[key]["ground"]; ax.plot([r["t_ins_mm"] for r in g], [(r["T_skin"]-273.15)*1.8+32 for r in g], color=c, ls="--", lw=2, label=key.replace("_", " ")+" ground run (95 F, still air)")
ax.axhline(250, color=CO, ls=":"); ax.text(0.6, 258, "~250 F epoxy limit", fontsize=7, color=CO); ax.set_xlabel("blanket thickness [mm]"); ax.set_ylabel("outer skin temperature [F]"); ax.legend(fontsize=7, frameon=False)
save(fig, "fig_thermal.png", "FIG 1.8  Steady radial balance; hot wall 700 K (casing) / 1050 K (tailpipe) ASSUMED; aerogel-class blanket; 2 mm gap, foil shield eps 0.15.")
print("ok")
