"""Parametric CAD (CadQuery -> STEP/STL) generated from params/ssrc1.json. Opens directly in FreeCAD/any CAD.
Outputs: cad/ssrc1_assembly.step, per-component STEP, cad/ssrc1_cfd_equivalent.stl (closed, inlet-subtracted equivalent body + surfaces)."""
import os, numpy as np, cadquery as cq
from .design import Design, ROOT

def biconvex_wire(x_le, y, z, chord, tc, n=21, plane="XY"):
    xs = np.linspace(0, 1, n)
    th = 0.5*tc*chord*4*xs*(1-xs)*1.0     # half-thickness of parabolic-arc section: t(x)=4 tc c xi(1-xi) -> half = 2 tc c xi (1-xi)
    th = 2*tc*chord*xs*(1-xs)
    up = [(x_le+chord*xi, y, z+t) for xi, t in zip(xs, th)]
    lo = [(x_le+chord*xi, y, z-t) for xi, t in zip(xs[::-1], th[::-1])]
    pts = up+lo[1:-1]
    return cq.Workplane("XY").polyline([cq.Vector(*p) for p in pts]).close()

def surface_solid(s, sweep_x, vertical=False, root_y=0.0):
    """Half surface (semi-span) lofted root->tip; mirrored for horizontal surfaces."""
    cr, ct, semi, tc = s["cr"], s["ct"], s["semi"], s["tc"]
    x0 = s["x_le"]; xt = x0 + np.tan(s["sweep_le"])*semi
    def wire(x, span, chord):
        xs = np.linspace(0, 1, 17); half = 2*tc*chord*xs*(1-xs)
        if not vertical:
            up = [cq.Vector(x+chord*a, span, h) for a, h in zip(xs, half)]
            lo = [cq.Vector(x+chord*a, span, -h) for a, h in zip(xs[::-1], half[::-1])][1:-1]
        else:
            up = [cq.Vector(x+chord*a, h, span) for a, h in zip(xs, half)]
            lo = [cq.Vector(x+chord*a, -h, span) for a, h in zip(xs[::-1], half[::-1])][1:-1]
        return cq.Wire.makePolygon(up+lo, close=True)
    w0 = wire(x0, 0.0, cr); w1 = wire(xt, semi, ct)
    sol = cq.Solid.makeLoft([w0, w1], True)
    out = cq.Workplane("XY").add(sol)
    if not vertical:
        out = out.union(cq.Workplane("XY").add(sol.mirror("XZ")))
    return out

def fuselage_solid(d, equivalent=False, A_cap=0.0, nst=28):
    xs = np.linspace(0, d.L, nst)
    r = np.interp(xs, d.x, d.r)
    if equivalent:
        r = np.sqrt(np.maximum(r**2 - A_cap/np.pi, 1e-5))
    wires = []
    for x, rr in zip(xs, r):
        wires.append(cq.Wire.makeCircle(float(rr), cq.Vector(float(x), 0, 0), cq.Vector(1, 0, 0)))
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, False))

def build(d=None, out=None):
    from .aero import Aero
    d = d or Design(); out = out or os.path.join(ROOT, "cad"); os.makedirs(out, exist_ok=True)
    A = Aero(d)
    comps = {
      "fuselage_oml": fuselage_solid(d),
      "wing": surface_solid(d.wing, 0),
      "htail": surface_solid(d.htail, 0),
      "vtail": surface_solid(d.vtail, 0, vertical=True),
    }
    asm = cq.Assembly(name="SSRC-1")
    for n, w in comps.items():
        cq.exporters.export(w, os.path.join(out, f"ssrc1_{n}.step"))
        asm.add(w, name=n)
    asm.save(os.path.join(out, "ssrc1_assembly.step"))
    # CFD equivalent closed body = inlet-subtracted fuselage + surfaces fused
    fe = fuselage_solid(d, True, A.A_cap)
    u = fe.union(comps["wing"]).union(comps["htail"]).union(comps["vtail"])
    cq.exporters.export(u, os.path.join(out, "ssrc1_cfd_equivalent.stl"), tolerance=0.0012, angularTolerance=0.15)
    cq.exporters.export(u, os.path.join(out, "ssrc1_cfd_equivalent.step"))
    vol = {n: w.val().Volume() for n, w in comps.items()}
    return vol

if __name__ == "__main__":
    print(build())
