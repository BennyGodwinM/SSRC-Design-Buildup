"""Grid for the fairing search: separate SDFs (1 mm voxels, positive outside): sI shell inner volume, sBW body+wing solids, sH fixed hardware (MG-105/110/118/119), sU union I+body+wing (allowed region boundary), sO outer fairing. -> /tmp/fair_grid.npz"""
import numpy as np, time
from .. import shell as S, brace_grid as G
from ..meshutil import *
from ..strutkin import mesh_of
def main():
    t0 = time.time(); R = S.run("R", with_ribs=False); body, wing, I, F = R["body"], R["wing"], R["I"], R["Fm"]
    Hs = S.hw_meshes("R"); H = None
    for k in ("MG-105", "MG-110", "MG-118", "MG-119"): H = to_man(Hs[k]) if H is None else H+to_man(Hs[k])
    BW = body+wing; U = I+BW
    out = {}
    for nm, man in (("sI", I), ("sBW", BW), ("sH", H), ("sU", U), ("sO", F)): out[nm] = G.sdf(G.raster(from_man(man))); print(nm, time.time()-t0, flush=True)
    np.savez_compressed("/tmp/fair_grid.npz", org=np.array([G.X0, G.Y0, G.Z0]), h=G.h, **out)
if __name__ == "__main__": main()
