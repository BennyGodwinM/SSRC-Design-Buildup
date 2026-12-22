"""Section 11B figures: active baseline candidate (facts.PFX / facts.REV_LABEL). Data: analysis/revG_*.json, analysis/revF2_*.json, engine_survey/out/revG_mc.json, invention dash_alt.json. Always compares G.0 with the F.2 reference."""
from ._style import *
from lib import facts
import numpy as np
KG = 2.2046226
G = "base:engine_survey/out/revG_mc.json"; RL = facts.REV_LABEL; P = facts.PFX; MB = "base:revG2/out/mass_basis.json"
def make(which):
    style()
    if which == "bill":
        g = facts.js(f"base:analysis/{P}_budget.json"); f = facts.js("base:analysis/revF2_budget.json")
        names = [x["name"] for x in g["groups"]]; fm = {x["name"]: x["kg"] for x in f["groups"]}
        y = np.arange(len(names))[::-1]; fig, ax = plt.subplots(figsize=(7.4, 4.0))
        ax.barh(y + .2, [fm.get(n, 0)*KG for n in names], .38, color=MU, alpha=.55, label=f'Rev F.2 reference, {f["total_kg"]*KG:.1f} lb ({f["total_kg"]:.2f} kg)')
        ax.barh(y - .2, [x["kg"]*KG for x in g["groups"]], .38, color=BL, label=f'{RL}, {g["total_kg"]*KG:.1f} lb ({g["total_kg"]:.2f} kg)')
        ax.set_yticks(y); ax.set_yticklabels(names, fontsize=8); ax.set_xlabel("mass, lb"); ax.grid(axis="y", visible=False); ax.legend(frameon=False, fontsize=8, loc="lower right"); return save(fig, "revg_bill")
    if which == "pdash":
        d = facts.js(G)["dash"]; fig, (a, b) = plt.subplots(1, 2, figsize=(8.2, 3.6))
        for M, c in (("1.02", TE), ("1.05", BL), ("1.1", AM)):
            hs = [8, 9, 10]; a.plot(hs, [100*d[f"{M}_{h}000"]["p_dash"] for h in hs], "-o", color=c, label=f"{RL}, M {M}")
            b.errorbar(hs, [d[f"{M}_{h}000"]["td_p50"] for h in hs], yerr=[[d[f"{M}_{h}000"]["td_p50"] - d[f"{M}_{h}000"]["td_p10"] for h in hs], [0]*3], fmt="-o", color=c, capsize=3, label=f"M {M} (P50, bar to P10)")
        a.set_xlabel("dash altitude, km"); a.set_ylabel("P(T/D >= 1), %"); a.set_ylim(40, 100); a.legend(frameon=False, fontsize=7)
        b.axhline(1, color=CO, ls="--", lw=1); b.set_xlabel("dash altitude, km"); b.set_ylabel("T/D with reheat"); b.legend(frameon=False, fontsize=7); fig.tight_layout(); return save(fig, "revg_pdash")
    if which == "alt":
        da = facts.js("inv:invention/out/dash_alt.json"); fig, ax = plt.subplots(figsize=(7.2, 3.6))
        ax.plot([h/1000 for h in da["HS"]], [100*da["P"][f"1.1_{h}"] for h in da["HS"]], "-o", color=MU, label="F.2 P1000 dry, M 1.1 (altitude study, PR #91)")
        d = facts.js(G)["dash"]; ax.plot([8, 9, 10], [100*d[f"1.1_{h}000"]["p_dash"] for h in (8, 9, 10)], "-s", color=BL, label=f"{RL} P550 + reheat, M 1.1")
        ax.plot([8, 9, 10], [100*d[f"1.05_{h}000"]["p_dash"] for h in (8, 9, 10)], "-D", color=AM, label=f"{RL} P550 + reheat, M 1.05 (target)")
        ax.axvspan(8, 9, color=TE, alpha=.12); ax.text(8.05, 12, "selected\n8 to 9 km", fontsize=8, color=TE)
        ax.set_xlabel("dash altitude, km"); ax.set_ylabel("P(T/D >= 1), %"); ax.legend(frameon=False, fontsize=7, loc="center right"); return save(fig, "revg_alt")
    if which == "mc":
        m = facts.js(f"base:analysis/{P}_mc_sens.json"); mb = facts.js(MB)["bases"]; f = facts.js("base:analysis/revF2_mc_sens.json")["mtow"]; s = sorted(m["sens_mtow"], key=lambda x: x["swing_mtow_kg"])
        fig, (a, b) = plt.subplots(1, 2, figsize=(8.8, 3.8), gridspec_kw={"width_ratios": [1.25, 1]})
        rows = [("F.2 reference (reve_f_mc)", f, MU), ("A closure-style, retired", mb["A_closure_flat0.77"], MU), ("B reve_f_mc as written, retired", mb["B_mc_asis"], MU), ("D policy growth, rigid", mb["D_policy_growth"], AM), (f"F lumpy growth: {RL} basis", mb["F_lumpy_policy_mean"], BL)]
        for i, (lab, qq, c) in enumerate(rows):
            a.plot([qq["p10"], qq["p90"]], [i, i], color=c, lw=6, alpha=.4, solid_capstyle="butt"); a.plot([qq["p50"]], [i], "o", color=c)
            a.text(qq["p90"] + .1, i, f'P50 {qq["p50"]:.2f}' + (f', P(<=25) {100*qq["p_le_25"]:.0f} %' if "p_le_25" in qq else ""), va="center", fontsize=7)
        a.axvline(25, color=CO, ls="--", lw=1.3); a.text(25, len(rows) - .35, "25 kg rule", color=CO, fontsize=8, ha="right")
        a.set_yticks(range(len(rows))); a.set_yticklabels([r[0] for r in rows], fontsize=7); a.set_ylim(-.5, len(rows)); a.set_xlim(22.5, 32); a.set_xlabel("MTOW, kg (bar P10 to P90, dot P50)"); a.grid(axis="y", visible=False)
        b.barh([x["driver"].replace(" +/-10 %", "") for x in s], [x["swing_mtow_kg"]*KG for x in s], color=CO); b.set_xlabel("MTOW swing for +/-10 % of group, lb"); b.grid(axis="y", visible=False); b.tick_params(axis="y", labelsize=7); fig.tight_layout(); return save(fig, "revg_mc")
    if which == "basis":
        d = facts.js(MB)["p_le_25_vs_growth_mean"]; g = [float(k) for k in d]; fig, ax = plt.subplots(figsize=(7.0, 3.4))
        ax.plot(g, [100*v for v in d.values()], "-o", color=BL)
        for k, lab in ((0.77, "A: 57 % (F.2 constant)"), (1.74, "D: 13 %")): ax.annotate(lab, (k, 100*d[f"{k:.2f}"]), xytext=(k + .08, 100*d[f"{k:.2f}"] + 8), fontsize=8, arrowprops=dict(arrowstyle="-", color=MU))
        ax.axvline(facts.val("mb.growth"), color=CO, ls="--", lw=1); ax.text(facts.val("mb.growth") - .03, 85, "policy growth\n1.74 kg", fontsize=8, color=CO, ha="right")
        ax.set_xlabel("mean growth added to the bill rows, kg"); ax.set_ylabel("P(MTOW <= 25 kg), %"); ax.set_ylim(0, 100); return save(fig, "revg_basis")
    if which == "movers":
        jt = facts.js(MB)["joint_table"]; lab = ["G.1 bill", "+ structure firm, fins out\n(28 kPa input)", "+ shell-as-structure\n(conditional)", "+ M5 0.5 m module\n(unproven)", "+ tank 5.0 kg\n(not credible yet)", "+ tank 4.5 kg\n(not credible yet)"]
        fig, ax = plt.subplots(figsize=(8.0, 3.8)); x = np.arange(len(jt)); w = .27
        for k, (nm, c) in enumerate((("none", TE), ("mid", BL), ("full", AM))): ax.bar(x + (k-1)*w, [100*r["F_lumpy_policy_mean"]["joint"][k] for r in jt], w, color=c, label=f"Reynolds loss: {nm}")
        ax.plot(x, [100*r["A_closure_flat0.77"]["joint"][1] for r in jt], "k_", ms=18, mew=2, label="old basis A (mid), retired")
        ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=6.5); ax.set_ylabel("joint P(MTOW<=25 kg and dash), %"); ax.set_ylim(0, 100); ax.legend(frameon=False, fontsize=7, loc="upper left"); ax.grid(axis="x", visible=False); return save(fig, "revg_movers")
    if which == "reheat":
        d = facts.js(G)["dash"]; fig, (a, b) = plt.subplots(1, 2, figsize=(8.2, 3.5))
        T = np.linspace(1000, 2300, 60)
        for T5, c in ((900, TE), (1000, BL), (1100, AM)): a.plot(T, np.sqrt(T/T5), color=c, label=f"T_t5 = {T5} K (turbine exit, illustrative)")
        a.axvline(2000, color=CO, ls="--", lw=1); a.text(2005, 1.02, "2000 K", color=CO, fontsize=8); a.set_xlabel("reheat total temperature T_t7, K"); a.set_ylabel("ideal thrust ratio sqrt(T_t7 / T_t5)"); a.legend(frameon=False, fontsize=7)
        ks = [(M, h) for M in ("1.02", "1.05", "1.1") for h in (8, 9, 10)]
        b.bar(range(9), [d[f"{M}_{h}000"]["gain_cycle"] for M, h in ks], color=[BL if M == "1.05" else MU for M, h in ks]); b.set_xticks(range(9)); b.set_xticklabels([f"M{M}\n{h} km" for M, h in ks], fontsize=6); b.set_ylim(1, 1.8)
        b.set_ylabel("cycle reheat gain (before realisation factor)"); b.grid(axis="x", visible=False); fig.tight_layout(); return save(fig, "revg_reheat")
    if which == "joint":
        jt = facts.js(MB)["joint_table"][0]; dsh = jt["dash"]; pf = jt["F_lumpy_policy_mean"]["p_mass"]; pa = jt["A_closure_flat0.77"]["p_mass"]
        lab = ["P(dash)\nM1.05, 8 km, mid", "P(MTOW<=25 kg)\nbasis F (reviewed)", "joint, basis F\n(reviewed, mid)", "P(MTOW<=25 kg)\nbasis A (retired)", "joint, basis A\n(optimistic, mid)"]
        v = [dsh[1], pf, jt["F_lumpy_policy_mean"]["joint"][1], pa, jt["A_closure_flat0.77"]["joint"][1]]; fig, ax = plt.subplots(figsize=(7.2, 3.4)); ax.bar(range(5), [100*x for x in v], color=[BL, AM, CO, MU, MU])
        for i, x in enumerate(v): ax.text(i, 100*x + 1.5, f"{100*x:.0f} %", ha="center", fontsize=9)
        ax.axhspan(63, 77, color=TE, alpha=.15); ax.text(4.45, 70, "claimed 63 to 77 %\n(Rev G.0 thread: unbooked\nlevers, no Reynolds loss)", fontsize=7, color=TE, ha="right", va="center")
        ax.set_xticks(range(5)); ax.set_xticklabels(lab, fontsize=7); ax.set_ylabel("probability, %"); ax.set_ylim(0, 100); ax.grid(axis="x", visible=False); return save(fig, "revg_joint")
