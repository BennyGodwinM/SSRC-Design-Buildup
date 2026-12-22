"""Rev F Monte-Carlo MTOW estimate and sensitivity ranking (MTOW, T/D at M1.1 4 km, approach speed).
MTOW MC: per-row status sigmas (massprops.model.SIGMA) on the post-lever bill, plus Bernoulli lever shortfall (a lever that fails puts its saving back):
p_fail L 0.05, M 0.25, H 0.50 (ASSUMED, no data). Sensitivity: one-at-a-time swings on bill groups, engine thrust, drag, CLmax, wing area.
SSRC_REV=F python3 -m ssrc.reve_f_mc -> analysis/revF_mc_sens.json, docs/revF/MC_SENSITIVITY.md   (T/D and approach need analysis/revF_perf.json and revF_eval.json from the chain)"""
import json, os, copy
import numpy as np
from .reve import load_E
from .massprops import model as mp, bom
from .massprops import revf
from .design import ROOT
PF = dict(L=0.05, M=0.25, H=0.50)

def lever_deltas(P):
    """Sequential mass change of each lever on the Rev F rows (bom rebuilt without levers, then each applied in order)."""
    Q = copy.deepcopy(P); rf = Q.pop("revF"); rows = bom.build(Q); rows = revf.harness(rows); d = []; m = lambda r: sum(x["kg"] for x in r if x["id"] != "C01")
    for lid, risk, nm, fn in revf.LEV:
        m0 = m(rows); rows = fn(rows); d.append((lid, risk, nm, m(rows)-m0))
    return d

def run(n=40000, seed=7):
    P = load_E(); rows = mp.get(P, 1.0)["rows"]; rng = np.random.default_rng(seed)
    m = np.array([r["kg"] for r in rows]); sg = np.array([mp.SIGMA.get(r["status"], 0.1) for r in rows]); keep = np.array([r["id"] != "C01" for r in rows])
    tot = (m*(1+sg*rng.standard_normal((n, len(rows))))*keep).sum(1)
    D = lever_deltas(P); back = np.zeros(n)
    for lid, risk, nm, dk in D:
        if dk < 0: back += (rng.random(n) < PF[risk])*(-dk)
    mtow = tot+back; mg = mp.margin(rows); gr = mg["margin"]-mg["margin_after_growth"]
    out = dict(n=n, nominal_kg=float(sum(r["kg"] for r in rows)), bill_noise=dict(p50=float(np.percentile(tot, 50)), p80=float(np.percentile(tot, 80)), sigma=float(tot.std())),
               mtow=dict(p10=float(np.percentile(mtow, 10)), p50=float(np.percentile(mtow, 50)), p80=float(np.percentile(mtow, 80)), p90=float(np.percentile(mtow, 90)), p_le_25=float((mtow <= 25.0).mean()), p_le_26=float((mtow <= 26.0).mean())),
               growth_allowance_over_contingency_kg=float(gr), levers=[dict(id=a, risk=b, text=c, kg=float(dk)) for a, b, c, dk in D])
    # sensitivity: MTOW
    grp = [("Engine and installation", lambda i: i[0] == "P" or i in ("T02", "T03", "T09", "T91", "H01")), ("Fuel load (U01)", lambda i: i == "U01"), ("Fuel system", lambda i: i[0] == "F"), ("Landing gear", lambda i: i[0] == "G"), ("Avionics/servos/power", lambda i: i[0] == "Y"), ("Fuselage structure", lambda i: i[0] in "ST" and i not in ("S22", "S23", "S24", "S25", "S30", "S33", "S35", "S36", "S37", "S38", "T02", "T03", "T09", "T91")), ("Wing, canard, fins", lambda i: i in ("S22", "S23", "S24", "S25", "S30", "S33", "S35", "S36", "S37", "S38")), ("Joints + amateur allowance", lambda i: i[0] == "J" or i == "AM01")]
    base = sum(r["kg"] for r in rows if r["id"] != "C01"); sens = []
    for nm, f in grp:
        k = sum(r["kg"] for r in rows if f(r["id"]) and r["id"] != "C01"); sens.append(dict(driver="%s +/-10 %%" % nm, base_kg=k, swing_mtow_kg=0.2*k))
    out["fuel_cases"] = [dict(fuel_kg=f, mtow_kg=float(base+(f-P["mass_kg"]["fuel"])+0.0)) for f in (4.5, 5.0, 5.4, 5.9)]   # six-DOF PR #80: mission burn about 5.4 kg, 5.9 kg with reserve
    sens.sort(key=lambda x: -x["swing_mtow_kg"]); out["sens_mtow"] = sens
    # T/D and approach
    try:
        pf = json.load(open(os.path.join(ROOT, "analysis", "rev%s_perf.json" % os.environ.get("SSRC_REV","F")))); ev = json.load(open(os.path.join(ROOT, "analysis", "rev%s_eval.json" % os.environ.get("SSRC_REV","F"))))
        r4 = [r for r in pf["rows"] if r["h"] == 4000.0 and r["M"] == 1.1][0]; T, Dd = r4["T"], r4["D_cfd"]; td0 = T/Dd; Vapp = ev["landing"]["Vapp_kt"]; S = P["wing"]["area"]; CL = ev["landing"]["CLmax_trim"]
        pod = 16.0
        tds = [("Net thrust -/+ 6 % (model sigma)", T*0.94/Dd, T*1.06/Dd), ("Drag +/- 12 % (CFD sigma)", T/(Dd*1.12), T/(Dd*0.88)), ("EGT cap 695 C (-14 N per 10 K, -85 N)", (T-85)/Dd, td0), ("Avionics pod + dorsal FPV fairing drag 25 N (vs 0)", T/(Dd+25.0), td0), ("Engine install loss 0.935 -> 0.90", T*0.90/0.935/Dd, td0), ("Mass +/- 1 kg (induced drag only, ~1 % per kg)", T/(Dd*1.01), T/(Dd*0.99))]
        out["td_base_4km_M1p1"] = td0; out["sens_td"] = sorted([dict(driver=a, lo=float(l), hi=float(h), swing=float(abs(h-l))) for a, l, h in tds], key=lambda x: -x["swing"])
        vs = [("Landing mass +/- 1 kg", Vapp*np.sqrt((P_m(rows)-1.0)/P_m(rows)), Vapp*np.sqrt((P_m(rows)+1.0)/P_m(rows))), ("CLmax(trim) +/- 0.05", Vapp*np.sqrt(CL/(CL+0.05)), Vapp*np.sqrt(CL/(CL-0.05))), ("Wing area +/- 10 %", Vapp/np.sqrt(1.1), Vapp/np.sqrt(0.9))]
        out["approach_base_kt"] = Vapp; out["sens_approach"] = sorted([dict(driver=a, lo=float(l), hi=float(h), swing=float(abs(h-l))) for a, l, h in vs], key=lambda x: -x["swing"])
    except Exception as e: out["td_note"] = "chain outputs missing: %s" % e
    # dash probability, dry vs reheat, from the propulsion thread's wide-prior thrust Monte-Carlo (PR #82): dry median T/D 0.97, P(T/D>=1) 37 % at M1.1, 4 km. Log-normal sigma back-solved from those two numbers; reheat x1.30 (T/D median x1.30), sigma widened +0.015 for the untested reheat module (ASSUMED)
    from math import log, erf, sqrt
    Phi = lambda z: 0.5*(1+erf(z/sqrt(2)))
    z37 = 0.3314; sg = log(1/0.97)/z37; dash = dict(sigma_ln_dry=sg, dry_median=0.97, dry_P_TD_ge_1=Phi(log(0.97)/sg)); sgr = sg+0.015
    dash.update(reheat_median=0.97*1.30, reheat_sigma_ln=sgr, reheat_P_TD_ge_1=Phi(log(0.97*1.30)/sgr), reheat_penalty_kg=2.7, deterministic_dry_TD_4km=1.09); out["dash_dry_vs_reheat"] = dash
    json.dump(out, open(os.path.join(ROOT, "analysis", "rev%s_mc_sens.json" % os.environ.get("SSRC_REV","F")), "w"), indent=1)
    md = ["# SSRC-1 Rev F: Monte-Carlo MTOW and sensitivity", "", "Method: `src/ssrc/reve_f_mc.py`. Row uncertainty from the status sigmas in `massprops/model.py` (n=%d), plus lever shortfall (a failed lever puts its saving back; p_fail L 5 %%, M 25 %%, H 50 %%, ASSUMED). Growth allowance is held separately (%.2f kg over the flat contingency)." % (n, gr), "",
          "| MTOW | kg | lb |", "|---|---:|---:|", "| Nominal bill | %.2f | %.1f |" % (out["nominal_kg"], out["nominal_kg"]*2.20462)]
    for k in ("p10", "p50", "p80", "p90"): md.append("| %s | %.2f | %.1f |" % (k.upper(), out["mtow"][k], out["mtow"][k]*2.20462))
    md += ["", "P(MTOW <= 25.0 kg / 55.1 lb) = **%.1f %%**; P(MTOW <= 26.0 kg) = %.1f %%." % (100*out["mtow"]["p_le_25"], 100*out["mtow"]["p_le_26"]), "", "## Sensitivity of MTOW (+/-10 % of each bill group, total swing)", "", "| Driver | base kg | swing kg |", "|---|---:|---:|"]
    for s_ in sens: md.append("| %s | %.2f | %.2f |" % (s_["driver"], s_["base_kg"], s_["swing_mtow_kg"]))
    if "sens_td" in out:
        md += ["", "## Sensitivity of T/D at M1.1, 4 km (base %.2f)" % out["td_base_4km_M1p1"], "", "| Driver | low | high |", "|---|---:|---:|"] + ["| %s | %.2f | %.2f |" % (x["driver"], x["lo"], x["hi"]) for x in out["sens_td"]]
        md += ["", "## Sensitivity of approach speed (base %.0f kt)" % out["approach_base_kt"], "", "| Driver | low kt | high kt |", "|---|---:|---:|"] + ["| %s | %.0f | %.0f |" % (x["driver"], x["lo"], x["hi"]) for x in out["sens_approach"]]
    md += ["", "## MTOW against fuel load (six-DOF PR #80 says the full mission needs 5.4-5.9 kg; tank sized 4.5 kg)", "", "| Fuel kg | bill MTOW kg (before growth) |", "|---:|---:|"] + ["| %.1f | %.2f |" % (c["fuel_kg"], c["mtow_kg"]) for c in out["fuel_cases"]]
    dd = out["dash_dry_vs_reheat"]
    md += ["", "## Dash probability at M1.1, 4 km: dry vs reheat (propulsion thread wide-prior thrust uncertainty)", "", "| Engine | median T/D | P(T/D >= 1) | MTOW cost |", "|---|---:|---:|---:|", "| Dry P1000 (deterministic model says 1.09) | %.2f | %.0f %% | 0 |" % (dd["dry_median"], 100*dd["dry_P_TD_ge_1"]), "| P1000 + reheat module (x1.30) | %.2f | %.0f %% | +%.1f kg |" % (dd["reheat_median"], 100*dd["reheat_P_TD_ge_1"], dd["reheat_penalty_kg"]), "", "Sigma (log) back-solved from the propulsion numbers (median 0.97, P=37 %%): %.3f; reheat sigma widened by 0.015 (ASSUMED). Until the thrust rig narrows the prior, reheat is the likelier way to make M1.1 but costs 2.7 kg against a rule already exceeded." % dd["sigma_ln_dry"]]
    md += ["", "## Lever realisation (sequential saving, kg)", "", "| Lever | risk | kg |", "|---|---|---:|"] + ["| %s %s | %s | %+.3f |" % (l["id"], l["text"][:70], l["risk"], l["kg"]) for l in out["levers"]]
    open(os.path.join(ROOT, "docs", "revF", "MC_SENSITIVITY%s.md" % ("" if os.environ.get("SSRC_REV","F") == "F" else "_" + os.environ["SSRC_REV"])), "w").write("\n".join(md)+"\n"); print("\n".join(md[:16]))
def P_m(rows): return sum(r["kg"] for r in rows)-0.85*sum(r["kg"] for r in rows if r["id"] == "U01")   # landing mass: 15 % fuel left
if __name__ == "__main__": run()
