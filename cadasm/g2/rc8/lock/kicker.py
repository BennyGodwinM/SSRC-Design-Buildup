"""Unlock kicker at the anchor: a fixed pusher acting on link 1 close to A rotates link 1 about the anchor hinge axis and flips the elbow through straight.
Checks: (1) link-1 rotation about the hinge axis is monotonic in f (pusher falls away), (2) stroke/force at s mm from A, (3) where the pusher tip sits vs shell/body.
usage: SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.kicker"""
import json, numpy as np
from .. import brace as B
dz = B.design(np.array(json.load(open("cadasm/g2/rc8/brace_design.json"))["x"])); A = dz["A"]
a1 = np.array([-0.052, 0.869, 0.492]); a1 /= np.linalg.norm(a1)
FS = np.linspace(0, 1, 21); ang = []; ptsf = {}
ref = None
for f in FS:
    p1, p2, E, N, D = B.brace_pts(dz, f, -1 if f == 0 else 1); d = (E-A)/np.linalg.norm(E-A)
    if ref is None: ref = d; u = ref-(ref@a1)*a1; u /= np.linalg.norm(u); w = np.cross(a1, u)
    ang.append(np.degrees(np.arctan2(d@w, d@u)))
ang = np.array(ang); print("link-1 angle about a1 vs f (deg):", np.round(ang[::2], 1)); print("monotonic:", bool(np.all(np.diff(ang) > 0) or np.all(np.diff(ang) < 0)))
L1 = dz["L1"]; g = B.grid()
for s in (15, 20, 25, 30, 40):
    d0 = None
    p1, p2, E, N, D = B.brace_pts(dz, 0, -1); d0 = (E-A)/np.linalg.norm(E-A); q = A+s*d0
    sF = B.look(g, "sF", q[None])[0]; sI = B.look(g, "sI", q[None])[0]
    dE = 4.0; stroke = dE*s/L1; print(f"s {s} mm: point {np.round(q,1)} sF {sF:.1f} sI {sI:.1f}  stroke for 4 mm at E {stroke:.2f} mm  force ratio {L1/s:.1f}")
