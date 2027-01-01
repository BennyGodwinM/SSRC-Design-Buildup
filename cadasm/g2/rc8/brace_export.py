"""Export the folding brace (links 8 x 1 as solid r4 envelopes, boss r5) in the extended (f = 0, locked) and stowed (f = 1) poses, RH side; LH is the y-mirror. -> out/oml3d/gear_rc8/brace/"""
import os, json, numpy as np, manifold3d as m3, cadquery as cq
from . import shell as S, brace as B
from .meshutil import *
from .brace_verify import solids
OUTB = os.path.join(S.OUT, "brace"); os.makedirs(OUTB, exist_ok=True)
def main():
    dz = B.design(np.array(json.load(open(os.environ["BRACE_JSON"]))["x"])); rows = []; csv = ["pose,f,part,x_mm,y_mm,z_mm"]
    for nm, f in (("extended", 0.0), ("mid", 0.5), ("stowed", 1.0)):
        sol, (A, E, N, ax, D) = solids(dz, f, -1 if f == 0 else 1); parts = []
        for k, m in sol.items():
            t = from_man(m); t.export(os.path.join(OUTB, "brace_%s_%s.stl" % (nm, k)))
            so = S.tosolid(m)
            if so is not None: parts.append(so)
        cq.exporters.export(cq.Workplane("XY").add(cq.Compound.makeCompound(parts)), os.path.join(OUTB, "MG-106_brace_%s_R.step" % nm))
        for lab, p in (("A_anchor", A), ("E_elbow", E), ("N_collar", N)): csv.append("%s,%.2f,%s,%.2f,%.2f,%.2f" % (nm, f, lab, *p))
        csv.append("%s,%.2f,hinge_axis_unit,%.4f,%.4f,%.4f" % (nm, f, *ax))
    open(os.path.join(OUTB, "brace_points.csv"), "w").write("\n".join(csv)+"\n"); print("\n".join(csv))
if __name__ == "__main__": main()
