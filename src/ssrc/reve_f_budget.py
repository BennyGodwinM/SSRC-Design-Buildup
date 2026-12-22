"""Rev F mass budget: per-subsystem allocation table (current bill vs allocation) from the unified bom, written to docs/revF/MASS_BUDGET.md and analysis/revF_budget.json.
Run with SSRC_REV=F: python3 -m ssrc.reve_f_budget"""
import json, os, collections
from .reve import load_E
from .massprops import model as mp
from .design import ROOT
GROUPS = [("Engine and installation", lambda i: i[0] == "P" or i in ("T02", "T03", "T09", "T91", "H01")), ("Fuel system and fuel", lambda i: i[0] in "FU"), ("Fuselage structure", lambda i: (i[0] in "ST" and i not in ("T02", "T03", "T09", "T91")) and not (i in ("S22", "S23", "S24", "S25", "S30", "S33") or i in ("S35", "S36", "S37", "S38"))), ("Wing, canard, tip fins", lambda i: i in ("S22", "S23", "S24", "S25", "S30", "S33", "S35", "S36", "S37", "S38")), ("Landing gear", lambda i: i[0] == "G"), ("Avionics, servos, power, harness", lambda i: i[0] == "Y" and i not in ("Y20", "Y21")), ("Recovery parachute", lambda i: i in ("Y20", "Y21")), ("Joints and local patches", lambda i: i[0] == "J"), ("Contingency", lambda i: i[0] == "C")]
def run():
    P = load_E(); rows = mp.get(P, 1.0)["rows"]; s = mp.roll(rows); mg = mp.margin(rows); out = []; used = set()
    for n, f in GROUPS:
        ids = [r for r in rows if f(r["id"]) and r["id"] not in used]; used |= {r["id"] for r in ids}; out.append((n, sum(r["kg"] for r in ids), len(ids)))
    left = [r for r in rows if r["id"] not in used]
    if left: out.append(("Other", sum(r["kg"] for r in left), len(left)))
    gr = mg["margin"]-mg["margin_after_growth"]
    md = ["# SSRC-1 Rev F mass budget", "", "Source: `src/ssrc/massprops/bom.py` with the `revF` block of `params/ssrc1_revF.json` (levers in `massprops/revf.py`). Rule: Boom 3.1, 25.0 kg (55.1 lb) MTOW including fuel and gear.", "", "| Subsystem | kg | lb | rows |", "|---|---:|---:|---:|"]
    for n, k, c in out: md.append("| %s | %.2f | %.2f | %d |" % (n, k, k*2.20462, c))
    md += ["| **Total** | **%.2f** | **%.2f** | |" % (s["mass"], s["mass"]*2.20462), "", "Growth allowance over the flat contingency: %.2f kg. Margin to the 25.0 kg rule after growth: **%+.2f kg (%+.1f lb)**; target at least +1.0 kg." % (gr, 25.0-s["mass"]-gr, (25.0-s["mass"]-gr)*2.20462), ""]
    json.dump(dict(groups=[dict(name=n, kg=k, rows=c) for n, k, c in out], total_kg=s["mass"], growth_kg=gr, margin_after_growth_kg=25.0-s["mass"]-gr), open(os.path.join(ROOT, "analysis", "rev%s_budget.json" % os.environ.get("SSRC_REV","F")), "w"), indent=1)
    open(os.path.join(ROOT, "docs", "revF", "MASS_BUDGET%s.md" % ("" if os.environ.get("SSRC_REV","F") == "F" else "_" + os.environ["SSRC_REV"])), "w").write("\n".join(md)); print("\n".join(md))
if __name__ == "__main__": run()
