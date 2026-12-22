"""Figures, branded HTML chapter, chapter.json from out/results.json.  Run after build_cost.py."""
import json, os, datetime, html
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); import sys; sys.path.insert(0, HERE)
from data import *
R = json.load(open(os.path.join(HERE, "out/results.json"))); FIG = os.path.join(HERE, "figs"); os.makedirs(FIG, exist_ok=True)
C = dict(blue="#2F6FEB", amber="#E0900A", teal="#139C84", coral="#D8492F", violet="#7A63DB", text="#0B0C0E", muted="#5B6068", border="#E3E5E9")
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": C["border"], "axes.labelcolor": C["muted"], "xtick.color": C["muted"], "ytick.color": C["muted"], "axes.grid": True, "grid.color": C["border"], "grid.linewidth": 0.6, "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False})
O4 = ["D-L", "D-F", "A-L", "A-F"]; OP = R["options"]; REC = "D-F"
d0 = datetime.date.fromisoformat(START)
def dt(w): return d0+datetime.timedelta(days=round(w*7))
usd = lambda x: "$"+format(round(x), ",")
def note(fig, s): fig.text(0.01, 0.008, s, fontsize=6.5, color=C["muted"], family="monospace")
def save(fig, n): fig.savefig(os.path.join(FIG, n+".png"), dpi=150); plt.close(fig)
OC = dict(zip(O4, (C["teal"], C["blue"], C["amber"], C["coral"])))

# ---- fig 1 cost stack
cat = [("Engine and afterburner", ["Propulsion", "Afterburner"], C["blue"]), ("Airframe materials and outsourced", ["Materials", "Outsourced"], C["teal"]), ("Tooling", ["Tooling"], C["amber"]),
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
ax.set_xticks(range(4)); ax.set_xticklabels(["Dry, lean", "Dry, full", "Reheat, lean", "Reheat, full"]); note(fig, "Source: cost/build_cost.py. No own labour, no sales tax beyond the creep allowance. TBL 3.1 gives every line."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig1_cost_stack")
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
    note(fig, "One-at-a-time, option D-F, other inputs at mode, events at expected value. Base line = modal programme."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, fn)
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
ax.set_xlabel("Bar: levelled expected run (outlined: critical). Whisker: finish P10-P80.", fontsize=8); note(fig, "Option D-F. 3 people, 20 h/week each, skill-matched at 1.0, off-skill at 0.6. Source: cost/model.py; schedule.json."); fig.tight_layout(rect=(0, 0.02, 1, 1)); save(fig, "fig6_gantt")
# ---- crew loading
ld = o["loading"]; wk = sorted(int(k) for k in ld); fig, ax = plt.subplots(figsize=(7.4, 3.4)); bot = np.zeros(len(wk))
for k, col, lab in (("A", C["blue"], "Person A (structures and composites)"), ("B", C["teal"], "Person B (propulsion, mechanics, test)"), ("C", C["amber"], "Person C (avionics, software, CAD)")):
    v = np.array([ld[str(w)][k] for w in wk]); ax.bar(wk, v, bottom=bot, color=col, width=1.0, label=lab); bot += v
ax.set_xlabel("Week from %s" % START); ax.set_ylabel("Crew hours per week"); ax.legend(frameon=False, fontsize=7, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.15)); note(fig, "Option D-F expected run. Gaps are waits on lead times, cures or the flight-test calendar."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig7_loading")
# ---- hours/week sweep
fig, ax = plt.subplots(figsize=(6.6, 3.4))
for oo in ("D-L", "D-F"): s = OP[oo]["sweep_hours"]; ax.plot([x["hrs_wk"] for x in s], [x["end"]/52 for x in s], marker="o", color=OC[oo], lw=2, label=oo)
ax.set_xlabel("Hours per person per week (3 people)"); ax.set_ylabel("Years to Boom attempt complete"); ax.legend(frameon=False, fontsize=8); note(fig, "Expected run, modal inputs. 40 h/week each is full-time."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig8_hours_sweep")
# ---- long lead
bl = sorted([r for r in BOM if r["lead"][2] > 0], key=lambda r: -r["lead"][2])[:14][::-1]
fig, ax = plt.subplots(figsize=(7.2, 4.0))
for i, r in enumerate(bl): ax.plot([r["lead"][0], r["lead"][2]], [i, i], color=C["muted"], lw=2); ax.plot(r["lead"][1], i, "o", color=C["coral"] if r["st"] == "ASSUMED" else C["blue"])
ax.set_yticks(range(len(bl))); ax.set_yticklabels([("%s %s" % (r["id"], r["item"]))[:56] for r in bl], fontsize=6.5); ax.set_xlabel("Lead time, weeks (min, mode, max)"); note(fig, "Coral dot = price status ASSUMED. Lead times are judgement; stock shown 'sold out' or 'last items' on sourced pages widens them."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig9_leadtimes")


import html
E = html.escape
def tbl(h, rows, cls=""): return "<table%s><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (cls, "".join("<th>%s</th>" % x for x in h), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows))
SC = R["scenarios"]
fig, ax = plt.subplots(figsize=(7.6, 3.8))
for i, sc_ in enumerate(SC[::-1]):
    a = dt(sc_["end"]["p50"]); b = dt(sc_["end"]["p80"]); col = C["blue"] if sc_["id"] != "P5" else C["coral"]
    ax.barh(i, (b-a).days, left=a.toordinal(), color=col, height=0.55); ax.plot([dt(sc_["end"]["p10"]).toordinal()], [i], "|", color=C["text"], ms=10)
    ax.text(b.toordinal()+8, i, "%s P50 / %s P80" % (usd(sc_["cost"]["p50"]), usd(sc_["cost"]["p80"])), va="center", fontsize=7, color=C["muted"])
ax.set_yticks(range(len(SC))); ax.set_yticklabels([x["id"]+" "+x["name"][:42] for x in SC[::-1]], fontsize=7)
xt = [datetime.date(y, m_, 1) for y in (2028, 2029, 2030) for m_ in (1, 7)]; ax.set_xticks([x.toordinal() for x in xt]); ax.set_xticklabels([x.strftime("%b %y") for x in xt], fontsize=7); ax.set_xlim(datetime.date(2028, 1, 1).toordinal(), datetime.date(2030, 9, 1).toordinal())
ax.set_xlabel("Boom attempt complete: tick = P10, bar = P50 to P80"); note(fig, "1,500 Monte-Carlo runs per plan, 3 people at 20 h/week. Plan costs from the bill plus bought assemblies and outsourced labour."); fig.tight_layout(rect=(0, 0.03, 1, 1)); save(fig, "fig10_shorten")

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
b0 = SC[0]
import model as _M
MARG = sum((r["qF"]-r["qL"])*r["uL"] for r in BOM if r["grp"] in AIRGROUPS and r["opt"] == "core")
stg_tbl = tbl(["Stage", "Flights for gate", "P(loss) per flight", "P(repeat)"], [[a_, b_, c_, d_] for a_, b_, c_, d_ in STAGES])
sc_tbl = tbl(["Plan", "What changes", "Cost P50 / P80", "Program over P50 / P80", "P(attempt flown)", "Person-h P50", "Date vs baseline (P50)", "Cost vs baseline (P50)"], [[x["id"]+" "+E(x["name"]), E(x["notes"]), "%s / %s" % (usd(x["cost"]["p50"]), usd(x["cost"]["p80"])), "%s / %s" % (x["end"]["d50"], x["end"]["d80"]), "%.0f %%" % (100*x["p_success"]), format(round(x["hours"]["p50"]), ","),
   "%+.0f wk" % (x["end"]["p50"]-b0["end"]["p50"]), "%+s" % usd(x["cost"]["p50"]-b0["cost"]["p50"])] for x in SC])
ex_tbl = tbl(["Plan", "Bought assembly or outsourced item", "USD"], [[x["id"], E(a), usd(b)] for x in SC for a, b in x["extra"]])
sw_tbl2 = tbl(["Hours per person per week", "Baseline P0 done", "Baseline cost", "Shortened P5 done", "P5 cost", "P7 done", "P7 cost"], [[a["hrs_wk"], a["date"], usd(a["cost"]), b["date"], usd(b["cost"]), c_["date"], usd(c_["cost"])] for a, b, c_ in zip(SC[0]["sweep"], SC[5]["sweep"], SC[7]["sweep"])])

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
opt_tbl = tbl(["", "Dry, lean (D-L)", "Dry, full (D-F)", "Reheat, lean (A-L)", "Reheat, full (A-F)"], [
 opt_row("Test programme", lambda o: "Rig phase A only; tap-test GVT; 1 airframe set" if o["level"] == "L" else "Rig phases A+B (50 kW air); shaker GVT; 2 airframe sets"),
 opt_row("Flight campaign (median)", lambda o: "%.0f flights, %.0f weeks" % (o["camp_det"]["flights"], o["camp_det"]["weeks"])), opt_row("P(Boom attempt flown)", lambda o: "%.0f %%" % (100*o["p_success"])),
 opt_row("Cost at modal inputs (expected)", lambda o: usd(o["det_cost"])), opt_row("Cost P10 / P50 / P80", lambda o: "%s / %s / %s" % (usd(o["cost"]["p10"]), usd(o["cost"]["p50"]), usd(o["cost"]["p80"]))), opt_row("Cost P95", lambda o: usd(o["cost"]["p95"])),
 opt_row("Boom attempt complete, P10 / P50 / P80", lambda o: " / ".join(o["end"]["dates"][k] for k in ("p10", "p50", "p80"))), opt_row("Weeks to completion, P50 / P80", lambda o: "%.0f / %.0f" % (o["end"]["p50"], o["end"]["p80"])),
 opt_row("Person-hours P10 / P50 / P80", lambda o: "%s / %s / %s" % tuple(format(round(o["hours"][k]), ",") for k in ("p10", "p50", "p80"))),
 opt_row("Recommended contingency (P80 minus expected)", lambda o: usd(o["cost"]["p80"]-o["det_cost"]))])
mil_rows = [[m, v["p10_date"], v["p50_date"], v["p80_date"]] for m, v in OP[REC]["milestones"].items()]
mil_tbl = tbl(["Milestone (option D-F)", "P10", "P50", "P80"], mil_rows)
mil_all = tbl(["Boom attempt complete", "P10", "P50", "P80"], [[o+" "+OP[o]["name"], *[OP[o]["end"]["dates"][k] for k in ("p10", "p50", "p80")]] for o in O4])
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
sweep_tbl = tbl(["Hours per person per week", "D-L done", "D-F done", "D-F cost (expected)"], [[a["hrs_wk"], a["date"], b["date"], usd(b["cost"])] for a, b in zip(OP["D-L"]["sweep_hours"], OP["D-F"]["sweep_hours"])])
oF, oL, aF = OP["D-F"], OP["D-L"], OP["A-F"]
ab_dc = R["extras"]["ab_delta_cost"]; ab_dw = R["extras"]["ab_delta_wk"]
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
H = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>SSRC-1 Rev F program cost and schedule</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet"><style>%(css)s</style></head><body><main>
<div class="tag">SSRC-1 Rev F.1 · Program cost and schedule · DRAFT</div><h1>Program cost and schedule for a team of three</h1><div class="name">Benny</div><div class="rule"></div>
<h2><span class="tag">SECTION 1</span><br>Summary</h2>
<p><b>Recommended plan: dry P1000, full test programme (D-F).</b> Cash cost <span class="k">%(f50)s at P50, %(f80)s at P80</span> (P10 %(f10)s). The program ends (attempt flown, or all airframes lost) <span class="k">%(e50)s at P50 and %(e80)s at P80</span> with three people at 20 h per week each. The campaign model gives only a <span class="k">%(psF)s chance the Boom attempt is actually flown with two airframes</span> (%(psm2)s at the campaign thread's modal loss rates); see Sec. 10 for how that changes with airframe count. Own labour is not costed; the plan needs about %(h50)s person-hours (P50).</p>
<ul><li><b>Lean test programme</b> (D-L, one airframe): %(l50)s P50, %(l80)s P80, over %(le50)s P50 and %(le80)s P80, but only %(psL)s chance of flying the attempt. One loss ends the program.</li>
<li><b>Afterburner option</b> adds about %(abc)s and %(abw)s weeks at the full test level (A-F: %(a50)s P50, %(ae50)s P50), plus a rig campaign of 20 s light-ups. It stays an option: the hardware adds 1.9 kg net plus 0.8 kg of fuel (PR #82) to a design already over the mass rule.</li>
<li><b>Schedule is crew-limited, not lead-time-limited.</b> Engine on hand %(eng)s (P50). Hours per person per week is the top driver of the date (rank correlation %(rho)s); see Sec. 8. At 40 h per week each the same plan finishes %(d40)s.</li>
<li><b>Cost is dominated by operations and unquoted items.</b> Flight operations are %(opsp)s of the modal cost. ASSUMED lines are %(asp)s of the core bill; only %(srp)s is SOURCED. Quotes for the engine, range fee, airspace counsel and Volz servos would remove the most uncertainty.</li>
<li><b>Airframe count is the main cost-versus-success lever:</b> each added airframe set costs about %(marg)s of bill plus about 250 person-hours and raises success by 10 to 30 points (Sec. 10). <b>Open blockers not priced:</b> no known authorization route for supersonic flight at 4-5 km AGL; Rev F.2 mass is 27.52 kg against the 25.0 kg rule (PR #74 branch); Boom funding rule says personal funds only.</li></ul>
<div class="tag">TBL 1.1</div>%(opt)s
<figure><img src="figs/fig1_cost_stack.png"><figcaption>FIG 1.1 Cost by category and option, modal inputs plus contingency to P80.</figcaption></figure>
<h2><span class="tag">SECTION 2</span><br>Basis, scope and rules applied</h2>
<ul><li><b>Configuration:</b> Rev F.2 frozen at b0fae18 (PR #74 branch): bill 27.52 kg, 2.5 m fuselage, 0.25 m² (2.69 ft²) wing, larger canard with two HV70 servos, JP Hobby ER-200 retracts with custom 90 mm oleos, drag chute, belly-pod avionics with FPV, dedicated engine pack, dry JetCat P1000-PRO, reheat as option B. The avionics group here carries more than the $4,063 parts list of PR #78 because it also prices the HIL bench, loggers, telemetry, spares and boards. Quantities flow from the Inputs sheet of the workbook.</li>
<li><b>Team:</b> three people, part-time, 20 h per week each (range 12 to 30). Person A leads structures and composites, B propulsion, mechanics and test, C avionics, software and CAD. Off-skill work is 60 %% efficient. Own labour has no cash cost; a shadow rate cell exists (default $0; at $35/h the P50 labour would be %(shp)s).</li>
<li><b>Shop:</b> the well-equipped amateur shop of structlight/DFM.md (vacuum bag, oven or hot-box to 150 °C, freezer, hobby CNC, lathe/mill, printers). No autoclave, no 5-axis, no RF welder. Hot tubes, Ti rings and bladders are bought as outsourced parts. Shop equipment the team already owns is not priced; program-specific tooling is.</li>
<li><b>COTS first:</b> %(cots)s of %(nb)s bill lines are COTS or COTS-class, %(cust)s are custom, each with the COTS option noted where one failed (gear struts, pitot probes, mount rings).</li>
<li><b>Airframe count:</b> A complete airframe sets are built up front (wing, fin, fuselage, hot section, fuel system, gear, avionics spares); a set costs the "marginal set" in the workbook. A loss consumes one set; after a loss the next set needs the campaign thread's 10 weeks (4 to 16) to ready. The engine and one avionics set are shared; each loss destroys the engine with probability 25 %% (ASSUMED) and then a replacement is bought. Lean = 1 set, full = 2 sets by default; Sec. 10 sweeps 1 to 5.</li>
<li><b>Status key:</b> SOURCED = vendor page read 2026-12-20 to 22 with URL (cached copies may carry the earlier stamp); CLASS = typical catalog-class price, quote needed; ASSUMED = placeholder or judgement. Currency 2026-12 USD; length and area in US units with SI in parentheses.</li></ul>
<h2><span class="tag">SECTION 3</span><br>Costed bill of materials</h2>
<p>%(nb)s lines: %(ns)s SOURCED, %(nc)s CLASS, %(na)s ASSUMED. The workbook (BOM sheet) carries these with live formulas; unit price for the lean level shown first where the level changes it.</p>
<div class="tag">TBL 3.1</div>%(bom)s
<p class="note">Sourced pages were sold out or low stock for several items (Cube autopilot page lists no stock; Matek GNSS, Molicel P42A and the JP controller show sold out or last items), so their lead-time ranges are wide. Engine price: JetCat lists the P1000-PRO as 'price on request' (part 71157-0000); the P300-PRO engine alone is $6,842 at one US dealer, used as an anchor only. The earlier plan assumed $13.5k; this one assumes $16k (range $12k to $26k).</p>
<figure><img src="figs/fig9_leadtimes.png"><figcaption>FIG 3.1 Longest lead times in the bill.</figcaption></figure>
<h2><span class="tag">SECTION 4</span><br>Labour hours by work package</h2>
<p>Skilled-builder hours start from the manufacturing plan (PR #33) scaled x1.6 for mold prep, trimming, bonding fixtures, QC and documentation, plus new work for retractable gear, FPV, flight-control firmware, the rig and flight test. Amateur factor on hands-on tasks: mode 1.3 (1.0 to 1.9). Effort growth: mode 1.0 (0.85 to 1.6). Skill assumption: nobody has built a turbine airframe before; one person has composites experience.</p>
<div class="tag">TBL 4.1</div>%(wp)s
<figure><img src="figs/fig7_loading.png"><figcaption>FIG 4.1 Crew loading by week, expected run.</figcaption></figure>
<h2><span class="tag">SECTION 5</span><br>Program schedule</h2>
<p>Week 0 is %(start)s. The schedule levels three people against %(nt)s tasks with predecessors, maximum crew per task, lead-time waits, cure and flight-calendar waits, and rework loops. The flight-test campaign (stages S0 to S8, gates, repeats, losses, rebuild weeks) is simulated with the logic of flighttest_f/mc.py (PR #89): 0.35 flyable days per week and 1.5 flights per day (modal), with the per-flight loss and repeat probabilities of that thread, all ASSUMED. Flight days, crew hours, calendar weeks, losses and airframe exhaustion all come from the same draw in each run. The Boom 30-day notice is given once the campaign reaches the dash build-up (S8).</p>
<div class="tag">TBL 5.1</div>%(mil)s<div class="tag">TBL 5.2</div>%(milall)s
<figure><img src="figs/fig6_gantt.png"><figcaption>FIG 5.1 Resource-levelled Gantt, option D-F, with Monte-Carlo finish whiskers.</figcaption></figure>
<h3>Critical path and long-lead items</h3>
<p>Expected critical path (D-F): %(crit)s. Tasks on the critical path in at least half of runs: %(crit50)s. The path is set by crew hours through rig Phase A, integration, ground test and the flight-test calendar, not by the engine (on hand %(eng)s). The longest external waits are the airspace and range agreement (12 to 60 weeks, mode 28), the engine (8 to 26), outsourced hot tubes (4 to 12) and stocked-out COTS parts. The airspace route (T08) is modelled as a lead time and is not on the critical path while crew hours and the flight campaign dominate; a failed route would end the program and is not modelled.</p>
<div class="tag">TBL 5.3</div>%(tl)s
<figure><img src="figs/fig8_hours_sweep.png"><figcaption>FIG 5.2 Completion versus team availability.</figcaption></figure><div class="tag">TBL 5.4</div>%(sweep)s
<h2><span class="tag">SECTION 6</span><br>Cost and completion distributions</h2>
<figure><img src="figs/fig2_cost_cdf.png"><figcaption>FIG 6.1 Cost distribution by option.</figcaption></figure>
<figure><img src="figs/fig3_end_cdf.png"><figcaption>FIG 6.2 Completion-date distribution by option.</figcaption></figure>
<p>Cost P50 sits above the modal cost because the ranges are right-skewed (range fee $0 to $30k, legal $2k to $25k, engine $12k to $26k, ASSUMED lines 0.7 to 2.0 x). Contingency is the gap from expected cost to P80: %(cont)s for D-F. Lead times, cures and flight days are sampled in the same runs, so late programs also cost more through overhead and crash exposure.</p>
<h2><span class="tag">SECTION 7</span><br>Monte-Carlo inputs</h2>
<p>3,000 runs per option, fixed seeds. Prices: each line gets its group multiplier (shared) times an independent factor 0.9 to 1.15. Tasks: each effort gets an independent factor 0.9 to 1.25. Events are Bernoulli draws.</p>
<div class="tag">TBL 7.1</div>%(dist)s<div class="tag">TBL 7.2</div>%(ev)s
<p class="note">Campaign stages and per-flight probabilities are in the table below (copied from flighttest_f/mc.py, ASSUMED). Each loss costs $1,500 for repair and requalification (ASSUMED) and 60 person-hours. Distribution shapes are judgement; no historical data for amateur turbine programs was found.</p>%(stg)s
<h2><span class="tag">SECTION 8</span><br>Sensitivity analysis</h2>
<p>Two views for option D-F. The tornado moves one input at a time from its P10 to its P90 (event probabilities from 0.5 to 1.5 x) with everything else at the mode. The Spearman rank correlation comes from the Monte-Carlo and captures interactions. Ranks agree on the leaders.</p>
<figure><img src="figs/fig4_tornado_cost.png"><figcaption>FIG 8.1 Cost tornado, D-F.</figcaption></figure><div class="tag">TBL 8.1</div>%(tc)s
<figure><img src="figs/fig5_tornado_end.png"><figcaption>FIG 8.2 Completion-time tornado, D-F.</figcaption></figure><div class="tag">TBL 8.2</div>%(te)s
<p><b>Reading.</b> Completion depends mostly on how many hours the three people can give and how much the work grows; lead times matter far less. Cost depends mostly on price accuracy of CLASS and ASSUMED lines and on the unquoted operations items. Workbook sheet Sensitivity holds the same tables for D-F, A-F and D-L.</p>
<h2><span class="tag">SECTION 9</span><br>Options: dry versus afterburner, lean versus full</h2>
<ul><li><b>Dry versus reheat:</b> %(abc)s and %(abw)s weeks at the full level. Reheat hardware is COTS family parts plus an outsourced IN625 liner (about $%(abhw)s core hardware), but development needs 220 to 260 h, 20 s rig light-ups and a 50 %% rework probability. It also needs a 0.65 m tail gap and the mass change in PR #82.</li>
<li><b>Lean versus full:</b> full (2 airframes) costs %(fl)s more at P50 and ends %(flw)s weeks later, but adds the ram-air rig phase and a spare airframe, and raises the chance the attempt is flown from %(psL)s to %(psF)s. Lean cannot absorb a loss.</li>
<li><b>M1.2 add-on:</b> the 130 kW air supply for M1.2 rig points is $32,000 (ASSUMED) and is not in any option.</li></ul>
<h2><span class="tag">SECTION 10</span><br>Airframe count and programme success</h2>
<p>The campaign Monte-Carlo (flighttest_f, PR #89) gives the chance of reaching and flying the Boom attempt before the airframes run out. Here it is joined to cost and date. Modal rates reproduce that thread (%(pm1)s, %(pm2)s, %(pm3)s for 1, 2, 3 airframes). The second column lets loss and repeat rates, rebuild time and thrust vary (rates x0.5 to x2), which lowers the mean. All per-flight probabilities are ASSUMED.</p>
<figure><img src="figs/fig11_airframes.png"><figcaption>FIG 10.1 Success probability and cost against airframe sets built.</figcaption></figure><div class="tag">TBL 10.1</div>%(attbl)s<div class="tag">TBL 10.2</div>%(atltbl)s
<p><b>Reading.</b> Going from 1 to 2 airframes adds about %(d12c)s at P50 and %(d12p)s points of success; 2 to 3 adds %(d23c)s and %(d23p)s points. The expected spend per successful attempt (mean cost divided by success probability) falls from %(c1)s at one airframe to %(c3)s at three and flattens near four to five airframes (%(c4)s, %(c5)s). Pre-building spares cuts the 10-week rebuild gap only if the spare is ready; the model keeps the campaign thread's 10 weeks, so it is conservative on dates. No common-cause failures (a design flaw that loses every airframe) are modelled, so real success odds are lower.</p>
<h2><span class="tag">SECTION 11</span><br>Shortening the schedule within the rules</h2>
<p>All plans keep amateur-shop manufacture, COTS first, retractable gear and the 3-person, 20 h/week team. Levers: lean test programme; fewer airframe sets (each costs success probability, Sec. 10); bought COTS assemblies (JP Hobby ER-200 full retract set with brakes at $899.99; pre-built harness and packs); outsourced labour-heavy packages at an assumed $90 per skilled hour (molds, fuselage shells, wing, fins, hot section). Outsourcing hours that would be saved by the shop are paid for, so it buys time with cash.</p>
<figure><img src="figs/fig10_shorten.png"><figcaption>FIG 11.1 Completion window and cost for each plan.</figcaption></figure><div class="tag">TBL 11.1</div>%(sctbl)s
<p><b>Best shortened plan with a fair chance of flying (P5, two airframes):</b> %(p5c)s P50 / %(p5c80)s P80, program over %(p5d)s P50 / %(p5d80)s P80, about %(p5w)s weeks earlier than baseline and %(p5s)s cheaper at P50, with %(p5p)s chance of flying the attempt. It drops the ram-air rig phase; the COTS gear set adds roughly 1.3 kg to a design already over the mass rule. <b>P6</b> adds a third airframe: %(p6c)s, %(p6d)s, %(p6p)s success. <b>P7</b> (one airframe) is the cheapest and fastest, %(p7c)s and %(p7d)s, but only %(p7p)s success. Outsourcing alone (P4) saves %(p4w)s weeks and costs %(p4c)s more.</p>
<div class="tag">TBL 11.2</div>%(extbl)s
<h3>Hours per week</h3><div class="tag">TBL 11.3</div>%(swtbl)s
<p class="note">Outsourced rate, shop availability and lead time are ASSUMED; no shop quoted. Reducing crew-hours helps only until the external waits bind: airspace route (12 to 60 weeks) and the flight-test calendar.</p>
<h2><span class="tag">SECTION 12</span><br>Open items, risks and what would change these numbers</h2>
<ul><li>Quotes: engine, Volz DA 15, airspace counsel, hosting range, outsourced hot tubes, Phase B air supply. Replace rows in the workbook BOM and rerun <code>python3 cost/build_cost.py; python3 cost/build_report.py</code>.</li>
<li>Rev F.2 bill is 27.52 kg against the 25.0 kg rule; any further redesign adds schedule not priced here. Retract rating, chute canopy size and engine length (0.55 vs 0.444 m) are open items in the gear and flight-test threads.</li>
<li>No authorization route exists today for supersonic flight at 4-5 km AGL. If the only route is a government range, cost and the transonic start date change and may exceed the P80 here. Boom funding rule: personal funds only.</li>
<li>Per-flight loss and repeat probabilities, engine-loss share, learning factor and the rate of usable flight days are judgements, not data.</li>
<li>No US sales tax by state, no holiday calendar, no wage cost, no tool purchases the team already owns, no price escalation beyond 8 %% creep.</li>
<li>The price pages were fetched through a cache: several carry a retrieval stamp one to two days old; confirm at order.</li></ul>
<h2><span class="tag">SECTION 13</span><br>Sources</h2><ul>%(src)s</ul>
<footer><span class="name">Benny</span> · 2026-12-22 · TBL/FIG numbering per section · DRAFT · cost/build_cost.py</footer></main></body></html>"""
srcs = ["<li>Rock West Composites T700S prepreg: %s (fetched 2026-12-18)</li>" % link("rw", ""), "<li>Easy Composites Rohacell 71: %s</li>" % link("ec", "")]
for k in ("jc", "jc3", "cube", "o4", "hv70", "p42", "sam", "er150", "erbc", "volz"): srcs.append("<li>%s</li>" % link(k, ""))
srcs += ["<li>%s</li>" % E(U[k]) for k in ("rig", "reheat", "mfg", "av", "gear", "dfm")]
srcs += ["<li>docs/revF/REQUIREMENTS.md, MASS_BUDGET.md (PR #74); flighttest/ (Rev E plan, regulatory findings); research/boom rules (MTOW 25 kg, personal funding).</li>"]
cp = ", ".join("%s" % t["id"] for t in oF["tasks"] if t["det_crit"])
page = H % dict(css=CSS, f50=usd(oF["cost"]["p50"]), f80=usd(oF["cost"]["p80"]), f10=usd(oF["cost"]["p10"]), e50=oF["end"]["dates"]["p50"], e80=oF["end"]["dates"]["p80"], h50=format(int(round(oF["hours"]["p50"], -1)), ","),
  l50=usd(oL["cost"]["p50"]), l80=usd(oL["cost"]["p80"]), le50=oL["end"]["dates"]["p50"], le80=oL["end"]["dates"]["p80"], abc=usd(ab_dc["F"]), abw="%.0f" % ab_dw["F"], a50=usd(aF["cost"]["p50"]), ae50=aF["end"]["dates"]["p50"],
  eng=oF["milestones"]["Engine on hand"]["p50_date"], rho="%+.2f" % [s for s in oF["spearman"] if s["key"] == "hrs_wk"][0]["rho_end"], d40=[x for x in oF["sweep_hours"] if x["hrs_wk"] == 40][0]["date"],
  opsp="%.0f %%" % (100*oF["det_groups"]["Flight ops"]/oF["det_cost"]), asp="%.0f %%" % (100*share["ASSUMED"]/tot_core), srp="%.0f %%" % (100*share["SOURCED"]/tot_core), shp=usd(sh(oF)), cots=cots_n, cust=cust_n, nb=len(BOM), engk=16,
  ns=cnt["SOURCED"], nc=cnt["CLASS"], na=cnt["ASSUMED"], bom=bom_html, wp=wp_tbl, start=START, nt=len(oF["tasks"]), mil=mil_tbl, milall=mil_all, crit=" > ".join(oF["crit_path"]), crit50=", ".join(t["id"] for t in crit_ids), tl=tl_tbl, sweep=sweep_tbl,
  cont=usd(oF["cost"]["p80"]-oF["det_cost"]), dist=dist_tbl, ev=ev_tbl, tc=torn_c, te=torn_e, abhw=format(round(sum(r["qF"]*r["uF"] for r in BOM if r["opt"] == "AB")), ","), fl=usd(oF["cost"]["p50"]-oL["cost"]["p50"]), flw="%.0f" % (oF["end"]["p50"]-oL["end"]["p50"]), src="".join(srcs), opt=opt_tbl, psF=("%.0f %%" % (100*oF["p_success"])), psm2=("%.0f %%" % (100*[x for x in AT if x["level"] == "F" and x["airframes"] == 2][0]["p_success_modal"])), psL="%.0f %%" % (100*oL["p_success"]), marg=usd(MARG),
  pm1="%.0f %%" % (100*AT[5]["p_success_modal"]), pm2="%.0f %%" % (100*AT[6]["p_success_modal"]), pm3="%.0f %%" % (100*AT[7]["p_success_modal"]), attbl=at_tbl, atltbl=atl_tbl, stg=stg_tbl,
  d12c=usd(AT[6]["cost"]["p50"]-AT[5]["cost"]["p50"]), d12p="%.0f" % (100*(AT[6]["p_success_modal"]-AT[5]["p_success_modal"])), d23c=usd(AT[7]["cost"]["p50"]-AT[6]["cost"]["p50"]), d23p="%.0f" % (100*(AT[7]["p_success_modal"]-AT[6]["p_success_modal"])),
  c1=usd(AT[5]["cost_per_success"]), c3=usd(AT[7]["cost_per_success"]), c4=usd(AT[8]["cost_per_success"]), c5=usd(AT[9]["cost_per_success"]), p5p="%.0f %%" % (100*SC[5]["p_success"]), p7c=usd(SC[7]["cost"]["p50"]), p7d=SC[7]["end"]["d50"], p7p="%.0f %%" % (100*SC[7]["p_success"]), p6p="%.0f %%" % (100*SC[6]["p_success"]),
  sctbl=sc_tbl, extbl=ex_tbl, swtbl=sw_tbl2, p5c=usd(SC[5]["cost"]["p50"]), p5c80=usd(SC[5]["cost"]["p80"]), p5d=SC[5]["end"]["d50"], p5d80=SC[5]["end"]["d80"], p5w="%.0f" % (SC[0]["end"]["p50"]-SC[5]["end"]["p50"]), p5s=usd(SC[0]["cost"]["p50"]-SC[5]["cost"]["p50"]), p6d=SC[6]["end"]["d50"], p6c=usd(SC[6]["cost"]["p50"]), p4w="%.0f" % (SC[0]["end"]["p50"]-SC[4]["end"]["p50"]), p4c=usd(SC[4]["cost"]["p50"]-SC[0]["cost"]["p50"]))
open(os.path.join(HERE, "SSRC1_RevF_Cost_Schedule.html"), "w").write(page)
# chapter.json
tc = sorted(oF["tornado"]["rows"], key=lambda r: -abs(r["cost_hi"]-r["cost_lo"]))[:5]; te = sorted(oF["tornado"]["rows"], key=lambda r: -abs(r["end_hi"]-r["end_lo"]))[:5]
ch = dict(id="cost_schedule", title="Program cost and schedule (team of three)", owner="Estimate program cost and schedule", status="draft",
  abstract="Costed bill of materials (%d lines: %d sourced, %d class, %d assumed), labour by work package and a resource-levelled schedule for a team of three building SSRC-1 Rev F.1 in an amateur workshop. Recommended plan (dry engine, full test): %s P50 / %s P80, Boom attempt complete %s P50 / %s P80 at 20 h per person per week. Monte-Carlo with sensitivity tornadoes for cost and date." % (len(BOM), cnt["SOURCED"], cnt["CLASS"], cnt["ASSUMED"], usd(oF["cost"]["p50"]), usd(oF["cost"]["p80"]), oF["end"]["dates"]["p50"], oF["end"]["dates"]["p80"]),
  results=[dict(name="Cost P10 / P50 / P80, %s" % o, us="%s / %s / %s" % (usd(OP[o]["cost"]["p10"]), usd(OP[o]["cost"]["p50"]), usd(OP[o]["cost"]["p80"])), si="", source="cost/out/results.json") for o in O4]+
   [dict(name="Boom attempt complete P50 / P80, %s" % o, us="%s / %s" % (OP[o]["end"]["dates"]["p50"], OP[o]["end"]["dates"]["p80"]), si="%.0f / %.0f weeks" % (OP[o]["end"]["p50"], OP[o]["end"]["p80"]), source="cost/model.py") for o in O4]+
   [dict(name="Person-hours P50 / P80 (D-F)", us="%s / %s h" % (format(round(oF["hours"]["p50"]), ","), format(round(oF["hours"]["p80"]), ",")), si="", source="Labour sheet"), dict(name="Top cost drivers (D-F)", us="; ".join(r["label"] for r in tc[:3]), si="", source="Sensitivity"), dict(name="Top date drivers (D-F)", us="; ".join(r["label"] for r in te[:3]), si="", source="Sensitivity")],
  tables=[dict(caption="Options", head=["", "D-L", "D-F", "A-L", "A-F"], rows=[["Cost P50"]+[usd(OP[o]["cost"]["p50"]) for o in O4], ["Cost P80"]+[usd(OP[o]["cost"]["p80"]) for o in O4], ["Done P50"]+[OP[o]["end"]["dates"]["p50"] for o in O4], ["Done P80"]+[OP[o]["end"]["dates"]["p80"] for o in O4]]),
          dict(caption="Milestones, D-F", head=["Milestone", "P10", "P50", "P80"], rows=mil_rows)],
  figures=[dict(path="figs/%s.png" % f, caption=c, source="cost/build_report.py") for f, c in (("fig1_cost_stack", "Cost by category and option"), ("fig2_cost_cdf", "Cost distribution"), ("fig3_end_cdf", "Completion distribution"), ("fig4_tornado_cost", "Cost tornado"), ("fig5_tornado_end", "Completion tornado"), ("fig6_gantt", "Resource-levelled Gantt"), ("fig7_loading", "Crew loading"), ("fig10_shorten", "Schedule-shortening plans"))],
  animations=[], body_md="Full chapter: cost/SSRC1_RevF_Cost_Schedule.html; workbook cost/SSRC1_RevF_Cost_Schedule_Workbook.xlsx; machine-readable schedule cost/out/schedule.json.",
  sources=[dict(key="BOMsrc", cite="Vendor pages listed in TBL 3.1, fetched 2026-12-20 to 22", url="https://www.robotshop.com/products/cube-orange-standard-set")])
json.dump(ch, open(os.path.join(HERE, "chapter.json"), "w"), indent=1)
print("report ok", len(page))
