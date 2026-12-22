"""Rev G concept: fuel/glide model, mass-lever Monte-Carlo, ladder, sensitivity.   Run from repo root:  python3 invention/rev_g.py   (needs invention/out/dash_alt.json from dash_alt.py)
Everything not computed from the repo chain is tagged ASSUMED and carries a distribution; sources in invention/REPORT.md.
MTOW = 27.522 (F.2 bill, incl. C01 0.65 kg contingency) + G (growth draw) + spiral x dry-mass deltas + fuel delta (+ bladder/tank scaling)."""
import os, sys, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "invention", "out")
rng = np.random.default_rng(20261222); N = 40000
tri = lambda a, m, b, n=N: rng.triangular(a, m, b, n)
BILL = 27.522; FUEL_F2 = 5.20
# ---- growth of the F.2 bill (project MC: P50 27.8, P80 28.4 => +0.28 / +0.88 over nominal 27.52)  [calibrated triangular]
G = tri(-0.35, 0.15, 1.5)
# ---- spiral on dry-mass deltas: mission perturbation gave d(burn)/d(m_dry) = 0.053 kg/kg (invention/out/spiral.json) + structure/gear scaling 0.02 => 1.05-1.10 (project used 1.12)
SP = tri(1.04, 1.07, 1.12)
# ---- fuel model (kg).  Baseline need 5.0-5.4 incl. reserve (six-DOF F.1, PR #80 handoff); tank F.2 = 5.2
need0 = rng.uniform(5.0, 5.4, N)
t_ret = rng.uniform(170, 230, N); t_on = rng.uniform(40, 90, N); mf_idle = rng.uniform(5.8, 7.3, N)*1e-3      # s, s, kg/s (550 mL/min x 0.8 kg/L = 7.3 g/s at SL; ASSUMED lower at altitude)
save_shut = np.clip(t_ret-t_on, 0, None)*mf_idle                       # kg, engine off from decel end to relight, idle for the last t_on
save_ground = rng.uniform(0.15, 0.39, N)                              # 90 s -> ~40 s ground idle (ground power + start at hold short): 50 s x 7.8 g/s max
save_reserve = 0.22                                                   # 0.10 + 60 s idle -> 0.10 + 30 s idle
alt_pen = rng.uniform(0.05, 0.30, N)                                  # 8 km vs 4 km: mission model +0.14 (8 km) + six-DOF climb adder (ASSUMED)
load_margin = 0.10
tank_by = {}
tank_by["alt"] = need0 + alt_pen + load_margin                          # step 1: altitude only (no other fuel change)
tank_by["ground"] = tank_by["alt"] - save_ground - save_reserve
tank_by["shut"] = tank_by["ground"] - save_shut
def fuel_delta(key): return tank_by[key] - FUEL_F2
# bladder, collector and bulkhead scale with volume (F01+F02+F06 = 0.651 kg at 5.2 kg fuel), derived
def tank_hw(tank): return 0.651*(tank/FUEL_F2 - 1)
# ---- mass levers: (id, group, text, tri(min,mode,max) kg [negative = saving], p_success, rule/risk tag)
L = [
 ("bat",  "systems",  "Ground power until line-up: avionics packs sized for 8 min flight, not 25 min (avionics_f: 36.3 Wh/pack at 25 min)", (-0.33, -0.20, -0.10), 0.55),
 ("paint","structure","Paint-free / in-mould gloss finish (S32 0.25 kg incl. paint ~3.4 m2 x 60-80 g/m2)",                          (-0.18, -0.12, -0.06), 0.60),
 ("thin", "structure","Thin-ply (30-60 gsm) skins: wing skin 0.55 -> 0.40 mm, fuselage shell ~10 % lighter",                        (-0.35, -0.22, -0.10), 0.45),
 ("hatch","structure","Consolidate three hatches to belly + one side (closure study)",                                                (-0.17, -0.17, -0.10), 0.50),
 ("lat",  "structure","Topology-optimised printed fittings / lattice (J-rows 0.27, gear ring 0.24, canard bulkhead 0.06)",           (-0.15, -0.10, -0.04), 0.50),
 ("estr", "structure","Engine casing as primary structure: delete mount rings/tabs (T02+T03 0.20 kg) in favour of two clamps",         (-0.20, -0.12, -0.04), 0.30),
 ("cont", "policy",   "Weigh-as-built: release contingency C01 (0.65 kg) as rows are weighed (closure study 0.30, 60 %)",             (-0.45, -0.30, -0.15), 0.60),
 ("er150","gear",     "ER-150 retracts instead of ER-200 (closure study; rating to be confirmed)",                                    (-0.34, -0.34, -0.20), 0.35),
 ("brk",  "gear",     "No wheel brakes (G04 0.17 kg) less a second chute for redundancy (+0.09 kg): chute-only stop",                    (-0.15, -0.08, -0.02), 0.40),
 ("dfin", "structure","Delete down tip fins (S37+S38 0.146 kg; Rev F: skid concept only)",                                            (-0.15, -0.15, -0.08), 0.40),
 ("elen", "propulsion","Engine length / tail-pipe trim per vendor drawing (closure study)",                                            (-0.10, -0.10, -0.04), 0.50),
]
lev = {}
for i, g, t, (a, m, b), p in L:
    lev[i] = np.where(rng.random(N) < p, tri(a, m, b), 0.0)
def mtow(keys, fuel_key=None):
    dry = sum((lev[k] for k in keys), np.zeros(N))
    f = fuel_delta(fuel_key) if fuel_key else np.zeros(N)
    hw = tank_hw(tank_by[fuel_key]) if fuel_key else 0.0
    return BILL + G + SP*(dry + hw) + f
ladder_steps = [
 ("F.2 baseline (growth draw only)",                       [], None),
 ("+ 8 km dash (extra climb fuel, no other change)",                       [], "alt"),
 ("+ ground idle 90->40 s, reserve 30 s idle, smaller tank", [], "ground"),
 ("+ engine off in the glide (relight at ~1 km)",            [], "shut"),
 ("+ ground-power battery sizing",                           ["bat"], "shut"),
 ("+ paint-free, thin-ply, hatches, lattice, engine-as-structure", ["bat","paint","thin","hatch","lat","estr"], "shut"),
 ("+ weigh-as-built contingency release",                    ["bat","paint","thin","hatch","lat","estr","cont"], "shut"),
 ("+ gear: ER-150, no brakes",                               ["bat","paint","thin","hatch","lat","estr","cont","er150","brk"], "shut"),
 ("+ delete down fins, engine length (all levers)",          [k for k, *_ in L], "shut"),
]
res = dict(ladder=[], levers=[], fuel={})
for name, keys, fk in ladder_steps:
    m = mtow(keys, fk); res["ladder"].append(dict(step=name, mean=float(m.mean()), p10=float(np.percentile(m,10)), p50=float(np.percentile(m,50)), p80=float(np.percentile(m,80)), p90=float(np.percentile(m,90)),
        P25=float((m <= 25.0).mean()), P26=float((m <= 26.0).mean()), P275=float((m <= 27.5).mean())))
    print(f"{name:70s} P50 {np.percentile(m,50):6.2f}  P80 {np.percentile(m,80):6.2f}  P(<=25.0) {(m<=25.0).mean():5.3f}  P(<=26) {(m<=26).mean():5.3f}")
allk = [k for k, *_ in L]; mG = mtow(allk, "shut")
# lever contribution (expected kg, spiral applied) and rank correlation with MTOW
for i, g, t, (a, m_, b), p in L:
    c = float((SP*lev[i]).mean()); rc = float(np.corrcoef(np.argsort(np.argsort(lev[i])), np.argsort(np.argsort(mG)))[0, 1])
    res["levers"].append(dict(id=i, group=g, text=t, tri=[a, m_, b], p=p, E_kg=c, rank_corr=rc))
for key in ("alt", "ground", "shut"):
    t = tank_by[key]; res["fuel"][key] = dict(mean=float(t.mean()), p10=float(np.percentile(t,10)), p90=float(np.percentile(t,90)))
res["fuel"]["save_shut"] = dict(mean=float(save_shut.mean()), p10=float(np.percentile(save_shut,10)), p90=float(np.percentile(save_shut,90)))
res["fuel"]["tank_hw_kg"] = float(tank_hw(tank_by["shut"]).mean())
# tornado on the fuel inputs: effect of each input on tank (corr)
fin = dict(need0=need0, alt_pen=alt_pen, save_ground=save_ground, save_shut=save_shut)
res["fuel"]["rank_corr_tank"] = {k: float(np.corrcoef(np.argsort(np.argsort(v)), np.argsort(np.argsort(tank_by["shut"])))[0, 1]) for k, v in fin.items()}
# what must be true for P(<=25.0 kg) = 50 %: required extra saving (kg) beyond all levers
res["need_for_P50_25"] = float(np.percentile(mG, 50) - 25.0)
res["need_for_P80_25"] = float(np.percentile(mG, 80) - 25.0)
res["mG_hist"] = np.histogram(mG, bins=np.arange(22, 31.01, 0.1))[0].tolist()
# sensitivity of the headline to the assumed lever success probabilities and to the fuel inputs
sens = {}
for sc in (0.6, 0.8, 1.0, 1.2):
    lv = {i: np.where(rng.random(N) < min(1.0, p*sc), tri(a, m_, b), 0.0) for i, g, t, (a, m_, b), p in L}
    mm = BILL + G + SP*(sum(lv.values()) + tank_hw(tank_by["shut"])) + fuel_delta("shut"); sens[f"p_scale_{sc}"] = dict(P50=float(np.percentile(mm,50)), P25=float((mm<=25).mean()))
for nm, dv in (("shutdown_saving_half", 0.5*save_shut.mean()), ("shutdown_saving_zero", save_shut.mean()), ("fuel_need_plus_0.5", -0.5)):
    mm = mG + (dv if nm != "fuel_need_plus_0.5" else -dv); sens[nm] = dict(P50=float(np.percentile(mm,50)), P25=float((mm<=25).mean()))
res["sens"] = sens
# stretch: all levers + sibling engine thread hypotheticals (engine group -x kg, no other change)
res["stretch"] = {f"engine_minus_{d}": dict(P50=float(np.percentile(mG - SP*d, 50)), P25=float(((mG - SP*d) <= 25.0).mean())) for d in (0.5, 1.0, 1.5, 2.0)}
base = mtow([], None); res["base"] = dict(mean=float(base.mean()), p50=float(np.percentile(base,50)), P25=float((base<=25).mean()))
np.save(os.path.join(OUT, "mtow_G.npy"), mG.astype(np.float32)); np.save(os.path.join(OUT, "mtow_base.npy"), base.astype(np.float32))
json.dump(res, open(os.path.join(OUT, "rev_g.json"), "w"), indent=1)
print(json.dumps(res["fuel"], indent=1)); print("need beyond all levers for P50<=25:", res["need_for_P50_25"], " P80:", res["need_for_P80_25"]); print(json.dumps(res["stretch"]))
for l in res["levers"]: print(f"{l['id']:7s} E {l['E_kg']:+.3f} kg  rc {l['rank_corr']:+.2f}")
