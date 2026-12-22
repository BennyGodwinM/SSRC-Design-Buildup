"""Closed 3-D CFD geometry for Rev E: body with the net inlet-subtracted area distribution + delta wing + canard + fin. python3 -m ssrc.export_cfd_reve <out.stl>
Lifting surfaces are also written as <out>_{wing,htail,vtail}.stl ('htail' = canard) so cfd3d_post can split forces by component."""
import sys, cadquery as cq, numpy as np
from .reve import load_E, canard_surface
from .design import Design
from .aero import Aero
from .export_cad import surface_solid

def build(out, nst=120, canard=True, surfaces=True):
    P = load_E(); d = Design(P); A = Aero(d); can = canard_surface(P)
    xs = np.linspace(0.0, d.L-0.004, nst)
    r = np.maximum(np.sqrt(np.maximum(np.interp(xs, d.x, np.asarray(A.S_net_closed))/np.pi, 0)), 0.0035)
    body = cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(float(rr), cq.Vector(float(x), 0, 0), cq.Vector(1, 0, 0)) for x, rr in zip(xs, r)], True))
    u = body.union(surface_solid(d.wing, 0)).union(surface_solid(d.vtail, 0, vertical=True)) if surfaces else body
    if canard and surfaces: u = u.union(surface_solid(can, 0))
    cq.exporters.export(u, out, tolerance=0.0010, angularTolerance=0.12)
    for n, sf, v in (("wing", d.wing, False), ("htail", can, False), ("vtail", d.vtail, True)):
        cq.exporters.export(surface_solid(sf, 0, vertical=v), out.replace(".stl", f"_{n}.stl"), tolerance=0.0006, angularTolerance=0.08)
if __name__ == "__main__": build(sys.argv[1], canard=(len(sys.argv) < 3 or sys.argv[2] not in ("nocanard", "bodyonly")), surfaces=(len(sys.argv) < 3 or sys.argv[2] != "bodyonly"))
