"""Hidden-line projection of a CadQuery shape with OCC HLR. Returns visible and hidden polylines in sheet coordinates (u right, v up)."""
import numpy as np, cadquery as cq
from OCP.HLRBRep import HLRBRep_PolyAlgo, HLRBRep_PolyHLRToShape
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir

VIEWS = {   # name: (viewing direction = from camera toward object, sheet-right axis in 3-D)
 "top":   ((0, 0, 1), (1, 0, 0)),     # looking down: u = +x (aft to right), v = +y... checked in calibrate()
 "side":  ((0, -1, 0), (1, 0, 0)),      # looking from -y side toward +y: u = +x, v = +z
 "front": ((1, 0, 0), (0, 1, 0)),     # looking from nose aft... u = +y, v = +z
}

def _polys(comp, n=24):
    out = []
    if comp is None or comp.IsNull(): return out
    sh = cq.Shape.cast(comp)
    for e in sh.Edges():
        try:
            pts = e.discretize(n) if e.geomType() != "LINE" else [e.startPoint(), e.endPoint()]
        except Exception:
            continue
        out.append(np.array([[p.x, p.y] for p in pts]))
    return out

def project(shape, view, n=24):
    d, xd = VIEWS[view]
    ax = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*d), gp_Dir(*xd))
    BRepMesh_IncrementalMesh(shape.wrapped, 0.0004, False, 0.25, False)
    algo = HLRBRep_PolyAlgo(); algo.Load(shape.wrapped); algo.Projector(HLRAlgo_Projector(ax)); algo.Update()
    h = HLRBRep_PolyHLRToShape(); h.Update(algo)
    vis = []; hid = []
    for f in (h.VCompound, h.Rg1LineVCompound, h.OutLineVCompound):
        try: vis += _polys(f(), n)
        except Exception: pass
    for f in (h.HCompound, h.Rg1LineHCompound, h.OutLineHCompound):
        try: hid += _polys(f(), n)
        except Exception: pass
    return vis, hid
