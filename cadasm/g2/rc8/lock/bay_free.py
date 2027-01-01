"""Free-volume mask for a second servo bay: inside shell inner volume by >=1 mm, >=1 mm from fixed hardware, >=1 mm from leg hardware in poses f=0..1 (12 steps).
usage: python3 -m cadasm.g2.rc8.lock.bay_free -> /tmp/bay_free.npz"""
import numpy as np
from .. import brace as B, shell as S
def main(cl=1.0, nf=13):
    g = B.grid(); sI, sF = g["sI"], g["sF"]; h = g["h"]; org = g["org"]
    m = (sI < -cl) & (sF > cl); idx = np.argwhere(m); print("inside&fixed-clear voxels", len(idx))
    pts = org + (idx+0.5)*h; ok = np.ones(len(idx), bool)
    for f in np.linspace(0, 1, nf):
        sL = B.look(g, "sL", B.unrot(pts, f)); ok &= sL > cl
    print("also clear of leg in all poses", ok.sum())
    free = np.zeros(sI.shape, bool); free[tuple(idx[ok].T)] = True
    np.savez_compressed("/tmp/bay_free.npz", free=free, org=org, h=h)
    ii = idx[ok]; print("bbox mm", (org+ii.min(0)*h).tolist(), (org+ii.max(0)*h).tolist())
if __name__ == "__main__": main()
