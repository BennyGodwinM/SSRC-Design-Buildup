"""rc8 strut MG-106 (and leg tube MG-101) swing check through the full retract stroke, after the 12.5 mm offset / -38 deg re-aim (units mm).
The strut is modelled as a rigid tube that turns with the leg about the skew axis (f = 0 extended ... 1 stowed). For each f: overlap volume with shell (slot cut), pedestal, housing, saddle, body, wing, and min distance.
usage: python3 -m cadasm.g2.rc8.strutkin -> out/oml3d/gear_rc8/flush/strutkin.json"""
import os, json, numpy as np, trimesh, manifold3d as m3, cadquery as cq
from . import shell as S
from .meshutil import *
def mesh_of(pn, stowed_side=None):
    sh = cq.importers.importStep(os.path.join(S.OUT, "mech", pn+".step")).val(); v, t = sh.tessellate(0.05, 0.2)
    m = trimesh.Trimesh(np.array([[a.x, a.y, a.z] for a in v]), np.array(t), process=True)
    if m.volume < 0: m.invert()
    return m
def rot_about(m, f):
    T = trimesh.transformations.rotation_matrix(f*S.Th, S.kk, S.P); m2 = m.copy(); m2.apply_transform(T); return m2
def main():
    R = S.run("R", with_ribs=False); shell = R["main"]; body = R["body"]; wing = R["wing"]
    fixed = {k: to_man(mesh_of(k)) for k in ("MG-105", "MG-110", "MG-118", "MG-119")}
    import cadasm.g2.rc8.pose as P2
    fixed = {}
    for k in ("MG-105", "MG-110", "MG-118", "MG-119"):
        m = P2.stow(cq.importers.importStep(os.path.join(S.OUT, "mech", k+".step")).val(), k, "R"); v, t = m.tessellate(0.05, 0.2)
        tm = trimesh.Trimesh(np.array([[a.x, a.y, a.z] for a in v]), np.array(t), process=True)
        if tm.volume < 0: tm.invert()
        fixed[k] = to_man(tm)
    res = {"f": [], "note": "strut and tube rotated rigidly with the leg; overlap volumes in mm3 (0 = clear)"}
    for pn in ("MG-106", "MG-101"):
        m0 = mesh_of(pn); rows = []
        for f in np.linspace(0, 1, 11):
            mf = to_man(rot_about(m0, f)); row = {"f": round(float(f), 2), "vol": mf.volume(), "shell": (mf ^ shell).volume(), "body": (mf ^ body).volume(), "wing": (mf ^ wing).volume()}
            for k, v in fixed.items(): row[k] = (mf ^ v).volume()
            rows.append(row)
        res[pn] = rows; print(pn); [print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}) for r in rows]
    # slot needed: sweep of the strut about the skew axis versus the modelled slot sweep (radius 10 around the leg)
    json.dump(res, open(os.path.join(S.OUT, "flush", "strutkin.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main()

def slot_extra(nf=20, grow=1.0):
    """extra slot needed for the strut: volume of the shell (main) hit by the strut swept over the stroke + grow mm, per side; also the width of the swept strut envelope about the leg axis"""
    R = S.run("R", with_ribs=False); shell = R["main"]; m0 = mesh_of("MG-106"); hulls = []
    for i in range(nf):
        a = rot_about(m0, i/nf); b = rot_about(m0, (i+1)/nf); hulls.append(to_man(trimesh.Trimesh(np.vstack([a.vertices, b.vertices])).convex_hull))
    sw = m3.Manifold.batch_boolean(hulls, m3.OpType.Add); swg = sw.minkowski_sum(sphere(grow, 8))
    hit = (shell ^ sw).volume(); hitg = (shell ^ swg).volume(); area = hitg/S.T_SH
    out = dict(shell_vol_hit_mm3=hit, shell_vol_hit_grow_mm3=hitg, extra_slot_area_mm2=area, mass_kg_side=area*1e-6*S.AREAL)
    print(out); return out
if __name__ == "__main__" and os.environ.get("SLOT"): pass
