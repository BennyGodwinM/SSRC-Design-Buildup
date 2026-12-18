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

REV_COMMITS = {"A": "3fe3611", "B": "810009b", "C": "fae6fb3", "D": "a9d78cb"}

def drag3d_configs():
    """The six full-aircraft 3-D Euler runs (M1.1, 3 km): name -> (Design, canard dict or None)."""
    c = {}
    for nm, rev in (("revB_L3", "B"), ("revC_L3", "C"), ("revD_L3", "D")): c[nm] = (Design(git_params(REV_COMMITS[rev])), None)
    base = git_params(REV_COMMITS["D"])
    for nm, key in (("tradeC", "C"), ("tradeD", "D")):
        s = [x for x in SPEC if x["key"] == key][0]; L = Layout(base, s); c[nm] = (L.d, s.get("canard"))
    P = load_E(); c["revE_L3"] = (Design(P), P["layout"]["canard"])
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
        d = Design(P); assert abs(d.fus_volume()-v["Vfus"]) < 2e-5, k
        out.append((k, v, d))
    return out

def lift_rows():
    p = os.path.join(ROOT, "analysis", "aerofast", "cfd_lift.json"); new = json.load(open(p)) if os.path.exists(p) else []
    old = jl("analysis/revE_cfd_alpha.json")
    for r in old: r.setdefault("M", 1.1)
    return old+new
