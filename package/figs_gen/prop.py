"""Propulsion, fuel and thermal figures (sections 6 and 15). All data read from workstream JSON/CSV through lib.facts / lib.refs."""
import csv, io, math
import numpy as np
from ._style import *
from lib import facts, refs
LBF = 0.2248089
FT = 3.2808399
PW = "prop:propulsion/weight/out/weight.json"; PR = "prop:propulsion/reheat/out/reheat.json"; PM = "prop:propulsion/reheat/out/mass.json"
PD = "prop:propulsion/deck/p1000_summary.json"; PP = "prop:propulsion/deck/rig_predictions.json"; PC = "prop:propulsion/deck/p1000_deck_baseline.csv"

def isa(h):
    T = 288.15 - 0.0065*h if h < 11000 else 216.65
    p = 101325*(T/288.15)**5.2559 if h < 11000 else 22632*math.exp(-9.80665*(h-11000)/(287.05*216.65))
    return T, p

def make(which):
    style()
    return globals()["_" + which]()

def _brayton():
    """T-s diagram of the calibrated P1000 cycle at the static point: stations 0, 2/3 (compressor), 4 (turbine inlet), 5 (turbine exit), 9 (nozzle)."""
    c = facts.js(PD)["calib"]; rows = list(csv.DictReader(io.StringIO(refs.read(PC))))
    r0 = rows[0]; PRc = float(r0["PR"]); T2 = float(r0["Tt2_K"]); T4 = c["T4_static_C"] + 273.15; T5 = c["Tt5_static_C"] + 273.15
    ec, et = c["eta_c"], c["eta_t"]; cp_c, cp_h = 1004.5, 1156.0; g_c, g_h = 1.4, 1.333; cs = 1004.5
    T3i = T2*PRc**((g_c-1)/g_c); T3 = T2 + (T3i-T2)/ec
    ds = lambda T, Tr, cp: cp*math.log(T/Tr)
    s2 = 0.0; s3 = s2 + ds(T3, T2, cp_c) - 287.0*math.log(PRc)       # pressure-ratio entropy rise
    s4 = s3 + ds(T4, T3, cp_h); s5 = s4 + ds(T5, T4, cp_h)
    # nozzle: Tt stays T5; exit static T9 from NPR_static
    npr = facts.js("prop:propulsion/rig/out/rig.json")["nozzle"]["NPR_static"]; T9 = T5*(1/npr)**((g_h-1)/g_h)
    s9 = s5
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    def curve(Ta, Tb, sa, sb, n=40, c=BL, **k):
        t = np.linspace(Ta, Tb, n); s = np.linspace(sa, sb, n); ax.plot(s, t, color=c, **k)
    # ideal (isentropic) compression and expansion for comparison
    s3i = s2; s4i = s3i + ds(T4, T3i, cp_h)
    ax.plot([s2, s3i], [T2, T3i], "--", color=MU, lw=1); ax.plot([s3i, s4i], [T3i, T4], "--", color=MU, lw=1)
    # real processes
    ts = np.linspace(0, 1, 40)
    ax.plot(s2 + (s3-s2)*ts, T2 + (T3-T2)*ts, color=BL, lw=2.2, label="compressor (η = %.2f)" % ec)
    tt = np.linspace(T3, T4, 60); ax.plot(s3 + cp_h*np.log(tt/T3), tt, color=CO, lw=2.2, label="combustor (heat addition)")
    tt = np.linspace(T4, T5, 40); ax.plot(s4 + (s5-s4)*np.linspace(0, 1, 40), tt, color=AM, lw=2.2, label="turbine (η = %.2f)" % et)
    ax.plot([s5, s5 + 20], [T5, T9], color=TE, lw=2.2, label="nozzle (static NPR %.2f)" % npr)
    for lab, s, T, dx, dy in (("2", s2, T2, -25, 25), ("3", s3, T3, 15, -30), ("4", s4, T4, -30, 10), ("5", s5, T5, -75, 25), ("9", s5+20, T9, 10, -35)):
        ax.plot([s], [T], "o", color=TX, ms=5); ax.annotate(f"{lab}: {T:.0f} K", (s, T), (s+dx, T+dy), fontsize=8, color=TX)
    ax.set_xlabel("entropy change, J/(kg K)  (reference station 2)"); ax.set_ylabel("temperature, K  (°F = 1.8 K − 459.67)")
    ax.set_title("Calibrated P1000-PRO cycle at the static point (π_c = %.1f). Dashed: isentropic." % PRc, fontsize=9, color=MU)
    ax.legend(frameon=False, fontsize=8, loc="upper left"); return save(fig, "prop_brayton")

def _lapse():
    """Left: installed net thrust against Mach at four altitudes from the deck, with the EGT-limited points. Right: ram recovery and ram pressure ratio."""
    lim = facts.js(PP)["lim"]; rows = list(csv.DictReader(io.StringIO(refs.read(PC))))
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.8))
    sea = [(float(r["Mach"]), float(r["net_thrust_N"])*LBF) for r in rows if float(r["alt_m"]) == 0]
    a.plot(*zip(*sea), "-", color=MU, lw=1.2, label="sea level (deck baseline, bare net)")
    for h, c in ((3000, BL), (4000, AM), (5000, TE), (6000, VI)):
        pts = [(float(k.split("_")[1]), v[0]*LBF, v[3]) for k, v in sorted(lim.items()) if k.startswith(str(h))]
        a.plot([p[0] for p in pts], [p[1] for p in pts], "-o", color=c, label=f"{h*FT/1000:.1f} kft ({h/1000:.0f} km), bare net flight thrust")
    a.set_xlabel("Mach"); a.set_ylabel("net thrust, lbf"); a.set_xlim(0, 1.25); a.legend(frameon=False, fontsize=7); a.set_title("Net thrust lapse with Mach and altitude", fontsize=9, color=MU)
    M = np.linspace(1.0, 1.6, 60); eta = 1 - 0.075*(M-1)**1.35
    b.plot(M, eta, color=BL, lw=2, label="η_r (MIL-E-5008B fit)")
    g = 1.4; pt_p0 = (1+0.2*M**2)**3.5; b.set_ylabel("recovery η_r"); b.set_xlabel("Mach")
    b2 = b.twinx(); b2.plot(M, pt_p0*eta, color=AM, lw=2, label="p_t2 / p_0 (with recovery)"); b2.plot(M, pt_p0, "--", color=AM, lw=1, label="p_t0 / p_0 (ideal)"); b2.set_ylabel("pressure ratio p_t2/p_0"); b2.grid(False); b2.spines["right"].set_visible(True)
    h1, l1 = b.get_legend_handles_labels(); h2, l2 = b2.get_legend_handles_labels(); b.legend(h1+h2, l1+l2, frameon=False, fontsize=7, loc="lower left")
    for m in (1.1, 1.2): b.axvline(m, color=BD, lw=1)
    b.set_title("Inlet total-pressure recovery and ram rise", fontsize=9, color=MU); fig.tight_layout(); return save(fig, "prop_lapse")

def _egt():
    """Net thrust sensitivity to the EGT cap: thrust and T/D against probe EGT cap, using the rig threshold table and the 4 km point."""
    t = facts.js("prop:propulsion/rig/out/rig.json")["thresholds"]; sens = facts.js("prop:propulsion/rig/out/rig.json")["egt_sens_N_per_K_4km"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.5))
    h = [x["h_m"]*FT/1000 for x in t]; w = 0.35; xs = np.arange(len(t))
    a.bar(xs-w/2, [x["shortfall_to_TD1"]*100 for x in t], w, color=BL, label="shortfall to T/D = 1.00"); a.bar(xs+w/2, [x["shortfall_to_TD105"]*100 for x in t], w, color=AM, label="shortfall to T/D = 1.05")
    a.set_xticks(xs); a.set_xticklabels([f"{x['h_m']*FT/1000:.1f} kft" for x in t]); a.axhline(0, color=MU, lw=1); a.set_ylabel("net-thrust shortfall tolerated, %"); a.legend(frameon=False, fontsize=8); a.set_title("How much thrust can be lost at M1.1 (Rev E drag)", fontsize=9, color=MU)
    b.plot(xs, [x["egt_cap_for_TD1_C"] for x in t], "-o", color=CO, label="probe EGT cap giving T/D = 1.00"); b.plot(xs, [x["egt_cap_for_TD105_C"] for x in t], "-o", color=VI, label="cap giving T/D = 1.05")
    b.axhline(750, color=MU, ls="--", lw=1); b.text(0.02, 752, "750 °C data-sheet limit", fontsize=8, color=MU); b.set_xticks(xs); b.set_xticklabels([f"{x['h_m']*FT/1000:.1f} kft" for x in t]); b.set_ylabel("probe EGT cap, °C"); b.legend(frameon=False, fontsize=8, loc="lower left")
    b.set_title("EGT cap that costs the margin (%.1f N/K at 4 km)" % sens, fontsize=9, color=MU); fig.tight_layout(); return save(fig, "prop_egt")

def _mc():
    """P10/P50/P90 of T/D from the propulsion Monte-Carlo (n = 400 decks per condition) and P(T/D >= 1) against altitude."""
    mc = facts.js(PW)["mc"]; fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.6))
    for M, c, dx in ((1.02, BL, -0.12), (1.1, AM, 0.0), (1.2, CO, 0.12)):
        hs = [3, 4, 5]
        k = lambda h, M=M: mc.get(f"{h}000_{M}") or mc.get(f"{h}000_{str(M)}")
        y = [k(h)["TD_P50"] for h in hs]; lo = [k(h)["TD_P50"]-k(h)["TD_P10"] for h in hs]; hi = [k(h)["TD_P90"]-k(h)["TD_P50"] for h in hs]
        a.errorbar([h*FT+dx for h in hs], y, yerr=[lo, hi], fmt="o-", color=c, capsize=3, label=f"M{M}")
        b.plot([h*FT for h in hs], [k(h)["P_TD_ge_1"]*100 for h in hs], "-o", color=c, label=f"M{M}")
    a.axhline(1, color=MU, lw=1.2); a.set_xlabel("altitude, kft"); a.set_ylabel("T/D, median with P10 to P90"); a.legend(frameon=False, fontsize=8); a.set_title("Pre-rig T/D distribution (propulsion thread, Rev E drag)", fontsize=9, color=MU)
    b.set_xlabel("altitude, kft"); b.set_ylabel("P(T/D ≥ 1), %"); b.set_ylim(0, 100); b.legend(frameon=False, fontsize=8); b.set_title("Probability that thrust exceeds drag", fontsize=9, color=MU)
    fig.tight_layout(); return save(fig, "prop_mc")

def _tornado():
    s = facts.js(PW)["sens_TD"]; b = s["base"]; d = sorted(s["rows"], key=lambda x: abs(x["hi"]-x["lo"])); fig, ax = plt.subplots(figsize=(7.4, 3.3))
    for i, x in enumerate(d):
        ax.barh(i, x["lo"]-b, left=b, color=TE); ax.barh(i, x["hi"]-b, left=b, color=CO)
    ax.set_yticks(range(len(d))); ax.set_yticklabels([x["name"] for x in d], fontsize=8); ax.axvline(b, color=TX, lw=1.2); ax.axvline(1, color=MU, ls="--"); ax.grid(axis="y", visible=False)
    ax.set_xlabel(f"T/D at M1.1, 4 km (base {b:.2f}; dashed = 1.0). Green: first value; red: second value"); return save(fig, "prop_tornado")

def _reheat():
    """Left: thrust ratio and wet T/D against reheat temperature (M1.1, 4 km, three efficiencies). Right: module mass stack."""
    cs = [c for c in facts.js(PR)["cases"] if c["M"] == 1.1 and c["h"] == 4000]; fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.8), gridspec_kw={"width_ratios": [1.1, 1]})
    for eta, ls, c in ((0.65, ":", MU), (0.8, "-", BL), (0.9, "--", TE)):
        r = sorted([x for x in cs if abs(x["eta"]-eta) < 1e-6], key=lambda x: x["Tt7"]); a.plot([x["Tt7"] for x in r], [x["TD_wet"] for x in r], ls, color=c, marker="o", label=f"T/D wet, η_b = {eta}")
    d = cs[0]["TD_dry"]; a.axhline(d, color=CO, lw=1.5); a.text(1700, d+0.02, ha="right", s= f"dry T/D = {d:.2f} (deck, Rev E drag)", fontsize=8, color=CO); a.axhline(1, color=MU, lw=1)
    a2 = a.twinx(); r = sorted([x for x in cs if abs(x["eta"]-0.8) < 1e-6], key=lambda x: x["Tt7"]); a2.plot([x["Tt7"] for x in r], [x["ratio"] for x in r], "-s", color=AM, label="thrust ratio F_wet/F_dry (η_b 0.8)"); a2.set_ylabel("thrust ratio"); a2.grid(False); a2.spines["right"].set_visible(True)
    a.set_ylim(0.95, 1.8); a.set_xlabel("reheat total temperature T_t7, K"); a.set_ylabel("T/D at M1.1, 13.1 kft"); h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels(); a.legend(h1+h2, l1+l2, frameon=False, fontsize=7, loc="upper left", ncol=2)
    m = facts.js(PM)["items"]; names = [k.split(" (")[0].split(",")[0][:40] for k in m]; vals = list(m.values()); left = 0
    cols = [BL, AM, TE, CO, VI, MU, "#8aa6e8", "#e8b45f", "#7cc8b8"]
    for i, (n, v) in enumerate(zip(names, vals)): b.barh(0, v, left=left, color=cols[i % len(cols)], label=f"{n} ({v:.2f})"); left += v
    b.barh(1, facts.js(PM)["fuel_20s_kg"], color=CO, label="fuel, 20 s"); b.set_yticks([0, 1]); b.set_yticklabels(["hardware", "fuel"]); b.set_xlabel("kg"); b.grid(axis="y", visible=False)
    b.legend(frameon=False, fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1); b.set_title("Reheat module mass stack (gross %.2f kg)" % facts.js(PM)["gross"], fontsize=9, color=MU)
    fig.tight_layout(); return save(fig, "prop_reheat")

def _fuel_burn():
    """Mission burn by phase (waterfall) with the tank requirement."""
    w = facts.js(PW); ph = w["burn_phases"]; fig, ax = plt.subplots(figsize=(7.6, 3.6)); cum = 0
    for i, p in enumerate(ph):
        ax.bar(i, p["kg"], bottom=cum, color=[BL, BL, AM, CO, CO, TE, TE, TE][i % 8]); ax.text(i, cum+p["kg"]+0.05, f"{p['kg']:.2f}", ha="center", fontsize=8); cum += p["kg"]
    ax.bar(len(ph), cum, color=MU); ax.text(len(ph), cum+0.05, f"{cum:.2f}", ha="center", fontsize=8, fontweight="bold")
    cl = facts.js("base:analysis/revF2_closure.json"); ax.axhline(cl["fuel_kg"], color=CO, ls="--"); ax.text(0, cl["fuel_kg"]+0.08, f"Rev F.2 bill fuel {cl['fuel_kg']:.1f} kg", fontsize=8, color=CO)
    ax.set_xticks(range(len(ph)+1)); ax.set_xticklabels([p["phase"].split(" (")[0].replace("Climb to 3,960 m and accelerate to M1.0+", "Climb + accel").replace("Return and descent idle/part power", "Return, descent").replace("Ground start + 30 s idle", "Start + idle")[:22] for p in ph] + ["Total"], rotation=35, ha="right", fontsize=8)
    ax.set_ylabel("cumulative fuel, kg"); ax.grid(axis="x", visible=False); ax.set_title("Mission fuel by phase, six-DOF baseline (4 km, 12 s dash)", fontsize=9, color=MU); return save(fig, "prop_fuelburn")

def _tank():
    """Tank volume against requirement: PR #82 shell-bump options and the Rev F.2 closure annulus-volume curve."""
    w = facts.js(PW)["tank"]; cl = facts.js("base:analysis/revF2_closure.json")["volume"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 3.6))
    opts = [("annulus\n3 mm wall", w["inputs"]["annulus_0.3_to_1.3_wall3mm_L"]), ("bump\n+2 mm", w["inputs"]["bump_2mm_L"]), ("bump\n+4 mm", w["inputs"]["bump_4mm_L"]), ("bump\n+6 mm", w["inputs"]["bump_6mm_L"]), ("bump\n+8 mm", w["inputs"]["bump_8mm_est_L"])]
    a.bar(range(len(opts)), [o[1] for o in opts], color=[MU, BL, BL, TE, TE]); a.set_xticks(range(len(opts))); a.set_xticklabels([o[0] for o in opts], fontsize=8)
    a.axhline(w["need_4p5_L"], color=AM, ls="--"); a.text(-0.4, w["need_4p5_L"]+0.1, "4.5 kg load: %.1f L" % w["need_4p5_L"], fontsize=8, color=AM); a.axhline(w["need_5p5_L"], color=CO, ls="--"); a.text(-0.4, w["need_5p5_L"]+0.1, "5.5 kg load: %.1f L" % w["need_5p5_L"], fontsize=8, color=CO)
    a.set_ylabel("usable volume, L"); a.grid(axis="x", visible=False); a.set_title("PR #82 F.1 geometry: shell-bump options", fontsize=9, color=MU)
    xs = [0, 3, 6]; ys = [cl["annulus_L_wall_0mm"], cl["annulus_L_wall_3mm"], cl["annulus_L_wall_6mm"]]; wall = np.linspace(0, 6.5, 50)
    co = np.polyfit(xs, ys, 2); b.plot(wall, np.polyval(co, wall), color=BL, lw=1.5, alpha=.6); b.plot(xs, ys, "o", color=BL, label="annulus volume (F.2 closure)")
    b.axhline(cl["required_L_with_3pct_ullage"], color=CO, ls="--", label="need %.2f L (5.2 kg + 3 %% ullage)" % cl["required_L_with_3pct_ullage"])
    b.plot([3], [w["inputs"]["annulus_0.3_to_1.3_wall3mm_L"]], "s", color=AM, label="PR #82 annulus, 3 mm wall (F.1 geometry)")
    b.set_xlabel("bag + shell wall thickness, mm"); b.set_ylabel("volume, L"); b.legend(frameon=False, fontsize=7); b.set_title("Rev F.2 closure: annulus volume against wall (curve is a quadratic through 3 points)", fontsize=8, color=MU)
    fig.tight_layout(); return save(fig, "prop_tank")

def _skin():
    """Adiabatic-wall (recovery) temperature against Mach at 3, 4, 5 km, turbulent r = Pr^(1/3) = 0.89 (ISA)."""
    Pr = 0.71; r = Pr**(1/3); M = np.linspace(0.6, 1.3, 50); fig, ax = plt.subplots(figsize=(7, 3.5))
    for h, c in ((3000, BL), (4000, AM), (5000, TE)):
        T0, _ = isa(h); Taw = T0*(1+r*0.2*M**2); ax.plot(M, Taw-273.15, color=c, label=f"{h*FT/1000:.1f} kft ({h/1000:.0f} km): T_aw")
    ax.axhline(40, color=CO, ls="--"); ax.text(0.61, 41.5, "DJI O4 Air Unit upper limit 40 °C (vendor)", fontsize=8, color=CO); ax.axhline(52, color=MU, ls=":"); ax.text(0.61, 53.5, "dash skin temperature quoted in avionics report: 52 °C", fontsize=8, color=MU)
    ax.set_xlabel("Mach"); ax.set_ylabel("recovery temperature, °C"); ax.legend(frameon=False, fontsize=8, loc="center left"); return save(fig, "prop_skin")

def _fuel_tornado():
    """Sensitivity of mission fuel (propulsion thread one-at-a-time), kg change from the 5.4 kg baseline."""
    d = sorted(facts.js(PW)["sens_fuel"], key=lambda x: abs(x["hi"]-x["lo"])); fig, ax = plt.subplots(figsize=(7.4, 3.2))
    for i, x in enumerate(d): ax.barh(i, x["lo"], color=TE); ax.barh(i, x["hi"], color=CO)
    ax.set_yticks(range(len(d))); ax.set_yticklabels([x["name"] for x in d], fontsize=8); ax.axvline(0, color=TX, lw=1.2); ax.grid(axis="y", visible=False)
    ax.set_xlabel("change in mission fuel, kg  (green: first value, red: second value)"); return save(fig, "prop_fueltornado")
