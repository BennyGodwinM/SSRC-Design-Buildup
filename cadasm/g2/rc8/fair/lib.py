import os
import numpy as np
from .. import brace as B
z = np.load("/tmp/fair_grid.npz"); G = {k: z[k] for k in ("sI", "sBW", "sH", "sU", "sO")}; G["org"] = z["org"]; G["h"] = float(z["h"])
P, le, PA, PB, kk, Th = B.P, B.le, B.PA, B.PB, B.kk, B.Th
def look(key, pts): return B.look(G, key, pts)
def rotfs(pts, f):
    v = pts-P; th = f*Th; return P+v*np.cos(th)+np.cross(kk, v)*np.sin(th)+np.outer(v@kk, kk)*(1-np.cos(th))
BRACE = os.environ.get('FAIR_BRACE', '1') == '1'
FS = np.r_[np.linspace(0, 0.8, 9), 0.85, 0.9, 0.95, 1.0]
def pts_ok(pts, cl=1.0, detail=False):
    """per-point boolean: stowed inside union by cl & clear of hardware; clear of hardware at all poses; clear of body/wing for f<=0.8 (mid-stroke)"""
    ok = np.ones(len(pts), bool); why = {}
    p1 = rotfs(pts, 1.0); well = ((p1[:, 0]-2085.0)**2+(p1[:, 1]-115.0)**2) <= (28.0-cl)**2
    a = ((look("sI", p1) <= -cl) & (look("sBW", p1) >= cl)) | well; b = look("sH", p1) >= cl; ok &= a & b; why["stow_shell"] = ~a; why["stow_hw"] = ~b
    c = np.zeros(len(pts), bool); d = np.zeros(len(pts), bool)
    for f in FS[:-1]:
        pf = rotfs(pts, f); h = look("sH", pf) < cl; c |= h
        if f <= 0.8: d |= look("sBW", pf) < cl
    if BRACE: br = brace_margin(pts) < 0; ok &= ~br; why["brace"] = br
    ok &= ~c & ~d; why["stroke_hw"] = c; why["stroke_bw"] = d
    return (ok, why) if detail else ok

# ---- brace obstacle (leg frame): brace3 STEP surface samples at f 0/0.5/1 (need >= cl) + centre-line samples at the other poses (tube r 4, need >= cl+4)
import os, json, cadquery as cq, trimesh
from scipy.spatial import cKDTree
_BR = None
def brace_trees():
    global _BR
    if _BR is None:
        from ..lock import brace3 as B3
        d = os.path.join(os.path.dirname(__file__), "..", "..", "out", "oml3d", "gear_rc8", "brace3"); surf = []; cl = []
        for pose, f in (("extended", 0.0), ("mid", 0.5), ("stowed", 1.0)):
            for pn in ("BRC-101", "BRC-102", "BRC-201A", "BRC-201E", "BRC-201N", "BRC-301", "BRC-302", "BRC-303", "BRC-304A", "BRC-304E", "BRC-304N", "BRC-401"):
                sh = cq.importers.importStep(os.path.join(d, f"{pn}_{pose}_R.step")).val(); v, t = sh.tessellate(0.1, 0.3)
                m = trimesh.Trimesh(np.array([[a.x, a.y, a.z] for a in v]), np.array(t)); surf.append(B.unrot(m.sample(max(400, int(m.area*2))), f))
        x = json.load(open(os.path.join(os.path.dirname(__file__), "..", "lock", "brace3_design.json")))["x"]; dz = B3.B.design(np.array(x)) if hasattr(B3, "B") else B.design(np.array(x))
        for f in np.linspace(0, 1, 11):
            if f in (0.0, 0.5, 1.0): continue
            r = B.brace_pts(dz, f, 1)
            if r is None: continue
            cl.append(B.unrot(np.vstack([r[0], r[1]]), f))
        _BR = (cKDTree(np.vstack(surf)), cKDTree(np.vstack(cl)))
    return _BR
def brace_margin(pts_leg):
    """min over the two clouds of (distance - required): surface cloud needs 1.0, centre-line cloud needs 5.0 (r 4 + 1); negative = violation"""
    ts, tc = brace_trees(); ds, _ = ts.query(pts_leg); dc, _ = tc.query(pts_leg); return np.minimum(ds-1.0, dc-5.0)
