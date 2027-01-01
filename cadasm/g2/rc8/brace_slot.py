"""Slot envelope for the folding brace: shell (main, with the current 20 mm-radius leg slot already cut) hit by the brace swept over f = 0..1 (hulls per step) grown 1 mm. Also fold angle and masses.
usage: BRACE_JSON=cadasm/g2/rc8/brace_design.json SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.brace_slot"""
import os, json, numpy as np, trimesh, manifold3d as m3
from . import shell as S, brace as B
from .meshutil import *
from .brace_verify import solids
def main():
    dz = B.design(np.array(json.load(open(os.environ["BRACE_JSON"]))["x"])); R = S.run("R", with_ribs=False); shell = R["main"]; I = R["I"]
    nf = 40; hulls = []; prev = None
    for i in range(nf+1):
        f = i/nf; sgn = -1 if f == 0 else 1; sol, _ = solids(dz, f, sgn); cur = {k: v for k, v in sol.items() if k in ("link1", "link2", "hinge")}
        if prev is not None:
            for k in cur: hulls.append(m3.Manifold.batch_hull([prev[k], cur[k]]))
        prev = cur
    sw = m3.Manifold.batch_boolean(hulls, m3.OpType.Add); swg = sw.minkowski_sum(sphere(1.0, 8)); hit = shell ^ swg
    res = dict(shell_hit_mm3=hit.volume(), slot_extra_area_mm2=hit.volume()/S.T_SH, slot_extra_area_cm2_per_side=hit.volume()/S.T_SH/100, mass_kg_side=hit.volume()/S.T_SH*1e-6*S.AREAL)
    bb = from_man(hit).bounds; res["hit_bbox_mm"] = np.round(bb, 1).tolist()
    # fold angle and lengths
    A = dz["A"]; out = []
    for f in (0, 1.0):
        sgn = -1 if f == 0 else 1; p1, p2, E, N, D = B.brace_pts(dz, f, sgn); u = (A-E)/np.linalg.norm(A-E); v = (N-E)/np.linalg.norm(N-E); out.append(dict(f=f, D=float(D), elbow_interior_angle_deg=float(np.degrees(np.arccos(u@v)))))
    res["links"] = dict(L1=dz["L1"], L2=dz["L2"], D0=dz["D0"]); res["fold"] = out
    tube = np.pi/4*(8**2-6**2)*2.81e-6; res["tube_kg"] = tube*(dz["L1"]+dz["L2"])
    print(json.dumps(res, indent=1)); json.dump(res, open(os.environ["BRACE_JSON"].replace(".json", "_slot.json"), "w"), indent=1)
if __name__ == "__main__": main()
