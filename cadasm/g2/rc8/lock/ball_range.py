"""Joint misalignment needed by the rc8 folding brace (PR 152 design) if one hinge axis is allowed at each end (hinge + ball) or a bare ball joint is used.
usage: SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.ball_range"""
import json, numpy as np
from scipy.optimize import minimize
from .. import brace as B
dz = B.design(np.array(json.load(open("cadasm/g2/rc8/brace_design.json"))["x"]))
FS = np.linspace(0, 1, 21); d1 = []; d2 = []; rows = []
for f in FS:
    sgn = -1 if f == 0 else 1; p1, p2, E, N, D = B.brace_pts(dz, f, sgn)
    a = (E-dz["A"]); a /= np.linalg.norm(a); b = (E-N); b /= np.linalg.norm(b)
    d1.append(a); d2.append((B.unrot(N+b*1.0, f)-B.unrot(N, f)).reshape(-1)[-3:])   # link 2 direction in the leg frame
d1 = np.array(d1); d2 = np.array(d2); d2 /= np.linalg.norm(d2, axis=1)[:, None]
def cone(d):   # smallest cone half angle about a free axis (deg)
    best = None
    for s in np.random.default_rng(0).normal(size=(200, 3)):
        r = minimize(lambda v: np.degrees(np.arccos(np.clip(d@(v/np.linalg.norm(v)), -1, 1))).max(), s, method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-4))
        if best is None or r.fun < best.fun: best = r
    return best.fun, best.x/np.linalg.norm(best.x)
def hingeball(d):  # one hinge axis a; ball must take the out-of-plane angle asin(d.a)
    best = None
    for s in np.random.default_rng(1).normal(size=(200, 3)):
        r = minimize(lambda v: np.degrees(np.arcsin(np.clip(np.abs(d@(v/np.linalg.norm(v))),0,1)).max()), s, method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-4))
        if best is None or r.fun < best.fun: best = r
    return best.fun, best.x/np.linalg.norm(best.x)
out = {}
for name, d in (("anchor link1 (body frame)", d1), ("collar link2 (leg frame)", d2)):
    c, ca = cone(d); h, ha = hingeball(d)
    spread = np.degrees(np.arccos(np.clip(d@d[0], -1, 1))).max()
    out[name] = dict(max_swing_from_first_deg=round(float(spread), 1), bare_ball_half_cone_deg=round(float(c), 1), hinge_plus_ball_out_of_plane_deg=round(float(h), 1), hinge_axis=[round(float(x), 3) for x in ha])
    print(name, out[name])
json.dump(out, open("cadasm/g2/rc8/lock/ball_range.json", "w"), indent=1)
# elbow: link 1 is a rigid body hinged at A about axis a1; bolt axis b fixed in the link-1 frame; link 2 (E->N) direction seen in that frame
a1 = np.array(out["anchor link1 (body frame)"]["hinge_axis"]); a1 /= np.linalg.norm(a1)
d12 = []; 
for f in FS:
    sgn = -1 if f == 0 else 1; p1, p2, E, N, D = B.brace_pts(dz, f, sgn)
    x1 = (E-dz["A"]); x1 /= np.linalg.norm(x1); z1 = a1-(a1@x1)*x1; z1 /= np.linalg.norm(z1); y1 = np.cross(z1, x1)
    v = N-E; v /= np.linalg.norm(v); d12.append([v@x1, v@y1, v@z1])
d12 = np.array(d12); h, hb = hingeball(d12)
out["elbow link2 dir in link1 frame"] = dict(hinge_plus_ball_out_of_plane_deg=round(float(h), 1), bolt_axis_in_link1_frame=[round(float(x), 3) for x in hb], fold_angle_range_deg=[round(float(np.degrees(np.arccos(-d12[0, 0]))), 1), round(float(np.degrees(np.arccos(-d12[-1, 0]))), 1)])
print(out["elbow link2 dir in link1 frame"])
json.dump(out, open("cadasm/g2/rc8/lock/ball_range.json", "w"), indent=1)
