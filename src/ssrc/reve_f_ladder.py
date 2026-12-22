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
 ("S4", "L", "Gear mount ring 4 -> 2.5 mm (G10)", sub(["G10"], 0.083)),
 ("S5", "M", "Tip-fin hardware 0.060 -> 0.035 kg, rudder horns deleted", sub(TF, 0.13)),
 ("S6", "L", "Aft Ti/Inconel tube 0.3/0.25 mm (FE-proven)", sub(["S%02d" % i for i in range(8, 15)], 0.11)),
 ("S7", "M", "Mount-ring wall 0.6 mm, longeron caps 6x1.8", lambda r: sub(["T02"], 0.06)(sub(["T01"], 0.04)(r))),
 ("S8", "M", "Paint/fastener allowance 0.35 -> 0.25", lambda r: setkg(r, "S32", 0.25)),
 ("S9", "M", "Up-fin skin 1.5 -> 1.2 mm (GVT needed)", sub(UP, 0.06)),
 ("V1", "M", "Packs 2x7S1P -> 2x3S1P on a 12 V bus (zero energy margin)", lambda r: setkg(r, "Y06", 0.702-0.374)),
 ("V2", "M", "Lighter GNSS pair", lambda r: setkg(r, "Y12", 0.116-0.101)),
 ("V3", "M", "Y05 hardware double-count with S30/S25", lambda r: setkg(r, "Y05", 0.04)),
 ("V4", "M", "BECs and carrier", sub(["Y18"], 0.036)),
 ("V5", "H", "Canard + 2 inboard elevon servos to 0.083 kg HV servo (bench test gate)", lambda r: [q.update(kg=0.083) for q in r if q["id"] in ("Y01a", "Y02a", "Y04")] and r),
 ("E1", "M", "Engine at data-sheet 11.00 kg (bom 11.35)", lambda r: setkg(r, "P01", 11.00)),
 ("E2", "M", "Share engine battery with avionics (P02 -> +0.20 kg on pack)", lambda r: add(drop(r, lambda q: q["id"] == "P02"), "Y90", "Avionics pack upsized for engine ECU", 0.20, 0.45)),
 ("E3", "M", "Oil premixed in fuel: delete P03 (vendor to confirm)", lambda r: drop(r, lambda q: q["id"] == "P03")),
 ("F1", "M", "Fuel load 4.5 -> 4.25 kg (lean ground ops)", lambda r: setkg(r, "U01", kg_of(r, "U01")-0.25)),
 ("G1", "M", "Retractable gear at low end of gear-thread range (1.12 kg)", lambda r: scale_rows(r, lambda i: i.startswith("G"), 1.12/1.69)),
 ("X1", "H", "Delete recovery parachute (0.40 kg); Boom/FAA range requirement unresolved", lambda r: drop(r, lambda q: q["id"] in ("Y20", "Y21"))),
]
def harness(r): return add(r, "Y92", "Wiring harness: bottom-up 0.36 kg less engine wiring P05 0.10 and gear wiring G11 0.10 already in bill", 0.16, 1.2, "EST")

def run():
    P = load_E(); rows = harness(copy.deepcopy(mp.get(P, 1.0)["rows"])); out = []
    def rec(lbl, rr):
        s = mp.roll(rr); mg = mp.margin(rr); gr = mg["margin"]-mg["margin_after_growth"]
        out.append(dict(label=lbl, mass_kg=s["mass"], mass_lb=s["mass"]*2.20462, vs25=25.0-s["mass"], vs25_after_growth=25.0-s["mass"]-gr, growth=gr, x_cg=s["x_cg"]))
    rec("Rev E.6 bill + harness row", copy.deepcopy(rows)); cur = rows
    for lid, risk, nm, fn in LEV:
        cur = fn(cur); rec("+ %s [%s] %s" % (lid, risk, nm), copy.deepcopy(cur))
    json.dump(dict(rule_kg=25.0, ladder=out), open(os.path.join(ROOT, "analysis", "revF_ladder.json"), "w"), indent=1, default=float)
    for r in out: print("%-110s %6.2f kg  after growth %+5.2f" % (r["label"][:110], r["mass_kg"], r["vs25_after_growth"]))
if __name__ == "__main__": run()
