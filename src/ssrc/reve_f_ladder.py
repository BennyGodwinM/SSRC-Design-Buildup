"""Rev F ladder v2: retractable gear is a REQUIREMENT (Benny 2026-12-21 20:37 PT), ground takeoff under own power. Levers from structlight/LEVERS.md (PR #76), avionics_f first pass (coordinator note), engine data sheet, mission ladder.
Risk tiers: L low (bookkeeping/proven), M medium (ASSUMED or hand-checked), H high (needs bench test/vendor/waiver). Adds a net wiring-harness row (+0.16 kg: bottom-up 0.36 less P05 and G11 already in the bill).
python3 -m ssrc.reve_f_ladder -> analysis/revF_ladder.json"""
import json, os, copy
from .reve import load_E
from .massprops import model as mp
from .design import ROOT
from .reve_f_closure import drop, setkg, add, scale_rows, kg_of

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
