"""Closed CFD body for the 3-D Euler runs: body of revolution with exactly the net (inlet-subtracted) area distribution S_net_closed(x)
plus wing, tail and fin. Regenerates cad/ssrc1_cfd_equiv_sharp.stl from params (the previous revision made it by hand).
python3 -m ssrc.export_cfd_body <out.stl> [params.json]"""
import sys, json, numpy as np, cadquery as cq
from .design import Design, load
from .aero import Aero
from .export_cad import surface_solid

def build(out, P=None, nst=120):
    d = Design(P or load()); A = Aero(d)
    xs = np.linspace(0.0, d.L-0.004, nst)
    r = np.sqrt(np.maximum(np.interp(xs, d.x, np.asarray(A.S_net_closed))/np.pi, 0))
    r = np.maximum(r, 0.0035)
    wires = [cq.Wire.makeCircle(float(rr), cq.Vector(float(x), 0, 0), cq.Vector(1, 0, 0)) for x, rr in zip(xs, r)]
    body = cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True))
    u = body.union(surface_solid(d.wing, 0)).union(surface_solid(d.htail, 0)).union(surface_solid(d.vtail, 0, vertical=True))
    cq.exporters.export(u, out, tolerance=0.0010, angularTolerance=0.12)
    # lifting surfaces alone for distance refinement
    for n, s, v in (("wing", d.wing, False), ("htail", d.htail, False), ("vtail", d.vtail, True)):
        cq.exporters.export(surface_solid(s, 0, vertical=v), out.replace(".stl", f"_{n}.stl"), tolerance=0.0006, angularTolerance=0.08)
    return out

if __name__ == "__main__":
    build(sys.argv[1], json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None)
