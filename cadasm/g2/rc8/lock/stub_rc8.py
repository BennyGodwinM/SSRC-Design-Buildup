"""Ti-6Al-4V root stub + lap joint for the rc8 leg tube (side-load PR 155 sec 7): stub 70 mm annealed Ti-6Al-4V from bar, 16 mm OD x 13 mm bore, integral fork (lug at the pivot), lap-joined to the 7075 tube at 70 mm from the pivot.
Same outer envelope (16 mm). Geometry (extended pose, mm; s along the leg axis from the pivot P, tube span s 10-275 in MG-101):
 MG-101S stub s 10-80 (70 mm) 16 OD x 13 bore; spigot s 80-105 OD 12.8 x ID 10.6 (25 mm lap, inside the 7075 bore 13, bond line 0.1 mm each side; rod MG-102 is 10 mm so the spigot ID passes it)
 MG-101T tube s 80-275, 16 x 1.5, bore 13 (lap socket = the tube bore over the spigot).
usage: SSRC_REV=G2E G3_DIR=gear_rc8 PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.stub_rc8 -> out/oml3d/gear_rc8/mech/MG-101S.step, MG-101T.step + stub.json"""
import os, json, numpy as np, cadquery as cq
from .. import shell as S
def ring(ro, ri, s0, s1, le):
    V = lambda a: cq.Vector(*[float(t) for t in a]); L = s1-s0; o = cq.Solid.makeCylinder(ro, L, V(S.P+s0*le), V(le)); return o.cut(cq.Solid.makeCylinder(ri, L, V(S.P+s0*le), V(le)))
def main():
    le = (S.We-S.P)/np.linalg.norm(S.We-S.P); d = os.path.join(S.OUT, "mech")
    # v4 (structure PR 149 sec 11): stub 160 mm (s 10-170) + external Ti sleeve 17.6 OD x 14.8 ID s 170-195 (25 mm); 7075 tube end turned down to 14.6 OD (0.8 mm wall) over s 170-195, full 16 x 1.5 from s 195.
    # Joint at s 195, not 150: a 17.6 mm sleeve at s 125-150 leaves only 0.5-1.0 mm to the shell (33.9 mm3 inside the 1 mm zone); from s 170 it is clear (0.0 mm3 at 1.0 mm). Sleeve ends 14 mm before the collar clamp (N at s 209).
    SL0, SL1 = float(os.environ.get("STUB_SL0", 170.0)), float(os.environ.get("STUB_SL1", 195.0))
    stub = ring(8.0, 6.5, 10.0, SL0, le).fuse(ring(8.8, 7.4, SL0, SL1, le)).clean(); tube = ring(8.0, 6.5, SL1, 275.0, le).fuse(ring(7.3, 6.5, SL0, SL1, le)).clean()
    cq.exporters.export(cq.Workplane("XY").add(stub), os.path.join(d, "MG-101S.step")); cq.exporters.export(cq.Workplane("XY").add(tube), os.path.join(d, "MG-101T.step"))
    old = cq.importers.importStep(os.path.join(d, "MG-101.step")).val().Volume()
    r = dict(stub_mm3=stub.Volume(), tube_mm3=tube.Volume(), old_tube_mm3=old, stub_kg=stub.Volume()*4.43e-6, tube_kg=tube.Volume()*2.81e-6, old_kg=old*2.81e-6)
    r["delta_kg_per_leg"] = r["stub_kg"]+r["tube_kg"]-r["old_kg"]; r["delta_kg_pair"] = 2*r["delta_kg_per_leg"]; json.dump(r, open(os.path.join(d, "stub.json"), "w"), indent=1); print(json.dumps(r, indent=1))
if __name__ == "__main__": main()
