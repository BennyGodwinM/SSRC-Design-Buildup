"""Rev F ladder v2: retractable gear is a REQUIREMENT (Benny 2026-12-21 20:37 PT), ground takeoff under own power. Levers from structlight/LEVERS.md (PR #76), avionics_f first pass (coordinator note), engine data sheet, mission ladder.
Risk tiers: L low (bookkeeping/proven), M medium (ASSUMED or hand-checked), H high (needs bench test/vendor/waiver). Adds a net wiring-harness row (+0.16 kg: bottom-up 0.36 less P05 and G11 already in the bill).
python3 -m ssrc.reve_f_ladder -> analysis/revF_ladder.json"""
import json, os, copy
from .reve import load_E
from .massprops import model as mp
from .design import ROOT
from .reve_f_closure import drop, setkg, add, scale_rows, kg_of

def sub(ids, dk):
    def f(r):
        for q in r:
            if q["id"] in ids: q["kg"] = max(q["kg"]-dk/len(ids), 0.0)
        return r
    return f
TF = ["S35", "S36", "S37", "S38"]; UP = ["S35", "S36"]
LEV = [
 ("S1", "L", "Tip-fin root patch starts at 34 % chord (FE-proven, structlight W1)", sub(["S24"], 0.124)),
 ("S2", "L", "Tip-fin wing doubler counted twice (fin mass vs wing S24)", sub(TF, 0.12)),
 ("S3", "M", "Canard bottom-up vs 6 kg/m2 rule (S25 0.27 -> 0.16)", sub(["S25"], 0.11)),
 ("S5", "M", "Tip-fin hardware 0.060 -> 0.035 kg, rudder horns deleted", sub(TF, 0.13)),
 ("S7", "M", "Mount-ring wall 0.6 mm, longeron caps 6x1.8", lambda r: sub(["T02"], 0.06)(sub(["T01"], 0.04)(r))),
 ("S8", "M", "Paint/fastener allowance 0.35 -> 0.25", lambda r: setkg(r, "S32", 0.25)),
 ("S9", "M", "Up-fin skin 1.5 -> 1.2 mm (GVT needed)", sub(UP, 0.06)),
 ("V1", "M", "Packs to 2x Samsung 35E 3S, 33 Wh (avionics PR #78; bench test BT-06)", lambda r: setkg(r, "Y06", 0.702-0.348)),
 ("V2", "M", "Lighter GNSS pair", lambda r: setkg(r, "Y12", 0.116-0.101)),
 ("V3", "M", "Y05 hardware double-count with S30/S25", lambda r: setkg(r, "Y05", 0.04)),
 ("V4", "M", "BECs and carrier", sub(["Y18"], 0.036)),
 ("V5", "H", "Servos to HV70 class, one per canard panel and inboard elevons (-0.478; avionics PR #78; fallback DA 26 +0.478)", sub(["Y01a", "Y02a", "Y04"], 0.478)),
 ("E1", "M", "Engine at data-sheet 11.00 kg (bom 11.35)", lambda r: setkg(r, "P01", 11.00)),
 ("E2", "M", "Share engine battery with avionics (P02 -> +0.20 kg on pack)", lambda r: add(drop(r, lambda q: q["id"] == "P02"), "Y90", "Avionics pack upsized for engine ECU", 0.20, 0.45)),
 ("E3", "M", "Oil premixed in fuel: delete P03 (vendor to confirm)", lambda r: drop(r, lambda q: q["id"] == "P03")),
 ("G1", "M", "Retractable gear at gear-thread planning value 1.47 kg (PR #81; range 0.98-2.06)", lambda r: scale_rows(r, lambda i: i.startswith("G"), 1.47/1.69)),
 ("H1", "M", "Hot section re-estimate: gas pipe + Ti/IN625 skin + 4 mm blanket (propulsion thread) net over bill rows (+0.75, range +0.6..+0.9)", lambda r: add(r, "H01", "Hot-section increment over bill (pipe 0.3+0.2, blanket 0.09, midpoint)", 0.75, 2.6)),
 ("X1", "H", "Delete recovery parachute (0.40 kg); Boom/FAA range requirement unresolved", lambda r: drop(r, lambda q: q["id"] in ("Y20", "Y21"))),
]
def harness(r): return add(r, "Y92", "Wiring harness: bottom-up 0.36 kg less engine wiring P05 0.10 and gear wiring G11 0.10 already in bill", 0.34, 1.2, "EST")

def run():
    P = load_E(); rows = harness(copy.deepcopy(mp.get(P, 1.0)["rows"])); out = []
    def rec(lbl, rr):
        s = mp.roll(rr); mg = mp.margin(rr); gr = mg["margin"]-mg["margin_after_growth"]
        out.append(dict(label=lbl, mass_kg=s["mass"], mass_lb=s["mass"]*2.20462, vs25=25.0-s["mass"], vs25_after_growth=25.0-s["mass"]-gr, growth=gr, x_cg=s["x_cg"]))
    rows0 = copy.deepcopy(rows); rec("Rev E.6 bill + harness row", copy.deepcopy(rows)); cur = rows
    for lid, risk, nm, fn in LEV:
        cur = fn(cur); rec("+ %s [%s] %s" % (lid, risk, nm), copy.deepcopy(cur))
    base = copy.deepcopy(cur); opts = []
    cur2 = copy.deepcopy(base)
    def o(lbl, rr):
        n = len(out); rec(lbl, rr); opts.append(out.pop())
    o("Rev F-0: all L/M levers + retractable gear 1.47 kg + chute kept", copy.deepcopy([q for q in base]) if False else None) if False else None
    nohigh = copy.deepcopy(rows0)
    for lid, risk, nm, fn in LEV:
        if risk != "H": nohigh = fn(nohigh)
    o("Option 0: L/M levers only, chute kept, 4.5 kg fuel, servos DA 26", nohigh)
    o("Option 1: + servo swap and chute deleted (all levers)", copy.deepcopy(base))
    r2 = copy.deepcopy(base); r2 = drop(r2, lambda q: q["id"] in ("S37", "S38")); o("Option 2: Option 1 + delete down tip fins (-0.27 kg)", r2)
    r3 = copy.deepcopy(r2); r3 = sub(["J02"], 0.12)(sub(["T04"], 0.05)(r3)); o("Option 3: Option 2 + delete engine-bay side hatches (-0.17 kg)", r3)
    json.dump(dict(rule_kg=25.0, options=opts, ladder=out), open(os.path.join(ROOT, "analysis", "revF_ladder.json"), "w"), indent=1, default=float)
    for r in opts: print("OPT %-90s %6.2f kg %+5.2f after growth" % (r["label"][:90], r["mass_kg"], r["vs25_after_growth"]))
    for r in out: print("%-110s %6.2f kg  after growth %+5.2f" % (r["label"][:110], r["mass_kg"], r["vs25_after_growth"]))
if __name__ == "__main__": run()
