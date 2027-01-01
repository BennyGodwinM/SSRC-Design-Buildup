"""Mesh-level checks of the tail fairing: stowed clearance (fairing grown 1.0 mm vs shell/body/wing/hardware), slot growth (swept fairing vs exposed shell), per side. usage: python3 -m cadasm.g2.rc8.fair.verify [psi T0 slope s0 s1]"""
import os, sys, json, numpy as np, trimesh, manifold3d as m3
from .lib import *
from .build import wedge
from .. import shell as S
from ..meshutil import *
def rot_man(M, f):
    T = trimesh.transformations.rotation_matrix(f*Th, kk, P); return M.transform(T[:3, :])
def main():
    a = os.environ.get('FAIR_ARGS', '').split(); psid = float(a[0]) if a else 30.0; T0 = float(a[1]) if len(a) > 1 else 9.5; sl = float(a[2]) if len(a) > 2 else 0.095; s0 = float(a[3]) if len(a) > 3 else 38.0; s1 = float(a[4]) if len(a) > 4 else 248.0
    W, tube = wedge(np.radians(psid), T0, sl, s0, s1); tail = W-tube
    R = S.run("R", with_ribs=False); main_ = R["main"]; body, wing, I = R["body"], R["wing"], R["I"]
    out = {"psi": psid, "T0": T0, "slope": sl, "tail_cm3": tail.volume()/1000}
    fs = rot_man(tail, 1.0); fg = fs.minkowski_sum(sphere(1.0, 8)) if False else None
    Hs = S.hw_meshes("R"); fixed = None
    for k in ("MG-105", "MG-110", "MG-118", "MG-119"): fixed = to_man(Hs[k]) if fixed is None else fixed+to_man(Hs[k])
    # stowed grown fairing (tail only) vs solids
    fg = fs.minkowski_sum(sphere(1.0, 8))
    well = m3.Manifold.cylinder(200, 27.0, 27.0, 64).translate((2085.0, 115.0, -100.0))
    out["stow_hit_shell_mm3"] = (fg ^ main_).volume(); out["stow_hit_fixed_mm3"] = (fg ^ fixed).volume()
    out["stow_hit_bodywing_outside_well_mm3"] = ((fg ^ (body+wing))-well).volume()
    out["stow_outside_inner_mm3"] = (fs-I-well).volume()
    # slot growth: swept tail over the stroke vs the exposed shell (tube slot already cut in main)
    hulls = []; N = 24
    for i in range(N):
        A = tail; pa = from_man(rot_man(A, i/N)).vertices; pb = from_man(rot_man(A, (i+1)/N)).vertices
        # swept by convex hull per piece: use hulls of sub-slabs to keep it tight
        hulls.append((pa, pb))
    sweep = None; parts = []
    sl_ = np.linspace(s0, s1, 13)
    for i in range(N):
        for j in range(12):
            pts = []
            for f in (i/N, (i+1)/N):
                sub = wedge_slab(np.radians(psid), T0, sl, s0, s1, sl_[j], sl_[j+1]); pts.append(rot_pts(sub, f))
            parts.append(to_man(trimesh.convex.convex_hull(np.vstack(pts))))
    sweep = m3.Manifold.batch_boolean(parts, m3.OpType.Add)
    hit = (main_ ^ sweep).volume(); sg = sweep.minkowski_sum(sphere(1.0, 8)); hitg = (main_ ^ sg).volume()
    out["slot_extra_mm2"] = hit/S.T_SH; out["slot_extra_grow1_mm2"] = hitg/S.T_SH; out["shell_kg_side"] = hitg/S.T_SH*1e-6*S.AREAL
    print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(S.OUT, "fair", "verify.json"), "w"), indent=1)
import os
from .build import Tof
def wedge_slab(psi, T0, sl, s0, s1, sa, sb):
    m = np.cos(psi)*PA+np.sin(psi)*PB; n = np.cross(le, m); pts = []
    for s in (sa, sb):
        T = Tof(s, T0, sl, s0, s1, s0, s1); c = P+s*le
        for a in np.linspace(0, 2*np.pi, 16, endpoint=False): pts.append(c+8.0*(np.cos(a)*m+np.sin(a)*n))
        pts.append(c+T*m)
    return np.array(pts)
def rot_pts(pts, f):
    T = trimesh.transformations.rotation_matrix(f*Th, kk, P); return (np.c_[pts, np.ones(len(pts))]@T.T)[:, :3]
if __name__ == "__main__": main()
