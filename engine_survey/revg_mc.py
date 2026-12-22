"""Rev G.0 (OPT-C) joint Monte-Carlo: P(MTOW <= 25 kg), P(T/D >= 1 at the dash) and joint, on params/ssrc1_revG.json.
Run: SSRC_REV=G PYTHONPATH=src python3 engine_survey/revg_mc.py   (needs propulsion/ from PR #82 for the engine prior; chain drag from ssrc.performance.Perf)
Thrust = P1000 deck draws (400) x generic-cycle ratio for P550RG at the condition; reheat gain realised x tri(0.75, 0.92, 1.08) of the cycle gain; rating uplift U(0.5, 1) x (x1.12 - 1);
Reynolds-index thrust loss U(0,1) x (7/12/14 % at 8/9/10 km) (customengine/invention assumption, applied in full range = conservative); drag x N(1, 0.06) of chain drag (resize credit in the chain, not CFD-confirmed).
Mass = G bill rows x (1 + sigma_status z) without contingency C01 + growth 0.77 kg (same basis as reve_f_closure2)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src")); sys.path.insert(0, os.path.join(ROOT, "propulsion")); sys.path.insert(0, os.path.join(ROOT, "propulsion", "weight"))
from engine_uncertainty import draw
from ssrc.design import Design
from ssrc.reve import load_E
from ssrc.performance import Perf
from ssrc.engine import ENGINES, Engine
from ssrc.massprops import model as mp
P = load_E(); d = Design(P); pf = Perf(d); eng = d.engine; N = 400
rng = np.random.default_rng(7); S = draw(N, 11)
rows = mp.get(P, 1.0)["rows"]; m = np.array([r["kg"] for r in rows]); sg = np.array([mp.SIGMA.get(r["status"], 0.1) for r in rows]); keep = np.array([r["id"] != "C01" for r in rows])
NM = 40000; mt = (m*(1+sg*rng.standard_normal((NM, len(rows))))*keep).sum(1)+0.77
out = dict(bill_kg=float(m.sum()), mtow_p50=float(np.percentile(mt, 50)), mtow_p80=float(np.percentile(mt, 80)), mtow_p90=float(np.percentile(mt, 90)), p_le_25=float((mt <= 25).mean()), p_le_26=float((mt <= 26).mean()), dash={})
p1000 = ENGINES["P1000"]; dry = Engine("d", 550, 0.93, 5.4, .1786, .416, .144, pr0=3.8)   # dry P550 (no reheat/rating) cycle
mmid = out["mtow_p50"]-0.5*P["mass_kg"]["fuel"]
rey = {8000: .07, 9000: .12, 10000: .14}
for M in (1.02, 1.05, 1.1):
    for h in (8000, 9000, 10000):
        F1 = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]; ok = np.isfinite(F1)
        r_dry = dry.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]
        r_wet = eng.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; gain = r_wet/r_dry/eng.rating_gain
        real = rng.triangular(0.75, 0.92, 1.08, N); rate = 1+rng.uniform(0.5, 1.0, N)*(eng.rating_gain-1)
        reyn = 1.0 if os.environ.get("NOREY") else 1-rng.uniform(0, 1, N)*rey[h]*1.3
        F = F1*r_dry*(1+(gain-1)*real)*rate*reyn
        D = pf.drag(M, h, mmid)*np.clip(rng.normal(1, .06, N), .5, None)
        td = (F/D)[ok]; pd = float((td >= 1).mean())
        # joint = P(mass) x P(dash) (independent draws): compute exactly
        out["dash"][f"{M}_{h}"] = dict(p_dash=pd, td_p10=float(np.percentile(td, 10)), td_p50=float(np.percentile(td, 50)), joint=pd*out["p_le_25"], gain_cycle=float(gain), T_det=float(pf.thrust(M, h)[0]), D_det=float(pf.drag(M, h, mmid)))
# ---- G.1 variants: (name, mass shift kg (negative = lighter), drag factor, Reynolds case)  [shifts from WEIGHT_TRACKER / Rev G close-out; ASSUMED independent]
out["variants"] = {}
VAR = [("bill", 0.0, 1.0), ("bookable levers (down fins -0.15, hatches -0.12; drag -2.1 %)", -0.27, 0.979), ("+ M5 light module (0.5 m duct, -0.60 kg)", -0.87, 0.979),
       ("+ M5 + tank 4.5 kg (-1.12 kg incl. bladder)", -1.99, 0.979), ("M5 + tank 5.0 kg (-0.56)", -1.43, 0.979)]
for nm, dm, dfac in VAR:
    pm = float(((mt+dm) <= 25).mean()); p50 = float(np.percentile(mt+dm, 50))
    row = dict(mtow_p50=p50, p_le_25=pm)
    for case, rscale in (("no_reynolds", 0.0), ("full_reynolds", 1.0), ("mid_reynolds", 0.5)):
        for M, h in ((1.05, 8000), (1.05, 9000)):
            F1 = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]; ok = np.isfinite(F1); rr = np.random.default_rng(3)
            r_dry = dry.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; r_wet = eng.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; gain = r_wet/r_dry/eng.rating_gain
            F = F1*r_dry*(1+(gain-1)*rr.triangular(0.75, 0.92, 1.08, N))*(1+rr.uniform(0.5, 1.0, N)*(eng.rating_gain-1))*(1-rr.uniform(0, 1, N)*rey[h]*1.3*rscale)
            td = (F/(pf.drag(M, h, mmid)*dfac*np.clip(rr.normal(1, .06, N), .5, None)))[ok]; pdash = float((td >= 1).mean())
            row[f"dash_{M}_{h}_{case}"] = pdash; row[f"joint_{M}_{h}_{case}"] = pdash*pm
    out["variants"][nm] = row
json.dump(out, open(os.path.join(HERE, "out", "revG_mc.json"), "w"), indent=1)
print({k: round(v, 3) if isinstance(v, float) else v for k, v in out.items() if k != "dash"})
for k, v in out["dash"].items(): print(k, {a: round(b, 3) for a, b in v.items()})
