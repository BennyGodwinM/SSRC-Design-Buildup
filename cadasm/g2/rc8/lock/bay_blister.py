"""Smallest local blister for a 2nd servo near the pivot: allow the box to poke out of the shell inner surface by delta mm (sI < -1+delta), still >=1 mm from fixed and leg hardware.
usage: python3 -m cadasm.g2.rc8.lock.bay_blister DELTA [rmax dims_c dims_b dims_a] -> prints feasible count, best |n.dir| and nearest centre"""
import sys, numpy as np
from scipy.ndimage import distance_transform_edt as edt
from .. import brace as B
from . import drive_synth as D
def main():
    dl = float(sys.argv[1]); rmax = float(sys.argv[2]) if len(sys.argv) > 2 else 90; dims = np.array([float(sys.argv[5]) if len(sys.argv) > 5 else 30.0, float(sys.argv[4]) if len(sys.argv) > 4 else 10.0, float(sys.argv[3]) if len(sys.argv) > 3 else 33.5])
    g = B.grid(); sI, sF, org = g["sI"], g["sF"], g["org"]; P = D.P
    m = (sI < -1+dl) & (sF > 1); idx = np.argwhere(m); pts = org+idx+0.5; ok = np.ones(len(idx), bool)
    for f in np.linspace(0, 1, 13): ok &= B.look(g, "sL", B.unrot(pts, f)) > 1
    free = np.zeros(sI.shape, bool); free[tuple(idx[ok].T)] = True; df = (edt(free)-edt(~free)).astype(np.float32)
    def dfree(p):
        i = np.round((p-org)/1.0-0.5).astype(int); out = np.full(len(p), -9.0, np.float32); v = (i >= 0).all(1) & (i < np.array(free.shape)).all(1); ii = i[v]; out[v] = df[ii[:, 0], ii[:, 1], ii[:, 2]]; return out
    zi = np.argwhere(free); p = org+zi+0.5; dd = df[tuple(zi.T)]; dP = np.linalg.norm(p-P, axis=1)
    cen = p[(dP < rmax) & (dd >= dims.min()/2-0.3)][::2]; print("delta", dl, "centres", len(cen), flush=True)
    from scipy.spatial.transform import Rotation as Rot
    def grid(n): return np.array(np.meshgrid(*[np.linspace(-dims[i]/2, dims[i]/2, n[i]) for i in range(3)], indexing="ij")).reshape(3, -1).T
    G0 = grid((3, 3, 3)); G1 = grid((7, 3, 7)); angs = np.radians(np.arange(-90, 91, 15)); res = []
    for ax in angs:
        for ay in angs:
            for az in angs:
                Rm = Rot.from_euler("xyz", [ax, ay, az]).as_matrix()
                dm = dfree((cen[:, None, :]+(G0@Rm.T)[None]).reshape(-1, 3)).reshape(len(cen), -1).min(1); gi = np.where(dm > 0.3)[0]
                if len(gi) == 0: continue
                d2 = dfree((cen[gi][:, None, :]+(G1@Rm.T)[None]).reshape(-1, 3)).reshape(len(gi), -1).min(1)
                for i in gi[d2 > 0.3]:
                    dv = P-cen[i]; dv /= np.linalg.norm(dv); res.append((*cen[i], *Rm.ravel(), abs(Rm[:, 2]@dv), np.linalg.norm(cen[i]-P)))
    r = np.array(res); print("feasible", len(r)); np.save("/tmp/blister_%g_%d.npy" % (dl, int(dims[2])), r)
    if len(r):
        j = np.argsort(r[:, -1])[:3]; print("nearest", r[j][:, [0, 1, 2, -2, -1]]); k = r[:, -2] < 0.35; print("with n ~perp to link:", k.sum(), r[k][np.argsort(r[k][:, -1])[:3]][:, [0, 1, 2, -2, -1]] if k.any() else "")
if __name__ == "__main__": main()
