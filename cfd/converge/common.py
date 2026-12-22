"""Shared helpers for the Rev E.6 CFD convergence study (cfd/converge). Reuses the PR #34 sweep driver (cfd/revE_sweep/sweep.py).
One command for a new geometry: python3 run.py --params <params.json> --tag <tag> all   (see run.py)"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SW = os.path.join(ROOT, "cfd", "revE_sweep")
sys.path.insert(0, SW); sys.path.insert(0, os.path.join(ROOT, "src"))
import sweep as S                                    # noqa: E402
import geom                                          # noqa: E402
S.DB = os.path.join(HERE, "results", "runs.jsonl")   # our own database; the PR #34 database is left untouched
os.makedirs(os.path.dirname(S.DB), exist_ok=True)
# mesh family: constant surface/region levels, base cell dx0 scaled by r = 1.4 per step (surface cell = dx0/8)
DX0 = {"coarse": 0.14, "medium": 0.10, "fine": 0.0714}
TIPFIN_WING_LE_REF = None   # wing LE at which params/tipfins.json was laid out (fins move with the wing by the difference)


def tip_dx(params_path):
    """Tip fins follow the wing: shift = current wing LE - wing LE of the layout in params/tipfins.json (Rev E.5: frac 0.6938 x L 2.8 m = 1.9426 m)."""
    from ssrc.design import Design
    return float(Design(json.load(open(params_path))).wing["x_le"] - 0.6938000638530819 * 2.8)


def build_geometry(params_path, tag, **kw):
    stl = os.path.join(ROOT, "cad", "revE", f"cfd_cv_{tag}.stl")
    geom.build(out=stl, params=params_path, tipfins=True, tipvar="b_aft60", tipfin_tc=0.030, tip_dx=tip_dx(params_path), **kw)
    return stl
