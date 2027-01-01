"""MG-112R tail fairing as a cadquery solid (ruled loft of tube-circle-plus-tangent-wedge sections), extended pose, RH, mm, the r 8 tube removed. -> out/oml3d/gear_rc8/fair/MG-112R.step
usage: FAIR_RAMP=22 FAIR_S1=190 python3 -m cadasm.g2.rc8.fair.step"""
import os, numpy as np, cadquery as cq
from .lib import *
from .build import Tof, OUT
def V(p): return cq.Vector(*[float(x) for x in p])
def wire(s, psi, T0, sl, s0, s1, r0=8.0):
    T = max(Tof(s, T0, sl, s0, s1, s0, s1), 8.4); m = np.cos(psi)*PA+np.sin(psi)*PB; nn = np.cross(le, m); c = P+s*le
    ut = r0*r0/T; vt = r0*np.sqrt(1-(r0/T)**2); pt = lambda u, v: c+u*m+v*nn
    e = [cq.Edge.makeLine(V(pt(T, 0)), V(pt(ut, vt))), cq.Edge.makeThreePointArc(V(pt(ut, vt)), V(pt(-r0, 0)), V(pt(ut, -vt))), cq.Edge.makeLine(V(pt(ut, -vt)), V(pt(T, 0)))]
    return cq.Wire.assembleEdges(e)
def main(psid=30.0, T0=9.5, sl=0.09, s0=38.0, s1=190.0, n=20):
    psi = np.radians(psid); ss = np.linspace(s0, s1-0.5, n+1); solid = None
    for a, b in zip(ss[:-1], ss[1:]):
        l = cq.Solid.makeLoft([wire(a, psi, T0, sl, s0, s1), wire(b, psi, T0, sl, s0, s1)], True); solid = l if solid is None else solid.fuse(l)
    a0 = P+(s0-1)*le; a1 = P+(s1+1)*le; tube = cq.Solid.makeCylinder(8.0, float(np.linalg.norm(a1-a0)), V(a0), V(a1-a0))
    solid = solid.clean().cut(tube); print("tail solid volume mm3", solid.Volume(), "valid", solid.isValid())
    cq.exporters.export(cq.Workplane().add(solid), os.path.join(OUT, "MG-112R.step")); return solid
if __name__ == "__main__": main()
