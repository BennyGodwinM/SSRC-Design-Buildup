"""Section 11B figures: active baseline candidate (facts.PFX / facts.REV_LABEL). Data: analysis/revG_*.json, analysis/revF2_*.json, engine_survey/out/revG_mc.json, invention dash_alt.json. Always compares G.0 with the F.2 reference."""
from ._style import *
from lib import facts
import numpy as np
KG = 2.2046226
G = "base:engine_survey/out/revG_mc.json"; RL = "Rev G.1"; P = "revG1"; G2 = "base:revG2/out/g2_mc.json"; MB = "base:revG2/out/mass_basis.json"
def make(which):
    style()
    if which == "g2prog":   # G.0 -> G.1 -> G.2 progression: bill, P50, P(<=25), dash, joint
        g = facts.js(G2); mb = facts.js(MB); b0 = facts.js("base:analysis/revG_budget.json")["total_kg"]; b1 = facts.js("base:analysis/revG1_budget.json")["total_kg"]
        fig, ax = plt.subplots(1, 3, figsize=(9.6, 3.5), gridspec_kw={"width_ratios": [1, 1.1, 1.3]})
        names = ["G.0", "G.1", "G.2\n(provisional)"]; col = [MU, BL, AM]
        v = [b0, b1, g["bill"]]; ax[0].bar(names, v, color=col)
        for i, x in enumerate(v): ax[0].text(i, x + .03, f"{x:.2f}", ha="center", fontsize=8)
        ax[0].axhline(25, color=CO, ls="--", lw=1); ax[0].set_ylim(23, 25.4); ax[0].set_ylabel("booked bill, kg"); ax[0].set_title("bill against 25 kg", fontsize=9); ax[0].grid(axis="x", visible=False)
        p50 = [facts.js("base:analysis/revG_mc_sens.json")["mtow"]["p50"], mb["bases"]["F_lumpy_policy_mean"]["p50"], g["bases"]["F_lumpy"]["p50"]]
        ax[1].bar(names, p50, color=col); ax[1].axhline(25, color=CO, ls="--", lw=1)
        for i, x in enumerate(p50): ax[1].text(i, x + .05, f"{x:.2f}", ha="center", fontsize=8)
        ax[1].set_ylim(23, 26.6); ax[1].set_ylabel("MTOW P50, kg"); ax[1].set_title("MTOW P50 (G.0 on its own older basis)", fontsize=8); ax[1].grid(axis="x", visible=False)
        jt = mb["joint_table"][0]; x = np.arange(3); w = .27
        rows = {"P(<=25 kg)": [None, jt["F_lumpy_policy_mean"]["p_mass"], g["bases"]["F_lumpy"]["p_le_25"]], "P(dash) mid": [None, jt["dash"][1], g["dash"][1]], "joint mass x dash (mid)": [None, jt["F_lumpy_policy_mean"]["joint"][1], g["bases"]["F_lumpy"]["joint_mass_dash"][1]], "joint with flame, wall, eff.": [None, None, g["bases"]["F_lumpy"]["joint_all"][1]]}
        for k, (lab, vals) in enumerate(rows.items()):
            for j in (1, 2):
                if vals[j] is not None: ax[2].bar(k + (j-1.5)*.38, 100*vals[j], .36, color=col[j]); ax[2].text(k + (j-1.5)*.38, 100*vals[j] + 1.5, f"{100*vals[j]:.0f}", ha="center", fontsize=8)
        ax[2].set_xticks(range(4)); ax[2].set_xticklabels(["P(<=25 kg)", "P(dash)\n(mid)", "joint\nmass x dash", "joint with\nflame, wall,\nefficiency"], fontsize=6.5); ax[2].set_ylim(0, 100); ax[2].set_ylabel("probability, %"); ax[2].set_title("G.1 (blue) against G.2 (amber), basis F", fontsize=8); ax[2].grid(axis="x", visible=False)
        fig.tight_layout(); return save(fig, "revg_g2prog")
    if which == "g2joint":   # joint by mass basis and Reynolds loss, with and without the assumed factors
        g = facts.js(G2); fig, ax = plt.subplots(figsize=(8.0, 3.6)); x = np.arange(3); w = .13
        cols = {"F_lumpy": BL, "D_policy": AM, "A_flat0.77": MU}; nm = {"F_lumpy": "basis F (lumpy, recommended)", "D_policy": "basis D (smooth policy growth)", "A_flat0.77": "basis A (old flat 0.77 kg, retired)"}
        for i, (b, c) in enumerate(cols.items()):
            ax.bar(x + (i*2-2.5)*w + w/2 - w/2, [100*v for v in g["bases"][b]["joint_mass_dash"]], w, color=c, alpha=.45, label=nm[b] + ": mass x dash")
            ax.bar(x + (i*2-1.5)*w + w/2 - w/2, [100*v for v in g["bases"][b]["joint_all"]], w, color=c, label=nm[b] + ": with flame, wall, efficiency")
        ax.set_xticks(x + -w); ax.set_xticklabels(["no Reynolds loss", "mid", "full"]); ax.set_ylabel("joint probability, %"); ax.set_ylim(0, 100); ax.legend(frameon=False, fontsize=6.5, loc="upper center", bbox_to_anchor=(.5, -.12), ncol=2); ax.grid(axis="x", visible=False); return save(fig, "revg_g2joint")
    if which == "g2td":   # chain rows at 3 to 6 km: Rev G.1 against Rev G.2 (analysis/revG1_perf.json, analysis/revG2_perf.json)
        r1 = facts.js("base:analysis/revG1_perf.json")["rows"]; r2 = facts.js("base:analysis/revG2_perf.json")["rows"]
        fig, (a, b) = plt.subplots(1, 2, figsize=(8.4, 3.5))
        for M, c in ((1.02, TE), (1.1, BL), (1.2, AM)):
            for rows, ls, lab in ((r1, "--", "G.1"), (r2, "-", "G.2 (provisional)")):
                rr = [r for r in rows if abs(r["M"] - M) < 1e-6]; hs = [r["h"]/1000 for r in rr]
                a.plot(hs, [r["TD_cfd"] for r in rr], ls, marker="o", color=c, label=f"{lab}, M{M}"); b.plot(hs, [100*r["P_TD_ge_1"] for r in rr], ls, marker="o", color=c, label=f"{lab}, M{M}")
        a.axhline(1, color=CO, ls=":", lw=1); a.set_xlabel("altitude, km"); a.set_ylabel("T/D (CFD-based drag)"); b.set_xlabel("altitude, km"); b.set_ylabel("P(T/D >= 1), %"); b.set_ylim(0, 100)
        a.legend(frameon=False, fontsize=6, ncol=1); fig.tight_layout(); return save(fig, "revg_g2td")
    if which == "g2movers":
        g = facts.js(G2); m = sorted(g["movers_mid_reynolds_basisF"], key=lambda r: r["d_joint"]); base = g["base_joint_F_mid"]
        fig, ax = plt.subplots(figsize=(8.0, 4.2)); ax.barh([r["lever"] for r in m], [100*r["d_joint"] for r in m], color=[TE if r["d_joint"] > 0 else CO for r in m])
        ax.axvline(0, color=TX, lw=.8); ax.set_xlabel(f"change in joint probability, points (base {100*base:.0f} % at mid Reynolds loss, basis F)"); ax.tick_params(axis="y", labelsize=6.5); ax.grid(axis="y", visible=False); return save(fig, "revg_g2movers")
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
        jt = facts.js(MB)["joint_table"]; lab = ["G.1 bill", "+ structure firm, fins out\n(28 kPa input)", "+ shell-as-structure\n(conditional)", "G.2 candidate\n(structure, up-fin patch,\ntank 5.0, no M5)", "+ M5 0.5 m module\n(unproven)", "+ tank 5.0 kg\n(not credible yet)", "+ tank 4.5 kg\n(not credible yet)"]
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
