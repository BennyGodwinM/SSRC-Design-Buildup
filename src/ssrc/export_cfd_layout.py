"""Closed 3-D CFD geometry for a trade-study layout: python3 -m ssrc.export_cfd_layout <key> <out.stl>"""
import sys, cadquery as cq, numpy as np
from .layout_trade import SPEC, Layout, jl
from .design import load, _surface
from .aero import Aero
from .export_cad import surface_solid

def build(key, out, nst=120):
    s = next(x for x in SPEC if x["key"] == key); L = Layout(load(), s); d = L.d; A = Aero(d)
    xs = np.linspace(0.0, d.L-0.004, nst)
    r = np.maximum(np.sqrt(np.maximum(np.interp(xs, d.x, np.asarray(A.S_net_closed))/np.pi, 0)), 0.0035)
    body = cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(float(rr), cq.Vector(float(x), 0, 0), cq.Vector(1, 0, 0)) for x, rr in zip(xs, r)], True))
    u = body.union(surface_solid(d.wing, 0)).union(surface_solid(d.vtail, 0, vertical=True))
    parts = [("wing", d.wing, False), ("vtail", d.vtail, True)]
    if s["kind"] == "conv": u = u.union(surface_solid(d.htail, 0)); parts.append(("htail", d.htail, False))
    if s["kind"] == "canard":
        c = s["canard"]; cs = _surface(c["area"], c["ar"], c["taper"], 0.04, c["x_le"]); u = u.union(surface_solid(cs, 0)); parts.append(("htail", cs, False))
    cq.exporters.export(u, out, tolerance=0.0010, angularTolerance=0.12)
    for n, sf, v in parts: cq.exporters.export(surface_solid(sf, 0, vertical=v), out.replace(".stl", f"_{n}.stl"), tolerance=0.0006, angularTolerance=0.08)
    print(key, "wing x_le", d.wing["x_le"], "span", d.wing["semi"]*2)
if __name__ == "__main__": build(sys.argv[1], sys.argv[2])
