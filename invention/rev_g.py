"""Rev G concept v2: fuel/glide model, mass-lever Monte-Carlo, ladder, sensitivity.   Run from repo root:  python3 invention/rev_g.py
v2 (2026-12-22, after Rev F owner review): relight at <= 6,000 m / 150 m/s envelope (relight stage 2 km), dead-stick option, no-brake and engine-casing levers removed,
tracker levers (ER-150, hatches, engine length, down fins, weigh-as-built) flagged and shown separately from this study's new levers, +0.19 kg high-altitude link/cold package.
Everything not computed from the repo chain is ASSUMED and carries a distribution.  MTOW = 27.522 (F.2 bill, incl. C01) + growth draw + spiral x dry deltas + fuel delta."""
import os, sys, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "invention", "out")
rng = np.random.default_rng(20261222); N = 40000
tri = lambda a, m, b, n=N: rng.triangular(a, m, b, n)
BILL = 27.522; FUEL_F2 = 5.20
G = tri(-0.35, 0.15, 1.5)                     # growth draw, calibrated to project MC (P50 27.8, P80 28.4)
SP = tri(1.04, 1.07, 1.12)                    # spiral (mission perturbation 0.046-0.053 kg/kg + structure scaling)
# ---- fuel: baseline need 5.0-5.4 kg incl. reserve (six-DOF F.1, 4 km, ~230 s idle return), tank F.2 = 5.2
need0 = rng.uniform(5.0, 5.4, N)
T_b = rng.uniform(170, 230, N)                # s of idle in the six-DOF return/approach (baseline policy C)
mf = rng.uniform(5.8, 7.3, N)*1e-3            # kg/s idle (550 mL/min x 0.8 kg/L = 7.3 g/s at SL; ASSUMED lower at altitude)
h_rl = rng.uniform(1500, 2500, N)             # m AGL relight altitude (start takes 30-40 s; envelope <= 6,000 m, <= 150 m/s)
t_on_A = h_rl/17.5*rng.uniform(0.9, 1.1, N) + rng.uniform(10, 25, N)   # s idle from relight to stop: descent at the six-DOF idle sink (~17.5 m/s = 4 km in 230 s) + landing roll
t_on_B = rng.uniform(10, 25, N)               # dead-stick: engine never relit; a few seconds of idle on the ground only
climb_pen = rng.uniform(0.10, 0.30, N)        # 8 km climb vs 4 km (mission model +0.14, six-DOF climb adder)
save_ground = rng.uniform(0.10, 0.39, N); load_margin = 0.10
res_C = 0.10 + 60*mf; res_A = 0.10 + 30*mf; res_B = 0.10 + 10*mf     # reserve policies: C = F.2 (60 s idle), A = 30 s, B = dead-stick (no go-around power)
def tank(policy, ground=True):
    base = need0 + climb_pen + load_margin
    if policy == "alt_only": return base + (0.41 if False else 0.0)
    g = save_ground if ground else 0.0
    if policy == "ground": return base - g - (res_C - res_A)
    if policy == "A":      return base - g - (res_C - res_A) - np.clip(T_b - t_on_A, 0, None)*mf
    if policy == "B":      return base - g - (res_C - res_B) - np.clip(T_b - t_on_B, 0, None)*mf
tanks = {k: tank(k) for k in ("alt_only", "ground", "A", "B")}
def tank_hw(t): return 0.651*(t/FUEL_F2 - 1)    # bladder, collector, bulkheads F01+F02+F06 scale with volume
# ---- mass levers.  src = "tracker" (already in the F.2 tracker / closure study: count once) or "new" (this study)
L = [
 ("hal",  "new*",    "MANDATORY high-altitude package: 900 MHz control, 1.3 GHz analog fallback, heated bay, extra cells (HIGH_ALT_LINKS.md +0.19)", (0.15, 0.19, 0.25), 1.00),
 ("bat",  "new",     "Ground power until line-up: avionics packs sized for ~11 min, net of the extra cells above (36.3 Wh/pack at 25 min today)",    (-0.30, -0.18, -0.08), 0.45),
 ("paint","new",     "Paint-free / in-mould finish (S32 0.25 kg incl. paint ~3.4 m2 x 60-80 g/m2)",                                              (-0.18, -0.12, -0.06), 0.60),
 ("thin", "new",     "Thin-ply (30-60 gsm) skins: wing skin 0.55 -> 0.40 mm, shell ~10 % lighter",                                               (-0.35, -0.22, -0.10), 0.45),
 ("lat",  "new",     "Topology-optimised printed fittings / lattice (J-rows 0.27, gear ring 0.24, canard bulkhead 0.06)",                        (-0.15, -0.10, -0.04), 0.50),
 ("hatch","tracker", "Consolidate hatches (closure study)",                                                                                      (-0.17, -0.17, -0.10), 0.50),
 ("cont", "tracker", "Weigh-as-built: release contingency C01 as rows are weighed (closure study 0.30, 60 %)",                                    (-0.45, -0.30, -0.15), 0.60),
 ("er150","tracker", "ER-150 retracts instead of ER-200 (closure study)",                                                                        (-0.34, -0.34, -0.20), 0.35),
 ("dfin", "tracker", "Delete down tip fins (closure study)",                                                                                    (-0.15, -0.15, -0.08), 0.40),
 ("elen", "tracker", "Engine length / tail-pipe trim (closure study)",                                                                           (-0.10, -0.10, -0.04), 0.50),
]
lev = {i: np.where(rng.random(N) < p, tri(a, m, b), 0.0) for i, g, t, (a, m, b), p in L}
NEW = [i for i, g, *_ in L if g.startswith("new")]; TRK = [i for i, g, *_ in L if g == "tracker"]
def mtow(keys, pol=None):
    dry = sum((lev[k] for k in keys), np.zeros(N)); f = (tanks[pol] - FUEL_F2) if pol else 0.0; hw = tank_hw(tanks[pol]) if pol else 0.0
    return BILL + G + SP*(dry + hw) + f
steps = [
 ("F.2 baseline (growth draw only)",                                           [], None),
 ("+ tracker levers only (what the F.2 owner already counts)",                 TRK, None),
 ("+ 8 km dash, climb fuel, high-altitude package, no fuel policy change",     TRK+["hal"], "alt_only"),
 ("+ ground idle 40 s, reserve 30 s idle, smaller tank",                        TRK+["hal"], "ground"),
 ("+ engine off in glide, relight ~2 km (policy A)",                            TRK+["hal"], "A"),
 ("+ new levers: ground-power packs, paint-free, thin-ply, lattice",           TRK+NEW, "A"),
 ("Option B: dead-stick baseline instead of relight (same levers)",             TRK+NEW, "B"),
]
res = dict(ladder=[], levers=[], fuel={})
for name, keys, pol in steps:
    m = mtow(keys, pol)
    res["ladder"].append(dict(step=name, mean=float(m.mean()), p10=float(np.percentile(m, 10)), p50=float(np.percentile(m, 50)), p80=float(np.percentile(m, 80)), p90=float(np.percentile(m, 90)), P25=float((m <= 25).mean()), P26=float((m <= 26).mean())))
    print(f"{name:75s} P50 {np.percentile(m,50):6.2f} P80 {np.percentile(m,80):6.2f}  P(<=25.0) {(m<=25).mean():5.3f}  P(<=26) {(m<=26).mean():5.3f}")
mA = mtow(TRK+NEW, "A"); mB = mtow(TRK+NEW, "B")
for i, g, t, (a, m_, b), p in L:
    res["levers"].append(dict(id=i, src=g, text=t, tri=[a, m_, b], p=p, E_kg=float((SP*lev[i]).mean()), rank_corr=float(np.corrcoef(np.argsort(np.argsort(lev[i])), np.argsort(np.argsort(mA)))[0, 1])))
for k, t in tanks.items(): res["fuel"][k] = dict(mean=float(t.mean()), p10=float(np.percentile(t, 10)), p90=float(np.percentile(t, 90)))
res["fuel"]["save_A"] = float((np.clip(T_b - t_on_A, 0, None)*mf).mean()); res["fuel"]["save_B"] = float((np.clip(T_b - t_on_B, 0, None)*mf).mean())
res["fuel"]["relight_vs_altitude"] = {str(h): float(np.mean(np.clip(T_b - (h/17.5 + 17.5), 0, None))*mf.mean()) for h in (1000, 1500, 2000, 3000, 4000, 6000)}   # sink 17.5 m/s idle descent + 17.5 s landing roll
res["fuel"]["tank_hw_A"] = float(tank_hw(tanks["A"]).mean())
res["need_for_P50_25_A"] = float(np.percentile(mA, 50) - 25.0); res["need_for_P80_25_A"] = float(np.percentile(mA, 80) - 25.0)
res["need_for_P50_25_B"] = float(np.percentile(mB, 50) - 25.0)
# sensitivity
sens = {}
for sc in (0.6, 0.8, 1.2):
    lv = {i: np.where(rng.random(N) < min(1.0, p*sc), tri(a, m_, b), 0.0) for i, g, t, (a, m_, b), p in L}
    mm = BILL + G + SP*(sum(lv.values()) + tank_hw(tanks["A"])) + (tanks["A"] - FUEL_F2); sens[f"p_scale_{sc}"] = dict(P50=float(np.percentile(mm, 50)), P25=float((mm <= 25).mean()))
for nm, dv in (("relight_saving_zero", res["fuel"]["save_A"]), ("fuel_need_plus_0.5", 0.5), ("fuel_need_minus_0.5", -0.5), ("spiral_1.12", None)):
    mm = mA + (dv if dv is not None else 0.0); 
    if nm == "spiral_1.12": mm = BILL + G + 1.12*(sum(lev[k] for k in TRK+NEW) + tank_hw(tanks["A"])) + (tanks["A"] - FUEL_F2)
    sens[nm] = dict(P50=float(np.percentile(mm, 50)), P25=float((mm <= 25).mean()))
res["sens"] = sens
# engine group stretch (A policy): bare engine mass change d kg (spiral applied) + airframe scaling when the engine core shrinks: structure -0.18 kg per -10 % thrust scale (ASSUMED, fuselage/duct/inlet rows ~1.8 kg scale ~ with core diameter)
res["stretch"] = {}
for d in (0.5, 1.0, 1.5, 2.0):
    kscale = 1 - d/11.0                       # constant specific mass: thrust scale ~ mass scale
    extra = 0.18*(1 - kscale)/0.1
    res["stretch"][f"engine_minus_{d}"] = dict(P50=float(np.percentile(mA - SP*d, 50)), P25=float(((mA - SP*d) <= 25).mean()), P50_with_airframe_scaling=float(np.percentile(mA - SP*d - extra, 50)), P25_with_airframe_scaling=float(((mA - SP*d - extra) <= 25).mean()))
res["base"] = dict(p50=float(np.percentile(mtow([], None), 50)))
np.save(os.path.join(OUT, "mtow_G.npy"), mA.astype(np.float32)); np.save(os.path.join(OUT, "mtow_GB.npy"), mB.astype(np.float32)); np.save(os.path.join(OUT, "mtow_base.npy"), mtow([], None).astype(np.float32))
json.dump(res, open(os.path.join(OUT, "rev_g.json"), "w"), indent=1)
print(json.dumps(res["fuel"], indent=0)); print("gap P50 A:", res["need_for_P50_25_A"], "P80:", res["need_for_P80_25_A"], " B:", res["need_for_P50_25_B"]); print(json.dumps(res["sens"])); print(json.dumps(res["stretch"]))
for l in res["levers"]: print(f"{l['id']:6s} {l['src']:8s} E {l['E_kg']:+.3f}  rc {l['rank_corr']:+.2f}")
