"""Robust pitch SAS: ONE gain set per schedule node that meets GM/PM >= 6 dB/45 deg for BOTH ends of the static-margin family at that node
(lo = model SM at worst-case CG; hi = lo + 0.446 for M >= 1.05, the re-calibration of the 3-D CFD thread that puts the dash static margin near +36 % instead of -8 %).
The two CFD interpretations bracket the truth, so the control law must not depend on which one is right.  Also maps the aft-SM floor for the robust design."""
import json, os, numpy as np
from multiprocessing import Pool
from scipy.optimize import differential_evolution, minimize
from .plant import build, envelope
from . import pitch as PI, loops as L
from .run_design import _js
from ..design import ROOT

D_SM_CAL = 0.34          # dash SM -8.4 % (alpha=3 deg calibration, 60 % fuel) -> +36 % (converged M1.1 sweep, provisional, 3-D CFD thread 2026-12-18)
NODES = [("n0.25", 0.25, 0.0, 0.15, 1.00), ("n0.4", 0.40, 1500.0, 0.15, 1.00), ("n0.6", 0.60, 3000.0, 0.15, 1.00), ("n0.8", 0.80, 3000.0, 0.15, 1.00), ("n0.9", 0.90, 3000.0, 0.30, 1.00),
         ("n0.95", 0.95, 3000.0, 0.30, 1.00), ("n1.0", 1.00, 3000.0, 0.30, 1.00), ("n1.05", 1.05, 3000.0, 0.30, 1.00), ("n1.1", 1.10, 3000.0, 0.30, 1.00), ("n1.2", 1.20, 3000.0, 0.30, 1.00), ("n1.3", 1.30, 4000.0, 0.30, 1.00)]
def smooth(M): t = np.clip((M-0.9)/0.15, 0, 1); return t*t*(3-2*t)

D_LO, D_HI = -0.10, 0.15      # table width: SM may be 10 points lower / 15 points higher than the nominal plant at the node (model error + CG range)
def family(node, table="A", d_lo=D_LO, d_hi=D_HI):
    """Family for a robust gain set at a node (worst-case-CG plant).  Table A: nominal = model SM (pessimistic calibration, dash SM about +2..+11 %).
    Table B: nominal shifted by D_SM_CAL*smooth(M) (converged-CFD claim, dash SM about +36 %).  Both +-(d_lo, d_hi) around nominal."""
    n, M, h, fr_lo, fr_hi = node; p = build(n, M, h, 0.0, fr_lo); sh = D_SM_CAL*smooth(M) if table == "B" else 0.0
    return [p.perturbed(dSM=sh+d_lo), p.perturbed(dSM=sh+d_hi)]

def rcost(lg, fam, wa, spec, tau=PI.TAU_DELAY):
    js = [PI.cost(lg, p, wa, spec, tau) for p in fam]; return max(js)+0.2*float(np.mean(js))

def robust(fam, wa=150.0, spec=PI.SPEC, seed=3):
    p = fam[0]; kn0 = max(abs(p.Ma), 1.0)/max(abs(p.Md), 1.0)/max(p.nz_a, 1e-3)
    bounds = [(-3, 1.5), (np.log10(kn0)-2.5, np.log10(kn0)+2.5), (-3.5, 1.5)]
    f = lambda lg: rcost(lg, fam, wa, spec)
    r = differential_evolution(f, bounds, seed=seed, maxiter=22, popsize=10, tol=1e-6, polish=False, init="sobol")
    r2 = minimize(f, r.x, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-6, maxiter=120)); x = r2.x if r2.fun <= r.fun else r.x
    outs = [PI.cost(x, p, wa, spec, ret=True) for p in fam]
    ok = all(PI.feasible(o) for o in outs if o) and all(o is not None for o in outs)
    return dict(g=(10**x).tolist(), members=[dict(name=p.name, SM=p.SM, pole=p.p_unstable(), mg=(o or {}).get("mg"), zeta=(o or {}).get("zeta"), step=(o or {}).get("step")) for p, o in zip(fam, outs)], feasible=bool(ok), wa=wa)

def _fmt(m):
    if not m["mg"]: return None
    g = lambda x: round(x, 1) if np.isfinite(x) else 99.0
    return (g(m["mg"]["GM_dn_dB"]), g(m["mg"]["GM_up_dB"]), round(m["mg"]["PM_deg"]))

def job(a):
    kind = a[0]
    if kind == "node": _, i, wa, tb = a; return a, robust(family(NODES[i], tb), wa)
    if kind == "floor": _, sm, wa = a; n = NODES[8]; p = build(n[0], n[1], n[2], 0.0, n[3]); return a, robust([p.perturbed(dSM=sm-p.SM), p.perturbed(dSM=sm+0.25-p.SM)], wa)      # M1.1/3 km: lo forced to SM=sm, 25-point-wide family
    _, i, wa, tb = a; return a, robust(family(NODES[i], tb), wa)

if __name__ == "__main__":
    jobs = [("node", i, 150.0, tb) for tb in ("A", "B") for i in range(len(NODES)) if (tb == "A" or NODES[i][1] >= 0.9)]+[("floor", sm, wa) for sm in (-0.04, -0.08, -0.12, -0.16, -0.20) for wa in (150.0, 250.0)]+[("servo", i, wa, "A") for i in (6, 8) for wa in (60.0, 100.0, 250.0, 400.0)]
    out = dict(nodes={}, nodesB={}, floor={}, servo={}); d = os.path.join(ROOT, "analysis", "sas")
    with Pool(4) as pool:
        for a, o in pool.imap_unordered(job, jobs, chunksize=1):
            if a[0] == "node": out["nodesB" if a[3] == "B" else "nodes"][NODES[a[1]][0]] = o
            elif a[0] == "floor": out["floor"].setdefault(str(a[1]), {})[str(a[2])] = o
            else: out["servo"].setdefault(NODES[a[1]][0], {})[str(a[2])] = o
            print(a, o["feasible"], [(round(m["SM"], 3), _fmt(m)) for m in o["members"]], flush=True)
            json.dump(out, open(os.path.join(d, "robust_pitch.json"), "w"), indent=1, default=_js)
