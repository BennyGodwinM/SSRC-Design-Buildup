"""Figures, branded HTML chapter, chapter.json from out/results.json.  Run after build_cost.py."""
import json, os, datetime, html
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); import sys; sys.path.insert(0, HERE)
from data import *
R = json.load(open(os.path.join(HERE, "out/results.json"))); FIG = os.path.join(HERE, "figs"); os.makedirs(FIG, exist_ok=True)
C = dict(blue="#2F6FEB", amber="#E0900A", teal="#139C84", coral="#D8492F", violet="#7A63DB", text="#0B0C0E", muted="#5B6068", border="#E3E5E9")
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": C["border"], "axes.labelcolor": C["muted"], "xtick.color": C["muted"], "ytick.color": C["muted"], "axes.grid": True, "grid.color": C["border"], "grid.linewidth": 0.6, "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False})
O4 = ["G-L", "G-L2", "G-F", "G-F3"]; OP = R["options"]; REC = "G-F"; F2 = R["f2"]; FO = F2["options"]["D-F"]
d0 = datetime.date.fromisoformat(START)
def dt(w): return d0+datetime.timedelta(days=round(w*7))
usd = lambda x: "$"+format(round(x), ",")
def note(fig, s): fig.text(0.01, 0.008, s, fontsize=6.5, color=C["muted"], family="monospace")
def save(fig, n): fig.savefig(os.path.join(FIG, n+".png"), dpi=150); plt.close(fig)
OC = dict(zip(O4, (C["teal"], C["blue"], C["amber"], C["coral"])))

# ---- fig 1 cost stack
cat = [("P550 engines and dash reheat", ["Propulsion", "Afterburner"], C["blue"]), ("Airframe materials and outsourced", ["Materials", "Outsourced"], C["teal"]), ("Tooling", ["Tooling"], C["amber"]),
       ("Avionics, FPV, gear", ["Avionics", "Gear"], C["violet"]), ("Thrust rig and test articles", ["Thrust rig", "Test articles"], C["coral"]), ("Flight operations", ["Flight ops"], "#8A9099"),
       ("Events, overhead, contingency", ["Loss repair and requalification", "Engine replacement after losses", "Prepreg scrap (first cure)", "Reheat module loss", "Programme overhead", "CONT"], "#C9CCD2")]
fig, ax = plt.subplots(figsize=(7.4, 4.0)); bot = np.zeros(4)
for lab, gs, col in cat:
    v = []
    for o in O4:
        g = dict(OP[o]["det_groups"]); g["CONT"] = OP[o]["cost"]["p80"]-OP[o]["det_cost"]; v.append(sum(g.get(x, 0) for x in gs))
    ax.bar(O4, np.array(v)/1000, bottom=bot/1000, color=col, label=lab, width=0.58); bot += np.array(v)
for i, o in enumerate(O4): ax.text(i, bot[i]/1000+3, "P80 $%dk" % round(bot[i]/1000), ha="center", fontsize=9, color=C["text"])
ax.set_ylabel("USD thousand, to P80"); ax.set_ylim(0, bot.max()/1000*1.38); ax.legend(frameon=False, fontsize=7, ncol=2, loc="upper left")
ax.set_xticks(range(4)); ax.set_xticklabels(["1 set, lean", "2 sets, lean", "2 sets, full", "3 sets, full"]); note(fig, "Source: cost/build_cost.py. Modal run (passes gate A) plus contingency to P80. No own labour. TBL 3.1 gives every line."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig1_cost_stack")
# ---- fig 2/3 CDFs
for key, fn, xl, sc, ttl in (("cost", "fig2_cost_cdf", "Total programme cost, USD thousand", 1e-3, "cost"), ("end", "fig3_end_cdf", "Program ends (attempt flown or airframes exhausted), date", 1, "end")):
    fig, ax = plt.subplots(figsize=(7.2, 3.7))
    for o in O4:
        z = np.load(os.path.join(HERE, "out/mc_%s.npz" % o))[key]; xs = np.sort(z); ys = np.arange(1, len(xs)+1)/len(xs)
        if key == "end": xs = np.array([dt(w).toordinal() for w in xs]); xs = [datetime.date.fromordinal(int(x)) for x in xs]
        else: xs = xs*sc
        ax.plot(xs, ys, color=OC[o], lw=2, label="%s  P50 %s  P80 %s" % (o, (usd(OP[o]["cost"]["p50"]) if key == "cost" else OP[o]["end"]["dates"]["p50"]), (usd(OP[o]["cost"]["p80"]) if key == "cost" else OP[o]["end"]["dates"]["p80"])))
    for q in (0.5, 0.8): ax.axhline(q, color=C["border"], lw=1)
    ax.set_xlabel(xl); ax.set_ylabel("Probability not exceeded"); ax.legend(frameon=False, fontsize=7, loc="lower right"); note(fig, "3,000 Monte-Carlo runs per option; inputs in TBL 7.1 and 7.2."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, fn)
# ---- tornado
def tornado(key, fn, xl, k0, k1, sc, fmt):
    o = OP[REC]; rows = sorted(o["tornado"]["rows"], key=lambda r: -abs(r[k1]-r[k0]))[:12][::-1]; base = o["tornado"]["base_cost" if key == "cost" else "base_end"]
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    for i, r in enumerate(rows):
        lo, hi = r[k0]*sc, r[k1]*sc; b = base*sc
        ax.barh(i, lo-b, left=b, color=C["teal"], height=0.6); ax.barh(i, hi-b, left=b, color=C["coral"], height=0.6)
        ax.text(max(lo, hi)+0.004*b, i, fmt(hi-lo), va="center", fontsize=7, color=C["muted"])
    ax.axvline(base*sc, color=C["text"], lw=1); ax.set_yticks(range(len(rows))); ax.set_yticklabels([r["label"][:52].replace("$", r"\$") for r in rows], fontsize=7); ax.set_xlabel(xl)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=C["teal"]), plt.Rectangle((0, 0), 1, 1, color=C["coral"])], labels=["input at P10 (or 0.5 p)", "input at P90 (or 1.5 p)"], frameon=False, fontsize=7, loc="lower right")
    note(fig, "One-at-a-time, option G-F, other inputs at mode, events at expected value. Base line = modal programme."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, fn)
tornado("cost", "fig4_tornado_cost", "Total cost, USD thousand", "cost_lo", "cost_hi", 1e-3, lambda v: "%+.0f k" % (v/1e-3*1e-3*1e3/1e3 if False else v))
tornado("end", "fig5_tornado_end", "Programme completion, weeks from %s" % START, "end_lo", "end_hi", 1, lambda v: "%+.1f wk" % v)
# ---- gantt
o = OP[REC]; T = o["tasks"]; n = len(T); wpc = {}; cols = [C["blue"], C["teal"], C["amber"], C["violet"], C["coral"], "#8A9099"]
fig, ax = plt.subplots(figsize=(8.0, 7.2))
for i, t in enumerate(T):
    y = n-1-i; col = cols[sorted({x["wp"] for x in T}).index(t["wp"]) % len(cols)]
    ax.barh(y, t["det_finish"]-t["det_start"], left=t["det_start"], color=col, height=0.62, edgecolor=C["text"] if t["det_crit"] else "none", linewidth=1.3)
    ax.plot([t["f10"], t["f80"]], [y, y], color=C["text"], lw=0.8, alpha=0.6); ax.plot([t["f10"], t["f10"]], [y-0.2, y+0.2], color=C["text"], lw=0.8, alpha=0.6); ax.plot([t["f80"], t["f80"]], [y-0.2, y+0.2], color=C["text"], lw=0.8, alpha=0.6)
ax.set_yticks(range(n)); ax.set_yticklabels(["%s %s" % (t["id"], t["name"][:46]) for t in T][::-1], fontsize=6.3)
ticks = list(range(0, int(o["end"]["p95"])+8, 26)); ax.set_xticks(ticks); ax.set_xticklabels([dt(w).strftime("%b %y") for w in ticks], fontsize=7); ax.set_xlim(0, max(ticks)+4)
ax.set_xlabel("Bar: levelled expected run (outlined: critical). Whisker: finish P10-P80.", fontsize=8); note(fig, "Option G-F. 3 people, 20 h/week each, skill-matched at 1.0, off-skill at 0.6. Source: cost/model.py; schedule.json."); fig.tight_layout(rect=(0, 0.02, 1, 1)); save(fig, "fig6_gantt")
# ---- crew loading
ld = o["loading"]; wk = sorted(int(k) for k in ld); fig, ax = plt.subplots(figsize=(7.4, 3.4)); bot = np.zeros(len(wk))
for k, col, lab in (("A", C["blue"], "Person A (structures and composites)"), ("B", C["teal"], "Person B (propulsion, mechanics, test)"), ("C", C["amber"], "Person C (avionics, software, CAD)")):
    v = np.array([ld[str(w)][k] for w in wk]); ax.bar(wk, v, bottom=bot, color=col, width=1.0, label=lab); bot += v
ax.set_xlabel("Week from %s" % START); ax.set_ylabel("Crew hours per week"); ax.legend(frameon=False, fontsize=7, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.15)); note(fig, "Option G-F expected run. Gaps are waits on lead times, cures or the flight-test calendar."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig7_loading")
# ---- hours/week sweep
fig, ax = plt.subplots(figsize=(6.6, 3.4))
for oo in ("G-L", "G-F"): s = OP[oo]["sweep_hours"]; ax.plot([x["hrs_wk"] for x in s], [x["end"]/52 for x in s], marker="o", color=OC[oo], lw=2, label=oo)
ax.set_xlabel("Hours per person per week (3 people)"); ax.set_ylabel("Years to Boom attempt complete"); ax.legend(frameon=False, fontsize=8); note(fig, "Expected run, modal inputs. 40 h/week each is full-time."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig8_hours_sweep")
# ---- long lead
bl = sorted([r for r in BOM if r["lead"][2] > 0], key=lambda r: -r["lead"][2])[:14][::-1]
fig, ax = plt.subplots(figsize=(7.2, 4.0))
for i, r in enumerate(bl): ax.plot([r["lead"][0], r["lead"][2]], [i, i], color=C["muted"], lw=2); ax.plot(r["lead"][1], i, "o", color=C["coral"] if r["st"] == "ASSUMED" else C["blue"])
ax.set_yticks(range(len(bl))); ax.set_yticklabels([("%s %s" % (r["id"], r["item"]))[:56] for r in bl], fontsize=6.5); ax.set_xlabel("Lead time, weeks (min, mode, max)"); note(fig, "Coral dot = price status ASSUMED. Lead times are judgement; stock shown 'sold out' or 'last items' on sourced pages widens them."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig9_leadtimes")


import html
E = html.escape
def tbl(h, rows, cls=""): return "<table%s><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (cls, "".join("<th>%s</th>" % x for x in h), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows))
SC = R["scenarios"]; GO = R["gate_orders"]; G0 = R["g0"]; G0F = G0["options"]["G-F"]
AT = R["airframe_trade"]
fig, ax = plt.subplots(figsize=(7.2, 3.8)); ax2 = ax.twinx(); ax2.grid(False)
for lev, ls in (("F", "-"), ("L", "--")):
    rows_ = [x for x in AT if x["level"] == lev]; xs = [x["airframes"] for x in rows_]
    ax.plot(xs, [100*x["p_success_modal"] for x in rows_], ls, color=C["blue"], marker="o", lw=2, label="P(attempt flown), modal rates" if lev == "F" else None)
    ax.plot(xs, [100*x["p_success"] for x in rows_], ls, color=C["teal"], marker="s", lw=2, label="P(attempt flown), with uncertainty" if lev == "F" else None)
    ax2.plot(xs, [x["cost"]["p50"]/1000 for x in rows_], ls, color=C["coral"], marker="^", lw=2, label="Cost P50 (right), %s test" % ("full" if lev == "F" else "lean (dashed)"))
ax.set_xlabel("Airframe sets built up front"); ax.set_ylabel("Probability Boom attempt is flown, %"); ax2.set_ylabel("Program cost P50, USD thousand"); ax.set_xticks(range(1, 6)); ax.set_ylim(0, 100)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels(); ax.legend(h1+h2, l1+l2, frameon=False, fontsize=7, loc="lower right")
note(fig, "Campaign logic from flighttest_f/mc.py (PR #89). Per-flight loss and repeat rates ASSUMED. Solid = full test programme, dashed = lean."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig11_airframes")
at_tbl = tbl(["Airframe sets", "P(success), modal rates", "P(success), with uncertainty", "Flights (median)", "Campaign weeks (median)", "Cost P50 / P80", "Boom attempt flown or program over, P50", "Mean cost / P(success)", "Person-h P50"],
  [[x["airframes"], "%.0f %%" % (100*x["p_success_modal"]), "%.0f %%" % (100*x["p_success"]), "%.0f" % x["flights_modal"], "%.0f" % x["weeks_modal"], "%s / %s" % (usd(x["cost"]["p50"]), usd(x["cost"]["p80"])), x["end"]["dates"]["p50"], usd(x["cost_per_success"]), format(round(x["hours"]["p50"]), ",")] for x in AT if x["level"] == "F"])
atl_tbl = tbl(["Airframe sets (lean test)", "P(success), with uncertainty", "Cost P50 / P80", "Program over, P50", "Mean cost / P(success)"], [[x["airframes"], "%.0f %%" % (100*x["p_success"]), "%s / %s" % (usd(x["cost"]["p50"]), usd(x["cost"]["p80"])), x["end"]["dates"]["p50"], usd(x["cost_per_success"])] for x in AT if x["level"] == "L"])
import model as _M
MARG = sum((r["qF"]-r["qL"])*r["uL"] for r in BOM if r["grp"] in AIRGROUPS and r["opt"] == "core")
stg_tbl = tbl(["Stage", "Flights for gate", "P(loss) per flight", "P(repeat)"], [[a_, b_, c_, d_] for a_, b_, c_, d_ in STAGES])
pA = (1-EVENTS["g_eff"])*(1-EVENTS["g_flame"])*(1-EVENTS["g_wall"])
gate_tbl = tbl(["Gate or branch", "Probability", "Basis", "Effect on the dash chance", "Effect on the program"], [
 ["A: burner efficiency fails (pass 0.92)", "%.0f %%" % (100*EVENTS["g_eff"]), "afterburner thread / rc5/rc6 analysis (PR #92)", "-", "program ends at gate A"], ["A: flame holding fails (pass 0.85, rc5/rc6 rig prior)", "%.0f %%" % (100*EVENTS["g_flame"]), "afterburner thread / rc5/rc6 analysis", "-", "program ends at gate A"],
 ["A: liner wall limit fails (pass 0.99)", "%.0f %%" % (100*EVENTS["g_wall"]), "afterburner thread / rc5/rc6 analysis", "-", "program ends at gate A"], ["A: all three pass", "%.0f %%" % (100*pA), "product of the three", "-", "airframe build released"],
 ["B rating 6 %", "%.0f %%" % (100*(1-EVENTS["g_r4"]-EVENTS["g_r0"])), "ASSUMED", "x1.0", "continue"], ["B rating limited to 4 %", "%.0f %%" % (100*EVENTS["g_r4"]), "ASSUMED", "x%.2f" % R4_X, "continue; 45 s fuel budget"], ["B no rating (0 %)", "%.0f %%" % (100*EVENTS["g_r0"]), "ASSUMED", "x%.2f" % R0_X, "continue at flagged odds (no-go in Sec. 11)"],
 ["Own controller will not run the P550 sensors and pump", "%.0f %%" % (100*EVENTS["p_ctrl"]), "ASSUMED", "-", "6 weeks rework"], ["Dash chance at M1.05, 8 km, mid Reynolds", "%.0f %%" % (100*PDASH_G), "Rev G.2 rc8 (six-DOF 24/24 at drag +30 N; rc5 100 % at k 1.0, 98 % at k 1.1, 6 % rating)", "-", "drawn once per campaign run"],
 ["Mass at or under 25 kg", "77 % / 94 %", "Rev G.2 rc8 (23.151 kg bill): policy 77 %, audited 94 %", "-", "weigh-in check: over 25 kg costs a weight-reduction delay (g_mass, 23 % policy), not an attempt"]])
fig, ax = plt.subplots(figsize=(7.6, 4.0))
for i, sc_ in enumerate(SC[::-1]):
    a_ = dt(sc_["end"]["p50"]); b_ = dt(sc_["end"]["p80"]); col = C["blue"] if sc_["id"] not in ("P6",) else C["coral"]
    ax.barh(i, (b_-a_).days, left=a_.toordinal(), color=col, height=0.55); ax.plot([dt(sc_["end"]["p10"]).toordinal()], [i], "|", color=C["text"], ms=10)
    ax.text(b_.toordinal()+8, i, "\\$%dk / \\$%dk | %.0f %%" % (round(sc_["cost"]["p50"]/1000), round(sc_["cost"]["p80"]/1000), 100*sc_["p_success"]), va="center", fontsize=6.5, color=C["muted"])
ax.set_yticks(range(len(SC))); ax.set_yticklabels([x["id"]+" "+x["name"][:50] for x in SC[::-1]], fontsize=6.5)
xt = [datetime.date(y, m_, 1) for y in (2028, 2029, 2030, 2031) for m_ in (1, 7)]; ax.set_xticks([x.toordinal() for x in xt]); ax.set_xticklabels([x.strftime("%b %y") for x in xt], fontsize=7); ax.set_xlim(datetime.date(2028, 1, 1).toordinal(), datetime.date(2033, 3, 1).toordinal())
ax.set_xlabel("Tick P10, bar P50-P80; label: cost P50 / P80 | P(flown)"); note(fig, "1,500 Monte-Carlo runs per plan, 3 people at 20 h/week. Plan costs from the bill plus bought assemblies and outsourced labour."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig10_shorten")
b0 = SC[0]; SCD = {x["id"]: x for x in SC}
sc_tbl = tbl(["Plan", "What changes", "Cost P50 / P80", "Program over P50 / P80", "P(attempt flown)", "Person-h P50", "Date vs baseline (P50)", "Cost vs baseline (P50)"], [[x["id"]+" "+E(x["name"]), E(x["notes"]), "%s / %s" % (usd(x["cost"]["p50"]), usd(x["cost"]["p80"])), "%s / %s" % (x["end"]["d50"], x["end"]["d80"]), "%.0f %%" % (100*x["p_success"]), format(round(x["hours"]["p50"]), ","),
   "%+.0f wk" % (x["end"]["p50"]-b0["end"]["p50"]), "%+s" % usd(x["cost"]["p50"]-b0["cost"]["p50"])] for x in SC])
ex_tbl = tbl(["Plan", "Bought assembly or outsourced item", "USD"], [[x["id"], E(a_), usd(b_)] for x in SC for a_, b_ in x["extra"]])
sw_tbl2 = tbl(["Hours per person per week", "Baseline P0 done", "Baseline cost", "P6 done", "P6 cost", "P7 done", "P7 cost"], [[a_["hrs_wk"], a_["date"], usd(a_["cost"]), b_["date"], usd(b_["cost"]), c_["date"], usd(c_["cost"])] for a_, b_, c_ in zip(SCD["P0"]["sweep"], SCD["P6"]["sweep"], SCD["P7"]["sweep"])])
go_tbl = tbl(["Ordering", "P(no-go)", "Decision date P50 / P80", "No-go date P50", "Mean spend at decision (all runs)", "Spend if no-go", "Spend if go", "Program cost P50", "Program over P50 (wk)"], [[x["id"]+": "+E(x["name"]), "%.0f %%" % (100*x["p_nogo"]), "%s / %s" % (x["d_dec_p50"], x["d_dec_p80"]), x["d_nogo_p50"], usd(x["c_dec_mean"]), usd(x["c_nogo_mean"] or 0), usd(x["c_go_mean"]), usd(x["cost_p50"]), "%.0f" % x["end_p50"]] for x in GO])
bestG = min(GO, key=lambda x: x["t_exp"]); cheapG = min(GO, key=lambda x: x["c_dec_mean"]); GOD = {x["id"]: x for x in GO}
go_read = ("%s reaches a go/no-go soonest (median %s, against %s for A-first) and has the lowest mean spend at the decision (%s, against %s). The gap is small: about %.0f weeks and %s, because the same three people must do both sets of work and the bench and rating test share the thrust stand and engine. A-first is the safest on spend if the rating odds are worse than assumed, since it holds the controller and sacrificial-engine work until the burner passes; Parallel and B-first spend that money earlier. Rating odds are ASSUMED, so this ranking is only as good as they are." % (bestG["id"], bestG["d_dec_p50"], GOD["A-first"]["d_dec_p50"], usd(cheapG["c_dec_mean"]), usd(GOD["A-first"]["c_dec_mean"]), GOD["A-first"]["t_dec_p50"]-bestG["t_dec_p50"], usd(GOD["A-first"]["c_dec_mean"]-cheapG["c_dec_mean"])))
f2a = {x["airframes"]: x for x in F2["airframe_trade"] if x["level"] == "F"}
g0a = {x["airframes"]: x for x in G0["airframe_trade"] if x["level"] == "F"}
cmp_tbl = tbl(["Airframe sets (full test)", "F.2 P(success)", "G.0 prev. P(success)", "G.2 P(success)", "F.2 cost P50", "G.2 cost P50", "G.2 cost P80", "G.2 program over P50", "G.2 mean cost / P(success)"], [[x["airframes"], "%.0f %%" % (100*f2a[x["airframes"]]["p_success"]), "%.0f %%" % (100*g0a[x["airframes"]]["p_success"]), "%.0f %%" % (100*x["p_success"]), usd(f2a[x["airframes"]]["cost"]["p50"]), usd(x["cost"]["p50"]), usd(x["cost"]["p80"]), x["end"]["dates"]["p50"], usd(x["cost_per_success"])] for x in AT if x["level"] == "F"])
fig, ax = plt.subplots(figsize=(7.2, 3.6)); ax2 = ax.twinx(); ax2.grid(False)
xs = list(range(1, 6)); gF = [x for x in AT if x["level"] == "F"]
ax.plot(xs, [100*f2a[a]["p_success"] for a in xs], color=C["blue"], marker="o", lw=2, label="F.2 P(success)"); ax.plot(xs, [100*x["p_success"] for x in gF], color=C["teal"], marker="s", lw=2, label="G.0 P(success)")
ax2.plot(xs, [f2a[a]["cost"]["p50"]/1000 for a in xs], "--", color=C["blue"], marker="o", lw=1.5, label="F.2 cost P50 (right)"); ax2.plot(xs, [x["cost"]["p50"]/1000 for x in gF], "--", color=C["teal"], marker="s", lw=1.5, label="G.0 cost P50 (right)")
ax.set_xlabel("Airframe sets built up front (full test)"); ax.set_ylabel("P(Boom attempt flown), %"); ax2.set_ylabel("Cost P50, USD thousand"); ax.set_xticks(xs); ax.set_ylim(0, 100)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels(); ax.legend(h1+h2, l1+l2, frameon=False, fontsize=7, loc="upper left"); note(fig, "Rev F.2 values from cost/out/results_F2.json (same campaign logic). G.0 includes gates A and B. All gate odds ASSUMED."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig12_f2_vs_g0")

# ------------------------------------------------------------------ HTML
def tbl(h, rows, cls=""): return "<table%s><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (cls, "".join("<th>%s</th>" % x for x in h), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows))
E = html.escape
def link(k, st):
    s = U[k]
    return '<a href="%s">%s</a>' % (s, "page") if s.startswith("http") and " " not in s else E(s)
bom_rows = [[r["id"], r["grp"], E(r["item"]), E(r["vendor"]), E(r["pn"]), "%g / %g" % (round(r["qL"], 2), round(r["qF"], 2)) if r["id"] not in ("M01", "M02") else "formula", ("$%s" % format(r["uL"], ",.2f")) + ("" if r["uF"] == r["uL"] else " / $%s" % format(r["uF"], ",.2f")), "<b>%s</b>" % r["st"], link(r["src"], r["st"]), r["date"], "%g-%g-%g" % r["lead"] if r["lead"][2] else "-", r["cots"], r["opt"]] for r in BOM]
bom_html = tbl(["ID", "Group", "Item", "Vendor", "Part no.", "Qty L / F", "Unit USD", "Status", "Source", "Date", "Lead wk", "COTS", "Opt"], bom_rows)
cnt = {s: sum(1 for r in BOM if r["st"] == s) for s in ("SOURCED", "CLASS", "ASSUMED")}; cots_n = sum(1 for r in BOM if r["cots"].startswith("COTS")); cust_n = sum(1 for r in BOM if r["cots"] == "Custom")
def opt_row(lab, f): return [lab]+[f(OP[o]) for o in O4]
opt_tbl = tbl(["", "G-L: lean, 1 airframe", "G-L2: lean, 2 airframes", "G-F: full, 2 airframes", "G-F3: full, 3 airframes"], [
 opt_row("Test programme", lambda o: "Rig phase A, tap-test GVT, coupons in-house" if o["level"] == "L" else "Rig phase A, shaker GVT, ASTM coupon set"),
 opt_row("P(program stops at gate A)", lambda o: "%.0f %%" % (100*o["p_stop"])),
 opt_row("Flight campaign (median)", lambda o: "%.0f flights, %.0f weeks" % (o["camp_det"]["flights"], o["camp_det"]["weeks"])), opt_row("P(Boom attempt flown)", lambda o: "%.0f %%" % (100*o["p_success"])),
 opt_row("Cost at modal inputs (passes gate A)", lambda o: usd(o["det_cost"])), opt_row("Cost P10 / P50 / P80", lambda o: "%s / %s / %s" % (usd(o["cost"]["p10"]), usd(o["cost"]["p50"]), usd(o["cost"]["p80"]))), opt_row("Cost P95", lambda o: usd(o["cost"]["p95"])),
 opt_row("Program over (attempt flown or ended), P10 / P50 / P80", lambda o: " / ".join(o["end"]["dates"][k] for k in ("p10", "p50", "p80"))), opt_row("Weeks to completion, P50 / P80", lambda o: "%.0f / %.0f" % (o["end"]["p50"], o["end"]["p80"])),
 opt_row("Person-hours P10 / P50 / P80", lambda o: "%s / %s / %s" % tuple(format(round(o["hours"][k]), ",") for k in ("p10", "p50", "p80"))),
 opt_row("Recommended contingency (P80 minus expected)", lambda o: usd(o["cost"]["p80"]-o["det_cost"]))])
mil_rows = [[m, v["p10_date"], v["p50_date"], v["p80_date"]] for m, v in OP[REC]["milestones"].items()]
mil_tbl = tbl(["Milestone (option G-F, runs that pass gate A)", "P10", "P50", "P80"], mil_rows)
mil_all = tbl(["Program over", "P10", "P50", "P80"], [[o+" "+OP[o]["name"], *[OP[o]["end"]["dates"][k] for k in ("p10", "p50", "p80")]] for o in O4])
tl_rows = [[t["id"], E(t["name"]), t["wp"].split(" ", 1)[0], t["skill"], ",".join(t["preds"]) or "-", format(round(t["skilled_h"]), ","), format(round(t["effort_h"]), ","), "%s to %s" % (t["det_start_date"], t["det_finish_date"]), "%s / %s / %s" % (t["f10_date"], t["f50_date"], t["f80_date"]), "%.0f %%" % (100*t["crit"])] for t in OP[REC]["tasks"]]
tl_tbl = tbl(["ID", "Task", "WP", "Skill", "After", "Skilled h", "Person-h (expected)", "Levelled run", "Finish P10 / P50 / P80", "On crit. path"], tl_rows)
# labour by WP
wp = {}
for t in OP[REC]["tasks"]: a = wp.setdefault(t["wp"], [0, 0, 0]); a[0] += t["skilled_h"]; a[1] += t["effort_h"]; a[2] += t["h80"]
wp_tbl = tbl(["Work package", "Skilled-builder h", "Person-h expected (amateur factor + effort growth)", "Person-h P80"], [[k, format(round(v[0]), ","), format(round(v[1]), ","), format(round(v[2]), ",")] for k, v in wp.items()]+[["<b>Total</b>", "<b>%s</b>" % format(round(sum(v[0] for v in wp.values())), ","), "<b>%s</b>" % format(round(sum(v[1] for v in wp.values())), ","), "<b>%s</b>" % format(round(sum(v[2] for v in wp.values())), ",")]])
dist_tbl = tbl(["Input", "Min", "Mode", "Max", "Meaning"], [[k, v["lo"], v["mode"], v["hi"], v["label"]] for k, v in R["dist"].items()])
ev_tbl = tbl(["Event", "Probability", "Consequence"], [[k, v["p"], v["doc"]] for k, v in R["events"].items()]) 
def torn_tbl(o, k0, k1, sc, f):
    rows = sorted(OP[o]["tornado"]["rows"], key=lambda r: -abs(r[k1]-r[k0]))[:12]; spd = {s["key"]: s for s in OP[o]["spearman"]}
    return tbl(["Rank", "Driver", "Input low / high", "Result low", "Result high", "Swing", "Spearman rho"], [[i+1, E(r["label"]), "%.3g / %.3g" % (r["lo_val"], r["hi_val"]), f(r[k0]), f(r[k1]), f(abs(r[k1]-r[k0])), "%+.2f" % spd[r["key"]]["rho_cost" if k0 == "cost_lo" else "rho_end"]] for i, r in enumerate(rows)])
torn_c = torn_tbl(REC, "cost_lo", "cost_hi", 1, usd); torn_e = torn_tbl(REC, "end_lo", "end_hi", 1, lambda v: "%.1f wk" % v)
sweep_tbl = tbl(["Hours per person per week", "G-L done", "G-F done", "G-F cost (expected)"], [[a["hrs_wk"], a["date"], b["date"], usd(b["cost"])] for a, b in zip(OP["G-L"]["sweep_hours"], OP["G-F"]["sweep_hours"])])
oF, oL, o3 = OP["G-F"], OP["G-L"], OP["G-F3"]
sh = lambda o: o["hours"]["p50"]*R["extras"]["labour_rate_shadow"]
share = {s: sum(r["qF"]*r["uF"] for r in BOM if r["st"] == s and r["opt"] == "core") for s in cnt}; tot_core = sum(share.values())
crit_ids = [t for t in OP[REC]["tasks"] if t["crit"] >= 0.5]
CSS = """:root{--bg:#fff;--surf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0;--am:#A85F00}
body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:var(--tx);background:var(--bg);margin:0}main{max-width:1020px;margin:0 auto;padding:40px 28px}
h1{font:500 30px 'IBM Plex Serif',Georgia,serif;margin:4px 0 10px}h2{font:500 22px 'IBM Plex Serif',Georgia,serif;margin:36px 0 6px;border-top:1px solid var(--bd);padding-top:18px}h3{font:600 15px 'IBM Plex Sans',system-ui;margin:18px 0 4px}
.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--bl)}.name{font:700 14px 'Instrument Sans',system-ui;letter-spacing:-.025em}
table{border-collapse:collapse;width:100%;font-size:11.5px;margin:8px 0}th{text-align:left;font:11px 'IBM Plex Mono',monospace;color:var(--mu);border-bottom:1px solid var(--bd);padding:4px 6px}td{border-bottom:1px solid var(--bd);padding:4px 6px;vertical-align:top}
figure{margin:14px 0}figure img{max-width:100%}figcaption,.note{font:11px 'IBM Plex Mono',monospace;color:var(--mu)}.k{color:var(--am);font-weight:600}.rule{width:48px;height:1.5px;background:var(--bl);margin:6px 0 14px}a{color:var(--bl)}
footer{margin-top:40px;border-top:1px solid var(--bd);padding-top:10px;color:var(--mu);font:11px 'IBM Plex Mono',monospace}"""
H = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>SSRC-1 Rev G.2 program cost and schedule</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet"><style>%(css)s</style></head><body><main>
<div class="tag">SSRC-1 Rev G.2 · Program cost and schedule · DRAFT</div><h1>Program cost and schedule for a team of three</h1><div class="name">Benny</div><div class="rule"></div>
<h2><span class="tag">SECTION 1</span><br>Summary</h2>
<p><b>Rev G.2 rc8 (one JetCat P550 with a custom dash reheat, M1.05 at 8 to 9 km) costs more and takes longer than Rev F.2, and carries a %(pst)s chance the program ends at the first gate.</b> Baseline (full test, 2 airframes, G-F): cash cost <span class="k">%(f50)s at P50, %(f80)s at P80</span> (P10 %(f10)s), against %(fo50)s / %(fo80)s for F.2. The program is over (attempt flown, or airframes exhausted, or gate A failed) <span class="k">%(e50)s at P50 and %(e80)s at P80</span> with three people at 20 h per week each, against %(foe50)s P50 for F.2. The chance that the Boom attempt is actually flown is <span class="k">%(psF)s</span> (F.2: %(fops)s), because three things must all work: the reheat bench result, the rating test, and a flight campaign that does not lose every airframe. Own labour is not costed; the plan needs about %(h50)s person-hours (P50).</p>
<ul><li><b>Propulsion development is the new cost and the new schedule driver.</b> The two gates add a second P550, a sacrificial P550, a throttled-inlet burner bench, a burst shield, an own engine controller and a film-cooled Inconel reheat module, plus the long-range link, tracker and beacons: %(devk)s of bill at modal prices, of which the afterburner module, bench and engines are %(abk)s here. The afterburner thread (PR #92) estimates $43k and 14 months P50 for module and rig, with gate A near month 9; this model puts gate A at week %(ga)s (P50 %(gad)s) and gate B at week %(gb)s with three part-time people, and its engines cost more ($14k and $7k against $6k each in the thread, neither sourced). The airframe build is held until gate A passes.</li>
<li><b>Gate branches in the Monte-Carlo.</b> Gate A now uses the analysed odds: burner efficiency passes 0.92, flame holding 0.85, wall 0.99, so all three pass %(pgo)s and a fail %(pst0)s of the time ends the program at about %(stopd)s. Gate B (rating) is still my assumption: 6 %% %(pr6)s, 4 %% %(pr4)s, none %(pr0)s. Dash chance in flight is %(pd)s (Rev G.2 mid-Reynolds) on the best branch and %(pdlow)s with no rating.</li>
<li><b>Airframe count.</b> With the gates, going from 1 to 2 airframes raises P(attempt flown) from %(ps1)s to %(ps2)s, and a third gives %(ps3)s; the ceiling is the dash chance, not the airframes. Lean (1 airframe) gives %(psL)s. See Sec. 10.</li>
<li><b>Added cost lines:</b> P550 priced from published anchors only (JetCat lists it as 'price on request', a legacy model; assumed $14,000, range $10.5k to $23k), long-range telemetry and an antenna tracker for 9 km flights, recovery beacons, and a test range able to host flight to 30,000 ft ($8,000 hosting line plus $9,000 counsel, both ASSUMED; no enquiries made).</li>
<li><b>Schedule is crew-limited.</b> Hours per person per week is the top date driver (rank correlation %(rho)s); at 40 h per week each the same plan is over %(d40)s. ASSUMED lines are %(asp)s of the core bill; %(srp)s is SOURCED. <b>Open blockers not priced:</b> no known authorization route for supersonic flight to 30,000 ft; Rev G.2 bill 23.82 kg, with a 77 %% (policy) to 94 %% (audited) probability of weighing in under the 25 kg cap. Mass is modelled as a weigh-in check that costs delay (%(dmass)s), not an attempt; if the weigh-in fix fails 30 %% of the time (ASSUMED), the chance the attempt is flown and under 25 kg is %(pjoint)s (policy) to %(pjoint2)s (audited) (PR #74); Boom funding is personal funds only.</li></ul>
<div class="tag">TBL 1.1</div>%(opt)s
<figure><img src="figs/fig1_cost_stack.png"><figcaption>FIG 1.1 Cost by category and option, modal inputs plus contingency to P80.</figcaption></figure>
<h2><span class="tag">SECTION 2</span><br>Basis, scope and rules applied</h2>
<ul><li><b>Configuration:</b> Rev G.2 rc8 (final gear booking d3h6, PR #121 on the rc7 stack of PR #114 and PR #74, docs/revG/REV_G2_RC8_GEAR.md, SSRC_REV=G2H): one JetCat P550 with the O6 dash reheat module (ABM-1 127 mm) and own engine controller, 6 %% rpm rating, tank 5.15 kg fuel, module 2.96 kg (about $33k parts, 20 s burn), custom skew-axis main retract with knuckle (KST X10 Pro servos, bench build and test) in the wing root under the d3h6 teardrop fairing (sandwich shells, 5 ribs per side, doors; round 7075 16 x 1.5 leg, 10 mm Ti rod, pedestal MG-110, housing MG-105, strut MG-106 carrying 830 N; 830 N lateral proof, joint stiffness and 3-coupon well test), rc8 flight code (PR #134: light-off M0.95, flameout abort to idle, dead-stick pattern, canard jam, seven-point simulation check) and a low-speed fairing lift and flare retune task (PR #132 six-DOF), wheel spin test to 36,800 rpm, wheel-well root coupon, 235 mm fins with rudder yaw damper, operating limits light turbulence and wind to 10 m/s (5 m/s first flights), strip 2,900 ft (modelled as 0.30 flyable days per week), dash at Mach 1.05 and 8 km. Bill 23.151 kg (51.04 lb), fuel 4.90 kg; MTOW P50 24.17 / 23.58 kg. Wing, canard, fin, gear and chute quantities in the bill of materials stay at the G.0 values (0.20 m², 0.068 m², 0.11 m², ER-150, 0.31 m²). Rev F.2 (P1000) and the previous G.0 run are the comparison cases. The avionics group carries more than the $4,063 parts list of PR #78 because it also prices the HIL bench, loggers, spares and boards, plus the long-range link, antenna tracker and recovery beacons that 9 km flights need. Quantities flow from the Inputs sheet of the workbook.</li>
<li><b>Team:</b> three people, part-time, 20 h per week each (range 12 to 30). Person A leads structures and composites, B propulsion, mechanics and test, C avionics, software and CAD. Off-skill work is 60 %% efficient. Own labour has no cash cost; a shadow rate cell exists (default $0; at $35/h the P50 labour would be %(shp)s).</li>
<li><b>Shop:</b> the well-equipped amateur shop of structlight/DFM.md (vacuum bag, oven or hot-box to 150 °C, freezer, hobby CNC, lathe/mill, printers). No autoclave, no 5-axis, no RF welder. Hot tubes, Ti rings and bladders are bought as outsourced parts. Shop equipment the team already owns is not priced; program-specific tooling is.</li>
<li><b>COTS first:</b> %(cots)s of %(nb)s bill lines are COTS or COTS-class, %(cust)s are custom, each with the COTS option noted where one failed (gear struts, pitot probes, mount rings).</li>
<li><b>Airframe count:</b> A complete airframe sets are built up front (wing, fin, fuselage, hot section, fuel system, gear, avionics spares); a set costs the "marginal set" in the workbook. A loss consumes one set; after a loss the next set needs the campaign thread's 10 weeks (4 to 16) to ready. The engine and one avionics set are shared; each loss destroys the engine with probability 25 %% (ASSUMED) and then a replacement is bought. Lean = 1 set, full = 2 sets by default; Sec. 10 sweeps 1 to 5.</li>
<li><b>Status key:</b> SOURCED = vendor page read 2026-12-20 to 22 with URL (cached copies may carry the earlier stamp); CLASS = typical catalog-class price, quote needed; ASSUMED = placeholder or judgement. Currency 2026-12 USD; length and area in US units with SI in parentheses.</li></ul>
<h2><span class="tag">SECTION 3</span><br>Costed bill of materials</h2>
<p>%(nb)s lines: %(ns)s SOURCED, %(nc)s CLASS, %(na)s ASSUMED. The workbook (BOM sheet) carries these with live formulas; unit price for the lean level shown first where the level changes it.</p>
<div class="tag">TBL 3.1</div>%(bom)s
<p class="note">Sourced pages were sold out or low stock for several items (Cube autopilot page lists no stock; Matek GNSS, Molicel P42A and the JP controller show sold out or last items), so their lead-time ranges are wide. Engine price: JetCat dealers list the P550-PRO-GH and -GL as 'price on request' and a legacy model (orkes.eu, read 2026-12-21). The published anchors are the P400-PRO-LN at EUR 10,748 and the P350-PRO-S at EUR 6,176; the P550 is assumed at $14,000, the bench engine at the same price, and the sacrificial engine at $7,000 used (the engine thread allows $5-6k extra). The engine price driver spans 0.75 to 1.65 x. Reheat and gate hardware are ASSUMED or CLASS: the throttled-inlet bench is $8,000, the controller boards $2,800, the burst shield $2,500, and the reheat liner and nozzle from a job shop $1,400 per set (2 to 4 sets).</p>
<figure><img src="figs/fig9_leadtimes.png"><figcaption>FIG 3.1 Longest lead times in the bill.</figcaption></figure>
<h2><span class="tag">SECTION 4</span><br>Labour hours by work package</h2>
<p>Skilled-builder hours start from the manufacturing plan (PR #33) scaled x1.6 for mold prep, trimming, bonding fixtures, QC and documentation, plus new work for retractable gear, FPV, flight-control firmware, the rig and flight test. Amateur factor on hands-on tasks: mode 1.3 (1.0 to 1.9). Effort growth: mode 1.0 (0.85 to 1.6). Skill assumption: nobody has built a turbine airframe before; one person has composites experience.</p>
<div class="tag">TBL 4.1</div>%(wp)s
<figure><img src="figs/fig7_loading.png"><figcaption>FIG 4.1 Crew loading by week, expected run.</figcaption></figure>
<h2><span class="tag">SECTION 5</span><br>Program schedule</h2>
<p>Week 0 is %(start)s. The schedule levels three people against %(nt)s tasks with predecessors, maximum crew per task, lead-time waits, cure and flight-calendar waits, and rework loops. The flight-test campaign (stages S0 to S8, gates, repeats, losses, rebuild weeks) is simulated with the logic of flighttest_f/mc.py (PR #89): 0.35 flyable days per week and 1.5 flights per day (modal), with the per-flight loss and repeat probabilities of that thread, all ASSUMED. Flight days, crew hours, calendar weeks, losses and airframe exhaustion all come from the same draw in each run. The Boom 30-day notice is given once the campaign reaches the dash build-up (S8).</p>
<div class="tag">TBL 5.1</div>%(mil)s<div class="tag">TBL 5.2</div>%(milall)s
<figure><img src="figs/fig6_gantt.png"><figcaption>FIG 5.1 Resource-levelled Gantt, option G-F, with Monte-Carlo finish whiskers.</figcaption></figure>
<h3>Critical path and long-lead items</h3>
<p>Expected critical path (G-F, runs that pass gate A): %(crit)s. Tasks on the critical path in at least half of runs: %(crit50)s. Gate A (burner bench, T25) falls at week %(ga)s (P50 %(gad)s) and gate B (rating test, T27) at week %(gb)s (P50 %(gbd)s); airframe structures wait for gate A so that no airframe money is spent on an engine route that fails. Gate A is later than the engine thread's 3 to 4 months because the engine arrives after 8 to 26 weeks, the thrust stand is built first (T20 to T21), and the reheat module is built before it is tested, all with three part-time people. The longest external waits are the airspace and range agreement (12 to 60 weeks), the engine and sacrificial engine (8 to 26), and outsourced liners.</p>
<div class="tag">TBL 5.3</div>%(tl)s
<figure><img src="figs/fig8_hours_sweep.png"><figcaption>FIG 5.2 Completion versus team availability.</figcaption></figure><div class="tag">TBL 5.4</div>%(sweep)s
<h2><span class="tag">SECTION 6</span><br>Cost and completion distributions</h2>
<figure><img src="figs/fig2_cost_cdf.png"><figcaption>FIG 6.1 Cost distribution by option.</figcaption></figure>
<figure><img src="figs/fig3_end_cdf.png"><figcaption>FIG 6.2 Completion-date distribution by option.</figcaption></figure>
<p>Cost P50 sits above the modal cost because the ranges are right-skewed (range fee $0 to $48k, legal $3k to $38k, engine 0.75 to 1.65 x, ASSUMED lines 0.7 to 2.0 x). The cost curve has a step: the %(pst)s of runs that stop at gate A cost far less than the rest. Contingency is the gap from expected cost to P80: %(cont)s for G-F. Lead times, cures and flight days are sampled in the same runs, so late programs also cost more through overhead and crash exposure.</p>
<h2><span class="tag">SECTION 7</span><br>Monte-Carlo inputs</h2>
<p>3,000 runs per option, fixed seeds. Prices: each line gets its group multiplier (shared) times an independent factor 0.9 to 1.15. Tasks: each effort gets an independent factor 0.9 to 1.25. Events are Bernoulli draws.</p>
<div class="tag">TBL 7.1</div>%(dist)s<div class="tag">TBL 7.2</div>%(ev)s
<div class="tag">TBL 7.3</div>%(gates)s
<p class="note">Campaign stages and per-flight probabilities are in the table below (copied from flighttest_f/mc.py, ASSUMED). Each loss costs $1,500 for repair and requalification (ASSUMED) and 60 person-hours. Distribution shapes are judgement; no historical data for amateur turbine programs was found.</p>%(stg)s
<h2><span class="tag">SECTION 8</span><br>Sensitivity analysis</h2>
<p>Two views for option G-F. The tornado moves one input at a time from its P10 to its P90 (event probabilities from 0.5 to 1.5 x) with everything else at the mode. The Spearman rank correlation comes from the Monte-Carlo and captures interactions. Ranks agree on the leaders.</p>
<figure><img src="figs/fig4_tornado_cost.png"><figcaption>FIG 8.1 Cost tornado, G-F.</figcaption></figure><div class="tag">TBL 8.1</div>%(tc)s
<figure><img src="figs/fig5_tornado_end.png"><figcaption>FIG 8.2 Completion-time tornado, G-F.</figcaption></figure><div class="tag">TBL 8.2</div>%(te)s
<p><b>Reading.</b> Completion depends mostly on how many hours the three people can give and how much the work grows; lead times matter far less. Cost depends mostly on price accuracy of CLASS and ASSUMED lines and on the unquoted operations items. Workbook sheet Sensitivity holds the same tables for G-F, G-F3 and G-L.</p>
<h2><span class="tag">SECTION 9</span><br>Options: test level and airframe count</h2>
<ul><li><b>Reheat is now baseline.</b> There is no dry option in Rev G.2: the P550 cannot reach the dash without the reheat module, so the engine axis of the earlier study is replaced by the gate branches. The M1.2 add-on (130 kW air supply, $32,000 ASSUMED) is still not in any option.</li>
<li><b>Lean versus full:</b> full (2 airframes, shaker GVT, ASTM coupon set) costs %(fl)s more at P50 than lean with 1 airframe and ends %(flw)s weeks later; lean with 2 airframes (G-L2) sits between them. The Phase B ram-air rig of Rev F.2 is dropped: the throttled-inlet burner bench replaces it, so the full and lean levels differ less than before.</li>
<li><b>Success against cost:</b> P(attempt flown) is %(psL)s for G-L, %(psL2)s for G-L2, %(psF)s for G-F and %(psF3)s for G-F3.</li></ul>
<h2><span class="tag">SECTION 10</span><br>Airframe count and programme success</h2>
<p>The campaign logic of flighttest_f (PR #89) is joined to cost, date and the two propulsion gates. Column "modal" uses the PR #89 loss and repeat rates with the expected-value dash chance, <b>given that gate A is passed</b> (gate A stop probability is not in it); column "with uncertainty" lets loss and repeat rates (x0.5 to x2), rebuild time and flyable-day rate vary and includes the 20 %% chance of stopping at gate A and the gate B branches. The two are not comparable with the 26 / 55 / 74 %% of PR #89, which assumed a fixed 92.5 %% per-flight dash and no gates. All per-flight probabilities and gate odds are ASSUMED.</p>
<figure><img src="figs/fig11_airframes.png"><figcaption>FIG 10.1 Success probability and cost against airframe sets built.</figcaption></figure><div class="tag">TBL 10.1</div>%(attbl)s<div class="tag">TBL 10.2</div>%(atltbl)s
<p><b>Reading.</b> Going from 1 to 2 airframes adds about %(d12c)s at P50 and %(d12p)s points of success; 2 to 3 adds %(d23c)s and %(d23p)s points. The expected spend per successful attempt (mean cost divided by success probability) falls from %(c1)s at one airframe to %(c3)s at three, %(c4)s at four and %(c5)s at five, so the curve is flat beyond three. The ceiling is set by the gates and the hardware dash chance, which more airframes cannot raise. The model keeps the campaign thread's 10-week rebuild gap, and it does not include common-cause failures (a design flaw that loses every airframe), so real success odds are lower.</p>
<h2><span class="tag">SECTION 11</span><br>Shortening the schedule and ordering the gates</h2>
<p>All plans keep amateur-shop manufacture, COTS first, retractable gear and the 3-person, 20 h/week team. Levers: lean test; fewer airframes (each costs success probability, Sec. 10); the COTS gear set (ER-200 full set $899.99; adds about 1.3 kg to a bill with 0.04 kg of margin, so it is a real mass cost); outsourced labour-heavy packages at an assumed $90 per skilled hour (molds, shells, wing, fins, hot section, reheat liner); and starting the airframe before gate A, which saves the gate A wait but strands airframe spend if gate A fails (gate A fails %(pst0)s of the time).</p>
<figure><img src="figs/fig10_shorten.png"><figcaption>FIG 11.1 Completion window and cost for each plan.</figcaption></figure><div class="tag">TBL 11.1</div>%(sctbl)s
<p><b>Reading.</b> The best plan with a fair chance of flying is %(bestp)s. Outsourcing alone saves %(p4w)s weeks for %(p4c)s more; starting the airframe before gate A saves %(p5w)s weeks and costs %(p5c)s more at P50, because the crew is the binding constraint and the gate work already fills it. The one-airframe plan P7 is the cheapest and fastest at %(p7c)s and %(p7d)s, with only %(p7p)s success.</p>
<div class="tag">TBL 11.2</div>%(extbl)s
<h3>Which gate to test first</h3>
<p>Three orderings were run with the same Monte-Carlo. A go/no-go is reached when a gate fails (the burner bench fails, or the rating test gives 0 %%, which the burner thread says no COTS option closes) or when both gates pass. Spend is cash committed by that date. Rating odds are ASSUMED; gate A odds are analysed.</p>
<div class="tag">TBL 11.3</div>%(gotbl)s
<p><b>Reading.</b> %(goread)s</p>
<h3>Hours per week</h3><div class="tag">TBL 11.4</div>%(swtbl)s
<p class="note">Outsourced rate, shop availability and lead time are ASSUMED; no shop quoted. Reducing crew-hours helps only until the external waits bind: the airspace route (12 to 60 weeks) and the flight-test calendar.</p>
<h2><span class="tag">SECTION 12</span><br>Comparison with Rev F.2 and Rev G.2</h2>
<p>Rev F.2 (P1000, dry dash at M1.1, 4 to 5 km) and the earlier G.0 run (assumed gate odds, 76 %% dash chance) are taken from the previous runs of this model (cost/out/results_F2.json, results_G0.json) and use the same campaign logic. At two airframes and full test: F.2 %(fo50)s P50 and %(fops)s; G.0 previous %(g050)s P50 and %(g0ps)s; G.2 %(f50)s P50 and %(psF)s. Moving from G.0 to G.2 changes the gate A odds (stop 20 %% to %(pst0)s), the dash chance (76 %% to 98 %%) and nothing else in the bill. F.2 had no gates and its dash chance was a per-flight draw, whereas G.0 draws a fixed hardware capability per run and ends the campaign after three failed dash attempts, so G.0 gets no credit for repeating a dash that the hardware cannot make.</p>
<figure><img src="figs/fig12_f2_vs_g0.png"><figcaption>FIG 11.1 Success probability and cost against airframe sets, F.2 and G.0.</figcaption></figure><div class="tag">TBL 11.1</div>%(cmp)s
<p><b>Reading.</b> At two airframes, G.2 costs %(dc)s more at P50 and ends %(dw)s weeks later than F.2, and P(attempt flown) moves from %(fops)s to %(psF)s. G.2 buys a design that can meet the 25 kg rule (23.82 kg in the bill, P(at or under 25 kg) 55 %% in the mass Monte-Carlo) where F.2 is 27.52 kg. The extra cost is the propulsion development and 30,000 ft operations. The shortening plans were rerun for G.2 (Sec. 11).</p>
<h2><span class="tag">SECTION 12A</span><br>Rev G.2 rc8 against rc7: what changed and why</h2>
%(rc8cmp)s
<h2><span class="tag">SECTION 13</span><br>Open items, risks and what would change these numbers</h2>
<ul><li>Quotes: P550 and sacrificial engine, Volz DA 15, airspace counsel, 30,000 ft hosting range, outsourced reheat liners, controller parts. Replace rows in the workbook BOM and rerun <code>python3 cost/build_cost.py; python3 cost/build_report.py</code>.</li>
<li>Rev G.2 rc8 bill is 23.151 kg with P(at or under 25 kg) 77 %% (policy) or 94 %% (audited), and placeholders still open (wheel-well root, d2 drag, fuel P90, landing flare law, rig priors, retract actuator mass); redesign time is not priced. The ER-150 is rated 20 kg against a landing mass near 18 kg. Gate B odds and the rating dash multipliers are my placeholders; gate A odds and the 98 %% dash chance come from the G.2 and afterburner analyses. The P550 high-altitude envelope and the wheel material are unknown.</li>
<li>No authorization route exists today for supersonic flight to 30,000 ft. If the only route is a government range, cost and the transonic start date change and may exceed the P80 here. Boom funding rule: personal funds only.</li>
<li>Per-flight loss and repeat probabilities, engine-loss share, learning factor and the rate of usable flight days are judgements, not data.</li>
<li>No US sales tax by state, no holiday calendar, no wage cost, no tool purchases the team already owns, no price escalation beyond 8 %% creep.</li>
<li>The price pages were fetched through a cache: several carry a retrieval stamp one to two days old; confirm at order.</li></ul>
<h2><span class="tag">SECTION 14</span><br>Sources</h2><ul>%(src)s</ul>
<footer><span class="name">Benny</span> · 2026-12-22 · TBL/FIG numbering per section · DRAFT · cost/build_cost.py</footer></main></body></html>"""
srcs = ["<li>Rock West Composites T700S prepreg: %s (fetched 2026-12-18)</li>" % link("rw", ""), "<li>Easy Composites Rohacell 71: %s</li>" % link("ec", "")]
for k in ("jc", "jc3", "cube", "o4", "hv70", "p42", "sam", "er150", "erbc", "volz"): srcs.append("<li>%s</li>" % link(k, ""))
srcs += ["<li>%s</li>" % E(U[k]) for k in ("rig", "reheat", "mfg", "av", "gear", "dfm")]
srcs += ["<li>docs/revF/REQUIREMENTS.md, MASS_BUDGET.md (PR #74); flighttest/ (Rev E plan, regulatory findings); research/boom rules (MTOW 25 kg, personal funding).</li>"]
def pct(x): return "%.0f %%" % (100*x)
AF = {x["airframes"]: x for x in AT if x["level"] == "F"}
devk = sum(r["qF"]*r["uF"] for r in BOM if r["id"] in ("P01b", "P01c", "AV21", "AV22", "AV23") or r["grp"] == "Afterburner")
tid = {t["id"]: t for t in oF["tasks"]}

R7 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "results_rc7.json"))); R7F = R7["options"]["G-F"]
DL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "rc8_delta.json")))
def wk(a, b): return "%+.0f wk" % ((dt(b)-dt(a)).days/7.0)
def _row(n, a, b, f): return [n, f(a), f(b)]
_pj = lambda o, g: o["p_success"]*(1-g*0.3)
rc8tbl = tbl(["Metric (G-F, full test, 2 airframes)", "rc7 (f0333e1)", "rc8 (d3h6)", "Change"], [
 ["Cost P50 / P80", "%s / %s" % (usd(R7F["cost"]["p50"]), usd(R7F["cost"]["p80"])), "%s / %s" % (usd(oF["cost"]["p50"]), usd(oF["cost"]["p80"])), "%+.1fk / %+.1fk" % ((oF["cost"]["p50"]-R7F["cost"]["p50"])/1e3, (oF["cost"]["p80"]-R7F["cost"]["p80"])/1e3)],
 ["Program over P50 / P80", "%s / %s" % (R7F["end"]["dates"]["p50"], R7F["end"]["dates"]["p80"]), "%s / %s" % (oF["end"]["dates"]["p50"], oF["end"]["dates"]["p80"]), "%+.1f / %+.1f wk" % (oF["end"]["p50"]-R7F["end"]["p50"], oF["end"]["p80"]-R7F["end"]["p80"])],
 ["P(attempt flown)", pct(R7F["p_success"]), pct(oF["p_success"]), "%+.1f pts" % (100*(oF["p_success"]-R7F["p_success"]))],
 ["Flown and at or under 25 kg (policy / audited)", "%s / %s" % (pct(_pj(R7F, 0.23)), pct(_pj(R7F, 0.06))), "%s / %s" % (pct(_pj(oF, 0.23)), pct(_pj(oF, 0.06))), "%+.1f / %+.1f pts" % (100*(_pj(oF, 0.23)-_pj(R7F, 0.23)), 100*(_pj(oF, 0.06)-_pj(R7F, 0.06)))],
 ["Gate A P50 / gate B P50", "%s / %s" % (R7F["milestones"]["Gate A: burner bench decision"]["p50_date"], R7F["milestones"]["Gate B: rating test decision"]["p50_date"]), "%s / %s" % (oF["milestones"]["Gate A: burner bench decision"]["p50_date"], oF["milestones"]["Gate B: rating test decision"]["p50_date"]), "-"],
 ["Person-hours P50", format(int(round(R7F["hours"]["p50"], -1)), ","), format(int(round(oF["hours"]["p50"], -1)), ","), "%+d h" % round(oF["hours"]["p50"]-R7F["hours"]["p50"], -1)],
 ["Mass bill / P(at or under 25 kg) policy / audited", "23.13 kg / 77 / 94 %", "23.151 kg / 77 / 94 %", "+0.021 kg; odds unchanged"],
 ["Per attempt incl. fuel (design odds, policy / audited)", "53 / 65 %", "53 / 65 %", "same (PR #121)"]])
_d = lambda a, b, k: DL[a][k]-DL[b][k]
rc8cmp = ("<p>The rc8 design change (wing-root gear under the d3h6 teardrop fairing, PR #121) leaves the flight odds as booked (dash about 100 %, joint 59 / 72 %, per attempt 53 / 65 %, mass 77 / 94 %) because the drag, mass and six-DOF checks closed. It therefore moves this estimate only through added work, not through the probability of the dash. The program model adds one new risk event, the fairing lift loss applying at low speed (50 % ASSUMED).</p><div class='tag'>TBL 12A.1</div>" + rc8tbl +
 "<p><b>Decomposition (same seed, 2,000 runs, G-F):</b> the new test and flight-code hours (T26 +20/+20 h, T35 +80/+100 h for the reconciled leg, MG-106, fairing shells and doors; T36 +130/+160 h for PR #134 flight code and the seven-point six-DOF validation; T38 +40/+50 h for the 830 N lateral proof, joint stiffness and the 3-coupon well test; new T39 50/70 h for low-speed CFD and flare retune) move P50 cost by %(c1)s and the end by %(e1)s; the new bill lines G10 fairing shells and mold plates, G11 reconciled leg hardware and X13 proof fixture move cost by %(c2)s; the flare-retune event (50 %, 5 weeks median delay, 60 % of 50-70 h rework) moves cost by %(c3)s and the end by %(e3)s. All of these inputs are ASSUMED hours or prices, not quotes.</p>"
 "<p><b>Not priced:</b> GL engine variant (+0.305 kg, -10 points of mass odds, unbooked), MR1 duct leak coupon (+0.11 kg if it fails), engine-out at dash (dead core 0/8 landings in six-DOF, handled only by flight-code requirement R3), servo back-drive bench test, and a second fairing iteration if the true drag exceeds the booked +20 N (CFD +12.6 N on the OML body; +30 to +58 N on earlier shapes, dash falls to 87 % at +46 N).</p>")
_rep = dict(
  c1=usd(abs(_d("minus_flare", "minus_flare_hours", "cost_p50"))), e1="%.1f wk" % (_d("minus_flare", "minus_flare_hours", "end_p50")), c2=usd(abs(_d("minus_flare_hours", "minus_flare_hours_bom", "cost_p50"))),
  c3=usd(abs(_d("rc8", "minus_flare", "cost_p50"))), e3="%.1f wk" % (_d("rc8", "minus_flare", "end_p50")))
for _k, _v in _rep.items(): rc8cmp = rc8cmp.replace("%(" + _k + ")s", _v)
page = H % dict(rc8cmp=rc8cmp, css=CSS, f50=usd(oF["cost"]["p50"]), f80=usd(oF["cost"]["p80"]), f10=usd(oF["cost"]["p10"]), e50=oF["end"]["dates"]["p50"], e80=oF["end"]["dates"]["p80"], h50=format(int(round(oF["hours"]["p50"], -1)), ","),
  fo50=usd(FO["cost"]["p50"]), fo80=usd(FO["cost"]["p80"]), foe50=FO["end"]["dates"]["p50"], fops=pct(FO["p_success"]), psF=pct(oF["p_success"]), psL=pct(oL["p_success"]), psL2=pct(OP["G-L2"]["p_success"]), psF3=pct(o3["p_success"]), ps1=pct(AF[1]["p_success"]), ps2=pct(AF[2]["p_success"]), ps3=pct(AF[3]["p_success"]),
  devk=usd(devk), pgo=pct(pA), pst0=pct(1-pA), pjoint=pct(oF["p_success"]*(1-0.23*0.3)), pjoint2=pct(oF["p_success"]*(1-0.06*0.3)), dmass="8 weeks median, 4 to 16, at 23 %", abk=usd(sum(r["qF"]*r["uF"] for r in BOM if r["grp"] == "Afterburner" or r["id"] in ("P01b", "P01c"))), g050=usd(G0F["cost"]["p50"]), g0ps=pct(G0F["p_success"]), pst=pct(oF["p_stop"]), pr6=pct(1-EVENTS["g_r4"]-EVENTS["g_r0"]), pr4=pct(EVENTS["g_r4"]), pr0=pct(EVENTS["g_r0"]), pd=pct(PDASH_G), pdlow=pct(PDASH_G*R0_X),
  stopd=oF["milestones"]["Gate A: burner bench decision"]["p50_date"],
  rho="%+.2f" % [s_ for s_ in oF["spearman"] if s_["key"] == "hrs_wk"][0]["rho_end"], d40=[x for x in oF["sweep_hours"] if x["hrs_wk"] == 40][0]["date"],
  asp="%.0f %%" % (100*share["ASSUMED"]/tot_core), srp="%.0f %%" % (100*share["SOURCED"]/tot_core), cots=cots_n, cust=cust_n, nb=len(BOM),
  ns=cnt["SOURCED"], nc=cnt["CLASS"], na=cnt["ASSUMED"], bom=bom_html, wp=wp_tbl, start=START, nt=len(oF["tasks"]), mil=mil_tbl, milall=mil_all, crit=" > ".join(oF["crit_path"]), crit50=", ".join(t["id"] for t in crit_ids), tl=tl_tbl, sweep=sweep_tbl,
  ga="%.0f" % tid["T25"]["det_finish"], gad=tid["T25"]["f50_date"], gb="%.0f" % tid["T27"]["det_finish"], gbd=tid["T27"]["f50_date"],
  cont=usd(oF["cost"]["p80"]-oF["det_cost"]), dist=dist_tbl, ev=ev_tbl, tc=torn_c, te=torn_e, fl=usd(oF["cost"]["p50"]-oL["cost"]["p50"]), flw="%.0f" % (oF["end"]["p50"]-oL["end"]["p50"]), src="".join(srcs), opt=opt_tbl, marg=usd(MARG),
  pm1=pct(AF[1]["p_success_modal"]), pm2=pct(AF[2]["p_success_modal"]), pm3=pct(AF[3]["p_success_modal"]), attbl=at_tbl, atltbl=atl_tbl, stg=stg_tbl, gates=gate_tbl, cmp=cmp_tbl,
  d12c=usd(AF[2]["cost"]["p50"]-AF[1]["cost"]["p50"]), d12p="%.0f" % (100*(AF[2]["p_success"]-AF[1]["p_success"])), d23c=usd(AF[3]["cost"]["p50"]-AF[2]["cost"]["p50"]), d23p="%.0f" % (100*(AF[3]["p_success"]-AF[2]["p_success"])),
  c1=usd(AF[1]["cost_per_success"]), c3=usd(AF[3]["cost_per_success"]), c4=usd(AF[4]["cost_per_success"]), c5=usd(AF[5]["cost_per_success"]),
  shp=usd(sh(oF)), engk=14, sctbl=sc_tbl, extbl=ex_tbl, swtbl=sw_tbl2, gotbl=go_tbl, goread=go_read, bestp="P6 (%s P50, over %s, %s success)" % (usd(SCD["P6"]["cost"]["p50"]), SCD["P6"]["end"]["d50"], pct(SCD["P6"]["p_success"])), p4w="%.0f" % (b0["end"]["p50"]-SCD["P4"]["end"]["p50"]), p4c=usd(SCD["P4"]["cost"]["p50"]-b0["cost"]["p50"]), p5w="%.0f" % (b0["end"]["p50"]-SCD["P5"]["end"]["p50"]), p5c=usd(SCD["P5"]["cost"]["p50"]-b0["cost"]["p50"]), p7c=usd(SCD["P7"]["cost"]["p50"]), p7d=SCD["P7"]["end"]["d50"], p7p=pct(SCD["P7"]["p_success"]),
  dc=usd(oF["cost"]["p50"]-FO["cost"]["p50"]), dw="%.0f" % (oF["end"]["p50"]-FO["end"]["p50"]))
open(os.path.join(HERE, "SSRC1_RevG2_Cost_Schedule.html"), "w").write(page)
# chapter.json
tc = sorted(oF["tornado"]["rows"], key=lambda r: -abs(r["cost_hi"]-r["cost_lo"]))[:5]; te = sorted(oF["tornado"]["rows"], key=lambda r: -abs(r["end_hi"]-r["end_lo"]))[:5]
ch = dict(id="cost_schedule", title="Program cost and schedule (team of three)", owner="Estimate program cost and schedule", status="draft",
  abstract="Costed bill of materials (%d lines: %d sourced, %d class, %d assumed), labour by work package and a resource-levelled schedule for a team of three building SSRC-1 Rev G.2 (rc8, P550 + dash reheat, gates A and B) in an amateur workshop. Baseline (full test, 2 airframes): %s P50 / %s P80, program over %s P50 / %s P80 at 20 h per person per week. Monte-Carlo with sensitivity tornadoes for cost and date." % (len(BOM), cnt["SOURCED"], cnt["CLASS"], cnt["ASSUMED"], usd(oF["cost"]["p50"]), usd(oF["cost"]["p80"]), oF["end"]["dates"]["p50"], oF["end"]["dates"]["p80"]),
  results=[dict(name="Cost P10 / P50 / P80, %s" % o, us="%s / %s / %s" % (usd(OP[o]["cost"]["p10"]), usd(OP[o]["cost"]["p50"]), usd(OP[o]["cost"]["p80"])), si="", source="cost/out/results.json") for o in O4]+
   [dict(name="Program over P50 / P80, %s" % o, us="%s / %s" % (OP[o]["end"]["dates"]["p50"], OP[o]["end"]["dates"]["p80"]), si="%.0f / %.0f weeks" % (OP[o]["end"]["p50"], OP[o]["end"]["p80"]), source="cost/model.py") for o in O4]+
   [dict(name="Person-hours P50 / P80 (G-F)", us="%s / %s h" % (format(round(oF["hours"]["p50"]), ","), format(round(oF["hours"]["p80"]), ",")), si="", source="Labour sheet"), dict(name="Top cost drivers (G-F)", us="; ".join(r["label"] for r in tc[:3]), si="", source="Sensitivity"), dict(name="Top date drivers (G-F)", us="; ".join(r["label"] for r in te[:3]), si="", source="Sensitivity")],
  tables=[dict(caption="Options", head=["", "G-L", "G-L2", "G-F", "G-F3"], rows=[["Cost P50"]+[usd(OP[o]["cost"]["p50"]) for o in O4], ["Cost P80"]+[usd(OP[o]["cost"]["p80"]) for o in O4], ["Done P50"]+[OP[o]["end"]["dates"]["p50"] for o in O4], ["Done P80"]+[OP[o]["end"]["dates"]["p80"] for o in O4]]),
          dict(caption="Milestones, G-F", head=["Milestone", "P10", "P50", "P80"], rows=mil_rows)],
  figures=[dict(path="figs/%s.png" % f, caption=c, source="cost/build_report.py") for f, c in (("fig1_cost_stack", "Cost by category and option"), ("fig2_cost_cdf", "Cost distribution"), ("fig3_end_cdf", "Completion distribution"), ("fig4_tornado_cost", "Cost tornado"), ("fig5_tornado_end", "Completion tornado"), ("fig6_gantt", "Resource-levelled Gantt"), ("fig7_loading", "Crew loading"), ("fig10_shorten", "Schedule-shortening plans"), ("fig11_airframes", "Success probability and cost against airframe sets"), ("fig12_f2_vs_g0", "Rev F.2 against Rev G.2"))],
  animations=[], body_md="Full chapter: cost/SSRC1_RevG2_Cost_Schedule.html; workbook cost/SSRC1_RevG2_Cost_Schedule_Workbook.xlsx; machine-readable schedule cost/out/schedule.json.",
  sources=[dict(key="BOMsrc", cite="Vendor pages listed in TBL 3.1, fetched 2026-12-20 to 22", url="https://www.robotshop.com/products/cube-orange-standard-set")])
json.dump(ch, open(os.path.join(HERE, "chapter.json"), "w"), indent=1)
print("report ok", len(page))
