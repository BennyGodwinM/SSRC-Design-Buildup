"""Rev F.2 architecture-level closure study: probability of reaching 25 kg for stacked 'next levers' on the F.2 bill, and engine alternatives with dash probability.
SSRC_REV=F2 python3 -m ssrc.reve_f_closure2 -> analysis/revF2_closure2.json (numbers feed docs/revF/CLOSURE_STUDY.md). Success probabilities are ASSUMED judgement, not data."""
import json, os
import numpy as np
from .design import ROOT
from .reve import load_E
from .massprops import model as mp

NEXT = [  # id, text, kg saved if it works, p_success, source
 ("N-a", "ER-150 retracts instead of ER-200 (vendor confirms rating 20 kg vs 22.9 kg landing mass)", 0.34, 0.35, "gear PR #81 (1.75 vs 2.09 kg)"),
 ("N-b", "Engine shutdown for the glide (airstart needed): fuel 5.2 -> 4.45 kg", 0.75, 0.40, "propulsion PR #82"),
 ("N-c", "Reserve and pattern policy: cut 60 s idle to 30 s, reserve to 0.10 kg", 0.30, 0.50, "mission PR #37 ladder (L3 0.25 kg)"),
 ("N-d", "Delete the two down tip fins (-37 N drag, tail scrape set by them)", 0.15, 0.40, "structlight LEVERS #9"),
 ("N-e", "Delete engine-bay side hatches", 0.17, 0.50, "structlight LEVERS #10"),
 ("N-f", "Weigh-as-built: growth allowance falls as rows move from ASSUMED/EST to weighed/vendor (about 40 % of today's 0.77 kg)", 0.30, 0.60, "massprops GROWTH policy"),
 ("N-g", "Engine 11.00 kg datasheet confirmed by weighing (bill already uses 11.00; 11.35 risk removed)", 0.00, 1.00, "propulsion"),
 ("N-h", "Engine length 0.444 m confirmed: fuselage 0.1 m shorter", 0.10, 0.50, "propulsion; datasheet silent"),
 ("N-i", "Drop FPV (DJI unit rated 40 C vs 52 C skin) and its 21700 pack growth", 0.21, 0.50, "avionics PR #78 update"),
 ("N-j", "Drop the pod rim caps by carrying the cut-out in the pod structure", 0.12, 0.60, "structlight CANARD_F2.md"),
 ("N-k", "Fuel shell bump instead of volume: smaller fuel load via better profile (needs sim)", 0.20, 0.30, "six-DOF PR #80"),
]
def run(n=40000, seed=11):
    P = load_E(); rows = mp.get(P, 1.0)["rows"]; rng = np.random.default_rng(seed)
    m = np.array([r["kg"] for r in rows]); sg = np.array([mp.SIGMA.get(r["status"], 0.1) for r in rows]); keep = np.array([r["id"] != "C01" for r in rows])
    base = (m*(1+sg*rng.standard_normal((n, len(rows))))*keep).sum(1)+0.77    # growth allowance as a fixed add (F2)
    out = dict(nominal_kg=float(m.sum()), base=dict(p50=float(np.percentile(base, 50)), p80=float(np.percentile(base, 80)), p_le_25=float((base <= 25).mean())))
    # nominal bill includes contingency (0.65): the MC above removes it and adds growth, so compare with the same basis
    tot = base.copy(); ok = np.zeros(n)
    for i, t, kg, p, src in NEXT: ok += (rng.random(n) < p)*kg
    tot = base-ok; sav_nom = sum(k for _, _, k, _, _ in NEXT); sav_exp = sum(k*p for _, _, k, p, _ in NEXT)
    out["next_levers"] = [dict(id=i, text=t, kg=k, p=p, source=s) for i, t, k, p, s in NEXT]
    out["all_succeed_kg"] = float(np.percentile(base, 50)-sav_nom); out["expected_saving_kg"] = sav_exp
    out["with_next_levers"] = dict(p50=float(np.percentile(tot, 50)), p80=float(np.percentile(tot, 80)), p_le_25=float((tot <= 25).mean()), p_le_26=float((tot <= 26).mean()))
    # mass spiral: each kg removed from dry mass cuts fuel by ~0.1 kg (mission PR #37: dry 23.18 kg -> 3.94 kg burn) and gear/structure loads by ~0.02
    out["spiral_factor"] = 1.12
    # engines (analysis/engine_study.json, Rev D baseline for the comparison; masses re-based on the F.2 bill by difference)
    es = json.load(open(os.path.join(ROOT, "analysis", "engine_study.json"))); f2 = float(np.percentile(base, 50)); b = es["P1000"]["mass_total"]
    eng = []
    for k in ("P1000", "P1000AB", "P550AB"):
        v = es[k]; eng.append(dict(engine=v["label"], mass_F2_basis_kg=f2+(v["mass_total"]-b), TD_M1p1_4km=v["TD"]["4000_1.1"], TD_M1p02_4km=v["TD"]["4000_1.02"], TD_M1p02_5km=v["TD"]["5000_1.02"], mission_closes=v["mission_closes"], body_area_scale=v["body_area_scale"]))
    out["engines"] = eng
    json.dump(out, open(os.path.join(ROOT, "analysis", "revF2_closure2.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float)[:2600])
if __name__ == "__main__": run()
