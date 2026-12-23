"""Rev G.2 rc8 workbook with live formulas (BOM, costs, labour, options). Called by build_cost.py."""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from data import *
HERE = os.path.dirname(os.path.abspath(__file__))
HF = Font(bold=True, color="FFFFFF"); FILL = PatternFill("solid", fgColor="2F6FEB"); INP = PatternFill("solid", fgColor="FFF4D6"); B = Font(bold=True)
def head(ws, cols, row=1):
    for j, c in enumerate(cols, 1):
        x = ws.cell(row=row, column=j, value=c); x.font = HF; x.fill = FILL; x.alignment = Alignment(wrap_text=True, vertical="top")
def widths(ws, d):
    for k, v in d.items(): ws.column_dimensions[k].width = v
O4 = ["G-L", "G-L2", "G-F", "G-F3"]; O2 = ["G-L", "G-F"]

def build(R):
    wb = Workbook(); wi = wb.active; wi.title = "Inputs"; head(wi, ["Input", "Value", "Unit", "Basis (yellow = input)"])
    ref = {}
    def inp(name, label, val, unit, basis, is_input=True):
        wi.append([label, val, unit, basis]); r = wi.max_row; ref[name] = "Inputs!$B$%d" % r
        if is_input: wi.cell(row=r, column=2).fill = INP
        return r
    inp("wing", "Wing area", GEOM["wing_m2"], "m2", "Rev F.1 (PR #74)"); inp("canard", "Canard area", GEOM["canard_m2"], "m2", "ASSUMED"); inp("fin", "Fin area (total)", GEOM["fin_m2"], "m2", "Rev F params")
    inp("wet", "Fuselage wetted area", GEOM["fus_wet_m2"], "m2", "Rev E 1.68 m2 x 2.5/2.8 length, ASSUMED")
    for k in ("wing", "canard", "fin", "fus"): inp("ply_"+k, "Prepreg plies, "+k, PLYS[k], "", "mfg plan (PR #33)")
    inp("extra", "Spars, ribs, frames, doublers extra fabric", 1.5, "m2", "mfg plan"); inp("waste", "Cutting waste factor", WASTE, "", "mfg plan"); inp("ydm2", "Fabric per yard of 50 in", PLY_M2, "m2/yd", "0.9144 x 1.27")
    inp("scrapL", "Prepreg scrap factor, lean (1 airframe + rework)", 1.25, "", "ASSUMED"); inp("scrapF", "Prepreg scrap factor, full (2 airframe sets)", 2.1, "", "ASSUMED")
    inp("fscrapL", "Foam scrap factor, lean", 1.25, "", "ASSUMED"); inp("fscrapF", "Foam scrap factor, full", 2.0, "", "ASSUMED")
    for k in ("wing", "canard", "fin"): inp("ft_"+k, "Foam mean thickness, "+k, FOAM_T[k], "m", "mfg plan")
    inp("fwaste", "Foam machining waste", FOAM_WASTE, "", "mfg plan")
    inp("tax", "Shipping and tax creep", 0.08, "fraction", "MC mode; range 0 to 0.20"); inp("ovh", "Programme overhead", OVERHEAD_USD_WK, "USD/week", "ASSUMED, range 30-120")
    inp("rate", "Own-labour shadow rate (not cash)", 0, "USD/h", "Default 0: no labour cost unless a rate is entered")
    inp("learn", "Amateur learning factor on hands-on tasks (mode)", DIST["learn"][1], "", "ASSUMED, MC 1.0-1.9"); inp("effg", "Effort growth factor (mode)", DIST["eff"][1], "", "MC 0.85-1.6"); inp("hrs", "Hours per person per week (mode)", DIST["hrs_wk"][1], "h", "ASSUMED part-time team of 3, MC 12-30")
    wi.append([]); wi.append(["Derived"]); wi.cell(row=wi.max_row, column=1).font = B
    r = wi.max_row+1; g = lambda n: ref[n].replace("Inputs!", "")
    wi.append(["Fabric laid up", "=2*%s*%s+2*%s*%s+2*%s*%s+%s*%s+%s" % (g("wing"), g("ply_wing"), g("canard"), g("ply_canard"), g("fin"), g("ply_fin"), g("wet"), g("ply_fus"), g("extra")), "m2", "formula"]); ref["fab"] = "Inputs!$B$%d" % r
    wi.append(["Prepreg to buy before scrap", "=%s*%s/%s" % (g("fab"), g("waste"), g("ydm2")), "yd", "formula"]); ref["yd"] = "Inputs!$B$%d" % (r+1)
    wi.append(["Foam volume incl. waste", "=(%s*%s+%s*%s+%s*%s)*%s*1000" % (g("wing"), g("ft_wing"), g("canard"), g("ft_canard"), g("fin"), g("ft_fin"), g("fwaste")), "L", "formula"]); ref["foam"] = "Inputs!$B$%d" % (r+2)
    widths(wi, {"A": 56, "B": 14, "C": 10, "D": 70})
    ws = wb.create_sheet("BOM")
    head(ws, ["ID", "Group", "Item", "Vendor", "Part number", "Qty lean (1 set)", "Qty full (2 sets)", "Unit USD lean", "Unit USD full", "Ext USD lean", "Ext USD full", "Price status", "Source", "Price date", "Lead min wk", "Lead mode wk", "Lead max wk", "COTS / custom", "Option", "Taxed", "Note", "Airframe-set row"])
    for r_ in BOM:
        n = ws.max_row+1; qL, qF, uL, uF = r_["qL"], r_["qF"], r_["uL"], r_["uF"]
        if r_["id"] == "M01": qL = "=CEILING(%s*%s,1)" % (ref["yd"], ref["scrapL"]); qF = "=CEILING(%s*%s,1)" % (ref["yd"], ref["scrapF"]); uL = "=IF(F%d>=5,76.59,81.79)" % n; uF = "=IF(G%d>=5,76.59,81.79)" % n
        if r_["id"] == "M02": qL = "=%s*%s" % (ref["foam"], ref["fscrapL"]); qF = "=%s*%s" % (ref["foam"], ref["fscrapF"]); uF = "=H%d" % n
        ws.append([r_["id"], r_["grp"], r_["item"], r_["vendor"], r_["pn"], qL, qF, uL, uF, "=F%d*H%d" % (n, n), "=G%d*I%d" % (n, n), r_["st"], U[r_["src"]], r_["date"], *r_["lead"], r_["cots"], r_["opt"], "yes" if r_["grp"] in TAXED else "no", r_["note"], "yes" if r_["grp"] in AIRGROUPS else "no"])
    nb = ws.max_row; ws.append([])
    rows = {}
    def tot(label, fL, fF): ws.append(["", "", label, "", "", "", "", "", "", fL, fF]); rows[label] = ws.max_row
    rng = lambda c: "%s2:%s%d" % (c, c, nb)
    tot("TOTAL core", '=SUMIFS(%s,%s,"core")' % (rng("J"), rng("S")), '=SUMIFS(%s,%s,"core")' % (rng("K"), rng("S")))
    tot("TOTAL afterburner add-on", '=SUMIFS(%s,%s,"AB")' % (rng("J"), rng("S")), '=SUMIFS(%s,%s,"AB")' % (rng("K"), rng("S")))
    tot("Taxed core", '=SUMIFS(%s,%s,"core",%s,"yes")' % (rng("J"), rng("S"), rng("T")), '=SUMIFS(%s,%s,"core",%s,"yes")' % (rng("K"), rng("S"), rng("T")))
    tot("Taxed afterburner", '=SUMIFS(%s,%s,"AB",%s,"yes")' % (rng("J"), rng("S"), rng("T")), '=SUMIFS(%s,%s,"AB",%s,"yes")' % (rng("K"), rng("S"), rng("T")))
    tot("Airframe-set rows (per option: lean 1 set, full 2 sets)", '=SUMIFS(%s,%s,"yes",%s,"core")' % (rng("J"), rng("V"), rng("S")), '=SUMIFS(%s,%s,"yes",%s,"core")' % (rng("K"), rng("V"), rng("S")))
    tot("Marginal cost of one more airframe set (full minus lean, modal prices)", "=K%d-J%d" % (ws.max_row, ws.max_row), "")
    tot("ASSUMED share of core", '=SUMIFS(%s,%s,"ASSUMED",%s,"core")/J%d' % (rng("J"), rng("L"), rng("S"), rows["TOTAL core"]), '=SUMIFS(%s,%s,"ASSUMED",%s,"core")/K%d' % (rng("K"), rng("L"), rng("S"), rows["TOTAL core"]))
    tot("CLASS share of core", '=SUMIFS(%s,%s,"CLASS",%s,"core")/J%d' % (rng("J"), rng("L"), rng("S"), rows["TOTAL core"]), '=SUMIFS(%s,%s,"CLASS",%s,"core")/K%d' % (rng("K"), rng("L"), rng("S"), rows["TOTAL core"]))
    tot("SOURCED share of core", '=SUMIFS(%s,%s,"SOURCED",%s,"core")/J%d' % (rng("J"), rng("L"), rng("S"), rows["TOTAL core"]), '=SUMIFS(%s,%s,"SOURCED",%s,"core")/K%d' % (rng("K"), rng("L"), rng("S"), rows["TOTAL core"]))
    widths(ws, {"A": 7, "B": 14, "C": 70, "D": 26, "E": 26, "M": 60, "U": 70})
    MARG = "BOM!K%d" % rows["Marginal cost of one more airframe set (full minus lean, modal prices)"] if False else "BOM!J%d" % rows["Marginal cost of one more airframe set (full minus lean, modal prices)"]
    wsum = wb.create_sheet("Cost_Summary"); head(wsum, ["Group", "Lean USD", "Full USD", "Option"])
    groups = []
    for r_ in BOM:
        if r_["grp"] not in groups: groups.append(r_["grp"])
    for gname in groups:
        n = wsum.max_row+1
        wsum.append([gname, '=SUMIFS(BOM!$J$2:$J$%d,BOM!$B$2:$B$%d,A%d)' % (nb, nb, n), '=SUMIFS(BOM!$K$2:$K$%d,BOM!$B$2:$B$%d,A%d)' % (nb, nb, n), "core"])
    wsum.append([]); wsum.append(["OPTIONS (modal prices; formulas)"] + O2); head(wsum, ["OPTIONS (modal prices; formulas)"] + O2, row=wsum.max_row)
    c = lambda col, rr: "BOM!%s%d" % (col, rows[rr])
    def orow(label, f4): wsum.append([label]+f4); return wsum.max_row
    r1 = orow("Core bill of materials, tooling, rig, tests, operations (incl. P550, dash reheat, sacrificial engine, links, tracker)", ["=" + c("J", "TOTAL core"), "=" + c("K", "TOTAL core")])
    r3 = orow("Shipping and tax creep on taxed groups", ["=%s*%s" % (c("J", "Taxed core"), ref["tax"]), "=%s*%s" % (c("K", "Taxed core"), ref["tax"])])
    rw = orow("Programme duration, weeks (MC P50, value)", [round(R["options"][o]["end"]["p50"], 1) for o in O2])
    r4 = orow("Programme overhead (USD/week x weeks)", ["=%s*%s%d" % (ref["ovh"], col, rw) for col in "BC"])
    r5 = orow("Expected cost of events at modal inputs: loss repair, engine loss, scrap (value from model)", [round(R["options"][o]["det_cost"]-sum(v for k, v in R["options"][o]["det_groups"].items() if k in groups or k == "Programme overhead")) for o in O2])
    r6 = orow("Contingency to reach MC P80 (value)", [round(R["options"][o]["cost"]["p80"]-R["options"][o]["det_cost"]) for o in O2])
    r7 = orow("TOTAL with contingency (formula)", ["=SUM(%s%d:%s%d)-%s%d" % (col, r1, col, r6, col, rw) for col in "BC"])
    orow("Monte-Carlo P10 (value; includes the stop branch)", [round(R["options"][o]["cost"]["p10"]) for o in O2]); orow("Monte-Carlo P50 (value)", [round(R["options"][o]["cost"]["p50"]) for o in O2]); orow("Monte-Carlo P80 (value)", [round(R["options"][o]["cost"]["p80"]) for o in O2])
    wsum.append(["Note: formula rows use modal prices; the Monte-Carlo P50 is higher because ranges are right-skewed (range fee, legal, engine, ASSUMED lines). Contingency row is the gap from expected to P80."])
    widths(wsum, {"A": 78, "B": 14, "C": 14, "D": 14})
    wl = wb.create_sheet("Labour"); head(wl, ["ID", "Work package", "Task", "Skill", "Skilled-builder h lean", "Skilled-builder h full", "Hands-on", "Amateur factor", "Effort factor", "Person-h lean", "Person-h full", "Max people", "Option"])
    for t in TASKS:
        n = wl.max_row+1
        wl.append([t["id"], t["wp"], t["name"], t["skill"], t["hL"], t["hF"], "yes" if t["hands"] else "no", '=IF(G%d="yes",%s,1)' % (n, ref["learn"]), "=" + ref["effg"], "=E%d*H%d*I%d" % (n, n, n), "=F%d*H%d*I%d" % (n, n, n), t["maxp"], t["opt"]])
    nl = wl.max_row; wl.append([]); lr = {}
    def lrow(label, fL, fF): wl.append(["", "", label, "", "", "", "", "", "", fL, fF]); lr[label] = wl.max_row
    for lab, crit in (("Core tasks (all options)", '"all"'), ("Full-test-only tasks", '"F"')):
        lrow(lab, '=SUMIFS(J2:J%d,M2:M%d,%s)' % (nl, nl, crit), '=SUMIFS(K2:K%d,M2:M%d,%s)' % (nl, nl, crit))
    for sk, nm in (("S", "Structures and composites"), ("P", "Propulsion, mechanics, test"), ("E", "Avionics, software, CAD")):
        lrow("Core hours, skill %s: %s" % (sk, nm), '=SUMIFS(J2:J%d,D2:D%d,"%s",M2:M%d,"all")' % (nl, nl, sk, nl), '=SUMIFS(K2:K%d,D2:D%d,"%s",M2:M%d,"all")' % (nl, nl, sk, nl))
    lrow("Crew capacity per week (3 people)", "=3*" + ref["hrs"], "=3*" + ref["hrs"])
    lrow("Weeks of crew time, core tasks (no waits, no skill mismatch)", "=J%d/J%d" % (lr["Core tasks (all options)"], lr["Crew capacity per week (3 people)"]), "=K%d/K%d" % (lr["Core tasks (all options)"], lr["Crew capacity per week (3 people)"]))
    lrow("Shadow value of core labour at Inputs rate (USD, 0 by default)", "=J%d*%s" % (lr["Core tasks (all options)"], ref["rate"]), "=K%d*%s" % (lr["Core tasks (all options)"], ref["rate"]))
    widths(wl, {"A": 6, "B": 22, "C": 70})
    wsc = wb.create_sheet("Schedule"); head(wsc, ["ID", "Task", "WP", "Skill", "Depends on", "Person-h (G-F, expected)", "Start wk (det)", "Finish wk (det)", "Start date (det)", "Finish date (det)", "Finish P10", "Finish P50", "Finish P80", "On critical path (det)", "Criticality index (MC)"])
    for t in R["options"]["G-F"]["tasks"]:
        wsc.append([t["id"], t["name"], t["wp"], t["skill"], ",".join(t["preds"]), round(t["effort_h"]), round(t["det_start"], 1), round(t["det_finish"], 1), t["det_start_date"], t["det_finish_date"], t["f10_date"], t["f50_date"], t["f80_date"], "yes" if t["det_crit"] else "", round(t["crit"], 3)])
    wsc.append([]); wsc.append(["", "Option completion (Boom attempt complete): P10, P50, P80"])
    for oid, o in R["options"].items(): wsc.append([oid, o["name"], "", "", "", "", "", "", "", "", o["end"]["dates"]["p10"], o["end"]["dates"]["p50"], o["end"]["dates"]["p80"]])
    widths(wsc, {"A": 7, "B": 70, "C": 20})
    wm = wb.create_sheet("MonteCarlo"); head(wm, ["Metric"]+O4)
    for lab, key, kk in (("Cost P10 USD", "cost", "p10"), ("Cost P50 USD", "cost", "p50"), ("Cost P80 USD", "cost", "p80"), ("Cost P95 USD", "cost", "p95"), ("Completion P10 (wk)", "end", "p10"), ("Completion P50 (wk)", "end", "p50"), ("Completion P80 (wk)", "end", "p80"), ("Completion P95 (wk)", "end", "p95")):
        wm.append([lab]+[round(R["options"][o][key][kk], 1) for o in O4])
    for lab, kk in (("Completion P10 date", "p10"), ("Completion P50 date", "p50"), ("Completion P80 date", "p80")): wm.append([lab]+[R["options"][o]["end"]["dates"][kk] for o in O4])
    wm.append(["P(stop at gate A, program ends)"]+[round(R["options"][o]["p_stop"], 3) for o in O4]); wm.append(["P(Boom attempt flown), gates + campaign Monte-Carlo"]+[round(R["options"][o]["p_success"], 3) for o in O4])
    for q in (10, 50, 80): wm.append(["Person-hours P%d" % q]+[round(R["options"][o]["hours"]["p%d" % q]) for o in O4])
    wm.append([]); wm.append(["Milestones (G-F, runs that pass gate A)", "P10", "P50", "P80"])
    for m, v in R["options"]["G-F"]["milestones"].items(): wm.append([m, v["p10_date"], v["p50_date"], v["p80_date"]])
    wm.append([]); head(wm, ["Input distribution (triangular)", "Min", "Mode", "Max", "Description"], row=wm.max_row+1)
    for k, v in DIST.items(): wm.append([k, v[0], v[1], v[2], v[3]])
    wm.append([]); head(wm, ["Event (Bernoulli)", "Probability", "", "", "Description"], row=wm.max_row+1)
    for k, v in EVENTS.items(): wm.append([k, v, "", "", EVENT_DOC[k]])
    widths(wm, {"A": 52, "B": 14, "C": 14, "D": 14, "E": 60})
    wt = wb.create_sheet("Sensitivity")
    for oid in ("G-F", "G-F3", "G-L"):
        o = R["options"][oid]; wt.append(["Option %s: %s. Base cost $%.0f, base completion %.1f wk (modal inputs, expected events)" % (oid, o["name"], o["tornado"]["base_cost"], o["tornado"]["base_end"])]); wt.cell(row=wt.max_row, column=1).font = B
        head(wt, ["Driver", "Low input (P10, or 0.5 p)", "High input (P90, or 1.5 p)", "Cost at low", "Cost at high", "Cost swing", "End wk at low", "End wk at high", "End swing wk", "Spearman rho cost", "Spearman rho end"], row=wt.max_row+1)
        spd = {s["key"]: s for s in o["spearman"]}
        for t in sorted(o["tornado"]["rows"], key=lambda r_: -abs(r_["cost_hi"]-r_["cost_lo"])):
            n = wt.max_row+1
            wt.append([t["label"], round(t["lo_val"], 3), round(t["hi_val"], 3), round(t["cost_lo"]), round(t["cost_hi"]), "=ABS(E%d-D%d)" % (n, n), round(t["end_lo"], 1), round(t["end_hi"], 1), "=ABS(H%d-G%d)" % (n, n), round(spd[t["key"]]["rho_cost"], 3), round(spd[t["key"]]["rho_end"], 3)])
        wt.append([])
    widths(wt, {"A": 72})
    wo = wb.create_sheet("Hours_per_week"); head(wo, ["Hours per person per week", "End wk G-L", "End date G-L", "End wk G-F", "End date G-F", "Cost G-F (expected)"])
    for a, b in zip(R["options"]["G-L"]["sweep_hours"], R["options"]["G-F"]["sweep_hours"]): wo.append([a["hrs_wk"], round(a["end"], 1), a["date"], round(b["end"], 1), b["date"], round(b["cost"])])
    wa = wb.create_sheet("Airframes_Trade"); head(wa, ["Airframe sets built", "P(success) at campaign modal rates (flighttest_f MC logic)", "P(success) with uncertainty (this MC)", "Flights median (modal)", "Campaign weeks median (modal)", "Cost modal formula USD", "Cost P50 (MC)", "Cost P80 (MC)", "Boom attempt done P50", "Boom attempt done P80", "Mean cost / P(success)", "Person-h P50", "Test level"])
    base = {"L": ("J", 1), "F": ("K", 2)}
    for lev in LEVELS:
        for o in [x for x in R["airframe_trade"] if x["level"] == lev]:
            n = wa.max_row+1; col, A0 = base[lev]
            wa.append([o["airframes"], round(o["p_success_modal"], 3), round(o["p_success"], 3), o["flights_modal"], round(o["weeks_modal"], 1), "=BOM!%s%d+(A%d-%d)*BOM!J%d" % (col, rows["TOTAL core"], n, A0, rows["Marginal cost of one more airframe set (full minus lean, modal prices)"]), round(o["cost"]["p50"]), round(o["cost"]["p80"]), o["end"]["dates"]["p50"], o["end"]["dates"]["p80"], round(o["cost_per_success"]), round(o["hours"]["p50"]), lev])
    wa.append([]); wa.append(["Notes: modal-rate success matches flighttest_f/out/results.json (26/55/74 % for 1/2/3 airframes there; this run uses 4,000 draws). The uncertainty column samples loss rate x0.5-2, repeat rate x0.5-2, thrust factor 0.6-1, rebuild 4-16 weeks. Per-flight loss and repeat probabilities are ASSUMED."])
    wa.append(["Cost modal formula = core bill (modal prices, no overhead or events) adjusted by the marginal set cost on the BOM sheet; MC columns include overhead, events and contingency effects."])
    widths(wa, {"A": 18, "B": 24, "C": 20, "D": 14, "E": 16, "F": 18, "G": 14, "H": 14, "I": 18, "J": 18, "K": 18, "L": 12, "M": 10})
    wsh = wb.create_sheet("Compare_F2_G2"); F2 = R["f2"]; head(wsh, ["Metric", "Rev F.2 (P1000, 2 airframes, full test)", "Rev G.2 rc8 (P550 + dash reheat, 2 airframes, full test)", "Change", "Rev G.0 (previous run, assumed gate odds)"])
    fo, go, g0 = F2["options"]["D-F"], R["options"]["G-F"], R["g0"]["options"]["G-F"]
    def cmp_(lab, a_, g_, g0_): wsh.append([lab, a_, g_, "=C%d-B%d" % (wsh.max_row+1, wsh.max_row+1), g0_])
    cmp_("Cost P50, USD", round(fo["cost"]["p50"]), round(go["cost"]["p50"]), round(g0["cost"]["p50"])); cmp_("Cost P80, USD", round(fo["cost"]["p80"]), round(go["cost"]["p80"]), round(g0["cost"]["p80"])); cmp_("Cost P10, USD", round(fo["cost"]["p10"]), round(go["cost"]["p10"]), round(g0["cost"]["p10"]))
    wsh.append(["Program over, P50 date", fo["end"]["dates"]["p50"], go["end"]["dates"]["p50"], "", g0["end"]["dates"]["p50"]]); wsh.append(["Program over, P80 date", fo["end"]["dates"]["p80"], go["end"]["dates"]["p80"], "", g0["end"]["dates"]["p80"]])
    cmp_("P(Boom attempt flown)", round(fo["p_success"], 3), round(go["p_success"], 3), round(g0["p_success"], 3)); cmp_("P(program stops at gate A)", 0, round(go["p_stop"], 3), round(g0["p_stop"], 3)); cmp_("Person-hours P50", round(fo["hours"]["p50"]), round(go["hours"]["p50"]), round(g0["hours"]["p50"]))
    cmp_("Mean cost per successful attempt, USD", round(fo["cost_per_success"]), round(go["cost_per_success"]), round(g0["cost_per_success"]))
    wsh.append([]); head(wsh, ["Airframes (full test)", "F.2 P(success) uncertainty", "G.2 P(success) uncertainty", "G.2 P(success) modal", "F.2 cost P50", "G.2 cost P50", "G.2 cost per success (mean)"], row=wsh.max_row+1)
    f2a = {x["airframes"]: x for x in F2["airframe_trade"] if x["level"] == "F"}
    for x in [y for y in R["airframe_trade"] if y["level"] == "F"]: wsh.append([x["airframes"], round(f2a[x["airframes"]]["p_success"], 3), round(x["p_success"], 3), round(x["p_success_modal"], 3), round(f2a[x["airframes"]]["cost"]["p50"]), round(x["cost"]["p50"]), round(x["cost_per_success"])])
    wsh.append([]); wsh.append(["Gate A odds and the 98 % dash chance are from the afterburner and G.2 analyses; gate B odds and dash multipliers are ASSUMED. Stop branch = gate A fails; cost is what was spent by then (fractions in data.STOP_FRAC)."])
    widths(wsh, {"A": 44, "B": 30, "C": 34, "D": 22, "E": 16, "F": 16, "G": 24})
    wg = wb.create_sheet("Gates"); head(wg, ["Gate / branch", "Probability", "Basis", "Effect on dash chance", "Effect on program"])
    for row_ in (["A: burner efficiency fails (pass 0.92)", EVENTS["g_eff"], "afterburner thread / rc5/rc6 analysis (PR #92)", "-", "program ends at gate A"], ["A: flame holding fails (pass 0.85, rc5/rc6 rig prior)", EVENTS["g_flame"], "afterburner thread / rc5/rc6 analysis", "-", "program ends at gate A"], ["A: liner wall limit fails (pass 0.99)", EVENTS["g_wall"], "afterburner thread / rc5/rc6 analysis", "-", "program ends at gate A"],
                 ["A: all three pass", round((1-EVENTS["g_eff"])*(1-EVENTS["g_flame"])*(1-EVENTS["g_wall"]), 3), "product", "-", "airframe build released"], ["B rating 6 %", round(1-EVENTS["g_r4"]-EVENTS["g_r0"], 2), "ASSUMED", "x1.0", "continue"], ["B rating 4 %", EVENTS["g_r4"], "ASSUMED", "x%.2f" % R4_X, "continue, 45 s fuel budget"], ["B no rating", EVENTS["g_r0"], "ASSUMED", "x%.2f" % R0_X, "continue at flagged odds (no-go in the gate-order study)"],
                 ["Own controller will not run P550 sensors", EVENTS["p_ctrl"], "ASSUMED", "-", "6 weeks rework"], ["Dash chance, mid Reynolds, M1.05 at 8 km", PDASH_G, "Rev G.2 rc8 (six-DOF 24/24 at drag +30 N; rc5 100 % at k 1.0, 98 % at k 1.1, 6 % rating)", "-", "drawn once per campaign run"], ["Mass P(at or under 25 kg), policy / audited", "0.77 / 0.94", "Rev G.2 rc8: policy 77 %, audited 94 %", "-", "compliance, not a program branch"]): wg.append(row_)
    widths(wg, {"A": 44, "B": 14, "C": 48, "D": 22, "E": 52})
    wsh = wb.create_sheet("Shortening"); head(wsh, ["Plan", "Name", "Test level", "Airframes", "What changes", "Cost P50", "Cost P80", "Done P10", "Done P50", "Done P80", "P(success)", "Mean cost / P(success)", "Person-h P50", "Bought or outsourced extras USD"])
    for x in R["scenarios"]: wsh.append([x["id"], x["name"], x["level"], x["airframes"], x["notes"], round(x["cost"]["p50"]), round(x["cost"]["p80"]), x["end"]["d10"], x["end"]["d50"], x["end"]["d80"], round(x["p_success"], 3), round(x["cost_per_success"]), round(x["hours"]["p50"]), round(x["extra_total"])])
    wsh.append([]); head(wsh, ["Plan", "Extra item", "USD"], row=wsh.max_row+1)
    for x in R["scenarios"]:
        for a_, b_ in x["extra"]: wsh.append([x["id"], a_, round(b_)])
    wsh.append([]); head(wsh, ["Hours per person per week", "P0 done (modal)", "P0 cost", "P6 done (modal)", "P6 cost", "P7 done (modal)", "P7 cost"], row=wsh.max_row+1)
    S_ = {x["id"]: x for x in R["scenarios"]}
    for i in range(len(S_["P0"]["sweep"])): wsh.append([S_["P0"]["sweep"][i]["hrs_wk"], S_["P0"]["sweep"][i]["date"], round(S_["P0"]["sweep"][i]["cost"]), S_["P6"]["sweep"][i]["date"], round(S_["P6"]["sweep"][i]["cost"]), S_["P7"]["sweep"][i]["date"], round(S_["P7"]["sweep"][i]["cost"])])
    widths(wsh, {"A": 8, "B": 60, "E": 60, "N": 24})
    wgo = wb.create_sheet("Gate_Order"); head(wgo, ["Ordering", "Description", "P(no-go)", "Decision P50 (wk)", "Decision P50 date", "Decision P80 date", "No-go date P50", "Mean spend at decision, all runs USD", "Mean spend if no-go USD", "Mean spend if go USD", "Program cost P50 USD", "Program over P50 (wk)"])
    for x in R["gate_orders"]: wgo.append([x["id"], x["name"], round(x["p_nogo"], 3), round(x["t_dec_p50"], 1), x["d_dec_p50"], x["d_dec_p80"], x["d_nogo_p50"], round(x["c_dec_mean"]), round(x["c_nogo_mean"] or 0), round(x["c_go_mean"]), round(x["cost_p50"]), round(x["end_p50"], 1)])
    wgo.append([]); wgo.append(["No-go = gate A fails (any of efficiency, flame holding, wall) or the rating test gives 0 %. Spend = cash committed by the decision date (group floors raised by progress of the mapped tasks) plus overhead. Gate B odds are ASSUMED."])
    widths(wgo, {"A": 10, "B": 60})
    wb.save(os.path.join(HERE, "SSRC1_RevG2_Cost_Schedule_Workbook.xlsx"))
