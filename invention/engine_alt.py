"""Concept T1 x engine size: does a high dash altitude let a LIGHTER or smaller engine close 25 kg?  Re-uses engine_survey/survey_calc.py's candidate list and method
(generic-cycle thrust ratio x P1000 wide-prior MC; drag = Rev F.2 chain at altitude x body-width factor) but extends altitude to 10 km and uses the Rev G fuel need.
Run (repo root):  SSRC_REV=F2 PROP82=/tmp/p82 python3 invention/engine_alt.py     -> invention/out/engine_alt.json"""
import os, sys, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PROP = os.environ.get("PROP82", "/tmp/p82")
for p in (os.path.join(ROOT, "mission"), os.path.join(ROOT, "src"), os.path.join(PROP, "propulsion"), os.path.join(PROP, "propulsion", "weight")): sys.path.insert(0, p)
from mission_model_hi import Tables, build_tables
from engine_uncertainty import draw
from ssrc.engine import Engine
tb = Tables(build_tables()); S = draw(400, 11); n = S["n"]; rng = np.random.default_rng(3)
G = json.load(open(os.path.join(ROOT, "invention", "out", "rev_g.json"))); mGs = {"A": np.load(os.path.join(ROOT, "invention", "out", "mtow_G.npy")).astype(float), "B": np.load(os.path.join(ROOT, "invention", "out", "mtow_GB.npy")).astype(float)}; FUELS = {"A": G["fuel"]["A"]["mean"], "B": G["fuel"]["B"]["mean"]}
SPIRAL = 1.07; SFC_REF = 0.1265; INST_P1000 = 12.34-11.00; R0 = 0.117+0.045
HS = [4000, 6000, 7000, 8000, 9000, 10000]; M = 1.1; W = 24.0*9.80665
exec(open(os.path.join(ROOT, "invention", "out", "Clist_from_engine_survey.py")).read().split("KCL")[0])
KCL = {1: 1.0, 2: 2.0, 3: 2.155, 4: 2.414, 5: 2.70}
def gen(F, m, pr0, d, L): return Engine("x", F, 1.65e-3*F, m, d, L, 0.14, pr0=pr0)
F1000 = {h: np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"] for h in HS}
base_cyc = {h: gen(1100, 12.5, 4.0, .234, .55).perf(M, h, install=1.0)[0] for h in HS}
sel = ["P1000", "P550x2", "TJ40x2", "NIKE", "TJ80_120", "P550x1", "TJ40x3", "P400x3", "P300x4"]
out = []
for c in C:
    cid, lab, nn, Fe, me, acc, L, d, sfc, pr0, xs, av, src = c
    if cid not in sel: continue
    e = gen(Fe, me, pr0, d, L); mtot = nn*(me+acc)
    inst_g = INST_P1000*nn*(d/0.234)*0.9 if nn > 1 or d != 0.234 else INST_P1000
    dm = (mtot-11.0)+(inst_g-INST_P1000); mts = {}; fuels = {}
    for pol in "AB":                                            # Rev G MTOW distribution (relight A / dead-stick B), engine group and fuel (SFC-scaled; idle scaling NOT modelled) swapped
        fuels[pol] = FUELS[pol]*sfc/SFC_REF; mts[pol] = mGs[pol] + SPIRAL*dm + (fuels[pol]-FUELS[pol])
    mt = mts["A"]; fuel = fuels["A"]
    pack = {1: 1.0, 2: 0.82, 3: 0.78, 4: 0.76, 5: 0.74}.get(nn, 0.72); rb = np.sqrt(nn*np.pi*d*d/4/pack/np.pi)+0.045; rscale = max((rb/R0)**2, 0.85); dfac = 1+0.55*(rscale-1)
    xr = np.ones(n) if cid == "P1000" else np.clip(rng.normal(1.0, 0.04 if xs == 0 else xs, n), 0.8, 1.2)
    row = dict(id=cid, label=lab, n=nn, F=nn*Fe, engine_kg=mtot, mtow_P50=float(np.percentile(mt, 50)), P25=float((mt <= 25).mean()), mtow_P50_B=float(np.percentile(mts["B"], 50)), P25_B=float((mts["B"] <= 25).mean()), fuel=fuel, dfac=dfac, avail=av, P={}, TD50={})
    for h in HS:
        r = nn*e.perf(M, h, install=1.0)[0]/base_cyc[h]
        F = F1000[h]*r*xr*0.99**(nn-1); D = tb.drag(M, h, W)*np.clip(rng.normal(1, 0.06, n), 0.5, None)*dfac
        td = (F/D); td = td[np.isfinite(td)]; row["P"][h] = float((td >= 1).mean()); row["TD50"][h] = float(np.percentile(td, 50))
    out.append(row)
    print(f"{lab:32s} F {nn*Fe:5.0f} N  eng {mtot:5.2f} kg  MTOW P50 {row['mtow_P50']:.2f}  P(<=25) A {row['P25']:.2f} B {row['P25_B']:.2f} | P(dash M1.1) " + " ".join(f"{h//1000}km:{row['P'][h]:.2f}" for h in HS))
json.dump(dict(HS=HS, rows=out), open(os.path.join(ROOT, "invention", "out", "engine_alt.json"), "w"), indent=1)
