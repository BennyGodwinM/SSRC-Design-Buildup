"""gear_d3h4: wing-root main-gear fairing built from the hardware envelope (coordinator 08:00Z, replaces the flat-roof lens of d3h3).
Diagnosis of d3h3 (measured on its STL, see REPORT_GEAR_D3H4.md): each section hung below a flat top plane at the centre-path height zc(x) (blend of the body z at the leg line to the wing lower surface,
smoothstep over x 1.74-2.085). Outboard of the body (y > R(x), 84 mm at x 1.85) that plane is an exposed roof that RISES 5.5 deg (max) aft, 15-20 mm below the wing, over x 1.70-2.00 (the
forward-facing area the CFD counts at x 1.80-1.90), and its flat top covers the pedestal and drive-housing corners only on the centre line (fit check: corners 3-11 mm outside).
Here every section is the convex hull of (a) the stowed hardware offset by the 1.7 mm margin (+0.3 mm chord allowance): oval leg tube 22 x 14, rod 12, hub block, wheel disc 50 x 20 + 1.6 door,
drive housing MG-105 40 x 36 x 12 (part set geard3_parts: centre at r_oml + 8.4 mm, x 1.68-1.72), saddle pedestal 40 x 40 x 9.5 mm above the skin (ASSUMED footprint, as in the fit check);
(b) a roof guide point that rises at a constant 3 deg from x 1.50 and merges into the wing lower surface near x 1.97, so the top of the fairing never rises faster than 3 deg;
(c) two anchor points on the body surface (14 mm above/below the hardware envelope) that make the fairing run tangentially into the body. Growth ahead of x 1.68 scales the heights over the skin by a smoothstep from x 1.40;
aft of the wheel (x 2.11-2.40) the section closes vertically onto the wing lower surface."""
import math, numpy as np, cadquery as cq
from scipy.spatial import ConvexHull
from . import geard3 as G
from .gearvar import wing_half_t
S = G.S
E = 0.0145                                # inclusion ranges widened by one station spacing so the ruled loft never cuts a corner
M = 0.0022                                 # margin 1.7 mm + 0.3 mm chord allowance
RAD = np.array([0.0, 0.9161, -0.4009]); TAN = np.array([0.0, 0.4009, 0.9161])
PV = np.array([1.74, 0.08933, -0.03903])-0.001*RAD; WS = np.array([2.085, 0.115, -0.006])
U = (WS-PV)/np.linalg.norm(WS-PV); E1 = np.cross(U, [0, 0, 1.0]); E1 /= np.linalg.norm(E1); E2 = np.cross(U, E1)
SKIN_P = np.array([1.74, 0.0893, -0.039])-0.008*RAD
PAR = dict(W_out=0.016, guide_deg=3.0, x_merge=1.975, f0=1.28, f1=1.67, x_w0=2.11, x_end=2.40, anchor_gap=0.014, xg0=1.50, hull_n=48, lead=0.06, W_out1=0.016, xw_a=1.74, xw_b=2.05, ta=0.011, tb=0.007, ped_h=0.0095, ped_half=0.020, round=0)
def circ(c, r, n=8): return [(c[0]+r*math.cos(t), c[1]+r*math.sin(t)) for t in np.linspace(0, 2*math.pi, n, endpoint=False)]
def oval_pts(c, a, b, e1, e2, n=24):
    out = []
    for q in np.linspace(0, 2*math.pi, n, endpoint=False):
        p = (c[0]+a*math.cos(q)*e1[0]+b*math.sin(q)*e2[0], c[1]+a*math.cos(q)*e1[1]+b*math.sin(q)*e2[1]); out += circ(p, M)
    return out
def leg_c(x):
    t = np.clip((x-PV[0])/(WS[0]-PV[0]), 0, 1); return PV+(WS-PV)*t
def p_lead(): return PAR["lead"]
def hardware(x, R):
    """list of (y, z) points of the offset hardware at plane x"""
    pts = []
    s = (x-PV[0])/U[0]                       # distance along the leg
    c = PV+U*s
    if PAR.get("round", 0) and -0.005-E <= s <= 0.345+E: pts += oval_pts((c[1], c[2]), 0.008, 0.008, (1, 0), (0, 1), 24)   # round 7075 tube 16 mm, constant to the wheel, no boss (structure PR #124 s7)
    elif -0.005-E <= s <= 0.265+E:
        if False: pass
        else: pts += oval_pts((c[1], c[2]), PAR["ta"], PAR["tb"], (E1[1], E1[2]), (E2[1], E2[2]))
    if not PAR.get("round", 0) and 0.255-E <= s <= 0.325+E: pts += oval_pts((c[1], c[2]), 0.006, 0.006, (1, 0), (0, 1), 24)
    if not PAR.get("round", 0) and 0.215-E <= s <= 0.340+E:              # hub block r 12 mm (s 0.30-0.335); its front is ramped (r 7 -> 12 mm over s 0.215-0.30, about 3.4 deg) so the envelope never steps down at the hub
        tr = float(np.clip((s-0.215)/0.085, 0, 1)); pts += oval_pts((c[1], c[2]), 0.007+0.005*tr*tr*(3-2*tr), 0.007+0.005*tr*tr*(3-2*tr), (1, 0), (0, 1), 24)
    if 1.68-M-E <= x <= 1.72+M+E:                # drive housing MG-105: centre r_oml + 8.4 mm, 12 thick (radial 2.4..14.4 mm), +-18 mm tangent, x 1.68-1.72
        for st in (-1, 1):
            for rr in (0.0144, 0.0024): pts += circ((R+rr)*RAD[1:]+st*0.018*TAN[1:], M, 6)
    if 1.74-PAR["ped_half"]-M-E <= x <= 1.74+PAR["ped_half"]+M+E:                # saddle pedestal: top 9.5 mm over the skin point, +-20 mm
        for st in (-1, 0, 1): pts += circ(SKIN_P[1:]+PAR["ped_h"]*RAD[1:]+st*PAR["ped_half"]*TAN[1:], M, 6)
    dx = x-WS[0]; rr = 0.025+M
    if -p_lead()-E <= dx <= rr+E:           # wheel disc r 25, z -16..+4 mm, door 1.6 mm below; lead-in: the lateral growth starts p_lead ahead of the disc centre (linear, instead of the disc's vertical front)
        h = math.sqrt(max(rr*rr-dx*dx, 0)) if dx >= -rr else 0.0
        h = max(h, rr*min(max((dx+p_lead())/p_lead(), 0), 1)) if dx < 0 else h
        zb, zt = WS[2]-0.0116-M, WS[2]+0.010+M
        for yy in (WS[1]-h, WS[1]+h):
            for zz in (zb, zt): pts.append((yy, zz))
    return pts
def zg(x, p=PAR):
    """roof guide: z = -0.0299 at x 1.50 rising tan(guide) to the wing lower surface"""
    return -0.0299+math.tan(math.radians(p["guide_deg"]))*(x-p["xg0"])
def body_pt(R, z, sign=1):
    r = R-0.003; return (math.sqrt(max(r*r-z*z, 0)), z)
def section_pts(x, R, p=PAR):
    hw = hardware(x, R); lc = leg_c(x); tq = float(np.clip((x-p["xw_a"])/(p["xw_b"]-p["xw_a"]), 0, 1)); Q = (lc[1]+p["W_out"]+(p["W_out1"]-p["W_out"])*tq*tq*(3-2*tq), zg(x, p)); roof = [] if p.get("noroof") else circ(Q, 0.004, 8)
    pts = [(yy, min(zz, float(wing_half_t(x, yy))-0.002)) for yy, zz in hw+roof]       # nothing sticks out of the wing upper surface
    zt = max(q[1] for q in pts); zb = min(q[1] for q in pts) if hw else zg(x, p)-0.03
    A = [body_pt(R, max(zt-p["anchor_gap"], -R*0.98)), body_pt(R, max(zb+p["anchor_gap"], -R*0.98))]
    return pts, A
def hull_poly(pts, A, n):
    P = np.array(pts+A); h = ConvexHull(P); V = P[h.vertices]            # ccw in (y, z)
    k0 = int(np.argmin(np.hypot(V[:, 0]-A[0][0], V[:, 1]-A[0][1])))
    V = np.roll(V, -k0, axis=0); V = np.vstack([V, V[:1]]); sl = np.r_[0, np.cumsum(np.hypot(*np.diff(V, axis=0).T))]
    t = np.linspace(0, sl[-1], n+1)[:-1]; return np.c_[np.interp(t, sl, V[:, 0]), np.interp(t, sl, V[:, 1])]
def section(x, g, p=PAR):
    R = lambda xx: float(np.interp(xx, g.x, g.oml))
    n = p["hull_n"]
    if x < p["f1"]:                         # growth: heights over the skin scaled by smoothstep from f0 to f1 (polar about the body axis)
        t = np.clip((x-p["f0"])/(p["f1"]-p["f0"]), 0, 1); f = t*t*(3-2*t)
        Rr = R(p["f1"]); pts, A = section_pts(p["f1"], Rr, p); P = hull_poly(pts, A, n); Rx = R(x)
        r = np.hypot(P[:, 0], P[:, 1]); ph = np.arctan2(P[:, 1], P[:, 0]); hgt = np.maximum(r-Rr, 0)       # height over the skin (anchors have h about -3 mm)
        r2 = np.where(r > Rr, Rx+f*hgt, Rx+(r-Rr)); return np.c_[r2*np.cos(ph), r2*np.sin(ph)]
    if x <= p["x_w0"]:
        pts, A = section_pts(x, R(x), p); P = hull_poly(pts, A, n); return P
    # closure aft of the wheel: section at x_w0 squeezed vertically onto the wing lower surface
    pts, A = section_pts(p["x_w0"], R(p["x_w0"]), p); P = hull_poly(pts, A, n)
    t = np.clip((p["x_end"]-x)/(p["x_end"]-p["x_w0"]), 0, 1); f = max(t*t*(3-2*t), 0.03)
    out = P.copy()
    for i, (yy, zz) in enumerate(P):
        zw = -float(wing_half_t(x, yy)); out[i, 1] = zw+f*(zz-(-float(wing_half_t(p["x_w0"], yy))))
    return out
def stations(p=PAR):
    X = np.linspace(p["f0"]+0.0134, p["x_end"], 75)+0.0004; X[-1] = p["x_end"]; return np.unique(np.concatenate([X, np.arange(2.0566, 2.1170, 0.0031)]))   # dense around the wheel disc (its chord is a square-root edge)
def build_side(g, sg, p=PAR):
    X = stations(p); ws = []
    for x in X:
        P = section(x, g, p); pts = [cq.Vector(x*S, sg*yy*S, zz*S) for yy, zz in P]
        pts = pts[::-1] if sg < 0 else pts
        ws.append(cq.Wire.makePolygon(pts, close=True))
    return cq.Solid.makeLoft(ws, True), X
