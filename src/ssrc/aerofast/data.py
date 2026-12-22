"""Calibration/validation data sets used by the fast aero model (all from CFD already in the repo + the new lift runs in analysis/aerofast/)."""
import json, os, copy, subprocess, numpy as np
from ..design import Design, ROOT, load
from ..aero import Aero
from ..layout_trade import Layout, SPEC
from ..reve import load_E

PINF = 70108.52557600716; Q11 = 0.5*1.4*PINF*1.1**2
def jl(p): return json.load(open(os.path.join(ROOT, p)))

def git_params(commit):
    return json.loads(subprocess.check_output(["git", "show", f"{commit}:params/ssrc1.json"], cwd=ROOT).decode())

REVE_CFD_COMMIT = "01fb326"      # Rev E geometry the alpha=3 CFD runs were made on (canard 0.035 m2); params/ssrc1_revE.json has moved on since (Rev E.1-E.3)
def reve_cfd_params():
    return json.loads(subprocess.check_output(["git", "show", f"{REVE_CFD_COMMIT}:params/ssrc1_revE.json"], cwd=ROOT).decode())

REV_COMMITS = {"A": "3fe3611", "B": "810009b", "C": "fae6fb3", "D": "a9d78cb"}

def drag3d_configs():
    """The six full-aircraft 3-D Euler runs (M1.1, 3 km): name -> (Design, canard dict or None)."""
    c = {}
    for nm, rev in (("revB_L3", "B"), ("revC_L3", "C"), ("revD_L3", "D")): c[nm] = (Design(git_params(REV_COMMITS[rev])), None)
    base = git_params(REV_COMMITS["D"])
    for nm, key in (("tradeC", "C"), ("tradeD", "D")):
        s = [x for x in SPEC if x["key"] == key][0]; L = Layout(base, s); c[nm] = (L.d, s.get("canard"))
    P = reve_cfd_params(); c["revE_L3"] = (Design(P), P["layout"]["canard"])
    return c

def drag3d_rows():
    return {r["name"]: r for r in jl("analysis/cfd3d_runs.json")}

def axi_variants():
    """17 axisymmetric open-inlet body variants (Rev C base + overrides), with geometry rebuilt and checked against the recorded volume."""
    db = jl("analysis/aft_study.json"); P0 = git_params(REV_COMMITS["C"]); out = []
    for k, v in db.items():
        P = copy.deepcopy(P0); o = v["over"] or {}
        if "nose_r" in o: P["fuselage"]["nose_r"] = o["nose_r"]
        for kk in ("aft_taper_frac", "tail_gap", "model", "wall_extra_m", "aft_shape_n"):
            if kk in o: P["engine"][kk] = o[kk]
        if "length" in o: P["fuselage"]["length"] = o["length"]
        d = Design(P)
        if abs(d.fus_volume()-v["Vfus"]) > 2e-5: continue          # variants added later on another base (Rev E.x) cannot be rebuilt from the Rev C base: skipped
        out.append((k, v, d))
    return out

def lift_rows():
    p = os.path.join(ROOT, "analysis", "aerofast", "cfd_lift.json"); new = json.load(open(p)) if os.path.exists(p) else []
    old = jl("analysis/revE_cfd_alpha.json")
    for r in old: r.setdefault("M", 1.1)
    return [r for r in old+new if "alpha" in r and r["alpha"] is not None]


def sweep_groups(M=1.1, a_hi=4.0, a_lo=-2.0):
    """Converged-ish 3-D Euler groups from the CFD thread's Rev E sweep (analysis/aerofast/cfd_sweep_runs.jsonl, copied from branch claude/project-thread-numoco, PR #34; same x_cg 2.0066 m).
    Slopes come from the alpha = -2 and +4 deg runs (t = 36 ms), which removes the numerical alpha = 0 offset (L0 about -500 N, M0 about +1300 N m). My own 20 ms single-point runs are NOT used:
    their alpha = +3 results still change with run time (alpha = 3 at 30 ms gives 817 N, alpha = 4 at 36 ms gives 2506 N in the sweep)."""
    R = {r["alpha"]: r for r in map(json.loads, open(os.path.join(ROOT, "analysis", "aerofast", "cfd_sweep_runs.jsonl"))) if r["beta"] == 0 and abs(r["M"]-M) < 1e-6 and r["alpha"] in (a_hi, a_lo)}
    a, b = R[a_hi], R[a_lo]; q = a["q"]; da = np.radians(a_hi-a_lo); out = {}
    for k in ("body", "canard", "wing", "fin", "total"):
        fa, fb = (a["F"][2], b["F"][2]) if k == "total" else (a["comp"][k]["F"][2], b["comp"][k]["F"][2]); ma, mb = (a["M0"][1], b["M0"][1]) if k == "total" else (a["comp"][k]["M0"][1], b["comp"][k]["M0"][1])
        out[k] = dict(CLa=(fa-fb)/(q*0.25*da), xcp=-(ma-mb)/(fa-fb) if abs(fa-fb) > 1 else None)
    out["alphas"] = (a_lo, a_hi); out["t_last"] = a["t_last"]
    cj = os.path.join(ROOT, "analysis", "aerofast", "converged_m110.json")
    if abs(M-1.1) < 1e-6 and (a_lo, a_hi) == (-2.0, 4.0) and os.path.exists(cj):
        # Late-time (56 ms) totals replace the 36 ms totals. Component split is not in the histories, so canard/fin and the
        # body/wing centres of pressure are held and the body and wing slopes are re-solved to match total CLa and NP.
        c = json.load(open(cj)); ct, nt = c["CLa"], c["NP"]
        Cc, Cf = out["canard"]["CLa"], out["fin"]["CLa"]; xc, xf = out["canard"]["xcp"], out["fin"]["xcp"] or 2.9
        xb, xw = out["body"]["xcp"], out["wing"]["xcp"]
        rest = ct-Cc-Cf; mom = ct*nt-Cc*xc-Cf*xf
        Wg = (mom-xb*rest)/(xw-xb); Bd = rest-Wg
        out["body"]["CLa"], out["wing"]["CLa"] = Bd, Wg
        out["total"] = dict(CLa=ct, xcp=nt); out["t_last"] = c["t"]; out["converged_override"] = True
    return out
