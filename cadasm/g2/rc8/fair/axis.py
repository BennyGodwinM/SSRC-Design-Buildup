"""Leg axis exposure: where the leg axis leaves the outer fairing (d3h6) in the extended pose; cache /tmp/fair_F.npz (outer-volume SDF on the brace grid)."""
import numpy as np, sys
from .. import shell as S, brace as B, brace_grid as G
from ..meshutil import *
def main():
    R = S.run("R", with_ribs=False); F = from_man(R["Fm"]); 
    occ = G.raster(F); sF_out = G.sdf(occ)
    np.savez_compressed("/tmp/fair_F.npz", sO=sF_out)
    P = B.P; le = B.le
    for s in range(0, 360, 10):
        p = P+s*le; i = np.round((p-np.array([G.X0, G.Y0, G.Z0]))/G.h-0.5).astype(int)
        print(s, p.round(1), "outerSDF", float(sF_out[tuple(i)]) if (i>=0).all() else None)
main()
