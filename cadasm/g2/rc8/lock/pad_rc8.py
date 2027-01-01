"""rc8 brace anchor pad close-out (structure PR 149 sec 12.2): potted solid insert under the 100 x 42 mm pad in place of Rohacell, 8 mm feather, 2 extra plies on the open 10 mm side. Units mm.
Pad frame as brace3_export: origin = body point nearest A, x along the body axis, z = outward body normal; pad spans local x +-50, y -42..0 (A at y 0, the fairing edge side), z 0..1 (outside the body skin).
Insert: frustum, top face 100 x 42 at z -0.25 (under the 0.25 mm outer skin ply), bottom face 84 x 26 at z -1.25 (8 mm feather all round), 0.7 g/cc syntactic paste or CFRP plug; the fuselage core part is cut by it (assemble.py).
Plies: 2 x 0.125 mm CFRP on the pad top, local y -42..-32, x +-50.
usage: SSRC_REV=G2E G3_DIR=gear_rc8 PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.pad_rc8"""
import os, json, numpy as np, cadquery as cq, trimesh
from .. import shell as S
from ..meshutil import load_solid
from .brace3_export import V, OUTB
def main():
    dz = json.load(open("cadasm/g2/rc8/lock/brace3_design.json"))
    from .. import brace as B
    dz = B.design(np.array(dz["x"])); bt = load_solid("BODY_OML"); cp, d, tid = trimesh.proximity.closest_point(bt, dz["A"][None]); n = bt.face_normals[tid[0]]
    ex = np.array([1.0, 0, 0]); ex = ex-(ex@n)*n; ex /= np.linalg.norm(ex)
    plane = cq.Plane(origin=V(cp[0]), xDir=V(ex), normal=V(n))
    ins = cq.Workplane(plane).workplane(offset=-0.25).center(0, -21.0).rect(100.0, 42.0).workplane(offset=-1.0).rect(84.0, 26.0).loft(combine=True).val()
    plies = cq.Workplane(plane).workplane(offset=1.0).center(0, -37.0).rect(100.0, 10.0).extrude(0.25).val()
    cq.exporters.export(cq.Workplane("XY").add(ins), os.path.join(OUTB, "BRC-502_insert_R.step")); cq.exporters.export(cq.Workplane("XY").add(plies), os.path.join(OUTB, "BRC-503_plies_R.step"))
    r = dict(insert_mm3=ins.Volume(), insert_kg_07=ins.Volume()*0.7e-6, plies_mm3=plies.Volume(), plies_kg=plies.Volume()*1.55e-6, origin=cp[0].round(2).tolist(), normal=n.round(4).tolist(), ex=ex.round(4).tolist())
    r["pair_kg"] = 2*(r["insert_kg_07"]+r["plies_kg"]); json.dump(r, open(os.path.join(OUTB, "pad_insert.json"), "w"), indent=1); print(json.dumps(r, indent=1))
if __name__ == "__main__": main()
