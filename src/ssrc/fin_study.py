"""Fin-on-cylinder mesh-resolution study (Euler, M1.1, 3 km). A truncated domain around the fin (upstream influence is nil in supersonic flow)
makes grid-convergence runs affordable. python3 -m ssrc.fin_study <variant> [params.json]  (variant: L3, L4, L5)."""
import os, sys, json, copy, numpy as np, cadquery as cq
from .design import Design, ROOT, load
from .export_cad import surface_solid
from . import export_openfoam as xo

VARIANTS = {"L3": None, "L4": ((0.02, 4), (0.06, 3)), "L5": ((0.010, 5), (0.030, 4), (0.08, 3))}

def build_stl(d, out_dir, rcyl=0.12):
    os.makedirs(out_dir, exist_ok=True)
    v = d.vtail; x0 = v["x_le"]
    fin = surface_solid(v, 0, vertical=True)
    cyl = cq.Workplane("YZ").workplane(offset=x0-2.0).circle(rcyl).extrude(5.0)   # extends beyond both domain ends
    both = cyl.union(fin)
    p_all = os.path.join(out_dir, "fin_cyl.stl"); p_fin = os.path.join(out_dir, "fin_only.stl")
    cq.exporters.export(both, p_all, tolerance=0.0004, angularTolerance=0.05)
    cq.exporters.export(fin, p_fin, tolerance=0.0004, angularTolerance=0.05)
    return p_all, p_fin, x0

def make(variant, P=None, tag="", M=1.1, h=3000.0, rcyl=0.12):
    d = Design(P or load()); v = d.vtail
    p_all, p_fin, x0 = build_stl(d, os.path.join(ROOT, "cad", "fin_study"+tag), rcyl)
    bbox = (x0-0.8, x0+v["cr"]+1.0, 0.95, 0.95)
    rl = VARIANTS[variant]
    kw = dict(ref_stls={"finref": p_fin}, ref_levels={"finref": rl}) if rl else {}
    case, info = xo.make(M=M, h=h, name=f"fin_{variant}{tag}", level=(2, 3), stl=p_all, bbox=bbox, loc=(bbox[0]+0.05, 0.5, 0.5), d=d, **kw)
    return case, info

if __name__ == "__main__":
    print(make(sys.argv[1], json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None, tag=sys.argv[3] if len(sys.argv) > 3 else ""))
