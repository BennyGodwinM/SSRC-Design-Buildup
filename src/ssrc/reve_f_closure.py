"""Rev F mass-closure ladder on the unified bill of mass (ssrc.massprops.bom). Levers are applied to the rows; nothing here edits bom.py.
python3 -m ssrc.reve_f_closure -> analysis/revF_closure.json.  Tiers: A design-only, B + launch/gear concept, C + operations/safety options.
Margin definition: rule 25.0 kg (55 lb) minus bill mass with the status-weighted growth allowance (mp.margin) in place of the flat 3 % contingency."""
import json, os, copy
from .reve import load_E
from .massprops import model as mp
from .design import ROOT

def drop(rows, pred): return [r for r in rows if not pred(r)]
def setkg(rows, i, kg):
    for r in rows:
        if r["id"] == i: r["kg"] = kg
    return rows
def add(rows, i, n, kg, x, st="EST"): rows.append(dict(id=i, group="Structure", name=n, kg=kg, status=st, source="Rev F lever", x=x, y=0.0, z=0.0, shape="PT", dims=(0, 0, 0), own=None)); return rows
def scale_rows(rows, pred, k):
    for r in rows:
        if pred(r["id"]): r["kg"] *= k
    return rows
def kg_of(rows, i): return sum(r["kg"] for r in rows if r["id"] == i)

COMMON = [
 ("A1", "Share engine battery with avionics (delete P02, +0.20 kg on avionics pack)", lambda r: add(drop(r, lambda q: q["id"] == "P02"), "Y90", "Avionics pack upsized for engine ECU", 0.20, 0.45)),
 ("A2", "Fasteners/paint/sealant allowance 0.35 -> 0.25 kg (weigh-as-built target)", lambda r: setkg(r, "S32", 0.25)),
 ("A3", "Avionics packs 0.70 -> 0.50 kg (7S1P pair sized to a 25 min flight; ASSUMED, avionics thread to confirm)", lambda r: setkg(r, "Y06", 0.50)),
 ("A4", "Lean ground operations: load 4.5 -> 4.25 kg (45 s idle, engine-off descent; mission PR #37 ladder)", lambda r: setkg(r, "U01", kg_of(r, "U01")-0.25)),
 ("E1", "Engine at data-sheet 11.00 kg (bom carries 11.35); weigh the unit on receipt", lambda r: setkg(r, "P01", 11.00)),
 ("E2", "Delete separate oil system P03: JetCat runs 3-5 % oil premixed in the fuel (data sheet); ASSUMED, vendor to confirm", lambda r: drop(r, lambda q: q["id"] == "P03")),
 ("A5", "Fuselage 2.8 -> 2.6 m (shell, frames, longerons, sleeve x0.93); fuel annulus still holds 4.25 kg; needs layout/CG chain re-run", lambda r: scale_rows(r, lambda i: (i[0] == "S" and i[1:].isdigit() and (int(i[1:]) <= 20)) or i in ("T01", "T04", "T05", "T91"), 0.93)),
]
GEAR = {
 "rail": ("B1", "Rail/catapult launch + belly skid instead of retractable gear (lug 0.15 + skid 0.35 kg)", lambda r: add(add(drop(r, lambda q: q["id"].startswith("G")), "G90", "Belly skid + plate", 0.35, 1.5), "G91", "Launch lug / rail shoes", 0.15, 1.8)),
 "gear_low": ("B2", "Retractable gear at the low end of the gear-thread range (1.12 kg, -35 %; needs weight-optimised design)", lambda r: scale_rows(r, lambda i: i.startswith("G"), 1.12/1.69)),
}
CHUTE = ("C1", "Delete recovery parachute + hardware (0.40 kg); no Boom text requires it, range/FAA unresolved", lambda r: drop(r, lambda q: q["id"] in ("Y20", "Y21")))

def run():
    P = load_E(); rows = mp.get(P, 1.0)["rows"]; out = dict(rule_kg=25.0, ladders={})
    def rec(res, label, rows_):
        s = mp.roll(rows_); mg = mp.margin(rows_); gr = mg["margin"]-mg["margin_after_growth"]
        res.append(dict(label=label, mass_kg=s["mass"], mass_lb=s["mass"]*2.20462, margin_vs_25_kg=25.0-s["mass"], growth_over_contingency_kg=gr, margin_vs_25_after_growth_kg=25.0-s["mass"]-gr, x_cg=s["x_cg"]))
    for name, g in (("rail+skid, no chute", [GEAR["rail"], CHUTE]), ("retractable gear (low range), chute kept", [GEAR["gear_low"]]), ("retractable gear (low range), no chute", [GEAR["gear_low"], CHUTE])):
        res = []; rec(res, "Rev E.6 baseline (unified bom.py)", copy.deepcopy(rows)); cur = copy.deepcopy(rows)
        for lid, nm, fn in COMMON+g:
            cur = fn(cur); rec(res, "+ %s: %s" % (lid, nm), copy.deepcopy(cur))
        out["ladders"][name] = res; print("==", name)
        for r in res: print("%-120s %6.2f kg  %+5.2f  after growth %+5.2f" % (r["label"][:120], r["mass_kg"], r["margin_vs_25_kg"], r["margin_vs_25_after_growth_kg"]))
    json.dump(out, open(os.path.join(ROOT, "analysis", "revF_closure.json"), "w"), indent=1, default=float)
if __name__ == "__main__": run()
