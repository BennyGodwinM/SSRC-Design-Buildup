"""Rev G.2 provisional: MTOW distribution on bases A/D/F (see docs/revG/MASS_BASIS.md) and joint with dash. SSRC_REV=G2 PYTHONPATH=src python3 revG2/g2_mc.py -> revG2/out/g2_mc.json
Dash P (M1.05, 8 km, none/mid/full Reynolds, down fins out) is the G.1 chain value from engine_survey/out/revG_mc.json; tail placeholder +10 N = -8 points; flame 0.94 (O6), wall 0.99, efficiency 0.92 (afterburner thread 48c4286, assumptions)."""
import os, sys, json
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "src"))
from ssrc.reve import load_E
from ssrc.massprops import model as mp
P = load_E(); rows = mp.get(P, 1.0)["rows"]; n = 200000; rng = np.random.default_rng(5)
m = np.array([r["kg"] for r in rows]); sg = np.array([mp.SIGMA[r["status"]] for r in rows]); keep = np.array([r["id"] != "C01" for r in rows])
gr = sum(r["kg"]*mp.GROWTH[r["status"]] for r in rows if r["id"] != "C01"); tot = (m*(1+sg*rng.standard_normal((n, len(rows))))*keep).sum(1)
ne = rng.poisson(gr/(0.15*np.exp(0.81/2)), n); lump = np.array([rng.lognormal(np.log(0.15), 0.9, k).sum() for k in ne])
B = {"A_flat0.77": tot+0.77, "D_policy": tot+gr, "F_lumpy": tot+lump}
rv = json.load(open(os.path.join(H, "..", "engine_survey", "out", "revG_mc.json")))["variants"]; k = [x for x in rv if x.startswith("bookable")][0]
dash = [max(0, rv[k]["dash_1.05_8000_%s_reynolds" % c]-0.08) for c in ("no", "mid", "full")]
FL, WL, EF = 0.94, 0.99, 0.92
out = dict(bill=float(m.sum()), bill_ex_C01=float(m[keep].sum()), policy_growth=float(gr), margin_after_growth=mp.margin(rows)["margin_after_growth"], dash=dash, factors=dict(flame=FL, wall=WL, eff=EF), bases={})
for b, x in B.items():
    pm = float((x <= 25).mean()); out["bases"][b] = dict(p10=float(np.percentile(x, 10)), p50=float(np.percentile(x, 50)), p80=float(np.percentile(x, 80)), p90=float(np.percentile(x, 90)), p_le_25=pm, p_le_26=float((x <= 26).mean()), joint_mass_dash=[pm*d for d in dash], joint_all=[pm*d*FL*WL*EF for d in dash])
# ranked movers: change in joint (basis F, mid Reynolds) for each lever
xF = B["F_lumpy"]; dm_ = dash[1]; base_j = float((xF <= 25).mean())*dm_*FL*WL*EF
mv = []
def mass_lever(nm, dm, ddash=0.0, dflame=0.0, deff=0.0):
    pm = float(((xF+dm) <= 25).mean()); j = pm*min(1, dm_+ddash)*min(1, FL+dflame)*WL*min(1, EF+deff); mv.append((nm, j-base_j))
mass_lever("flame holds with certainty (rig test passes, 0.94->1.0)", 0, dflame=0.06)
mass_lever("burner efficiency gate certain (0.92->1.0)", 0, deff=0.08)
mass_lever("Reynolds loss none (dash 91% vs mid)", 0, ddash=rv[k]["dash_1.05_8000_no_reynolds"]-0.08-dm_)
mass_lever("tail drag placeholder removed (+10 N -> 0)", 0, ddash=0.08)
mass_lever("tank 5.1 kg (six-DOF P99, +0.1)", +0.1)
mass_lever("tank 4.8 kg (-0.2 vs 5.0)", -0.2)
mass_lever("tank 4.5 kg (-0.5)", -0.5)
mass_lever("growth realised 0.45 kg below policy (reference only, not booked)", -0.45)
mass_lever("reclosable nozzle not needed / ECU delta 0 (-0.075)", -0.075)
mass_lever("liner 0.6 mm class lever, DA15 servos (-0.6 total, conditional)", -0.6)
mass_lever("tail +18 mm costs +0.15 kg instead of +0.05", +0.10)
mass_lever("burner blanket +0.25 needed", +0.25)
mass_lever("six-DOF fuel P90 forces tank 5.5 kg", +0.5)
out["movers_mid_reynolds_basisF"] = sorted([dict(lever=a, d_joint=float(b)) for a, b in mv], key=lambda x: -abs(x["d_joint"])); out["base_joint_F_mid"] = base_j
json.dump(out, open(os.path.join(H, "out", "g2_mc.json"), "w"), indent=1)
print({k: round(v, 3) if isinstance(v, float) else v for k, v in out.items() if k in ("bill", "margin_after_growth", "dash", "base_joint_F_mid")})
for b, v in out["bases"].items(): print(b, round(v["p50"], 2), round(v["p80"], 2), round(v["p_le_25"], 2), [round(x, 2) for x in v["joint_mass_dash"]], [round(x, 2) for x in v["joint_all"]])
for x in out["movers_mid_reynolds_basisF"]: print(round(x["d_joint"]*100, 1), x["lever"])
