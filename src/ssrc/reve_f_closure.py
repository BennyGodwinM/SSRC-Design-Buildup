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
def kg_of(rows, i): return sum(r["kg"] for r in rows if r["id"] == i)

LEV = [
 ("A1", "A", "Share engine battery with avionics (delete P02, +0.20 kg on avionics pack)", lambda r: add(drop(r, lambda q: q["id"] == "P02"), "Y90", "Avionics pack upsized for engine ECU", 0.20, 0.45)),
 ("A2", "A", "Fasteners/paint/sealant allowance 0.35 -> 0.25 kg (weigh-as-built target)", lambda r: setkg(r, "S32", 0.25)),
 ("A3", "A", "Avionics packs 0.70 -> 0.50 kg (size 7S1P pair to a 25 min flight; ASSUMED, avionics thread to confirm)", lambda r: setkg(r, "Y06", 0.50)),
 ("A4", "A", "Lean ground operations: load 4.5 -> 4.25 kg (45 s idle, engine-off descent; mission PR #37 ladder)", lambda r: setkg(r, "U01", kg_of(r, "U01")-0.25)),
 ("B1", "B", "Rail/catapult launch + belly skid instead of retractable tricycle gear (lug 0.15 + skid 0.35 kg)", lambda r: add(add(drop(r, lambda q: q["id"].startswith("G")), "G90", "Belly skid + plate", 0.35, 1.5), "G91", "Launch lug / rail shoes", 0.15, 1.8)),
 ("C1", "C", "Delete recovery parachute + hardware (0.40 kg); no Boom text requires it, range/FAA unresolved", lambda r: drop(r, lambda q: q["id"] in ("Y20", "Y21"))),
]

def run():
    P = load_E(); rows = mp.get(P, 1.0)["rows"]; out = []
    def rec(label, rows_):
        s = mp.roll(rows_); mg = mp.margin(rows_); gr = mg["margin"]-mg["margin_after_growth"]
        out.append(dict(label=label, mass_kg=s["mass"], mass_lb=s["mass"]*2.20462, margin_vs_25_kg=25.0-s["mass"], growth_over_contingency_kg=gr, margin_vs_25_after_growth_kg=25.0-s["mass"]-gr, x_cg=s["x_cg"]))
    rec("Rev E.6 baseline (unified bom.py)", copy.deepcopy(rows)); cur = copy.deepcopy(rows)
    for lid, tier, name, fn in LEV:
        cur = fn(cur); rec("+ %s (%s): %s" % (lid, tier, name), copy.deepcopy(cur))
    json.dump(dict(rule_kg=25.0, results=out), open(os.path.join(ROOT, "analysis", "revF_closure.json"), "w"), indent=1, default=float)
    for r in out: print("%-110s %6.2f kg  %+5.2f  after growth %+5.2f" % (r["label"][:110], r["mass_kg"], r["margin_vs_25_kg"], r["margin_vs_25_after_growth_kg"]))
if __name__ == "__main__": run()
