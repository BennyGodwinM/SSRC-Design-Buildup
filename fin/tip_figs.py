"""Figures + chapter for the tip-fin roll-authority trade.  PYTHONPATH=src python3 -m fin.tip_figs -> fintips/figs/*.png, fintips/chapter.json"""
import os, json, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(ROOT, "fintips"); os.makedirs(os.path.join(OUT, "figs"), exist_ok=True)
R = lambda n: json.load(open(os.path.join(HERE, "results", n)))
tf, ts_, cs, k1 = R("tipfins.json"), R("tipfin_struct.json"), R("centre_scan.json"), R("tipfins_kup1.json")
C = dict(blue="#2F6FEB", amber="#E0900A", teal="#139C84", coral="#D8492F", violet="#7A63DB", text="#0B0C0E", mut="#5B6068", grid="#E3E5E9")
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": C["grid"], "axes.labelcolor": C["mut"], "xtick.color": C["mut"], "ytick.color": C["mut"], "axes.grid": True, "grid.color": C["grid"], "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "font.size": 9})
def foot(fig, n, src): fig.text(0.01, 0.01, f"FIG {n}  |  {src}", fontsize=7, color=C["mut"], family="DejaVu Sans Mono"); fig.text(0.99, 0.01, "Benny  2026-12-18", fontsize=7, color=C["mut"], ha="right")
FT, LB, FT2, SQFT, KG2LB = 3.28084, 0.224809, 10.7639, 1, 2.20462
base = ts_["baseline"]; cands = ts_["candidates"]; b0 = tf["baseline_roll"]["dash"]
labels = ["baseline\ncentre fin"]+[f"{'twin up' if c['h_dn'] is None else 'up/down'}\nat {int(c['eta']*100)} % span" for c in cands]
cl = [tf["baseline"]["dash"]["Cl_b"]]+[c["Cl_b_dash"] for c in cands]; b15 = [b0["beta_trim_max_deg@1.5"]]+[c["beta_trim_1p5"] for c in cands]; b5 = [b0["beta_trim_max_deg@5.0"]]+[c["beta_trim_5"] for c in cands]

def fig1():
    fig, ax = plt.subplots(1, 2, figsize=(8.8, 3.5)); x = np.arange(len(labels))
    ax[0].bar(x, [abs(v) for v in cl], color=[C["mut"]]+[C["blue"] if "twin" in l else C["teal"] for l in labels[1:]]); ax[0].set_xticks(x, labels, fontsize=7); ax[0].set_ylabel(r"$|C_{l\beta}|$ per rad at M1.1"); ax[0].set_title("Dihedral effect", fontsize=9, loc="left")
    for lim, ls, col in ((0.080, "--", C["coral"]), (0.268, "--", C["amber"])): ax[0].axhline(lim, color=col, ls=ls, lw=1)
    ax[0].text(len(labels)-0.5, 0.09, "limit for beta = 1 deg, +-1.5 deg elevon", ha="right", color=C["coral"], fontsize=7); ax[0].text(len(labels)-0.5, 0.28, "+-5 deg elevon", ha="right", color=C["amber"], fontsize=7)
    w = 0.38; ax[1].bar(x-w/2, b15, w, color=C["coral"], label="+-1.5 deg elevon"); ax[1].bar(x+w/2, b5, w, color=C["amber"], label="+-5 deg elevon"); ax[1].set_xticks(x, labels, fontsize=7); ax[1].axhline(1.0, color=C["text"], lw=1, ls=":"); ax[1].text(len(labels)-0.5, 1.05, "beta = 1 deg", ha="right", fontsize=7)
    ax[1].set_ylabel("max trimmable sideslip, deg"); ax[1].set_title("Roll authority to hold sideslip", fontsize=9, loc="left"); ax[1].legend(frameon=False, fontsize=7, loc="upper left")
    fig.tight_layout(rect=(0, 0.04, 1, 1)); foot(fig, "TIP 1", "fin/tipfins.py; M1.1, 9,840 ft, Cl_da = 0.053/rad (elevon 25 % chord, 60 % span)"); fig.savefig(os.path.join(OUT, "figs", "roll_authority.png"), dpi=170); plt.close(fig)

def fig2():
    fig, ax = plt.subplots(1, 3, figsize=(9.0, 3.3), sharey=True)
    W = tf["wing"]; semi = W["semi"]; zg = 0.30                     # CG line height above ground
    th = np.radians(12.0); ph = np.radians(5.0)
    for a, (title, c) in zip(ax, [("baseline centre fin", None)]+[(f"{'twin up' if c['h_dn'] is None else 'up/down'} at {int(c['eta']*100)} %", c) for c in cands[:2]]):
        a.add_patch(plt.Circle((0, 0), 0.087, fc="#F6F7F9", ec=C["text"], lw=1)); a.plot([-semi, semi], [0, 0], color=C["text"], lw=2)
        drop = (2.75-W["x_le"]*0-2.12)*np.sin(th)       # TE point aft of main gear at 12 deg pitch
        gy = -(zg-drop)                                   # ground line seen at the fin TE station
        a.axhline(gy, color=C["coral"], lw=1.2); a.text(0.0, gy-0.025, "ground at 12 deg pitch (fin TE station)", color=C["coral"], fontsize=6, ha="center")
        if c is None: a.plot([0, 0], [0, 0.514], color=C["blue"], lw=4); a.text(0.02, 0.51, "0.514 m", fontsize=7, color=C["blue"])
        else:
            y = c["eta"]*semi
            for s in (-1, 1):
                a.plot([s*y, s*y], [0, c["h_up"]], color=C["blue"], lw=4)
                if c["h_dn"]: a.plot([s*y, s*y], [0, -c["h_dn"]], color=C["teal"], lw=4)
            a.text(y+0.01, c["h_up"], f"{c['h_up']:.2f} m", fontsize=7, color=C["blue"])
            if c["h_dn"]: a.text(y+0.01, -c["h_dn"]-0.03, f"{c['h_dn']:.2f} m", fontsize=7, color=C["teal"])
        a.set_title(title, fontsize=8, loc="left"); a.set_aspect("equal"); a.set_xlim(-0.45, 0.45); a.set_ylim(-0.3, 0.6); a.set_xlabel("y, m")
    ax[0].set_ylabel("z above wing plane, m"); fig.tight_layout(rect=(0, 0.04, 1, 1)); foot(fig, "TIP 2", "rear view; fin lengths from fin/tipfins.py (sizing 'req'); gear data from gear/chapter.json"); fig.savefig(os.path.join(OUT, "figs", "layouts.png"), dpi=170); plt.close(fig)

def fig3():
    fig, ax = plt.subplots(1, 3, figsize=(8.8, 3.0)); x = np.arange(len(cands)); nm = labels[1:]
    ax[0].bar(x, [c["mass_vs_baseline_kg"]*KG2LB for c in cands], color=C["violet"]); ax[0].set_title("Mass vs baseline, lb", fontsize=9, loc="left")
    ax[1].bar(x, [c["drag_extra_N"]*LB for c in cands], color=C["amber"]); ax[1].set_title("Extra drag M1.1, lbf", fontsize=9, loc="left")
    ax[2].bar(x, [c["TD"] for c in cands], color=C["teal"]); ax[2].axhline(ts_["baseline"]["TD"], color=C["text"], ls=":", lw=1); ax[2].axhline(1.0, color=C["coral"], lw=1); ax[2].set_ylim(0.9, 1.08); ax[2].set_title("T/D at M1.1, 9,840 ft", fontsize=9, loc="left")
    for a in ax: a.set_xticks(x, nm, fontsize=6)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); foot(fig, "TIP 3", "fin/tipfin_struct.py; baseline T/D 1.057 (dotted), T 955 N, D 903 N (analysis/revE_perf.json)"); fig.savefig(os.path.join(OUT, "figs", "penalties.png"), dpi=170); plt.close(fig)

if __name__ == "__main__": fig1(); fig2(); fig3(); print("figs ok")

def chapter():
    M2FT, N2LB, KG = 3.28084, 0.224809, 2.20462
    W = tf["wing"]; b0 = tf["baseline_roll"]["dash"]; cl0 = tf["baseline"]["dash"]["Cl_b"]; bs = ts_["baseline"]
    def row(c):
        n = "twin up" if c["h_dn"] is None else "up/down"; return [f"{n} at {int(c['eta']*100)} % span", f"{c['h_up']*M2FT*12:.1f}" + (f" / {c['h_dn']*M2FT*12:.1f}" if c["h_dn"] else " / -"), f"{c['area_m2']*10.7639:.2f} ({c['area_ratio']:.2f}x)", f"{c['Cl_b_dash']:.2f}",
                f"{c['beta_trim_1p5']:.2f} / {c['beta_trim_5']:.2f}", f"{c['delta_beta1']:.1f}", f"{c['drag_extra_N']*N2LB:.1f}", f"{c['TD']:.3f}", f"{c['mass_vs_baseline_kg']*KG:+.2f}", f"{c['wing_roll_moment_ult_Nm']*0.737562:.0f}"]
    t1 = [["layout", "height up / down, in", "total fin area, ft2", "Cl_beta, per rad", "max trimmable beta, deg (1.5 / 5 deg elevon)", "elevon for beta 1 deg, deg", "extra drag, lbf", "T/D M1.1", "mass vs baseline, lb", "wing roll moment ult, lbf ft"],
          ["baseline centre fin", "20.2 / -", "1.18 (1.00x)", f"{cl0:.2f}", f"{b0['beta_trim_max_deg@1.5']:.2f} / {b0['beta_trim_max_deg@5.0']:.2f}", f"{b0['delta_for_beta1_deg']:.1f}", "0.0", f"{bs['TD']:.3f}", "0.00", f"{cands[0]['wing_roll_moment_baseline_Nm']*0.737562:.0f}"]]+[row(c) for c in cands]
    t2 = [["fin (each)", "skin mm", "flutter ratio", "f1 clamped / root soft 0.2, Hz", "min MS", "rudder hinge moment lbf ft"]]
    t2.append(["baseline centre", f"{bs['fin']['ts_mm']:.2f}", f"{bs['fin']['flutter_ratio']:.2f}", f"{bs['fin']['f1_clamped']:.0f} / {bs['fin']['f1_soft02']:.0f}", f"{bs['fin']['min_MS']:.2f}", f"{bs['fin']['H_hinge_max']*0.737562:.1f}"])
    for c in cands:
        for nm, f in (("up", c["up"]), ("down", c["down"])):
            if f: t2.append([f"{'twin' if c['h_dn'] is None else 'up/down'} {int(c['eta']*100)} % {nm}", f"{f['ts_mm']:.2f}", f"{f['flutter_ratio']:.2f}", f"{f['f1_clamped']:.0f} / {f['f1_soft02']:.0f}", f"{f['min_MS']:.2f}", f"{f['H_hinge_max']*0.737562:.1f}"])
    t3 = [["centre fin AR", "area ft2 (ratio)", "root chord in", "Cl_beta", "extra drag lbf"]]+[[f"{r['ar']:.1f}", f"{r['area_m2']*10.7639:.2f} ({r['area_ratio']:.2f}x)", f"{r['chord_root_m']*39.37:.0f}", f"{r['Cl_b_dash']:.2f}", f"{r['drag_extra_N']*N2LB:.0f}"] for r in cs["rows"]]
    c1, c2, c3, c4 = cands
    ud = c2; limit19 = 0.30-0.64*np.sin(np.radians(19.3))-0.19*np.sin(np.radians(5))
    res = [dict(name="Baseline Cl_beta / roll authority (M1.1)", us=f"{cl0:.2f} per rad; +-1.5 deg elevon trims beta {b0['beta_trim_max_deg@1.5']:.2f} deg, +-5 deg trims {b0['beta_trim_max_deg@5.0']:.2f} deg", si="Cl_da 0.053 per rad", source="fin/results/tipfins.json"),
           dict(name="Requirement on |Cl_beta| to hold 1 deg sideslip", us="<= 0.08 with +-1.5 deg elevon; <= 0.27 with +-5 deg", si="3 deg: <= 0.027 / 0.089", source="Cl_da delta / beta"),
           dict(name="Twin up fins, 60 % span", us=f"Cl_beta {c1['Cl_b_dash']:.2f} (-{100*(1-c1['Cl_b_dash']/cl0):.0f} %), area {c1['area_m2']*10.7639:.2f} ft2, +{c1['drag_extra_N']*N2LB:.0f} lbf drag, T/D {c1['TD']:.3f}", si="", source="fin/tipfin_struct.py"),
           dict(name="Up/down pairs, down fin at clearance limit, 60 % span", us=f"Cl_beta {c2['Cl_b_dash']:.2f} (-{100*(1-c2['Cl_b_dash']/cl0):.0f} %), area {c2['area_m2']*10.7639:.2f} ft2, +{c2['drag_extra_N']*N2LB:.0f} lbf drag, T/D {c2['TD']:.3f}, mass {c2['mass_vs_baseline_kg']*KG:+.2f} lb", si="down fin {:.3f} m".format(c2["h_dn"]), source="fin/tipfin_struct.py"),
           dict(name="Up/down pairs at 70 % span", us=f"Cl_beta {c4['Cl_b_dash']:.2f}, area {c4['area_m2']*10.7639:.2f} ft2, +{c4['drag_extra_N']*N2LB:.0f} lbf, T/D {c4['TD']:.3f}, mass {c4['mass_vs_baseline_kg']*KG:+.2f} lb", si="", source="fin/tipfin_struct.py"),
           dict(name="Ground clearance (down fin)", us=f"limit {c2['clearance_limit_dn_m']*M2FT*12:.1f} in at 12 deg pitch, 5 deg roll, 1.2 in margin; touches ground near 13 deg pitch with roll", si=f"{c2['clearance_limit_dn_m']:.3f} m; at the 19.3 deg tail-scrape angle the limit is {limit19-0.03:.2f} m", source="gear/chapter.json (CG line 0.30 m, main gear x 2.12 m)")]
    body = f"""**Question.** The centre fin gives Cl_beta = {cl0:.2f} per rad at M1.1. The wing elevons have Cl_da = 0.053 per rad, so +-1.5 deg trims only {b0['beta_trim_max_deg@1.5']:.2f} deg of sideslip and +-5 deg trims {b0['beta_trim_max_deg@5.0']:.2f} deg. Holding beta = 1 deg needs |Cl_beta| <= 0.08 (+-1.5 deg) or <= 0.27 (+-5 deg). Twin tip fins and up/down tip-fin pairs were sized for equal fin Cn_beta (the fin side-force term of the baseline, in all three states: M1.1, M0.9 and landing). Fin chord is the local wing chord; the model is the stability.py strip theory (Cy = -cla(AR_eff) S_f/S x 0.9), a single up fin gets an endplate factor 1.25 on AR (ASSUMED), an up/down pair acts as one fin of span h_up + h_down.

**Twin up fins do not help.** At 60 % span the fins are 0.35 m tall (centroid 0.13 m above the wing plane against 0.21 m for the centre fin), but they need {c1['area_ratio']:.2f}x the area, so area times height barely changes: Cl_beta {cl0:.2f} -> {c1['Cl_b_dash']:.2f}. Roll authority stays near zero. They cost {c1['drag_extra_N']*N2LB:.0f} lbf of drag (T/D {bs['TD']:.3f} -> {c1['TD']:.3f}) and save {abs(c1['mass_vs_baseline_kg'])*KG:.2f} lb of structure because the loads and the moment arm are smaller.

**Up/down pairs cancel most of Cl_beta, but the down fin is clearance-limited.** Equal up and down heights would cancel it entirely (Cl_beta -0.02, +-1.5 deg trims 3.4 deg), but that needs 0.20 to 0.22 m down fins; at the 12 deg landing attitude with 5 deg of roll only {c2['clearance_limit_dn_m']*100:.0f} cm fits (gear thread: CG line 0.30 m above ground, main gear at 2.12 m). With the down fin at its limit the residual is Cl_beta {c2['Cl_b_dash']:.2f} (-{100*(1-c2['Cl_b_dash']/cl0):.0f} %): +-1.5 deg trims {c2['beta_trim_1p5']:.2f} deg and +-5 deg trims {c2['beta_trim_5']:.1f} deg. Cost: area {c2['area_ratio']:.2f}x, +{c2['drag_extra_N']*N2LB:.0f} lbf drag and T/D {c2['TD']:.3f} (below 1.0), mass {c2['mass_vs_baseline_kg']*KG:+.2f} lb with two servos kept (both rudders on the up fins give {c2['rudder_yaw_power_ratio']:.2f} of baseline yaw control power). The wing sees about 80 % less roll moment from the fins, because up and down side loads cancel at the wing; the through-spar carries each fin's bending locally. The 70 % span variant is cheaper (area {c4['area_ratio']:.2f}x, +{c4['drag_extra_N']*N2LB:.0f} lbf, T/D {c4['TD']:.3f}) with Cl_beta {c4['Cl_b_dash']:.2f}.

**At the wing tip itself nothing fits.** The delta tip chord is 0.072 m (2.8 in). Equal-Cn_beta fins there are 0.65 to 0.85 m tall (single) or 0.52 m up with 0.13 m down; infeasible. Moving inboard to 60 to 70 % span gives 0.24 to 0.30 m of chord. A lower-aspect-ratio centre fin does not help either (TBL TIP 3): Cl_beta grows as area x height.

**Structure and flutter.** Each outboard fin sees 185 to 430 lbf of ultimate side force (down fins 55 lbf). Skins are 0.50 to 0.77 mm, flutter ratio >= 1.30, clamped first bending {min(c['up']['f1_clamped'] for c in cands):.0f} to {max(c['up']['f1_clamped'] for c in cands):.0f} Hz and {min(c['up']['f1_soft02'] for c in cands):.0f} to {max(c['up']['f1_soft02'] for c in cands):.0f} Hz with the soft root (f_root 0.2), all above 67 Hz. These are clamped to a rigid wing. The real constraint is the joint into a 4 % thick wing (13 mm at 60 % span): it needs a local rib or doubler (0.04 kg per fin, included in the mass) and a root stiffness that has not been computed. Not verified: wing local stiffness.

**Conclusion.** Tip fins do not fix roll authority by themselves. Twin up fins cut Cl_beta by 13 to 18 %. Up/down pairs cut it by 73 to 77 % within the ground-clearance limit, yet +-5 deg of elevon still trims only 1.8 to 2.1 deg of sideslip. They cost 0.18 to 0.37 lb of mass, 5 to 12 lbf of drag and 0.03 to 0.06 of T/D. The cheaper lever is more roll control power. With the baseline fin, +-5 deg of elevon needs Cl_da of 0.11 per rad to hold 1 deg of sideslip (0.34 for 3 deg), twice and six times today's 0.053. Recommendation for S&C: keep the centre fin, raise Cl_da to at least 0.11 per rad (larger elevons or canard differential), and add a rudder-aileron interconnect so the SAS keeps beta near 1 deg. Adopt up/down pairs at 70 % span only if the elevon cannot grow, accepting about -0.03 T/D and +0.18 lb.
"""
    chapter = dict(id="fin_tips", title="Outboard fins and roll authority (twin up, up/down)", owner="Size Rev E fin structure thread", status="draft",
        abstract="Roll authority at M1.1 is limited by Cl_beta = -0.56 per rad (tall fin) against Cl_da = 0.053 per rad. Twin up fins at equal Cn_beta cut Cl_beta by only 13 to 18 %; up/down pairs cut it by 73 to 77 % within the ground-clearance limit, at 1.2 to 1.5 times the fin area, 5 to 12 lbf of drag, 0.03 to 0.06 of T/D and 0.2 to 0.4 lb. Neither holds more than 2.1 deg of sideslip with +-5 deg of elevon; more elevon power is the cheaper lever.",
        results=res, tables=[dict(caption="TBL TIP 1  Layout comparison at equal fin Cn_beta (M1.1, 9,840 ft)", head=t1[0], rows=t1[1:]), dict(caption="TBL TIP 2  Fin structure, flutter and rudder hinge moment", head=t2[0], rows=t2[1:]), dict(caption="TBL TIP 3  Lower-aspect-ratio centre fin at equal Cn_beta", head=t3[0], rows=t3[1:])],
        figures=[dict(path="fintips/figs/roll_authority.png", caption="TIP 1  Cl_beta and maximum trimmable sideslip", source="fin/tipfins.py"), dict(path="fintips/figs/layouts.png", caption="TIP 2  Rear view of the three layouts with landing ground line", source="fin/tipfins.py"), dict(path="fintips/figs/penalties.png", caption="TIP 3  Mass, drag and T/D penalties", source="fin/tipfin_struct.py")],
        animations=[], body_md=body,
        sources=[dict(key="stability.py", cite="src/ssrc/stability.py strip/slender-body lateral derivatives (SSRC-1 repo)", url=""), dict(key="Gear", cite="gear/chapter.json: CG line height, gear positions, tail scrape angle", url=""), dict(key="Perf", cite="analysis/revE_perf.json thrust and CFD drag at M1.1", url="")],
        open_items=["analysis/revE_roll.json from the Rev E thread was not on the PR #12 branch; Cl_da and elevon limits here come from reve_analysis.roll_control (25 % chord, 60 % span). Re-run with the Rev E table when it lands", "Endplate factor 1.25 (single up fin) and wing-tip sidewash are ASSUMED; K_UP = 1.0 raises the area by about 8 percent (fin/results/tipfins_kup1.json)", "Fin-wing junction interference drag and wing-tip vortex effects are not modelled; supersonic fin CLalpha from the slender strip model, not CFD", "Wing local joint stiffness for the outboard fins not computed; needs wing FEA (wingstruct thread)", "Elevon authority is the cheaper lever: needs a roll-control trade (larger elevons, canard differential, rudder-aileron interconnect) before committing to extra fins", "Down fins limit touchdown pitch to about 13 deg with 5 deg roll; gear and tail-scrape budgets would have to be rechecked"])
    json.dump(chapter, open(os.path.join(OUT, "chapter.json"), "w"), indent=1); print("chapter ok")
if __name__ == "__main__": chapter()
