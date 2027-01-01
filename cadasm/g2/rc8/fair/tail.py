"""Tail fairing on the oleo tube: the tube (r 8) is the leading edge, a solid wedge bonded on the aft half runs tangent to a tail tip at distance T(s) along psi (measured from the leg axis in the plane normal to it, psi from PA toward PB). Per-slab maximum T with every point >= 1.0 mm clear (stowed: inside shell/union, hardware; stroke: hardware, body/wing).
usage: python3 -m cadasm.g2.rc8.fair.tail -> /tmp/fair_tail.json"""
import numpy as np, json
from matplotlib.path import Path
from scipy.spatial import ConvexHull
from .lib import *
R0 = 8.0
def section_pts(T, psi, r0=R0, dr=0.5):
    th = np.linspace(0, 2*np.pi, 72, endpoint=False); C = np.c_[r0*np.cos(th), r0*np.sin(th)]; tip = np.array([[T, 0.0]]); H = np.vstack([C, tip]); hull = H[ConvexHull(H).vertices]
    pth = Path(hull); us = np.arange(-r0, T+1e-9, dr); vs = np.arange(-r0, r0+1e-9, dr); U, V = np.meshgrid(us, vs); q = np.c_[U.ravel(), V.ravel()]; q = q[pth.contains_points(q, radius=1e-6)]
    m = np.cos(psi)*PA+np.sin(psi)*PB; n = np.cross(le, m); return q[:, 0:1]*m[None, :]+q[:, 1:2]*n[None, :]
def slab_T(s, psi, ds=2.0, Tmax=45.0):
    best = R0
    for T in np.arange(R0+1, Tmax+1e-9, 1.0):
        sec = section_pts(T, psi); ok = True
        for s_ in np.arange(s, s+5.0001, ds):
            if not pts_ok(P+s_*le+sec).all(): ok = False; break
        if not ok: break
        best = T
    return best
if __name__ == "__main__":
    out = {}
    for psid in (5, 15, 23, 30, 40):
        psi = np.radians(psid); row = [(int(s), float(slab_T(s, psi))) for s in range(40, 265, 10)]; out[psid] = row
        print(psid, [int(t) for s, t in row], flush=True)
    json.dump(out, open("/tmp/fair_tail.json", "w"))
