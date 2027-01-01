"""Leg tail fairing MG-112R (rc8): wedge bonded on the aft side of the oleo tube (tube r 8 is the leading edge). Planform T(s): tip distance from the leg axis along psi.
usage: python3 -m cadasm.g2.rc8.fair.build [psi_deg T0 slope s_a s_b] -> out/oml3d/gear_rc8/fair/ (STL mm, extended pose) + verification (stowed/stroke clearances, slot growth)"""
import os, sys, json, numpy as np, trimesh, manifold3d as m3
from .lib import *
from .tail import pts_ok, section_pts
from .. import shell as S
from ..meshutil import *
OUT = os.path.join(S.OUT, "fair"); os.makedirs(OUT, exist_ok=True)
def Tof(s, T0, slope, s0, s1, sa, sb):
    """tip distance: linear T0+slope*(s-s0) on [s0,s1]; blends to the tube radius at both ends (ramps of 10 mm)"""
    T = T0+slope*(s-s0); 
    if s < s0+10: T = min(T, 8.0+(T-8.0)*(s-s0)/10)
    RAMP = float(os.environ.get('FAIR_RAMP', '12'))
    if s > s1-RAMP: T = min(T, 8.0+(T-8.0)*(s1-s)/RAMP)
    return max(8.0, T)
def wedge(psi, T0, slope, s0=38.0, s1=248.0, n=40, r0=8.0, tube_r=8.0):
    m = np.cos(psi)*PA+np.sin(psi)*PB; nn = np.cross(le, m); hulls = []; prev = None
    for s in np.linspace(s0, s1, n+1):
        T = Tof(s, T0, slope, s0, s1, s0, s1); c = P+s*le; th = np.linspace(0, 2*np.pi, 32, endpoint=False)
        pts = [c+r0*(np.cos(a)*m+np.sin(a)*nn) for a in th]+[c+T*m]; pts = np.array(pts)
        if prev is not None: hulls.append(to_man(trimesh.convex.convex_hull(np.vstack([prev, pts])))) 
        prev = pts
    W = m3.Manifold.batch_boolean(hulls, m3.OpType.Add)
    tube = cyl_tube(r0, s0-1, s1+1)
    return W, tube
def cyl_tube(r, s0, s1):
    a = P+s0*le; b = P+s1*le; return __import__("cadasm.g2.rc8.shell", fromlist=["x"]).cyl_between(a, b, r, 48)
def main():
    psid = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0; T0 = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0; slope = float(sys.argv[3]) if len(sys.argv) > 3 else 0.10
    psi = np.radians(psid); s0 = float(sys.argv[4]) if len(sys.argv) > 4 else 38.0; s1 = float(sys.argv[5]) if len(sys.argv) > 5 else 248.0; W, tube = wedge(psi, T0, slope, s0, s1)
    tail = W-tube; print("wedge volume cm3 %.2f (incl tube %.2f)" % (tail.volume()/1000, W.volume()/1000))
    mesh = from_man(W); mesh.export(os.path.join(OUT, "fair_R_ext.stl"))
    pts = mesh.sample(60000)+0.0; inside = np.array(W.volume())  # surface samples
    ok, why = pts_ok(pts, 1.0, True); print("surface samples ok %.4f" % ok.mean(), {k: int(w.sum()) for k, w in why.items()})
    json.dump(dict(psi=psid, T0=T0, slope=slope, vol_cm3=W.volume()/1000, tail_cm3=tail.volume()/1000, ok=float(ok.mean())), open(os.path.join(OUT, "fair_params.json"), "w"))
if __name__ == "__main__": main()
