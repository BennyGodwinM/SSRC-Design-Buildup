"""Export the rc8 folding brace as CAD parts (cadquery solids, mm) in extended (f 0), mid (0.5) and stowed (1.0) poses, RH side; LH = y-mirror.
Parts (per leg): BRC-101 link 1 (8x1 7075 tube), BRC-102 link 2, BRC-201 x3 RBC SM4 rod ends (A, E, N), BRC-301 fork on link 2 (elbow), BRC-302 anchor clevis, BRC-303 collar clevis, BRC-304 x3 4 mm pins,
BRC-401 bistable spring (flat leaf on link 2), BRC-402 unlock lanyard (0.8 mm Dyneema cord) + crank pin, BRC-501 anchor pad (CFRP 1 mm).
usage: SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.brace3_export -> out/oml3d/gear_rc8/brace3/"""
import os, json, numpy as np, cadquery as cq
from .. import shell as S, brace as B
from . import brace3 as C
OUTB = os.path.join(S.OUT, "brace3"); os.makedirs(OUTB, exist_ok=True)
V = lambda a: cq.Vector(*[float(t) for t in a])
def cylx(c, n, r, w): n = C.unit(n); return cq.Solid.makeCylinder(r, w, V(np.asarray(c)-n*w/2), V(n))
def tube(a, b, ro, ri):
    d = b-a; L = np.linalg.norm(d); n = d/L; o = cq.Solid.makeCylinder(ro, L, V(a), V(n)); i = cq.Solid.makeCylinder(ri, L, V(a), V(n)); return o.cut(i)
def fuse(*s):
    r = s[0]
    for t in s[1:]: r = r.fuse(t)
    return r.clean()
def parts(dz, f, ax):
    F = C.frames(dz, f, ax); A, E, N, x1, x2 = F["A"], F["E"], F["N"], F["x1"], F["x2"]; aE = F["aE"]; aA = F["aA"]; aN = F["aN"]
    nA = F["z1"]; nEh = C.perp(aE, x1); nN = C.perp(aN, x2); P = {}
    def rodend(c, sd, hn, pin):
        head = cylx(c, hn, C.HEAD_R, C.HEAD_W); ball = cylx(c, pin, C.BALL_R, C.BALL_W); neck = cq.Solid.makeCylinder(C.NECK_R, 30.0-0.0, V(c), V(sd))      # 30 mm centre to shank end incl. M4 thread 18 mm (thread part inside the link plug)
        return fuse(head, ball, neck).cut(cylx(c, pin, 2.0, 12.0))
    P["BRC-201A"] = rodend(A, x1, nA, aA); P["BRC-201E"] = rodend(E, -x1, nEh, aE); P["BRC-201N"] = rodend(N, -x2, nN, aN)
    P["BRC-101"] = tube(A+x1*C.NECK_L, E-x1*C.NECK_L, 4.0, 3.0); P["BRC-102"] = tube(E+x2*(C.EAR_R+2), N-x2*C.NECK_L, 4.0, 3.0)
    ears = []
    for s in (-1, 1):
        cen = E+aE*s*(C.SPAN/2+C.EAR_T/2); ears += [cylx(cen, aE, C.EAR_R, C.EAR_T), cq.Solid.makeCylinder(2.5, np.linalg.norm(x2*(C.EAR_R+2)), V(cen), V(x2))]
    bridge = cq.Solid.makeCylinder(4.0, 2.0, V(E+x2*(C.EAR_R+0.0)), V(x2))
    P["BRC-301"] = fuse(*ears, bridge)
    P["BRC-304E"] = cylx(E, aE, 2.0, C.SPAN+2*C.EAR_T); P["BRC-304A"] = cylx(A, aA, 2.0, C.SPAN+2*C.EAR_T); P["BRC-304N"] = cylx(N, aN, 2.0, C.SPAN+2*C.EAR_T)
    def clevis(c, pin, base_dir, BASE=6.0):
        e = [cylx(c+pin*s*(C.SPAN/2+C.EAR_T/2), pin, C.EAR_R, C.EAR_T) for s in (-1, 1)]; bl = cq.Solid.makeCylinder(C.EAR_R, BASE, V(c), V(base_dir)) ; return fuse(*e, bl)
    P["BRC-302"] = clevis(A, aA, C.unit(NEAR["A"]-A), float(np.linalg.norm(NEAR["A"]-A))-1.0); P["BRC-303"] = clevis(N, aN, C.unit(N-(S.P+S.kk*((N-S.P)@S.kk))))
    # bistable spring (leaf 10 x 3 x 0.4 on link 2 near the elbow) and unlock lanyard cord from the elbow toward the crank point
    u = C.unit(np.cross(x2, aE)); P["BRC-401"] = cq.Solid.makeBox(10, 3, 0.4).translate(V(E+x2*20+u*4.2-np.array([5, 1.5, 0.2]))) if False else cq.Solid.makeBox(10.0, 3.0, 0.4, V(E+x2*(C.EAR_R+6)+u*4.0-np.array([5.0, 1.5, 0.2])))
    return P, F
NEAR = {}
def main():
    import trimesh
    from ..meshutil import load_solid
    x = np.array(json.load(open(os.environ.get("BRACE_JSON", "cadasm/g2/rc8/lock/brace3_design.json")))["x"]); dz = B.design(x); ax = C.fit_axes(dz)
    bt = load_solid("BODY_OML"); cp, d, tid = trimesh.proximity.closest_point(bt, dz["A"][None]); NEAR["A"] = cp[0]; n = bt.face_normals[tid[0]]
    rows = []
    for nm, f in (("extended", 0.0), ("mid", 0.5), ("stowed", 1.0)):
        P, F = parts(dz, f, ax)
        cq.exporters.export(cq.Workplane("XY").add(cq.Compound.makeCompound(list(P.values()))), os.path.join(OUTB, "MG-106_brace3_%s_R.step" % nm))
        for k, s in P.items():
            cq.exporters.export(cq.Workplane("XY").add(s), os.path.join(OUTB, "%s_%s_R.step" % (k, nm))); rows.append((nm, k, s.Volume()))
    # anchor pad: 1 mm CFRP slab conforming approx., 100 (along x) x 42 (toward -b) mm, 15 mm feather not modelled; fits inside the fairing inner volume (see report)
    ex = np.array([1.0, 0, 0]); ex = ex-(ex@n)*n; ex /= np.linalg.norm(ex); ey = np.cross(n, ex)
    pad = cq.Workplane("XY").add(cq.Solid.makeBox(100.0, 42.0, 1.0).translate(V([-50, -42, 0]))).val()
    M = np.column_stack([ex, ey, n]); loc = cq.Location(cq.Plane(origin=V(cp[0]), xDir=V(ex), normal=V(n)))
    pad = pad.moved(loc); cq.exporters.export(cq.Workplane("XY").add(pad), os.path.join(OUTB, "BRC-501_anchor_pad_R.step"))
    json.dump([dict(pose=a, part=b, vol_mm3=c) for a, b, c in rows], open(os.path.join(OUTB, "brace3_parts.json"), "w"), indent=1); print(len(rows), "parts exported"); [print(r) for r in rows[-14:]]
if __name__ == "__main__": main()
