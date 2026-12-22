"""P550 reheat figures for sections 6, 12, 15 and 16 (Rev G.1 baseline). Every curve is read from workstream JSON/CSV through lib.refs/lib.facts;
the only computed curves are textbook theory lines (labelled) and the ISA/Rayleigh relations. Sources: ceng (PR #92 customengine/out, decks),
inv (PR #91 invention/p550/out), sixdof (PR #80), base (analysis/revG1_*.json, engine_survey/out/revG_mc.json)."""
import csv, io, math
import numpy as np
from ._style import *
from lib import facts, refs
CE = "ceng:customengine/out/"; DK = "ceng:customengine/decks/p550_thrust_fuel.csv"; INV = "inv:invention/p550/out/"; SD = "sixdof:analysis/sixdof/"
GMC = "base:engine_survey/out/revG_mc.json"
MARK = {1.02: "s", 1.05: "o", 1.1: "^"}

def make(which):
    style(); return globals()["_" + which]()

def _deck():
    rows = list(csv.DictReader(io.StringIO(refs.read(DK))))
    return [{k: float(v) if v not in ("", "nan") else float("nan") for k, v in r.items()} for r in rows]

def _col(rows, h, col):
    r = sorted([x for x in rows if x["h_m"] == h], key=lambda x: x["M"]); return [x["M"] for x in r], [x[col] for x in r]

def _isa(h):
    T = 288.15 - 0.0065*h if h < 11000 else 216.65
    p = 101325*(T/288.15)**5.2559 if h < 11000 else 22632*math.exp(-9.80665*(h-11000)/(287.05*216.65))
    return T, p, p/(287.05*T)

# ---------------------------------------------------------------- section 6
def _reheat_theory():
    """Left: ideal thrust-ratio trend sqrt(Tt7/Tt5) against reheat temperature, with the P550 deck's wet/dry ratio at 8, 9 and 10 km (2000 K). Right: Rayleigh heat-addition."""
    g = facts.js(CE + "p550.json")["geo"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 3.8))
    T7 = np.linspace(1131, 2200, 60)
    a.plot(T7, np.sqrt(T7/1131.), color=BL, lw=2, label="ideal gross-thrust trend √(T_t7/T_t5), T_t5 = 1131 K")
    for h, c in (("8000", BL), ("9000", AM), ("10000", TE)):
        a.plot([2000], [g[h]["ratio"]], "o", color=c, ms=7, label=f"P550 deck wet/dry at M1.1, {int(h)/1000:.0f} km (2000 K)")
    nm = facts.js(CE + "p550b.json")["no_rating_hotter"]
    a.plot([2000, 2100, 2200], [nm[k]["ratio"] for k in ("2000", "2100", "2200")], "-s", color=CO, lw=1.2, label="deck ratio at 2000, 2100, 2200 K (9 km)")
    a.set_xlabel("reheat total temperature T_t7, K"); a.set_ylabel("net thrust ratio, wet/dry"); a.legend(frameon=False, fontsize=7, loc="upper left")
    a.set_title("Reheat thrust ratio: ideal trend and the P550 deck", fontsize=9, color=MU)
    gam = 1.30; M = np.linspace(0.05, 1.0, 200)
    Tr = (gam+1)*M**2*(2+(gam-1)*M**2)/(1+gam*M**2)**2
    pr = (gam+1)/(1+gam*M**2)*((2/(gam+1))*(1+(gam-1)/2*M**2))**(gam/(gam-1))
    b.plot(M, Tr, color=CO, lw=2, label="T_t / T_t* (Rayleigh, γ = 1.30)"); b.plot(M, pr, color=BL, lw=2, label="p_t / p_t*")
    m1, m2 = g["9000"]["M1"], g["9000"]["M2"]
    for m, lab in ((m1, "flameholder"), (m2, "burner exit")):
        mm = np.array([m]); t = (gam+1)*mm**2*(2+(gam-1)*mm**2)/(1+gam*mm**2)**2
        b.plot(mm, t, "o", color=TX); b.annotate(f"{lab}, M {m:.2f}", (m, t[0]), (m+.04, t[0]-.2), fontsize=8)
    b.set_xlabel("duct Mach number"); b.set_ylabel("ratio to thermal-choking value"); b.legend(frameon=False, fontsize=8, loc="center left")
    b.set_title("Heat addition in a constant-area duct", fontsize=9, color=MU)
    return save(fig, "p550_reheat_theory")

def _lapse():
    """P550 installed net thrust against Mach at 8 and 9 km: dry, dry with full Reynolds loss, 6 % rating, reheat 2000 K without and with rating; drag points from the Rev G dash MC."""
    rows = _deck(); G = facts.js(GMC)["dash"]; LB = 0.2248089
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.9), sharey=True)
    for a, h in zip(axs, (8000, 9000)):
        for col, c, ls, lab in (("F_dry_N", MU, "-", "dry, no Reynolds loss"), ("F_dry_fullRe_N", MU, "--", "dry, full Reynolds loss"), ("F_rate6_N", AM, "-", "dry, 6 % rating"),
                                ("F_rh2000_rate0_N", TE, "-", "reheat 2000 K, no rating"), ("F_rh2000_rate6_N", BL, "-", "reheat 2000 K, 6 % rating")):
            m, f = _col(rows, h, col); a.plot(m, np.array(f)*LB, ls, color=c, lw=2 if "rate6_N" in col and "rh" in col else 1.3, label=lab)
        for M in (1.02, 1.05, 1.1): a.plot([M], [G[f"{M}_{h}"]["D_det"]*LB], MARK[M], color=CO, ms=7, label="drag, Rev G.1 MC deterministic" if M == 1.02 else None)
        a.set_xlim(0.7, 1.2); a.set_xlabel("Mach"); a.set_title(f"{h/1000:.0f} km ({h*3.2808/1000:.1f} kft)", fontsize=9, color=MU)
    axs[0].set_ylabel("net thrust or drag, lbf"); axs[0].legend(frameon=False, fontsize=7, loc="upper left")
    return save(fig, "p550_lapse")

def _alt_lapse():
    """Thrust against altitude at M1.05 relative to sea level (dry, reheat) against density^n lapse, and the static-pressure fall that drag follows."""
    rows = _deck(); fig, a = plt.subplots(figsize=(6.8, 3.9)); hs = np.arange(0, 10001, 1000)
    def at(col):
        out = []
        for h in hs:
            r = [x for x in rows if x["h_m"] == h and abs(x["M"]-1.05) < 1e-6]; out.append(r[0][col])
        return np.array(out)
    for col, c, lab in (("F_dry_N", MU, "dry thrust (deck)"), ("F_dry_fullRe_N", MU, "dry, full Reynolds loss"), ("F_rh2000_rate6_N", BL, "reheat 2000 K, 6 % rating")):
        y = at(col); a.plot(hs/1000, y/y[0], "--" if "full" in col else "-", color=c, lw=2, label=lab)
    rho = np.array([_isa(h)[2] for h in hs]); p = np.array([_isa(h)[1] for h in hs])
    a.plot(hs/1000, (rho/rho[0])**0.75, ":", color=AM, lw=2, label="(ρ/ρ₀)^0.75, textbook lapse")
    a.plot(hs/1000, p/p[0], color=CO, lw=2, label="static pressure p/p₀ (drag at fixed Mach)")
    a.set_xlabel("altitude, km"); a.set_ylabel("ratio to sea level, M1.05"); a.legend(frameon=False, fontsize=7.5)
    a.set_title("Why altitude helps the dash: drag follows p, thrust follows ρ^0.75 or slower", fontsize=9, color=MU)
    return save(fig, "p550_alt_lapse")

def _nozzle():
    """Nozzle area schedule: throat dry and wet area and exit-to-throat ratio from the P550 reheat sizing at 8, 9, 10 km; NPR; wet/dry thrust."""
    g = facts.js(CE + "p550.json")["geo"]; hs = ["8000", "9000", "10000"]; x = [int(h)/1000 for h in hs]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.6))
    a.plot(x, [g[h]["A8_dry_cm2"] for h in hs], "-o", color=BL, lw=2, label="A8 dry (stock throat)"); a.plot(x, [g[h]["A8_wet_cm2"] for h in hs], "-o", color=CO, lw=2, label="A8 wet (reheat on)")
    a.plot(x, [g[h]["A_duct_cm2"] for h in hs], "--", color=MU, label="duct flow area")
    a.set_xlabel("design altitude, km (M1.1)"); a.set_ylabel("area, cm²"); a.legend(frameon=False, fontsize=8); a.set_title("Throat area must open about 1.6× when reheat lights", fontsize=9, color=MU)
    b.plot(x, [g[h]["NPR"] for h in hs], "-o", color=TE, lw=2, label="nozzle pressure ratio"); b.set_ylabel("NPR", color=TE)
    c = b.twinx(); c.plot(x, [g[h]["ratio"] for h in hs], "-s", color=AM, lw=2, label="wet/dry thrust"); c.set_ylabel("wet/dry thrust", color=AM); c.grid(False)
    b.set_xlabel("design altitude, km (M1.1)"); b.set_title("Choked in flight (NPR ≈ 3.2 to 3.3 > 1.85)", fontsize=9, color=MU)
    return save(fig, "p550_nozzle")

def _rating():
    """Rating uplift: thrust gain against rpm rating for exponents k = 2.6, 3.0, 3.5 (study range) and the deck's own +6 % ratio; burst margin by wheel material."""
    d = facts.js(CE + "p550d.json")["burst"]; rows = _deck()
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 3.8)); n = np.linspace(0, 0.08, 40)
    for k, c in ((2.6, TE), (3.0, BL), (3.5, CO)): a.plot(n*100, (1+n)**k, color=c, lw=1.8, label=f"F ∝ N^{k}")
    r = [x for x in rows if x["h_m"] == 8000 and abs(x["M"]-1.05) < 1e-6][0]
    a.plot([6], [r["F_rate6_N"]/r["F_dry_N"]], "o", color=TX, label="deck +6 % at M1.05, 8 km"); a.plot([6], [1.12], "s", color=AM, label="Rev G chain (×1.12)")
    a.set_xlabel("rpm rating, %"); a.set_ylabel("thrust ratio"); a.legend(frameon=False, fontsize=7.5); a.set_title("Rating uplift against thrust-speed exponent", fontsize=9, color=MU)
    mats = [("Ti-6Al-4V", BL), ("2618 aluminium", AM), ("Inconel 718 (hot wheel)", CO)]
    for i, (m, c) in enumerate(mats):
        v = [d[f"{m}|{r_}"]["burst_speed_margin"] for r_ in ("0.0", "0.04", "0.06", "0.08")]
        b.plot([0, 4, 6, 8], v, "-o", color=c, label=m)
    b.axhline(1.20, color=MU, ls="--"); b.text(0.1, 1.205, "1.20 typical certification margin on speed", fontsize=7.5, color=MU)
    b.set_xlabel("rpm rating, %"); b.set_ylabel("crude burst margin on speed"); b.legend(frameon=False, fontsize=7.5, loc="lower left"); b.set_title("Burst-margin screen (hub stress ASSUMED = 0.4 ρU²)", fontsize=9, color=MU)
    return save(fig, "p550_rating")

def _dash_vs_T():
    """P(dash) at 9 km against reheat temperature for four ratings (preliminary design, M1.1 target); points computed at 1300 to 2000 K."""
    g = facts.js(CE + "p550.json")["grid"]; fig, a = plt.subplots(figsize=(6.8, 3.9)); Ts = [1300, 1400, 1550, 1800, 2000]
    for n, c in ((0.0, MU), (0.04, TE), (0.06, BL), (0.08, CO)):
        a.plot(Ts, [100*g[f"{T}_{n}"]["p"]["9000"] if f"{T}_{n}" in g else float("nan") for T in Ts], "-o", color=c, lw=2, label=f"rating {n*100:.0f} %")
    a.axhline(90, color=MU, ls="--", lw=1); a.text(1305, 91.5, "90 %", fontsize=8, color=MU)
    a.set_xlabel("reheat total temperature, K"); a.set_ylabel("P(T/D ≥ 1), M1.1, 9 km, %"); a.legend(frameon=False, fontsize=8)
    a.set_title("Rating and reheat temperature trade (customengine preliminary design)", fontsize=9, color=MU)
    return save(fig, "p550_dash_vs_T")

def _derisk_map():
    """Joint probability at M1.05, 9 km against reheat-gain scale and realised rating (de-risk study); go/amber/stop thresholds."""
    d = facts.js(CE + "p550d.json")["joint_M105_9km"]; gs = sorted(d, key=float); rs = ["0.0", "0.02", "0.04", "0.06"]
    Z = np.array([[100*d[g][r] for r in rs] for g in gs]); fig, a = plt.subplots(figsize=(6.6, 4.4))
    im = a.imshow(Z, origin="lower", cmap="YlGnBu", aspect="auto", vmin=0, vmax=100)
    a.set_xticks(range(4)); a.set_xticklabels(["none", "+2 %", "+4 %", "+6 %"]); a.set_yticks(range(len(gs))); a.set_yticklabels(gs)
    for i in range(len(gs)):
        for j in range(4): a.text(j, i, f"{Z[i,j]:.0f}", ha="center", va="center", fontsize=8, color="white" if Z[i, j] > 55 else TX)
    a.axhline(gs.index("0.9")-.5, color=CO, lw=1.5); a.axhline(gs.index("0.8")-.5, color=AM, lw=1.5, ls="--"); a.grid(False)
    a.text(3.55, gs.index("0.9")-.4, "go ≥ 0.9", color=CO, fontsize=8, ha="right"); a.text(3.55, gs.index("0.8")-.4, "stop < 0.8", color=AM, fontsize=8, ha="right")
    a.set_xlabel("rating realised"); a.set_ylabel("reheat gain scale (burner efficiency / 0.80)"); plt.colorbar(im, label="joint P(dash and ≤ 25 kg), %")
    a.set_title("Bench-test thresholds: what the two gates are worth", fontsize=9, color=MU); return save(fig, "p550_derisk_map")

def _options():
    """P(dash) at M1.05, 8 km and 9 km for the thrust-margin options (G0 follow-up), spread = no / mid / full Reynolds weight."""
    t = facts.js(CE + "p550g.json")["thrust_options"]; names = list(t)
    fig, a = plt.subplots(figsize=(8.2, 4.0)); y = np.arange(len(names))
    for h, off, c in (("8000", -.18, BL), ("9000", .18, TE)):
        none = [100*t[n]["0.0"][h] for n in names]; mid = [100*t[n]["0.5"][h] for n in names]; full = [100*t[n]["1.0"][h] for n in names]
        a.hlines(y+off, full, none, color=c, lw=3, alpha=.45); a.plot(mid, y+off, "o", color=c, label=f"{int(h)/1000:.0f} km (bar: full to no Reynolds loss, dot: mid)")
    a.set_yticks(y); a.set_yticklabels(names, fontsize=7.5); a.invert_yaxis(); a.set_xlabel("P(T/D ≥ 1), M1.05, %"); a.legend(frameon=False, fontsize=8, loc="lower left"); a.grid(axis="y", visible=False)
    a.set_title("Thrust-margin options without vendor involvement", fontsize=9, color=MU); return save(fig, "p550_options")

def _modules():
    """Reheat module options M0 to M7: net mass, MTOW P50 and P(MTOW ≤ 25 kg) in the customengine model."""
    m = facts.js(CE + "p550g.json")["module"]; ks = list(m); lab = [k.split(" ")[0] for k in ks]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.7)); x = np.arange(len(ks))
    a.bar(x, [m[k]["net_p50"] for k in ks], color=[BL if l in ("M5", "M6") else MU for l in lab]); a.set_xticks(x); a.set_xticklabels(lab); a.set_ylabel("module net mass, kg")
    a.set_title("Module net mass (incl. relight allowance)", fontsize=9, color=MU)
    b.bar(x, [100*m[k]["p25"] for k in ks], color=[BL if l in ("M5", "M6") else MU for l in lab]); b.set_xticks(x); b.set_xticklabels(lab); b.set_ylabel("P(MTOW ≤ 25 kg), %, customengine model")
    b.set_title("M6 is the booked G.1 module; M5 is the unproven short duct", fontsize=9, color=MU)
    return save(fig, "p550_modules")

def _liner():
    """Liner wall temperature at the end of the burn: heat-sink thickness against burn duration, and the film-cooled options at 20 s, with IN625 limits."""
    g = facts.js(CE + "p550g.json")["liner_short"]; f = facts.js(CE + "p550.json")["liner"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.8)); th = ["0.5", "0.8", "1.2", "1.6", "2.0"]
    for burn, c in (("8", TE), ("10", BL), ("13", AM), ("15", CO)): a.plot([float(t) for t in th], [g[burn][t] for t in th], "-o", color=c, label=f"{burn} s burn")
    a.axhline(1250, color=MU, ls="--"); a.axhline(1300, color=MU, ls=":"); a.text(0.52, 1255, "IN625 1250 K continuous, 1300 K one burn", fontsize=7.5, color=MU)
    a.set_xlabel("heat-sink liner thickness, mm"); a.set_ylabel("wall temperature after burn, K"); a.legend(frameon=False, fontsize=8); a.set_title("Heat-sink liner, 2000 K gas (assumed h = 213 W/m²K)", fontsize=9, color=MU)
    for k, c in (("0.3 mm no film", CO), ("0.8 mm no film", AM), ("0.8 mm + film", TE), ("0.5 mm + film", BL)):
        b.plot(f[k]["t"], f[k]["T"], color=c, lw=2, label=k)
    b.axhline(1250, color=MU, ls="--"); b.set_xlabel("time since light-off, s"); b.set_ylabel("liner wall temperature, K"); b.legend(frameon=False, fontsize=8); b.set_title("Film cooling (bleed air, effectiveness 0.4 assumed) is required", fontsize=9, color=MU)
    return save(fig, "p550_liner")

def _meas():
    """Measurement margin on Mach 1.0 (customengine targets study): 1-sigma budget and the 2-sigma margin each method needs."""
    m = facts.js(CE + "p550c.json")["meas"]; s = m["sig"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 3.5)); names = {"pitot_static": "pitot-static position error", "air_temperature": "air temperature (3 K)", "wind_single_run": "wind, single run (8 m/s)", "wind_reciprocal_mean": "wind, mean of 2 runs (2 m/s)", "gnss_speed": "GNSS speed (0.5 m/s)"}
    ks = list(s); a.barh(range(len(ks)), [s[k] for k in ks], color=BL); a.set_yticks(range(len(ks))); a.set_yticklabels([names[k] for k in ks], fontsize=8); a.invert_yaxis(); a.set_xlabel("1σ in Mach (ASSUMED)"); a.grid(axis="y", visible=False)
    meth = [("pitot-static run", m["rss_pitot_run"]), ("GNSS, single run", m["rss_gnss_single"]), ("GNSS, mean of reciprocal runs", m["rss_gnss_recip"])]
    b.barh(range(3), [2*v for _, v in meth], color=TE); b.set_yticks(range(3)); b.set_yticklabels([n for n, _ in meth], fontsize=8); b.invert_yaxis(); b.grid(axis="y", visible=False)
    for t, c, lab in ((.05, CO, "M1.05"), (.03, AM, "M1.03")): b.axvline(t, color=c, ls="--"); b.text(t+.001, 2.4, lab, color=c, fontsize=8)
    b.set_xlabel("2σ Mach margin required above 1.0"); b.set_xlim(0, .08); return save(fig, "p550_meas")

# ---------------------------------------------------------------- section 12
def _td_mach():
    """Deterministic T/D (reheat, rating, Rev G.1 drag) against Mach at 8, 9 and 10 km, with the P10 of the sampled T/D."""
    G = facts.js(GMC)["dash"]; fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 3.8))
    for h, c in ((8, BL), (9, TE), (10, AM)):
        Ms = [1.02, 1.05, 1.1]
        a.plot(Ms, [G[f"{M}_{h*1000}"]["T_det"]/G[f"{M}_{h*1000}"]["D_det"] for M in Ms], "-o", color=c, lw=2, label=f"{h} km deterministic T/D")
        a.plot(Ms, [G[f"{M}_{h*1000}"]["td_p50"] for M in Ms], "--", color=c, lw=1.2, label=f"{h} km sampled median")
        a.plot(Ms, [G[f"{M}_{h*1000}"]["td_p10"] for M in Ms], ":", color=c, lw=1.2)
        b.plot(Ms, [100*G[f"{M}_{h*1000}"]["p_dash"] for M in Ms], "-o", color=c, lw=2, label=f"{h} km")
    a.axhline(1, color=CO, lw=1.5); a.set_xlabel("Mach"); a.set_ylabel("T/D (reheat, 6 % rating)"); a.legend(frameon=False, fontsize=7, ncol=1); a.set_title("Deterministic, sampled median (dashed), P10 (dotted)", fontsize=9, color=MU)
    b.set_xlabel("Mach"); b.set_ylabel("P(T/D ≥ 1), %"); b.set_ylim(50, 100); b.legend(frameon=False, fontsize=8); b.set_title("Dash probability, Rev G.1 bill, with Reynolds-index loss", fontsize=9, color=MU)
    return save(fig, "p550_td_mach")

def _variants():
    """Rev G.1 dash and joint probability, M1.05 at 8 km, by variant of the booked bill (engine_survey revg_mc.py, basis A mass) and by Reynolds weight."""
    v = facts.js(GMC)["variants"]; ks = list(v); lab = ["booked bill", "+ bookable levers", "+ M5 module", "+ M5 + 4.5 kg tank", "M5 + 5.0 kg tank"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True); y = np.arange(len(ks))
    for ax, key, t in ((a, "dash", "P(dash) M1.05, 8 km"), (b, "joint", "joint with P(MTOW ≤ 25 kg), basis A mass")):
        for sfx, c, nm in (("no", TE, "no Reynolds loss"), ("mid", BL, "mid"), ("full", CO, "full loss")):
            ax.plot([100*v[k][f"{key}_1.05_8000_{sfx}_reynolds"] for k in ks], y, "o", color=c, label=nm)
        ax.hlines(y, [100*v[k][f"{key}_1.05_8000_full_reynolds"] for k in ks], [100*v[k][f"{key}_1.05_8000_no_reynolds"] for k in ks], color=MU, alpha=.4, lw=3)
        ax.set_xlabel("%"); ax.set_title(t, fontsize=9, color=MU); ax.grid(axis="y", visible=False)
    a.set_yticks(y); a.set_yticklabels(lab, fontsize=8); a.invert_yaxis(); a.legend(frameon=False, fontsize=8, loc="lower right")
    return save(fig, "p550_variants")

def _sens():
    """One-at-a-time sensitivity of the dash probability at 8 and 9 km (customengine preliminary design, M1.1 point), relative to nominal."""
    s = facts.js(CE + "p550.json")["sens"]; ks = [k for k in s if k != "nominal"]; nom = s["nominal"]
    fig, a = plt.subplots(figsize=(7.6, 3.8)); y = np.arange(len(ks))
    for h, off, c in (("8000", -.2, BL), ("9000", .2, TE)):
        a.barh(y+off, [100*(s[k][h]-nom[h]) for k in ks], height=.36, color=c, label=f"{int(h)/1000:.0f} km (nominal {100*nom[h]:.0f} %)")
    a.set_yticks(y); a.set_yticklabels(ks, fontsize=8); a.invert_yaxis(); a.axvline(0, color=TX, lw=1); a.set_xlabel("change in P(dash), percentage points"); a.legend(frameon=False, fontsize=8); a.grid(axis="y", visible=False)
    a.set_title("What moves the dash probability (customengine preliminary design, M1.1)", fontsize=9, color=MU); return save(fig, "p550_sens")

def _burn_time():
    """Reheat on-time and fuel to M1.02 plus 5 s hold and 3 s margin for six scenarios (preliminary design, 22.5 kg, 9 km)."""
    d = facts.js(CE + "p550b.json"); ks = [k for k in d if k.startswith("22.5|") and "dry" not in k]
    fig, a = plt.subplots(figsize=(8, 3.5)); y = np.arange(len(ks))
    a.barh(y, [d[k]["on_time_total_s"] for k in ks], color=BL); a.set_yticks(y); a.set_yticklabels([k.split("|")[1] for k in ks], fontsize=8); a.invert_yaxis(); a.grid(axis="y", visible=False)
    for i, k in enumerate(ks): a.text(d[k]["on_time_total_s"]+.3, i, f"{d[k]['fuel_kg']*1000:.0f} g", va="center", fontsize=8, color=MU)
    a.set_xlabel("reheat on-time to M1.02 + 5 s hold + 3 s margin, s (label: reheat fuel)"); a.set_title("Reheat duty: the dry engine never reaches Mach 1.0 at 9 km", fontsize=9, color=MU)
    return save(fig, "p550_burn_time")

# ---------------------------------------------------------------- section 16
def _sd_profile():
    """Six-DOF Rev G.0 racetrack on the P550 deck (PR #80): Mach and altitude against time, and ground track, 8 and 9 km, full Reynolds loss."""
    t = facts.js(SD + "revg_profile_traces.json")
    fig, axs = plt.subplots(1, 3, figsize=(11.2, 3.6))
    for k, c in (("racetrack_8km", BL), ("racetrack_9km", TE)):
        d = t[k]; lab = k.split("_")[1]
        axs[0].plot(d["t"], d["M"], color=c, lw=1.4, label=lab); axs[1].plot(d["t"], np.array(d["h"])/1000, color=c, lw=1.4, label=lab)
        axs[2].plot(np.array(d["yE"])/1000, np.array(d["xN"])/1000, color=c, lw=1.4, label=lab)
    axs[0].axhline(1.0, color=CO, lw=1); axs[0].set_ylim(0, 1.3); axs[0].set_xlabel("time, s"); axs[0].set_ylabel("Mach"); axs[0].set_xlim(0, 700); axs[0].legend(frameon=False)
    axs[1].set_xlabel("time, s"); axs[1].set_ylabel("altitude, km"); axs[1].set_xlim(0, 700); axs[2].set_xlabel("east, km"); axs[2].set_ylabel("north, km"); axs[2].set_aspect("equal")
    axs[0].set_title("Mach", fontsize=9, color=MU); axs[1].set_title("Altitude", fontsize=9, color=MU); axs[2].set_title("Ground track (fuel exhausted before touchdown)", fontsize=9, color=MU)
    return save(fig, "p550_sd_profile")

def _sd_fuel():
    """Fuel remaining at each phase mark of the racetrack runs (five-and-a-half kilogram tank), and the OPT-C straight-climb runs' burn."""
    d = facts.js(SD + "revg_profile.json"); fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.7))
    order = ["rotate", "climb", "accel", "dash", "decel", "return"]
    for k, c, ls in (("racetrack_8km", BL, "-"), ("racetrack_9km", TE, "-"), ("racetrack_8km_noloss", BL, "--"), ("racetrack_9km_noloss", TE, "--")):
        mk = d[k]["marks"]; a.plot([mk[o]["t"] for o in order], [mk[o]["fuel"] for o in order], ls, marker="o", color=c, label=k.replace("racetrack_", ""))
        a.plot([float(d[k]["events"][0][0])], [0], "x", color=CO, ms=8)
    a.set_xlabel("time at phase mark, s"); a.set_ylabel("fuel left, kg (tank 5.5 kg)"); a.legend(frameon=False, fontsize=7.5); a.set_title("Rev G.0 racetrack: fuel exhausted (×) before landing", fontsize=9, color=MU)
    o = facts.js(SD + "optC_F2.json"); nm = [r["name"].replace("OPT-C ", "").replace(", 5 s dash, M1.05", "") for r in o]
    b.barh(range(len(o)), [r["burn"] for r in o], color=BL); b.barh(range(len(o)), [r["fuel_end"] for r in o], left=[r["burn"] for r in o], color=TE)
    b.set_yticks(range(len(o))); b.set_yticklabels(nm, fontsize=8); b.invert_yaxis(); b.set_xlabel("fuel burned (blue) + left (green), kg"); b.set_xlim(0, 5.6); b.grid(axis="y", visible=False)
    b.set_title("OPT-C straight climb, 5.0 kg tank (F.2 airframe)", fontsize=9, color=MU); return save(fig, "p550_sd_fuel")

# ---------------------------------------------------------------- section 15
def _tank():
    """Tank volume: litres needed for the Rev G.1 fuel and the annulus at 0, 3 and 6 mm wall."""
    c = facts.js("base:analysis/revG1_closure.json"); v = c["volume"]; fig, a = plt.subplots(figsize=(6.2, 3.6))
    labs = ["annulus, 0 mm wall", "annulus, 3 mm wall", "annulus, 6 mm wall", "needed (fuel / 0.8)", "needed + 3 % ullage"]
    vals = [v["annulus_L_wall_0mm"], v["annulus_L_wall_3mm"], v["annulus_L_wall_6mm"], v["required_L"], v["required_L_with_3pct_ullage"]]
    a.barh(range(5), vals, color=[MU, BL, MU, CO, CO]); a.set_yticks(range(5)); a.set_yticklabels(labs, fontsize=8); a.invert_yaxis(); a.set_xlabel("litres"); a.grid(axis="y", visible=False)
    for i, x in enumerate(vals): a.text(x+.1, i, f"{x:.2f}", va="center", fontsize=8)
    a.set_title(f"Rev G.1: {c['fuel_kg']} kg tank does not fit the annulus at 3 mm wall", fontsize=9, color=MU); return save(fig, "p550_tank")

def _skin():
    """Adiabatic-wall (recovery) temperature against Mach at 0, 4, 8 and 9 km (turbulent, r = 0.89) with the 40 °C DJI O4 rating, and the reheat-bay wall temperatures."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.7)); M = np.linspace(0.3, 1.3, 60)
    for h, c in ((0, MU), (4000, AM), (8000, BL), (9000, TE)):
        T = _isa(h)[0]; a.plot(M, T*(1+0.89*0.2*M**2)-273.15, color=c, lw=2, label=f"{h/1000:.0f} km")
    a.axhline(40, color=CO, ls="--"); a.text(0.32, 42, "DJI O4 vendor rating 40 °C", fontsize=8, color=CO); a.axvline(1.05, color=MU, ls=":")
    a.set_xlabel("Mach"); a.set_ylabel("recovery temperature, °C"); a.legend(frameon=False, fontsize=8); a.set_title("Aerodynamic heating (ISA)", fontsize=9, color=MU)
    g = facts.js(CE + "p550.json")["liner"]
    for k, c in (("0.8 mm no film", AM), ("0.5 mm + film", BL)): b.plot(g[k]["t"], g[k]["T"], color=c, lw=2, label=k)
    b.axhline(1250, color=MU, ls="--"); b.set_xlabel("reheat time, s"); b.set_ylabel("liner wall temperature, K"); b.legend(frameon=False, fontsize=8); b.set_title("Reheat liner (hot side of the engine bay)", fontsize=9, color=MU)
    return save(fig, "p550_skin")

def _g1_sens():
    """Rev G.1 chain sensitivities: T/D at the chain's 4 km, M1.1 row, and approach speed (analysis/revG1_mc_sens.json). Left: T/D drivers. Right: MTOW drivers (bill rows ±10 %)."""
    s = facts.js("base:analysis/revG1_mc_sens.json"); fig, (a, b) = plt.subplots(1, 2, figsize=(10.4, 3.8))
    d = sorted(s["sens_td"], key=lambda x: x["swing"]); base = s["td_base_4km_M1p1"]
    for i, x in enumerate(d): a.barh(i, x["hi"]-x["lo"], left=x["lo"], color=BL)
    a.set_yticks(range(len(d))); a.set_yticklabels([x["driver"][:44] for x in d], fontsize=7.5); a.axvline(base, color=AM, lw=2); a.axvline(1, color=CO, ls="--"); a.set_xlabel(f"T/D, chain row M1.1, 4 km (base {base:.2f})"); a.grid(axis="y", visible=False)
    m = sorted(s["sens_mtow"], key=lambda x: x["swing_mtow_kg"])
    b.barh(range(len(m)), [x["swing_mtow_kg"] for x in m], color=TE); b.set_yticks(range(len(m))); b.set_yticklabels([x["driver"][:40] for x in m], fontsize=7.5); b.set_xlabel("MTOW swing for ±10 % on the bill row, kg"); b.grid(axis="y", visible=False)
    return save(fig, "p550_g1_sens")

def _reynolds():
    """Reynolds-index loss on the P550 thrust (CLOSEOUT derivation) against altitude at M1.05 for exponents 0.1, 0.2, 0.3, with the P1000 for scale. Values are hand-copied from invention/p550/REPORT_P550_CLOSEOUT.md Table, section 1."""
    h = [6, 8, 9, 10]; rni = [0.86, 0.69, 0.62, 0.55]
    L = {"P550 n=0.1": [0, 3.8, 5.7, 7.6], "P550 n=0.2": [0, 7.6, 11.4, 15.3], "P550 n=0.3": [0, 11.4, 17.2, 23.0], "P1000 n=0.2": [0, 0, 1.1, 5.1]}
    fig, a = plt.subplots(figsize=(6.6, 3.8))
    for (k, v), c in zip(L.items(), (TE, BL, CO, MU)): a.plot(h, v, color=c, label=k, ls="--" if "1000" in k else "-", marker="o")
    for x, r in zip(h, rni): a.text(x, -2.2, f"RNI {r}", ha="center", fontsize=7.5, color=MU)
    a.set_ylim(-3.5, 25); a.set_xlabel("altitude, km (M1.05)"); a.set_ylabel("thrust loss, %"); a.legend(frameon=False, fontsize=8)
    a.set_title("Reynolds-index loss is size-driven (hand-typed from the close-out report)", fontsize=9, color=MU); return save(fig, "p550_reynolds")

def _fuel_phases():
    """Mission fuel by phase in the invention point-mass model (fuel_levers.json baseline) against the six-DOF racetrack fuel at the same phase marks, and MTOW against fuel load for Rev G.1 and Rev F.2."""
    f = facts.js(INV + "fuel_levers.json")["baseline"]; seg = f["seg"]; ks = list(seg)
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.8)); cum = np.cumsum([seg[k] for k in ks])
    a.bar(range(len(ks)), [seg[k] for k in ks], color=BL, label="point-mass burn by phase"); a.plot(range(len(ks)), cum, "-o", color=CO, label="cumulative")
    for i, k in enumerate(ks): a.text(i, seg[k]+.05, f"{f['t'][k]:.0f} s", ha="center", fontsize=7.5, color=MU)
    sd = facts.js(SD + "revg_profile.json")["racetrack_8km"]["marks"]; a.axhline(5.5, color=AM, ls="--"); a.text(0, 5.6, "6-DOF tank 5.5 kg (all burned)", fontsize=8, color=AM)
    a.axhline(sd["accel"]["fuel"] and 5.5-sd["accel"]["fuel"], color=TE, ls=":"); a.text(0, 5.5-sd["accel"]["fuel"]+.1, "6-DOF: burned before the dash starts (8 km)", fontsize=8, color=TE)
    a.set_xticks(range(len(ks))); a.set_xticklabels(ks, fontsize=8); a.set_ylabel("fuel, kg"); a.legend(frameon=False, fontsize=8, loc="center left"); a.set_title("Point-mass mission burns 3.1 kg; six-DOF flown profile burns the 5.5 kg tank", fontsize=9, color=MU)
    g1 = facts.js("base:analysis/revG1_mc_sens.json")["fuel_cases"]; f2 = facts.js("base:analysis/revF2_mc_sens.json")["fuel_cases"]
    b.plot([x["fuel_kg"] for x in g1], [x["mtow_kg"] for x in g1], "-o", color=BL, lw=2, label="Rev G.1 (P550), bill with fuel changed")
    b.plot([x["fuel_kg"] for x in f2], [x["mtow_kg"] for x in f2], "--o", color=MU, label="Rev F.2 reference (P1000)")
    cap = facts.js("base:analysis/revG1_closure.json")["cap_kg"]; b.axhline(cap, color=CO, lw=1); b.text(4.52, cap+.06, f"{cap} kg target cap (closure study)", fontsize=8, color=CO)
    b.set_xlabel("fuel load, kg"); b.set_ylabel("MTOW, kg"); b.legend(frameon=False, fontsize=8); b.set_title("Every 0.5 kg of fuel is 0.5 kg of MTOW", fontsize=9, color=MU)
    return save(fig, "p550_fuel_phases")
