"""Radial free envelope around the leg axis: r_max(s, theta) such that a point at that radius is inside the shell inner volume by >=1 mm and >=1 mm from fixed hardware in the stowed pose, and >=1 mm from fixed hardware at all 12 stroke poses. m(theta)=cos(th)*PA+sin(th)*PB (PA ~ horizontal, PB ~ up-ish)."""
import numpy as np, json
from cadasm.g2.rc8.fair import search as Q
from cadasm.g2.rc8 import brace as B
g = Q.g; P, le, PA, PB = B.P, B.le, B.PA, B.PB
THS = np.arange(0, 360, 10); SS = np.arange(20, 311, 10); RS = np.arange(0, 40.1, 0.5)
def env(cl=1.0):
    out = np.zeros((len(SS), len(THS)))
    for i, s in enumerate(SS):
        for j, th in enumerate(np.radians(THS)):
            m = np.cos(th)*PA+np.sin(th)*PB; n = np.cross(le, m)
            pts = P+s*le+RS[:, None]*m[None, :]
            ok = np.ones(len(RS), bool)
            p1 = Q.rotfs(pts, 1.0); ok &= B.look(g, "sI", p1) <= -cl; ok &= B.look(g, "sF", p1) >= cl
            for f in np.linspace(0, 0.95, 12): ok &= B.look(g, "sF", Q.rotfs(pts, f)) >= cl
            bad = np.where(~ok)[0]; out[i, j] = RS[(bad[0]-1) if len(bad) else -1] if (len(bad) and bad[0] > 0) else (0.0 if len(bad) else RS[-1])
    return out
if __name__ == "__main__":
    E = env(); np.save("/tmp/fair_env.npy", E)
    print("PA", PA.round(3), "PB", PB.round(3), "le", le.round(3))
    xf = np.array([1.0, 0, 0]); mf = xf-(xf@le)*le; mf /= np.linalg.norm(mf); psi = np.degrees(np.arctan2(mf@PB, mf@PA)); print("flow (x) projected direction psi deg:", round(psi, 1), "(and", round(psi+180, 1), ")")
    print("s\\th", *THS[::3])
    for i, s in enumerate(SS): print(s, *[("%4.1f" % v) for v in E[i, ::3]])
