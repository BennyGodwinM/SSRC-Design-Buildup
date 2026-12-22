"""Gain schedule construction and verification.
Nodes: worst-case-CG design per Mach (15 % fuel subsonic -> landing/pattern; 30 % fuel for M >= 0.9: operational rule 'no supersonic flight below 30 % fuel'), gains scaled by q_node/q in flight.
verify(): linear margins of the scheduled loops at every envelope point, over fuel states, on a dense Mach grid (with interpolated gains), and for uncertainty families."""
import json, os, numpy as np
from multiprocessing import Pool
from .plant import build, envelope
from . import pitch as PI, lat as LT, loops as L
from ..design import ROOT

# (name, M, h, fuel fraction) design nodes for the pitch schedule
NODES = [("n0.25", 0.25, 0.0, 0.15), ("n0.4", 0.40, 1500.0, 0.15), ("n0.6", 0.60, 3000.0, 0.15), ("n0.8", 0.80, 3000.0, 0.15), ("n0.9", 0.90, 3000.0, 0.30), ("n0.95", 0.95, 3000.0, 0.30),
         ("n1.0", 1.00, 3000.0, 0.30), ("n1.05", 1.05, 3000.0, 0.30), ("n1.1", 1.10, 3000.0, 0.30), ("n1.2", 1.20, 3000.0, 0.30), ("n1.3", 1.30, 4000.0, 0.30)]
WA = 150.0
def node_plant(n): return build(n[0], n[1], n[2], 0.0, n[3])
def _job(n):
    p = node_plant(n); o = PI.design(p, wa=WA); return n[0], json.loads(json.dumps(o, default=_js)) if o else None
def design_pitch_nodes():
    with Pool(4) as pool: res = pool.map(_job, NODES)
    out = dict(res); json.dump(out, open(os.path.join(ROOT, "analysis", "sas", "pitch_nodes.json"), "w"), indent=1); return out

def table_from(pitch_nodes, lat_pts):
    """lat_pts: dict name->design from lat_design.json at wa=150 for the dash/landing/takeoff points; mapped to Mach nodes by nearest M"""
    M, q, pg, lg = [], [], [], []
    for n in NODES:
        p = node_plant(n); o = pitch_nodes[n[0]]
        # lateral gains: nearest envelope design by Mach among those feasible
        best = min(lat_pts.items(), key=lambda kv: abs(kv[1]["M"]-n[1])); M.append(n[1]); q.append(p.q); pg.append(o["g"]); lg.append(best[1]["g"])
    return dict(M=M, q=q, pitch=pg, lat=lg)
