"""Programme-level figures (cost and risk functions converted to Rev G.0/G.1): risk matrix, six-DOF block diagram and modes, cost and schedule, test ladder, CAD sheet census.
All data come from JSON (cost alias, sixdof alias, cad alias, analysis/revF2_*.json) except the risk register, which is the
assessed list in RISKS below (likelihood and consequence are judgements; the notes say which come from data)."""
from ._style import *
from lib import facts
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
import numpy as np
LB = 2.2046226
COST = "cost:cost/out/results.json"
SD = "sixdof:analysis/sixdof/"
OPT = (("G-L", "Lean test, 1 airframe", BL), ("G-L2", "Lean test, 2 airframes", TE), ("G-F", "Full test, 2 airframes (baseline)", AM), ("G-F3", "Full test, 3 airframes", CO))
# id, short name, likelihood 1-5, consequence 1-5  (scales in section 21.2). Keep in step with the table in content/21_risks.md.
RISKS = [("R01", "MTOW above 25 kg rule", 5, 5), ("R02", "Fuel need above tank", 4, 4), ("R03", "Dash probability (gain, rating unmeasured)", 3, 5),
         ("R04", "Drag above CFD (pod, bays)", 3, 4), ("R05", "Liftoff speed / rotation", 4, 3), ("R06", "Landing roll and flare", 4, 4),
         ("R07", "SAS plant moment mismatch", 3, 4), ("R08", "Failure departure, no FDI", 3, 5), ("R09", "Dutch-roll damping at dash", 3, 3),
         ("R10", "Flutter, GVT not run", 2, 5), ("R11", "Hot section heats avionics", 3, 3), ("R12", "Structure proof failure", 2, 4),
         ("R13", "No airspace route (4-5 km, 9 km)", 4, 5), ("R14", "Crew hours drive schedule", 4, 3), ("R15", "Cost basis mostly assumed", 3, 3),
         ("R16", "Airframe or engine loss in test", 4, 4), ("R17", "CAD and models one rev behind", 4, 2), ("R18", "Source files disagree", 3, 2),
         ("R19", "Gate A: burner bench fails", 3, 5), ("R20", "Gate B: 6 % rating not realised", 4, 4), ("R21", "Own controller will not run P550", 3, 4)]
def _band(s): return CO if s >= 15 else (AM if s >= 8 else TE)
def make(which):
    style()
    if which == "risk_matrix":
        fig, ax = plt.subplots(figsize=(7.4, 5.4))
        for L in range(1, 6):
            for C in range(1, 6):
                ax.add_patch(Rectangle((C-.5, L-.5), 1, 1, color=_band(L*C), alpha=.22, lw=0))
                ax.text(C+.44, L-.44, str(L*C), fontsize=6.5, color=MU, ha="right", va="bottom")
        cell = {}
        for r in RISKS: cell.setdefault((r[2], r[3]), []).append(r[0])
        for (L, C), ids in cell.items():
            for i, k in enumerate(ids):
                ax.text(C-.4+.42*(i % 2), L+.28-.2*(i//2), k, fontsize=8, fontweight="bold", color=TX, ha="left", va="center")
        ax.set_xlim(.5, 5.5); ax.set_ylim(.5, 5.5); ax.set_xticks(range(1, 6)); ax.set_yticks(range(1, 6)); ax.grid(False)
        ax.set_xticklabels(["1 minor", "2 moderate", "3 serious", "4 severe", "5 loss/rule"], fontsize=8)
        ax.set_yticklabels(["1 rare", "2 unlikely", "3 possible", "4 likely", "5 near-certain"], fontsize=8)
        ax.set_xlabel("consequence"); ax.set_ylabel("likelihood"); ax.set_title("Rev G risk matrix (21 risks), score = L x C (red 15+, amber 8-14, teal below 8)", fontsize=9, color=TX)
        return save(fig, "prog_risk_matrix")
    if which == "risk_rank":
        d = sorted(RISKS, key=lambda r: r[2]*r[3]); fig, ax = plt.subplots(figsize=(7.2, 5))
        ax.barh([f"{r[0]} {r[1]}" for r in d], [r[2]*r[3] for r in d], color=[_band(r[2]*r[3]) for r in d])
        for i, r in enumerate(d): ax.text(r[2]*r[3]+.3, i, f"{r[2]} x {r[3]}", va="center", fontsize=7.5, color=MU)
        ax.axvline(15, color=CO, ls="--", lw=1); ax.axvline(8, color=AM, ls="--", lw=1); ax.set_xlabel("risk score L x C"); ax.grid(axis="y", visible=False); return save(fig, "prog_risk_rank")
    if which == "eom":
        fig, ax = plt.subplots(figsize=(8, 3.9)); ax.set_xlim(0, 16); ax.set_ylim(0, 7.8); ax.axis("off")
        def box(x, y, w, h, t, c=BL):
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15", fc="white", ec=c, lw=1.5)); ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=6.6, color=TX)
        def arr(x0, y0, x1, y1, t="", c=MU):
            ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9, color=c, lw=1.2))
            if t: ax.text((x0+x1)/2, (y0+y1)/2+.2, t, fontsize=6.8, color=MU, ha="center")
        box(.2, 5.6, 2.8, 1.5, "Autopilot / mission\nguidance (harness)", VI); box(3.8, 5.6, 2.8, 1.5, "SAS: pitch, roll, yaw\nloops + alpha limiter", BL)
        box(7.4, 5.6, 2.3, 1.5, "Servos\nrate + position limit", TE); box(10.5, 5.6, 2.6, 1.5, "Aero database\nCFD + VLM, M, a, b, d", AM)
        box(10.5, 3.3, 2.6, 1.5, "Engine deck\nthrust, fuel flow, lag", AM); box(10.5, 1.0, 2.6, 1.5, "Gear\nspring-damper, brakes", AM)
        box(13.7, 2.9, 2.1, 2.5, "Rigid body\nm(dv/dt+w x v)=F\nIdw/dt+w x Iw=M\nquaternion", CO)
        box(.2, 1.0, 2.8, 1.5, "Sensors\ngyro, vane, noise", VI); box(3.8, 1.0, 2.8, 1.5, "Atmosphere, wind,\nturbulence", VI)
        for a, b in (((3.0, 6.35), (3.8, 6.35)), ((6.6, 6.35), (7.4, 6.35)), ((9.7, 6.35), (10.5, 6.35))): arr(*a, *b)
        arr(13.1, 6.1, 14.6, 5.4, "F, M"); arr(13.1, 4.05, 13.7, 4.05); arr(13.1, 1.75, 14.2, 2.9); arr(6.6, 2.2, 10.5, 3.9, "gusts"); ax.plot([14.75, 14.75, 1.6, 1.6], [2.9, .3, .3, 1.0], color=CO, lw=1.2); arr(1.6, .3, 1.6, 1.0, "", CO); ax.text(8, .42, "states (v, w, q, h)", fontsize=6.8, color=CO, ha="center")
        arr(1.6, 2.5, 1.6, 5.6)
        ax.set_title("Six-DOF simulation structure (src/ssrc/sixdof: vehicle, aero, env, sim, ctrl, mission)", fontsize=9, color=TX); return save(fig, "prog_eom")
    if which == "modes":
        lm = facts.js(SD + "linear_modes.json") or []; fig, axs = plt.subplots(1, 2, figsize=(8, 3.4))
        cols = {"sp": BL, "ph": TE, "dr": CO}; lab = {"sp": "short period", "ph": "phugoid", "dr": "Dutch roll"}; seen = set()
        for x in lm:
            for k in ("sp", "ph", "dr"):
                if k in x:
                    axs[0].scatter(x["M"], x[k]["wn"], color=cols[k], s=26, label=None if k in seen else lab[k]); axs[1].scatter(x["M"], x[k]["zeta"], color=cols[k], s=26); seen.add(k)
        axs[0].set_yscale("log"); axs[0].set_xlabel("Mach"); axs[0].set_ylabel("natural frequency, rad/s (open loop)"); axs[0].legend(frameon=False, fontsize=8)
        axs[1].axhline(.35, color=MU, ls="--", lw=1); axs[1].text(.1, .37, "typical RC target 0.35", fontsize=7, color=MU); axs[1].set_xlabel("Mach"); axs[1].set_ylabel("damping ratio, open loop"); axs[1].set_ylim(0, 1)
        fig.suptitle("Linearised modes on the Rev E.6/F.1 vehicle (PR #80 linear_modes.json)", fontsize=9); fig.tight_layout(); return save(fig, "prog_modes")
    if which == "takeoff":
        t = facts.js(SD + "takeoff_study_F1.json") or []; fig, ax = plt.subplots(figsize=(7.2, 3.6)); t = t[::-1]
        ax.barh([x[0] for x in t], [x[1] for x in t], color=[TE if x[1] <= 130 else (AM if x[1] <= 145 else CO) for x in t])
        for i, x in enumerate(t): ax.text(x[1]+1, i, f"{x[1]:.0f} kt, {x[2]:.0f} ft ({x[1]*.5144:.0f} m/s, {x[2]*.3048:.0f} m)", va="center", fontsize=7.2, color=MU)
        ax.axvline(112, color=MU, ls="--", lw=1); ax.text(112.5, len(t)-.45, "gear-thread 112 kt", fontsize=7, color=MU); ax.set_xlim(90, 215); ax.set_xlabel("liftoff speed, kt (six-DOF F.1 takeoff study)"); ax.grid(axis="y", visible=False); return save(fig, "prog_takeoff")
    if which == "fail":
        f = facts.js(SD + "failures.json") or {}; names = list(f)[::-1]; fig, ax = plt.subplots(figsize=(7.2, 4.4))
        ax.barh(range(len(names)), [1]*len(names), color=[CO if f[n]["departed"] else TE for n in names]); ax.set_yticks(range(len(names))); ax.set_yticklabels(names, fontsize=7.5)
        for i, n in enumerate(names): ax.text(.5, i, ("DEPARTS" if f[n]["departed"] else "holds") + f"   max |a| {f[n]['max_alpha']:.0f} deg, max phi {f[n]['max_phi']:.0f} deg", ha="center", va="center", fontsize=7, color="white" if f[n]["departed"] else TX)
        ax.set_xticks([]); ax.grid(False); nd = sum(1 for n in names if f[n]["departed"]); ax.set_title(f"{nd} of {len(names)} injected failures depart (no FDI modelled)", fontsize=9, color=TX); return save(fig, "prog_fail")
    if which == "fuel":
        fs = facts.js(SD + "fuel_study.json") or {}; fig, ax = plt.subplots(figsize=(7.4, 3.5)); n = list(fs)
        ax.bar(range(len(n)), [fs[k]["fuel_burn_kg"]*LB for k in n], color=[CO if fs[k]["fuel_end"] <= 0 else BL for k in n])
        for i, k in enumerate(n): ax.text(i, fs[k]["fuel_burn_kg"]*LB+.2, f'{fs[k]["fuel_burn_kg"]*LB:.1f} lb\n({fs[k]["fuel_burn_kg"]:.2f} kg)' + ("\nran dry" if fs[k]["fuel_end"] <= 0 else ""), ha="center", fontsize=7)
        tank = facts.get("fuel.tank") or 5.2
        for v, c, t in ((4.5, MU, "tank F.1 4.5 kg"), (tank, TE, f"tank F.2 {tank:.1f} kg")): ax.axhline(v*LB, color=c, ls="--", lw=1.4); ax.text(len(n)-.5, v*LB+.15, t, ha="right", fontsize=7.5, color=c)
        ax.set_xticks(range(len(n))); ax.set_xticklabels([k.replace(", ", ",\n", 1) for k in n], fontsize=6.8); ax.set_ylim(0, 18); ax.set_ylabel("fuel burned to landing, lb (7.2 kg = ran dry)"); return save(fig, "prog_fuel")
    if which == "hours":
        d = facts.js(COST); fig, ax = plt.subplots(1, 2, figsize=(8, 3.5))
        for k, n, c in OPT:
            s = d["options"][k]["sweep_hours"]; ax[0].plot([x["hrs_wk"] for x in s], [x["end"]/52.18 for x in s], "-o", color=c, label=n, ms=4); ax[1].plot([x["hrs_wk"] for x in s], [x["cost"]/1000 for x in s], "-o", color=c, ms=4)
        for a in ax: a.set_xlabel("hours per person per week (3 people)"); a.set_xscale("log"); a.set_xticks([5, 10, 20, 40, 60]); a.set_xticklabels(["5", "10", "20", "40", "60"])
        ax[0].axvline(20, color=MU, ls=":", lw=1); ax[1].axvline(20, color=MU, ls=":", lw=1); ax[0].set_ylabel("deterministic completion, years from 2026-12-28"); ax[1].set_ylabel("deterministic cost, $k"); ax[0].legend(frameon=False, fontsize=7.5)
        fig.tight_layout(); return save(fig, "prog_hours")
    if which == "scatter":
        d = facts.js(COST); fig, ax = plt.subplots(figsize=(7.2, 4.2))
        for k, n, c in OPT:
            o = d["options"][k]; x0, x1, xm = [o["cost"][q]/1000 for q in ("p10", "p80", "p50")]; y0, y1, ym = [o["end"][q]/52.18 for q in ("p10", "p80", "p50")]
            ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fc=c, alpha=.14, ec=c)); ax.plot([xm], [ym], "o", color=c, ms=7); ax.text(xm, ym+.12, f"{k}", ha="center", fontsize=8, color=c, fontweight="bold")
        f = (d.get("f2") or {}).get("options", {}).get("D-F")
        if f:
            x0, x1, xm = [f["cost"][q]/1000 for q in ("p10", "p80", "p50")]; y0, y1, ym = [f["end"][q]/52.18 for q in ("p10", "p80", "p50")]
            ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, fc="none", ec=MU, ls="--")); ax.plot([xm], [ym], "s", color=MU, ms=6); ax.text(xm, y0-.18, "Rev F.2 D-F (comparison)", ha="center", fontsize=7.5, color=MU)
        ax.set_xlabel("cost, $k (box = P10 to P80, dot = P50)\nRev G.0 options; grey dashed = Rev F.2 D-F, same model", fontsize=8.5); ax.set_ylabel("program over, years from start", fontsize=8.5); return save(fig, "prog_scatter")
    if which == "milestones":
        d = facts.js(COST); o = d["options"]["G-F"]["milestones"]; names = list(o)[::-1]; fig, ax = plt.subplots(figsize=(7.4, 3.6))
        for i, n in enumerate(names):
            m = o[n]; ax.plot([m["p10"], m["p80"]], [i, i], color=BL, lw=5, alpha=.35, solid_capstyle="butt"); ax.plot([m["p50"]], [i], "o", color=AM); ax.plot([m["det"]], [i], "|", color=TX, ms=10)
            ax.text(m["p80"]+2, i, f'{m["p50_date"][:7]}', va="center", fontsize=7, color=MU)
        ax.set_yticks(range(len(names))); ax.set_yticklabels(names, fontsize=7.5); ax.set_xlabel("weeks from 2026-12-28 (bar = P10 to P80, dot = P50, tick = deterministic; G-F, 2 airframes, 3 x 20 h/week; Rev G.0 incl. gates A and B)"); ax.set_xlim(0, 300); ax.grid(axis="y", visible=False); return save(fig, "prog_milestones")
    if which == "airframes":
        d = facts.js(COST)["airframe_trade"]; fig, ax = plt.subplots(1, 2, figsize=(8, 3.5))
        for lv, c, n in (("L", BL, "lean test"), ("F", AM, "full test")):
            r = [x for x in d if x["level"] == lv]; A = [x["airframes"] for x in r]
            ax[0].plot(A, [x["p_success_modal"]*100 for x in r], "-o", color=c, ms=4, label=n + ", modal rates"); ax[0].plot(A, [x["p_success"]*100 for x in r], "--s", color=c, ms=3.5, alpha=.7, label=n + ", rate uncertainty")
            ax[1].plot(A, [x["cost_per_success"]/1000 for x in r], "-o", color=c, ms=4, label=n)
        ax[0].set_ylabel("P(Boom attempt flown), %"); ax[1].set_ylabel("cost per successful attempt, $k (P50 cost / P)"); ax[0].legend(frameon=False, fontsize=7)
        for a in ax: a.set_xlabel("airframe sets"); a.set_xticks([1, 2, 3, 4, 5]); a.axvline(2, color=MU, ls=":", lw=1)
        ax[1].legend(frameon=False, fontsize=7.5); fig.tight_layout(); return save(fig, "prog_airframes")
    if which == "ladder":
        d = facts.js(COST)["options"]["G-F"]["tasks"]; ids = [("T21", "Rig Phase A: engine accepted"), ("T25", "GATE A: afterburner bench"), ("T27", "GATE B: rating test"), ("T37", "Proof tests"), ("T41", "Weigh, CG, GVT"), ("T42", "Taxi, brakes, ground run"), ("T43", "Readiness review"),
            ("T50", "Flight campaign S0-S7"), ("T51n", "Boom 30-day notice"), ("T52", "Boom attempt")]
        tm = {t["id"]: t for t in d}; fig, ax = plt.subplots(figsize=(7.6, 4.3))
        for i, (k, n) in enumerate(ids[::-1]):
            t = tm[k]; ax.barh(i, t["f80"]-t["f10"], left=t["f10"], color=BL, alpha=.3, height=.5); ax.plot([t["f50"]], [i], "o", color=AM); ax.text(t["f80"]+2, i, f'{t["f50_date"]}', va="center", fontsize=7, color=MU)
        ax.set_yticks(range(len(ids))); ax.set_yticklabels([n for _, n in ids[::-1]], fontsize=8); ax.set_xlabel("task finish, weeks from 2026-12-28 (bar P10 to P80, dot P50; cost model G-F, 2 airframes)"); ax.grid(axis="y", visible=False); ax.set_xlim(20, 300); return save(fig, "prog_ladder")
    if which == "learning":
        n = np.arange(1, 11); fig, ax = plt.subplots(figsize=(6.4, 3.3))
        for r, c in ((.7, CO), (.8, AM), (.9, BL)): ax.plot(n, n**(np.log(r)/np.log(2)), "-o", color=c, ms=3.5, label=f"{int(r*100)} % curve (b = {np.log(r)/np.log(2):.2f})")
        ax.set_xlabel("unit number n"); ax.set_ylabel("unit hours relative to unit 1"); ax.legend(frameon=False, fontsize=8); ax.set_title("Wright learning curve T_n = T_1 n^b", fontsize=9, color=TX); return save(fig, "prog_learning")
    if which == "pert":
        x = np.linspace(0, 1, 300); a, m, b = 0, .3, 1; fig, ax = plt.subplots(figsize=(6.4, 3.3))
        tri = np.where(x < m, 2*x/(m*(b-a)), 2*(b-x)/((b-m)*(b-a))); al = 1+4*(m-a)/(b-a); be = 1+4*(b-m)/(b-a)
        from math import gamma
        pdf = x**(al-1)*(1-x)**(be-1)*gamma(al+be)/(gamma(al)*gamma(be))
        ax.plot(x, tri, color=BL, label="triangular (cost model)"); ax.plot(x, pdf, color=AM, label="PERT beta (lambda = 4)"); ax.axvline(m, color=MU, ls=":", lw=1); ax.axvline((a+4*m+b)/6, color=AM, ls="--", lw=1)
        ax.set_xlabel("normalised duration (0 = optimistic, 1 = pessimistic)"); ax.set_ylabel("density"); ax.legend(frameon=False, fontsize=8); return save(fig, "prog_pert")
    if which == "gates_tree":
        ev = facts.js(COST)["events"]; fig, ax = plt.subplots(figsize=(8, 4.4)); ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")
        def box(x, y, w, h, s, c=BL):
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15", fc="white", ec=c, lw=1.5)); ax.text(x+w/2, y+h/2, s, ha="center", va="center", fontsize=7, color=TX)
        def arr(x0, y0, x1, y1, s="", c=MU):
            ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9, color=c, lw=1.2))
            if s: ax.text((x0+x1)/2, (y0+y1)/2+.18, s, fontsize=7, color=MU, ha="center")
        pa = 1-(1-ev["g_eff"]["p"])*(1-ev["g_flame"]["p"])*(1-ev["g_wall"]["p"]); pm = 0.0; b4, b0 = ev["g_r4"]["p"], ev["g_r0"]["p"]
        box(.2, 3.8, 2.6, 1.4, "Gate A (T25)\nburner bench\nthrottled inlet", TE)
        box(5.0, 7.0, 2.8, 1.2, f"STOP {pa*100:.0f} %\nprogram ends", CO); box(5.0, 3.9, 2.8, 1.2, f"(efficiency {ev["g_eff"]["p"]*100:.0f} %,\nflame {ev["g_flame"]["p"]*100:.0f} %,\nwall {ev["g_wall"]["p"]*100:.0f} %)", AM); box(5.0, .9, 2.8, 1.2, f"GO {(1-pa)*100:.0f} %\n(by difference)", TE)
        arr(2.8, 4.5, 5.0, 7.6, f"{pa*100:.0f} %"); arr(2.8, 4.5, 5.0, 4.5, f"{pm*100:.0f} %"); arr(2.8, 4.5, 5.0, 1.5)
        box(9.0, 3.8, 2.6, 1.4, "Gate B (T27)\nstepped rating\ntest, +2/+4/+6 %", TE); arr(7.8, 4.5, 9.0, 4.5); arr(7.8, 1.5, 9.4, 3.8)
        box(12.6, 6.6, 3.1, 1.2, f"0 % rating {b0*100:.0f} %\ndash chance x0.45", CO); box(12.6, 3.9, 3.1, 1.2, f"4 % rating {b4*100:.0f} %\ndash chance x0.93", AM); box(12.6, 1.2, 3.1, 1.2, f"6 % rating {(1-b4-b0)*100:.0f} %\n(by difference)", TE)
        arr(11.6, 4.5, 12.6, 7.2); arr(11.6, 4.5, 12.6, 4.5); arr(11.6, 4.5, 12.6, 1.8)
        ax.text(8, .2, f"controller incompatibility {ev['p_ctrl']['p']*100:.0f} % (rework), engine lost per airframe loss {ev['p_engloss']['p']*100:.0f} %; base dash chance 0.76 (hand-off)", fontsize=7, color=MU, ha="center")
        ax.set_title("Rev G.0 cost-plan gate tree (all probabilities ASSUMED)", fontsize=9, color=TX); return save(fig, "prog_gates_tree")
    if which == "gates_map":
        # hand-typed from customengine/p550/REPORT_P550_DERISK.md TBL 1.1 (joint %, M1.05, 9 km, report's own mass distribution)
        gs = [0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3]; rt = ["no rating", "+2 %", "+4 %", "+6 %"]
        Z = np.array([[2, 10, 25, 47], [6, 18, 41, 63], [14, 34, 55, 76], [25, 47, 69, 81], [38, 61, 79, 85], [51, 73, 82, 87], [63, 80, 86, 88], [74, 84, 87, 88]])
        fig, ax = plt.subplots(figsize=(6.6, 4.2)); im = ax.imshow(Z, cmap="Blues", vmin=0, vmax=100, aspect="auto", origin="lower")
        for i in range(Z.shape[0]):
            for j in range(Z.shape[1]): ax.text(j, i, f"{Z[i, j]}", ha="center", va="center", fontsize=8, color="white" if Z[i, j] > 55 else TX)
        ax.set_xticks(range(4)); ax.set_xticklabels(rt); ax.set_yticks(range(len(gs))); ax.set_yticklabels([f"{g:.1f}" for g in gs]); ax.grid(False)
        ax.axhline(2.5, color=CO, lw=1.6); ax.axhline(3.5, color=TE, lw=1.6)
        ax.text(3.55, 2.5, "stop | amber", fontsize=7, color=CO, va="center", ha="left"); ax.text(3.55, 3.5, "amber | go", fontsize=7, color=TE, va="center", ha="left")
        ax.set_xlabel("rating realised (gate B)"); ax.set_ylabel("reheat gain scale = burner efficiency / 0.80 (gate A)"); ax.set_title("Joint P(mass and dash), %, M1.05 at 9 km (DERISK report basis, hand-typed)", fontsize=9, color=TX)
        return save(fig, "prog_gates_map")
    if which == "cad_sheets":
        d = facts.js("cad:cadasm/out/drawing_index.json") or []; groups = {}
        for x in d:
            n = x["no"][2:]; k = "General (D-0xx)" if n.startswith("0") else ("Assemblies (D-1xx)" if n.startswith("1") else "Part sheets (D-2xx and up)"); groups[k] = groups.get(k, 0)+1
        fig, ax = plt.subplots(figsize=(6, 2.4)); ax.barh(list(groups)[::-1], list(groups.values())[::-1], color=[BL, AM, TE]); [ax.text(v+.5, i, str(v), va="center", fontsize=8) for i, v in enumerate(list(groups.values())[::-1])]
        ax.set_xlabel(f"sheets (set total {len(d)})"); ax.grid(axis="y", visible=False); return save(fig, "prog_cad_sheets")
