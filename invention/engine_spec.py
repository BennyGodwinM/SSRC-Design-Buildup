"""Engine requirement vs dash altitude: static thrust (P1000-equivalent scaling) for P(T/D>=1)=P* at M1.1, and the engine mass that gives MTOW P50 / P80 = 25.0 kg with the Rev G lever stack.
Run: SSRC_REV=F2 PROP82=/tmp/p82 python3 invention/engine_spec.py   -> invention/out/engine_spec.json   (hand to the 'Design custom lightweight engine' thread)"""
import os, sys, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PROP = os.environ.get("PROP82", "/tmp/p82")
for p in (os.path.join(ROOT, "mission"), os.path.join(ROOT, "src"), os.path.join(PROP, "propulsion"), os.path.join(PROP, "propulsion", "weight")): sys.path.insert(0, p)
from mission_model_hi import Tables, build_tables
from engine_uncertainty import draw
tb = Tables(build_tables()); S = draw(400, 11); n = S["n"]; rng = np.random.default_rng(9)
mGs = {"A": np.load(os.path.join(ROOT, "invention", "out", "mtow_G.npy")).astype(float), "B": np.load(os.path.join(ROOT, "invention", "out", "mtow_GB.npy")).astype(float)}; SP = 1.07
HS = [4000, 5000, 6000, 7000, 8000, 9000, 10000]; W = 24.0*9.80665; ks = np.linspace(0.3, 1.6, 131); out = dict(HS=HS, rows=[])
for M in (1.05, 1.10):
  for h in HS:
    F = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]; D = tb.drag(M, h, W)*np.clip(rng.normal(1, 0.06, n), 0.5, None); ok = np.isfinite(F)
    pk = np.array([((F*k/D)[ok] >= 1).mean() for k in ks]); row = dict(M=M, h=h)
    for Pt in (0.5, 0.8, 0.9):
        k = float(np.interp(Pt, pk, ks)); row[f"F_P{int(Pt*100)}"] = 1100*k
    out["rows"].append(row)
    print(M, h, {a: round(b) for a, b in row.items() if a.startswith("F_")})
# mass cap: engine group mass (bare engine) such that Rev G MTOW hits 25.0 at P50/P80 (all else per Rev G; fuel/SFC unchanged)
for pol, mG in mGs.items():
  for q in (50, 80, 90):
    gap = np.percentile(mG, q) - 25.0; out[f"engine_mass_max_P{q}" + ("" if pol == "A" else "_B")] = 11.0 - gap/SP
    print(f"policy {pol}: engine bare mass for MTOW P{q} <= 25.0 kg: {11.0-gap/SP:.2f} kg (P1000 11.00)")
json.dump(out, open(os.path.join(ROOT, "invention", "out", "engine_spec.json"), "w"), indent=1)
