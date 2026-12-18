"""CFD geometry generated from geom/ssrc_master.json only: closed body with the inlet-subtracted area distribution (area_net_closed) + wing + canard + fin,
as one fused STL plus per-component STLs (force splitting).  python3 -m ssrc.master.gen_cfd [outdir]  -> models/cfd/ssrc1_revE_cfd.stl, cfd_summary.json"""
import json, math, os, sys, numpy as np, cadquery as cq
from .interface import load_master
from ..design import ROOT
OUT = os.path.join(ROOT, "models", "cfd")

def surface_solid(s):
    fin = s["kind"] == "fin"; xt = s["x_le_root_m"]+math.tan(math.radians(s["sweep_le_deg"]))*s["semi_m"]
    def wire(x, span, chord):
        xi = np.linspace(0, 1, 17); half = 2*s["tc"]*chord*xi*(1-xi)
        f = (lambda a, h: cq.Vector(x+chord*a, h, span)) if fin else (lambda a, h: cq.Vector(x+chord*a, span, h))
        up = [f(a, h) for a, h in zip(xi, half)]; lo = [f(a, -h) for a, h in zip(xi[::-1], half[::-1])][1:-1]
        return cq.Wire.makePolygon(up+lo, close=True)
    sol = cq.Solid.makeLoft([wire(s["x_le_root_m"], 0.0, s["root_chord_m"]), wire(xt, s["semi_m"], s["tip_chord_m"])], True)
    w = cq.Workplane("XY").add(sol)
    return w if fin else w.union(cq.Workplane("XY").add(sol.mirror("XZ")))

def build(outdir=OUT, m=None, nst=120):
    m = m or load_master(); os.makedirs(outdir, exist_ok=True)
    data = np.array(m["area_net_closed"]["data"]); L = m["fuselage"]["length_m"]
    xs = np.linspace(0.0, L-0.004, nst); r = np.maximum(np.sqrt(np.maximum(np.interp(xs, data[:, 0], data[:, 1])/np.pi, 0)), 0.0035)
    body = cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(float(rr), cq.Vector(float(x), 0, 0), cq.Vector(1, 0, 0)) for x, rr in zip(xs, r)], True))
    comps = {s["name"]: surface_solid(s) for s in m["surfaces"]}; u = body
    for c in comps.values(): u = u.union(c)
    kw = dict(tolerance=0.0010, angularTolerance=0.12)
    cq.exporters.export(u, os.path.join(outdir, "ssrc1_revE_cfd.stl"), **kw)
    cq.exporters.export(body, os.path.join(outdir, "ssrc1_revE_cfd_body.stl"), **kw)
    for n, c in comps.items(): cq.exporters.export(c, os.path.join(outdir, "ssrc1_revE_cfd_%s.stl" % n), tolerance=0.0006, angularTolerance=0.08)
    summ = dict(params_hash=m["params_hash"], volume_m3=float(u.val().Volume()), body_volume_m3=float(body.val().Volume()), component_volume_m3={n: float(c.val().Volume()) for n, c in comps.items()}, valid=bool(u.val().isValid()),
                bbox=[float(getattr(u.val().BoundingBox(), k)) for k in ("xmin", "xmax", "ymin", "ymax", "zmin", "zmax")])
    json.dump(summ, open(os.path.join(outdir, "cfd_summary.json"), "w"), indent=1); return summ

if __name__ == "__main__": print(json.dumps(build(sys.argv[1] if len(sys.argv) > 1 else OUT), indent=1))
