"""Exact (manifold) check of a brace design from brace.search: tubes r4, joint bosses r5, vs shell inner volume, fixed hardware, body, wing, leg-attached hardware (swung), over the stroke. mm, mm3.
usage: python3 -m cadasm.g2.rc8.brace_verify design.json"""
import os, sys, json, numpy as np, trimesh, manifold3d as m3
from .. import shell as S, brace as B
from ..meshutil import *
from ..strutkin import mesh_of, rot_about
def cyl(a, b, r): return S.cyl_between(np.asarray(a, float), np.asarray(b, float), r)
def solids(dz, f, sgn):
    p1, p2, E, N, D = B.brace_pts(dz, f, sgn, n=10.0); A = dz["A"]
    t1 = cyl(A, E, B.RT); t2 = cyl(E, N, B.RT)
    bosses = [cyl(a-np.array([0, 0, 0]), a, 1) for a in []]
    def boss(c, axis, L=12.0, r=7.0):
        axis = axis/np.linalg.norm(axis); return cyl(c-axis*L/2, c+axis*L/2, r)
    d1 = (E-A); d2 = (N-E); ax = np.cross(d1, d2)
    if np.linalg.norm(ax) < 1e-6: ax = np.cross(d1, [0, 0, 1.0])
    hub = boss(E, ax); ea = boss(A, ax); na = boss(N, ax)
    return dict(link1=t1, link2=t2, hinge=hub, anchor=ea, collar=na), (A, E, N, ax/np.linalg.norm(ax), D)
def main(fn):
    dz = B.design(np.array(json.load(open(fn))["x"])); R = S.run("R", with_ribs=False); body, wing, I = R["body"], R["wing"], R["I"]
    Hs = S.hw_meshes("R"); fixed = m3.Manifold.batch_boolean([to_man(Hs[k]) for k in ("MG-105", "MG-110", "MG-118", "MG-119")]+[body, wing], m3.OpType.Add)
    legk = ("MG-101", "MG-102", "MG-103", "MG-104", "MG-107", "MG-111", "MG-113", "MG-116"); lm = {k: mesh_of(k) for k in legk}
    out = []; g = 1.0; s1 = sphere(g, 8)
    for f in (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 1.0):
        sgn = -1 if f == 0 else 1; sol, (A, E, N, ax, D) = solids(dz, f, sgn); tot = m3.Manifold.batch_boolean(list(sol.values()), m3.OpType.Add)
        gr = tot.minkowski_sum(s1)
        if f == 1.0:    # use the true stowed hardware pose (knuckle fold applied)
            legm = m3.Manifold.batch_boolean([to_man(Hs[k]) for k in legk], m3.OpType.Add)
        else: legm = m3.Manifold.batch_boolean([to_man(rot_about(lm[k], f)) for k in legk], m3.OpType.Add)
        # remove the collar zone from the leg test: brace sphere around N 14 mm is the clevis
        cz = m3.Manifold.sphere(14.0, 16).translate(tuple(N)); cza = m3.Manifold.sphere(14.0, 16).translate(tuple(A))
        hitF = ((gr-cza) ^ fixed).volume(); hitL = ((gr-cz) ^ legm).volume(); hitF0 = ((tot-cza) ^ fixed).volume(); hitL0 = ((tot-cz) ^ legm).volume()
        row = dict(f=f, D=round(float(D), 1), E=np.round(E, 1).tolist(), N=np.round(N, 1).tolist(), touch_fixed=round(hitF0, 2), touch_leg=round(hitL0, 2), within1mm_fixed=round(hitF, 2), within1mm_leg=round(hitL, 2))
        if f >= 0.9: row["outside_shell_mm3"] = round((tot-I).volume(), 2); row["outside_shell_1mm_mm3"] = round((gr-I).volume(), 2)
        out.append(row); print(row, flush=True)
    json.dump(dict(design=dict(A=dz["A"].tolist(), psi=float(dz["psi"]), q=dz["q"].tolist(), L1=dz["L1"], L2=dz["L2"], D0=dz["D0"]), rows=out), open(fn.replace(".json", "_verify.json"), "w"), indent=1)
if __name__ == "__main__": main(os.environ["BRACE_JSON"])
