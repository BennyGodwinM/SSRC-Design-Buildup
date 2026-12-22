"""Whole-aircraft mass closure trade for Rev E on the bottom-up mass model (ssrc.massprops, PR #17). Applies mass levers to the bill of mass and reports mass, margin, CG and the M1.1 static margin at the dash.
python3 -m ssrc.reve_closure -> analysis/revE_closure.json.  Levers marked REQ need a requirement or rules decision (Benny / Boom); the rest are design changes."""
import json, os, copy
import numpy as np
from .reve import load_E, RevE
from .massprops import model as mp
from .design import ROOT

def scale(rows, ids, k): 
    for r in rows:
        if r["id"] in ids or any(r["id"].startswith(i) for i in ids if i.endswith("*")): r["kg"] *= k
def drop(rows, pred): return [r for r in rows if not pred(r)]

LEVERS = [
  ("L1", "Jettisonable launch dolly + belly skid instead of retractable tricycle gear", "REQ (launch method)", lambda rows: drop(rows, lambda r: r["id"].startswith("G")) + [dict(id="G90", group="Structure", name="Belly skid + skid plate", kg=0.35, status="EST", source="Rev A-D skid (params mass_kg)", x=1.5, y=0.0, z=-0.08, shape="PT", dims=(0, 0, 0), own=None)]),
  ("L2", "Rail or catapult launch, no gear (launch lug 0.15 kg)", "REQ (launch method; Benny decided not to query Boom on rail launch)", lambda rows: drop(rows, lambda r: r["id"].startswith("G")) + [dict(id="G91", group="Structure", name="Launch lug / rail shoes", kg=0.15, status="EST", source="ASSUMED", x=1.8, y=0.0, z=-0.05, shape="PT", dims=(0, 0, 0), own=None)]),
  ("L3", "Lean operations: 4.5 kg load cut by 0.25 kg (45 s ground idle, engine-off descent, 60 deg climb cap; mission PR #37 ladder 3.9 to 3.75 kg burn)", "operations (reduces test flexibility)", lambda rows: (scale(rows, ["U01"], 1-0.25/max(1e-9, sum(r["kg"] for r in rows if r["id"] == "U01"))), rows)[-1]),
  ("L4", "Share the engine battery with avionics (delete P02, +0.2 kg on the avionics pack)", "design", lambda rows: drop(rows, lambda r: r["id"] == "P02") + [dict(id="Y90", group="Systems", name="Avionics pack upsized for engine ECU", kg=0.20, status="EST", source="ASSUMED", x=0.45, y=0.0, z=0.0, shape="PT", dims=(0, 0, 0), own=None)]),
  ("L5", "Replace flat 3 % contingency by status-weighted growth only (already counted in the margin check)", "accounting, no hardware", lambda rows: drop(rows, lambda r: r["id"] == "C01")),
]

def evaluate(P, rows, label):
    s = mp.roll(rows); mg = mp.margin(rows); L = P["fuselage"]["length"]
    R = RevE(P, 1.0); c = R.d.wing["mac"]; out = dict(label=label, mass=s["mass"], x_cg=s["x_cg"], margin=mg["margin"], margin_after_growth=mg["margin_after_growth"])
    # dash SM at 60 % fuel: shift the model CG by the difference of this roll-up from the 60 % fuel roll-up of the unmodified bill; neutral point from the calibrated pitch model
    return out, s

def run(fuel_kg=None):
    P = load_E()
    if fuel_kg is None: fuel_kg = float(os.environ.get("FUEL_KG", P["mass_kg"]["fuel"]))
    P["mass_kg"]["fuel"] = fuel_kg
    base = mp.get(P, 1.0); rows0 = base["rows"]; res = []
    for r in rows0:   # bag mass scales with tank volume (mission analysis PR #37: 5.0 kg tank for a 4.5 kg load)
        if r["id"] == "F01": r["kg"] *= max(fuel_kg, 3.7)/3.7
    R = RevE(P, 1.0); c = R.d.wing["mac"]
    def dash_sm(rows_full, frac=0.6):
        Pf = copy.deepcopy(P); b = mp.get(P, frac); rows = copy.deepcopy(rows_full)
        # remove the fuel difference from the full-fuel rows to reach the dash fuel state
        for r in rows:
            if r["id"] == "U01": r["kg"] = r["kg"]*frac
        s = mp.roll(rows); R.set_fuel(0.0, frac); R.ms = dict(R.ms); R.ms.update(mass=s["mass"], x_cg=s["x_cg"], Iyy=s["Iyy"])
        D = R.pitch(1.1, 3000.0); D2 = R.pitch(1.05, 3000.0); return float(D["SM"])*100, float(D2["SM"])*100, s["x_cg"]
    def add(label, kind, rows):
        s = mp.roll(rows); mg = mp.margin(rows); sm11, sm105, xd = dash_sm(rows)
        res.append(dict(label=label, kind=kind, mass_kg=s["mass"], mass_lb=s["mass"]*2.20462, margin_kg=mg["margin"], margin_after_growth_kg=mg["margin_after_growth"], margin_vs_rule_25kg=25.0-s["mass"], margin_vs_target_24p9kg=24.9-s["mass"], margin_vs_rule_after_growth_kg=25.0-s["mass"]-(mg["margin"]-mg["margin_after_growth"]), x_cg_full=s["x_cg"], x_cg_dash=xd, SM_M11_dash_pct=sm11, SM_M105_dash_pct=sm105))
    add("Baseline (PR #17 bill of mass, Rev E.1 geometry)", "-", copy.deepcopy(rows0))
    for lid, name, kind, fn in LEVERS:
        add(f"{lid}: {name}", kind, fn(copy.deepcopy(rows0)))
    combos = [("L1+L3+L4+L5", ["L1", "L3", "L4", "L5"]), ("L2+L3+L4+L5", ["L2", "L3", "L4", "L5"]), ("L3+L4+L5 (no requirement change)", ["L3", "L4", "L5"])]
    for name, ids in combos:
        rows = copy.deepcopy(rows0)
        for lid, _, _, fn in LEVERS:
            if lid in ids: rows = fn(rows)
        add(name, "REQ" if ("L1" in ids or "L2" in ids) else "design", rows)
    out = dict(fuel_kg=fuel_kg, cap_kg=mp.CAP, results=res, volume=mp.volume_check(P), note="Levers L1/L2 need a launch-method decision. Fuel need (L3) is not yet verified against a mission fuel calculation. Thermal/structure savings from the fuselage, wing and fin threads are not included until their PRs land.")
    json.dump(out, open(os.path.join(ROOT, "analysis", os.environ.get("CLOSURE_OUT", "revE_closure.json")), "w"), indent=1, default=float)
    for r in res: print("%-85s %6.2f kg  margin %+5.2f (after growth %+5.2f)  dash SM %+5.1f %%  (M1.05 %+5.1f)" % (r["label"][:85], r["mass_kg"], r["margin_kg"], r["margin_after_growth_kg"], r["SM_M11_dash_pct"], r["SM_M105_dash_pct"]))
    return out

if __name__ == "__main__": run()
