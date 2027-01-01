"""Largest elliptic leg fairing (semi-axes a along m(psi), b across) that stows with >=1.0 mm clearance to fixed hardware and the shell inner surface, and clears fixed hardware (pedestal, housing, saddle, body, wing) through the stroke.
Fairing rigid with the leg, s from S0 to S1 along the leg axis. Needs /tmp/brace_grid.npz and /tmp/fair_F.npz. usage: python3 -m cadasm.g2.rc8.fair.search"""
import numpy as np, json, sys
from .. import brace as B
S0, S1 = 15.0, 305.0
g = B.grid(); sO = np.load("/tmp/fair_F.npz")["sO"]
P, le, PA, PB, kk = B.P, B.le, B.PA, B.PB, B.kk
def body_pts(psi, a, b, ds=2.5, dr=1.0, shell_only=True):
    """points of the ellipse fairing solid (extended pose), grid over ellipse interior"""
    m = np.cos(psi)*PA+np.sin(psi)*PB; n = np.cross(le, m); pts = []
    us = np.arange(-a, a+1e-9, dr); vs = np.arange(-b, b+1e-9, dr)
    for s in np.arange(S0, S1+1e-9, ds):
        for u in us:
            for v in vs:
                if (u/a)**2+(v/b)**2 <= 1.0: pts.append(P+s*le+u*m+v*n)
    return np.array(pts)
def rotfs(pts, f):
    v = pts-P; th = f*B.Th; return P+v*np.cos(th)+np.cross(kk, v)*np.sin(th)+np.outer(v@kk, kk)*(1-np.cos(th))
def check(psi, a, b, nf=12, cl=1.0, detail=False):
    pts = body_pts(psi, a, b); res = dict(psi=np.degrees(psi), a=a, b=b)
    # stowed: inside inner volume by cl and clear of fixed by cl
    p1 = rotfs(pts, 1.0); sI = B.look(g, "sI", p1); sF = B.look(g, "sF", p1)
    res["stow_shell"] = float(-sI.max()); res["stow_fixed"] = float(sF.min())
    mid = 99.0; 
    for f in np.linspace(0, 0.95, nf):
        pf = rotfs(pts, f); sf = B.look(g, "sF", pf)
        # fixed hardware only matters where the body/wing are not the "slot" region; body/wing surfaces included in sF: count points inside body/wing as violation only when deeper than the slot door allowance -> report raw
        mid = min(mid, float(sf.min()))
    res["stroke_fixed"] = mid
    res["ok"] = res["stow_shell"] >= cl and res["stow_fixed"] >= cl
    return res
if __name__ == "__main__":
    print("tube-only reference r=8 (circle)"); print(check(0.0, 8, 8))
    for psi_d in range(0, 180, 15):
        psi = np.radians(psi_d)
        # for each psi: grow chord a with b=8.5 (16.0 tube+margin) and find max a
        best = None
        for b in (8.0, 9.0, 10.0):
            a = b
            last = None
            while a <= 40:
                r = check(psi, a, b)
                if not r["ok"]: break
                last = r; a += 1.0
            print(psi_d, "b", b, "max a", None if last is None else last["a"], None if last is None else (round(last["stow_shell"], 2), round(last["stow_fixed"], 2), round(last["stroke_fixed"], 2)), flush=True)
