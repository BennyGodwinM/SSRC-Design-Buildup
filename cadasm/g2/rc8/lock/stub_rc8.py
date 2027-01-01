"""Ti-6Al-4V root stub + lap joint for the rc8 leg tube (side-load PR 155 sec 7): stub 70 mm annealed Ti-6Al-4V from bar, 16 mm OD x 13 mm bore, integral fork (lug at the pivot), lap-joined to the 7075 tube at 70 mm from the pivot.
Same outer envelope (16 mm). Geometry (extended pose, mm; s along the leg axis from the pivot P, tube span s 10-275 in MG-101):
 MG-101S stub s 10-80 (70 mm) 16 OD x 13 bore; spigot s 80-105 OD 12.8 x ID 10.6 (25 mm lap, inside the 7075 bore 13, bond line 0.1 mm each side; rod MG-102 is 10 mm so the spigot ID passes it)
 MG-101T tube s 80-275, 16 x 1.5, bore 13 (lap socket = the tube bore over the spigot).
usage: SSRC_REV=G2E G3_DIR=gear_rc8 PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.stub_rc8 -> out/oml3d/gear_rc8/mech/MG-101S.step, MG-101T.step + stub.json"""
import os, json, numpy as np, cadquery as cq
from .. import shell as S
LUG_END = float(os.environ.get('STUB_LUG_END', 16.0))   # structure PR 149 sec 14.2: lugs run s 0-16 (merge with the ring s 10-16 = 6 mm), was 12
# OCC cannot build the concave 1.5 mm junction fillet on this geometry (tried ellipse junction edges: BRep_API not done); it is a drawing note (R1.5 machined) until a robust solid fillet is made. STUB_FILLET>0 tries it.
FILLET = float(os.environ.get('STUB_FILLET', 0.0))
def ring(ro, ri, s0, s1, le):
    V = lambda a: cq.Vector(*[float(t) for t in a]); L = s1-s0; o = cq.Solid.makeCylinder(ro, L, V(S.P+s0*le), V(le)); return o.cut(cq.Solid.makeCylinder(ri, L, V(S.P+s0*le), V(le)))
def fork(le):
    """two 3 mm hub lugs (faces at 6-9 mm from the mid plane, next to the 5 mm pedestal ears at 9-14) with R5 lug eyes around the 6 mm pin, running to s 12 into a 2 mm end web (r 8.0, inside the 16 OD: r 9.6 poked 0.47 mm through the shell inner surface) that closes the tube bore at s 10-12; pin bore 6.0 + 0.05 (MG-118 is 6 mm)."""
    V = lambda a: cq.Vector(*[float(t) for t in a]); a = S.kk/np.linalg.norm(S.kk); w = np.cross(a, le); w /= np.linalg.norm(w)
    WEB = os.environ.get("STUB_WEB", "0") == "1"      # end web dropped in the CAD-close-out 3 thread (lugs keep their s 10-12 overlap with the ring end); STUB_WEB=1 restores PR 159's 2 mm web
    web = cq.Solid.makeCylinder(8.0, 2.0, V(S.P+10.0*le), V(le)); parts = [web] if WEB else []
    for sg in (-1, 1):
        c0 = S.P+a*sg*7.5-a*1.5                                             # lug slab 3 mm thick along a
        eye = cq.Solid.makeCylinder(5.0, 3.0, V(c0), V(a))
        pts = [S.P+w*6.0*0+le*0.0+w*5.0, S.P+le*LUG_END+w*6.0, S.P+le*LUG_END-w*6.0, S.P-w*0.0+le*0.0-w*5.0]
        wire = cq.Wire.makePolygon([V(t+a*sg*7.5-a*1.5) for t in pts], close=True); body = cq.Solid.extrudeLinear(cq.Face.makeFromWires(wire), V(a*3.0))
        lug = eye.fuse(body).clean().cut(cq.Solid.makeCylinder(3.025, 3.0, V(c0), V(a))); parts.append(lug)
    r = parts[0]
    for q in parts[1:]: r = r.fuse(q)
    return r.clean()
def fillet_junction(sh, le):
    """1.5 mm fillet where the lug slabs meet the ring (structure PR 149 sec 14.2): edges in s 9-17.5 that lie on the lug/ring intersection; falls back to unfilleted (prints a warning) if OCC cannot"""
    if FILLET <= 0: return sh
    P = S.P; sel = []
    for e in sh.Edges():
        bb = e.BoundingBox(); c = np.array([e.Center().x, e.Center().y, e.Center().z]); s = (c-P)@le
        if 9.0 < s < LUG_END+0.5 and bb.DiagonalLength < 40:
            # intersection edges are not on the ring's OD r 8 cylinder alone nor on a lug face alone: test a point at the edge centre for distance from the leg axis
            a = c-P-((c-P)@le)*le; r = np.linalg.norm(a)
            if 7.0 < r < 10.5: sel.append(e)
    for n in (len(sel), 0):
        try:
            r = sh.fillet(FILLET, sel[:n] if n else []) if n else sh
            if r.isValid(): print('fillet edges', n, 'vol', r.Volume()-sh.Volume()); return r
        except Exception as ex: print('fillet try failed', n, ex)
    print('WARNING fillet not applied'); return sh
def main():
    le = (S.We-S.P)/np.linalg.norm(S.We-S.P); d = os.path.join(S.OUT, "mech")
    # v4 (structure PR 149 sec 11): stub 160 mm (s 10-170) + external Ti sleeve 17.6 OD x 14.8 ID s 170-195 (25 mm); 7075 tube end turned down to 14.6 OD (0.8 mm wall) over s 170-195, full 16 x 1.5 from s 195.
    # Joint at s 195, not 150: a 17.6 mm sleeve at s 125-150 leaves only 0.5-1.0 mm to the shell (33.9 mm3 inside the 1 mm zone); from s 170 it is clear (0.0 mm3 at 1.0 mm). Sleeve ends 14 mm before the collar clamp (N at s 209).
    SL0, SL1 = float(os.environ.get("STUB_SL0", 170.0)), float(os.environ.get("STUB_SL1", 195.0))
    stub = ring(8.0, 6.5, 10.0, SL0, le).fuse(ring(8.8, 7.4, SL0, SL1, le)).clean()
    if os.environ.get("STUB_FORK", "1") == "1": stub = fillet_junction(stub.fuse(fork(le)).clean(), le)     # integral fork (structure PR 149 sec 1.3a, 23 mm ear spacing): 3 mm hub lugs at +-7.5 mm from the mid plane, R5 around the pivot pin, 2 mm end web s 10-12
    tube = ring(8.0, 6.5, SL1, 275.0, le).fuse(ring(7.3, 6.5, SL0, SL1, le)).clean()
    cq.exporters.export(cq.Workplane("XY").add(stub), os.path.join(d, "MG-101S.step")); cq.exporters.export(cq.Workplane("XY").add(tube), os.path.join(d, "MG-101T.step"))
    old = cq.importers.importStep(os.path.join(d, "MG-101.step")).val().Volume()
    r = dict(stub_mm3=stub.Volume(), tube_mm3=tube.Volume(), old_tube_mm3=old, stub_kg=stub.Volume()*4.43e-6, tube_kg=tube.Volume()*2.81e-6, old_kg=old*2.81e-6)
    r["delta_kg_per_leg"] = r["stub_kg"]+r["tube_kg"]-r["old_kg"]; r["delta_kg_pair"] = 2*r["delta_kg_per_leg"]; json.dump(r, open(os.path.join(d, "stub.json"), "w"), indent=1); print(json.dumps(r, indent=1))
if __name__ == "__main__": main()
