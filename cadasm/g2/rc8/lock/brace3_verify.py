"""Exact (manifold) check of the brace3 design with rod-end/clevis solids vs shell inner volume, body, wing, fixed hardware, leg hardware (units mm, mm3).
usage: SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.brace3_verify [design.json]"""
import sys, json, numpy as np, manifold3d as m3
from .. import shell as S, brace as B
from ..meshutil import *
from ..strutkin import mesh_of, rot_about
from . import brace3 as C
def cyl(c, n, r, w):
    n = C.unit(n); return S.cyl_between(c-n*w/2, c+n*w/2, r)
def man_solids(dz, f, ax):
    F = C.frames(dz, f, ax); A, E, N, x1, x2 = F["A"], F["E"], F["N"], F["x1"], F["x2"]
    nA = F["z1"]; nEh = C.perp(F["aE"], x1); nN = C.perp(F["aN"], x2); aE = F["aE"]; out = {}
    def rodend(c, sd, hn, pin, nm):
        out[nm+"_head"] = cyl(c, hn, C.HEAD_R, C.HEAD_W); out[nm+"_ball"] = cyl(c, pin, C.BALL_R, C.BALL_W); out[nm+"_neck"] = S.cyl_between(c, c+sd*C.NECK_L, C.NECK_R)
    rodend(A, x1, nA, F["aA"], "A"); rodend(E, -x1, nEh, aE, "E1"); rodend(N, -x2, nN, F["aN"], "N")
    out["link1"] = S.cyl_between(A+x1*C.NECK_L, E-x1*C.NECK_L, C.TUBE_R); out["link2"] = S.cyl_between(E+x2*(C.EAR_R+2), N-x2*C.NECK_L, C.TUBE_R)
    for s in (-1, 1):
        cen = E+aE*s*(C.SPAN/2+C.EAR_T/2); out["ear%d" % s] = cyl(cen, aE, C.EAR_R, C.EAR_T)+S.cyl_between(cen, E+x2*(C.EAR_R+2)+aE*s*(C.SPAN/2+C.EAR_T/2), 2.5)
    out["pin_E"] = cyl(E, aE, 2.0, C.SPAN+2*C.EAR_T)
    return out, F
def main(fn="cadasm/g2/rc8/lock/brace3_design.json"):
    dz = B.design(np.array(json.load(open(fn))["x"])); ax = C.fit_axes(dz)
    R = S.run("R", with_ribs=False); body, wing, I = R["body"], R["wing"], R["I"]
    Hs = S.hw_meshes("R"); fixed = m3.Manifold.batch_boolean([to_man(Hs[k]) for k in ("MG-105", "MG-110", "MG-118", "MG-119")]+[body, wing], m3.OpType.Add)
    legk = ("MG-101", "MG-102", "MG-103", "MG-104", "MG-107", "MG-111", "MG-113", "MG-116"); lm = {k: mesh_of(k) for k in legk}
    outside = (m3.Manifold.cube((1000, 1000, 1000), True).translate((1900, 100, -100))-I)     # everything outside the shell inner volume
    rows = []
    for f in (0, 0.3, 0.6, 0.8, 0.9, 0.95, 1.0):
        sol, F = man_solids(dz, f, ax); row = dict(f=f, tilt_A=C.tilt(F["z1"], F["aA"]), tilt_E=C.tilt(C.perp(F["aE"], F["x1"]), F["aE"]), tilt_N=C.tilt(C.perp(F["aN"], F["x2"]), F["aN"]))
        legm = m3.Manifold.batch_boolean([to_man(Hs[k]) for k in legk], m3.OpType.Add) if f == 1.0 else m3.Manifold.batch_boolean([to_man(rot_about(lm[k], f)) for k in legk], m3.OpType.Add)
        cza = m3.Manifold.sphere(9.0, 16).translate(tuple(dz["A"])); czn = m3.Manifold.sphere(float(__import__("os").environ.get("NZ", "14")), 16).translate(tuple(F["N"]))
        for nm, m in sol.items():
            g1 = m.minkowski_sum(sphere(1.0, 8)) if f >= 0.9 else m
            row[nm] = dict(fix0=round(((m-cza) ^ fixed).volume(), 3), fix1=round(((g1-cza) ^ fixed).volume(), 3), leg0=round(((m-czn) ^ legm).volume(), 3), leg1=round(((g1-czn) ^ legm).volume(), 3))
            if f == 1.0: row[nm]["out0"] = round((m-cza-czn ^ outside).volume(), 3) if False else round(((m-cza) - I).volume(), 3); row[nm]["out1"] = round(((g1-cza) - I).volume(), 3)
        bad = {k: v for k, v in row.items() if isinstance(v, dict) and any(v[q] > 0.001 for q in v)}
        print(f, {k: v for k, v in row.items() if not isinstance(v, dict)}, "BAD" if bad else "clear", {k: v for k, v in bad.items()}, flush=True); rows.append(row)
    json.dump(rows, open(fn.replace(".json", "_verify.json"), "w"), indent=1)
if __name__ == "__main__": main(*sys.argv[1:])
