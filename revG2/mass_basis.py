"""Rev G.1/G.2 mass-distribution reconciliation: why closure-style (57 %) and reve_f_mc (30 %) differ, and the recommended basis.
Run: SSRC_REV=G1 PYTHONPATH=src python3 revG2/mass_basis.py -> revG2/out/mass_basis.json
Bases (all sample the G1 bill rows with status sigmas, massprops.model.SIGMA, without contingency C01):
 A closure : + flat 0.77 kg growth (a stale F.2 constant, ignores the G.1 policy value)
 B mc_asis : reve_f_mc as written: Bernoulli lever shortfall over every revf.LEV entry (incl. excluded X1 and architecture swaps G2.. at p_fail 0.25)
 C mc_fixed: shortfall only on levers listed in the spec and that are unbuilt engineering savings (decisions/datasheet rows excluded)
 D policy  : + the project growth policy mp.GROWTH (the same number behind margin_after_growth)
 E half    : + 50 % of policy growth (sigma and growth both describe estimate error, so full policy double counts part)"""
import os, sys, json, copy
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from ssrc.reve import load_E
from ssrc.massprops import model as mp
from ssrc import reve_f_mc as f
from ssrc.massprops import revf
P = load_E(); rows = mp.get(P, 1.0)["rows"]; n = 200000; rng = np.random.default_rng(5)
m = np.array([r["kg"] for r in rows]); st = [r["status"] for r in rows]; sg = np.array([mp.SIGMA[s] for s in st]); keep = np.array([r["id"] != "C01" for r in rows])
gr = sum(r["kg"]*mp.GROWTH[r["status"]] for r in rows if r["id"] != "C01")
tot = (m*(1+sg*rng.standard_normal((n, len(rows))))*keep).sum(1)
D = f.lever_deltas(P); listed = set(P["revF"]["levers"])
decisions = {"G2", "G3", "G4", "G5", "G6", "G7", "G8", "N1", "N2", "N3", "N4", "N5", "E1", "G1", "AM", "H1"}   # sized by datasheet, quote or bottom-up design: row sigma covers them
def shortfall(sel):
    b = np.zeros(n)
    for lid, risk, nm, dk in D:
        if dk < 0 and sel(lid): b += (rng.random(n) < f.PF[risk])*(-dk)
    return b
st_ = lambda x: dict(mean=float(x.mean()), p10=float(np.percentile(x, 10)), p50=float(np.percentile(x, 50)), p80=float(np.percentile(x, 80)), p90=float(np.percentile(x, 90)), p_le_25=float((x <= 25).mean()), p_le_26=float((x <= 26).mean()))
B = {"A_closure_flat0.77": tot+0.77, "B_mc_asis": tot+shortfall(lambda l: True), "C_mc_fixed": tot+shortfall(lambda l: l in listed and l not in decisions),
     "D_policy_growth": tot+gr, "E_half_policy": tot+0.5*gr}
# F: lumpy growth, compound Poisson with mean = policy growth, event size lognormal (median 0.15 kg, sigma_ln 0.9: sizes seen in the tracker, H1 0.75, gear 0.26, AM 0.30, V6 0.21, A1 0.20)
ev_mean = 0.15*np.exp(0.9**2/2); lam = gr/ev_mean; ne = rng.poisson(lam, n); lump = np.array([rng.lognormal(np.log(0.15), 0.9, k).sum() for k in ne])
B["F_lumpy_policy_mean"] = tot+lump
grid = {("%.2f" % g): float(((tot+g) <= 25).mean()) for g in (0.0, 0.5, 0.77, 1.0, 1.25, 1.5, 1.735, 2.0)}   # P(<=25) against mean growth added to the rows (growth over the removed contingency 0.56 included)
out = dict(bill=float(m.sum()), contingency=float(m[~keep].sum()), policy_growth=float(gr), row_sigma=float(tot.std()),
           lever_deltas=[dict(id=a, risk=b, kg=float(d), in_spec=a in listed, decision=a in decisions, exp_putback=float(-d*f.PF[b]) if d < 0 else 0.0) for a, b, c, d in D],
           expected_shortfall=dict(asis=float(sum(-d*f.PF[b] for a, b, c, d in D if d < 0)), x1_spurious=float(sum(-d*f.PF[b] for a, b, c, d in D if a == "X1")),
                                   decisions_wrongly_included=float(sum(-d*f.PF[b] for a, b, c, d in D if d < 0 and a in decisions and a in listed)), fixed=float(sum(-d*f.PF[b] for a, b, c, d in D if d < 0 and a in listed and a not in decisions))),
           bases={k: st_(v) for k, v in B.items()}, p_le_25_vs_growth_mean=grid)
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "mass_basis.json"), "w"), indent=1)
print({k: v for k, v in out.items() if k not in ("lever_deltas", "bases")}); print(grid); [print(k, {a: round(b, 3) for a, b in v.items()}) for k, v in out["bases"].items()]

# ---- joint table: mass shifts (kg, negative = lighter) x dash P at M1.05, 8 km from engine_survey/out/revG_mc.json (none/mid/full Reynolds), independence assumed
rv = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine_survey", "out", "revG_mc.json")))["variants"]
dk = lambda name: [rv[name]["dash_1.05_8000_%s_reynolds" % c] for c in ("no", "mid", "full")] if False else [rv[name]["dash_1.05_8000_no_reynolds"], rv[name]["dash_1.05_8000_mid_reynolds"], rv[name]["dash_1.05_8000_full_reynolds"]]
dash_bill = dk("bill"); dash_fin = dk([k for k in rv if k.startswith("bookable")][0])   # fins deleted (-2.1 % drag)
CASES = [("G.1 bill", 0.0, dash_bill), ("+ structure firm (hatches -0.17, fins -0.15, frames +0.08, aerogel +0.09, doubler/corner +0.004), fins out", -0.146, dash_fin),
         ("+ conditional shell-as-structure -0.20", -0.346, dash_fin), ("G.2 candidate: structure firm + 24-ply fin patch +0.104 + tank 5.0 kg (-0.56), no M5", -0.602, dash_fin), ("+ M5 0.5 m module -0.60 (burner eff >= 0.72 unproven)", -0.946, dash_fin), ("+ tank 5.0 kg (-0.56)", -1.506, dash_fin), ("+ tank 4.5 kg (-1.12)", -2.066, dash_fin)]
J = []
for nm, dm, ds in CASES:
    row = dict(case=nm, shift_kg=dm, dash=ds)
    for bk in ("A_closure_flat0.77", "D_policy_growth", "F_lumpy_policy_mean"):
        pm = float(((B[bk]+dm) <= 25).mean()); row[bk] = dict(p_mass=pm, p50=float(np.percentile(B[bk]+dm, 50)), joint=[pm*x for x in ds])
    J.append(row)
out["joint_table"] = J
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "mass_basis.json"), "w"), indent=1)
for r in J: print(r["case"][:50], {k: (round(v["p_mass"], 2), [round(x, 2) for x in v["joint"]]) for k, v in r.items() if isinstance(v, dict)})

# ---- G.2 ABM-1 cases (customengine/abm, 08:40Z): module row P08 3.32 -> 3.09 (ABM-1 net 2.79 + 0.30 relight/controller as before; the 2.79 already holds 0.10 relight + 0.10 controller, so up to 0.20 may be double counted)
# visible factors: P_flame 0.72 and P_wall 0.99 (ABM report joint 0.48 = flame x wall x dash 0.99 x mass 0.67; flame prior log-uniform k 0.2-3.6 is ASSUMED, ABM-1 needs k >= 0.49 -> 0.69), dash and mass from this file
PF_, PW_ = 0.72, 0.99
G2 = []
for nm, dm in (("G.2: structure firm -0.146, ST3 +0.104, ABM-1 -0.23, tank 5.0 -0.56", -0.146+0.104-0.23-0.56), ("same, tank 5.5 kg kept", -0.146+0.104-0.23), ("same, tank 4.8 kg (-0.7)", -0.146+0.104-0.23-0.70),
               ("tank 5.0 and ABM-1 +0.25 blanket", -0.146+0.104-0.23+0.25-0.56)):
    pm = {bk: float(((B[bk]+dm) <= 25).mean()) for bk in ("A_closure_flat0.77", "D_policy_growth", "F_lumpy_policy_mean")}
    G2.append(dict(case=nm, shift=dm, p_mass=pm, p50_F=float(np.percentile(B["F_lumpy_policy_mean"]+dm, 50)), p_dash=dash_fin, P_flame=PF_, P_wall=PW_,
                   joint_F=[pm["F_lumpy_policy_mean"]*x for x in dash_fin], joint_F_full=[pm["F_lumpy_policy_mean"]*x*PF_*PW_ for x in dash_fin]))
out["g2_abm"] = G2; json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "mass_basis.json"), "w"), indent=1)
for r in G2: print(r["case"], round(r["p50_F"], 2), {k: round(v, 2) for k, v in r["p_mass"].items()}, [round(x, 2) for x in r["joint_F"]], [round(x, 2) for x in r["joint_F_full"]])

# ---- G.2 module choice (08:46Z, PR #92 48c4286): ABM-1 127 mm + O6 with fuller tail vs ABM-1b 110->95 mm in existing tail
# module row vs G.1 3.32: opt1 2.79+0.075 ECU +0.12 O6 +0.04 insulation = 3.025; opt2 2.48+0.075 = 2.555. Tail: opt1 +0.05 kg, +10 N (-8 dash points, 3.3 per 1 % drag)
# opt2 efficiency gate P(eff >= 0.72) 0.70 is ASSUMED (report gives P10 0.60 only); opt1 efficiency taken as 1.0 (not limiting in ABM report, A 0.89 P50)
base_dm = -0.146+0.104-0.56
OPT = [("1: ABM-1 127 mm + O6, fuller tail, engine fwd", base_dm+(3.025-3.32)+0.05, [max(0, x-0.08) for x in dash_fin], 0.94, 0.99, 1.0),
       ("2: ABM-1b in existing tail", base_dm+(2.555-3.32), dash_fin, 0.84, 0.99, 0.70)]
R = []
for nm, dm, ds, pfl, pw, pe in OPT:
    pm = float(((B["F_lumpy_policy_mean"]+dm) <= 25).mean())
    R.append(dict(case=nm, shift=dm, p_mass=pm, p50=float(np.percentile(B["F_lumpy_policy_mean"]+dm, 50)), dash=ds, flame=pfl, wall=pw, eff=pe, joint_mass_dash=[pm*x for x in ds], joint_all=[pm*x*pfl*pw*pe for x in ds]))
out["g2_options"] = R; json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "mass_basis.json"), "w"), indent=1)
for r in R: print(r["case"], round(r["p50"], 2), round(r["p_mass"], 2), [round(x, 2) for x in r["dash"]], [round(x, 2) for x in r["joint_mass_dash"]], [round(x, 2) for x in r["joint_all"]])
