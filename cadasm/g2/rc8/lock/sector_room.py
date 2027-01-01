"""Room for a lock dog on the leg hub at the pivot: largest radius r (mm from the skew axis) at each in-plane angle phi such that a dog of radius RD stays inside the fairing shell and clear of fixed hardware/body/wing for the whole stroke f 0..1.
usage: SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.sector_room"""
import json, numpy as np
from .. import brace as B
P, kk, Th = B.P, B.kk, B.Th
g = B.grid(); le = B.le
e1 = le-(le@kk)*kk; e1 /= np.linalg.norm(e1); e2 = np.cross(kk, e1)     # e1 = leg axis direction projected normal to k; e2 completes
print("angle leg axis to k (deg):", np.degrees(np.arccos(le@kk)).round(1))
RD = 3.0; FS = np.linspace(0, 1, 26); res = {}
def ok(phi, r, s, rd=RD, clr=1.0):
    p0 = P+r*(np.cos(phi)*e1+np.sin(phi)*e2)+s*kk
    for f in FS:
        p = P+B.rotf(p0-P, f)
        sF = B.look(g, "sF", p[None])[0]; sI = B.look(g, "sI", p[None])[0]
        if sF < rd+clr or (f >= 0.95 and sI > -(rd+clr)): return False
    return True
for s in (0.0, 5.0, -5.0, 9.0, -9.0):
    row = {}
    for phid in range(0, 360, 15):
        rmax = 0.0
        for r in np.arange(2, 40, 1.0):
            if ok(np.radians(phid), r, s): rmax = r
            else: break
        row[phid] = rmax
    res[s] = row; best = max(row, key=row.get)
    print("axial offset", s, "best phi", best, "r", row[best], " all:", {k: v for k, v in row.items() if v >= 10})
json.dump({str(k): v for k, v in res.items()}, open("cadasm/g2/rc8/lock/sector_room.json", "w"), indent=1)
