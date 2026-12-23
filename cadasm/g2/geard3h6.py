"""gear_d3h6/h7: wing-root gear fairing with slope-limited and curvature-smoothed growth (coordinator 09:41Z).
Why: d3h4/h5 lofted a hull per station, so the pedestal/housing blocks and the wheel disc ended abruptly between stations (aft faces to 49-56 deg at x 1.73-1.79 and 2.05-2.11, forward faces to 25-40 deg).
Here every section is still the convex hull of the same hardware (+ roof guide + body anchors) but is reduced to its support function H(x, theta) (90+ normal directions). The extension over the body
E = H - R(x) (>= 0) is filtered along x: (1) cone dilation E_d = max_x' [E_hw(x') - k_f (x'-x)] fore / - k_a (x-x') aft (slope of every outer face against the flow <= k), (2) raised-cosine smoothing of half-width L
(slope change limited to about k/L), (3) ratchet so E >= E_hw everywhere (the hardware plus margin is always enclosed), (4) convexification. Section = intersection of the half-planes.
"""
import math, numpy as np, cadquery as cq
from . import geard3h4 as G4
from .gearvar import wing_half_t
S = G4.S
CHECK = False
PAR6 = dict(kf=6.0, ka=4.0, L=0.05, x0=1.20, x1=2.55, dx=0.002, ndir=120, th0=-125.0, th1=45.0, Rb=0.0015, nwin=90, dst=0.010, x_end=2.30, x_w0=2.115, fmin=0.10)
def set_hw(round_=1):
    G4.PAR.update(round=round_, ta=0.008, tb=0.008, ped_h=0.013, ped_half=0.025); G4.M = 0.0026
def set_noroof(on=True): G4.PAR["noroof"] = on                 # d3h8: no rising roof guide, only hardware + body anchors
def set_axis(drop):
    """d3h7: pivot axis sinks `drop` m into a skin slot (8 -> 6.5 mm over the skin); the wheel stays, so the tube line tilts a little"""
    G4.PV = np.array([1.74, 0.08933, -0.03903])-0.001*G4.RAD-drop*G4.RAD
    G4.U = (G4.WS-G4.PV)/np.linalg.norm(G4.WS-G4.PV); G4.E1 = np.cross(G4.U, [0, 0, 1.0]); G4.E1 /= np.linalg.norm(G4.E1); G4.E2 = np.cross(G4.U, G4.E1)
def dirs(p): th = np.radians(np.linspace(0, 360, p["ndir"], endpoint=False)); return th, np.c_[np.cos(th), np.sin(th)]
def hw_support(g, p, X):
    """absolute support function of the d3h4 hull (hardware + roof guide + body anchors + deep anchors 30 mm inside the body so that the hull stays attached to the body while it is eroded), nx x ndir; -1 where no hardware or guide point exists"""
    th, D = dirs(p); R = lambda xx: float(np.interp(xx, g.x, g.oml)); H = np.full((len(X), len(D)), -1.0)
    for i, x in enumerate(X):
        if x > G4.PAR["x_w0"] or x < G4.PAR["xg0"]: continue          # the guide (and so the pod) starts at xg0; aft of the wheel the closure is the vertical squeeze
        try: pts, A = G4.section_pts(x, R(x), G4.PAR)
        except ValueError: continue                                     # no hardware and no guide at this station
        if not pts: continue
        deep = [((R(x)-0.030)/max(math.hypot(*a), 1e-9)*a[0], (R(x)-0.030)/max(math.hypot(*a), 1e-9)*a[1]) for a in A]
        P = np.array(pts+A+deep); H[i] = (P@D.T).max(0)
    return H
def dilate(E, X, kf, ka):
    out = E.copy(); tf, ta = math.tan(math.radians(kf)), math.tan(math.radians(ka))
    for j in range(len(X)):
        dxm = X-X[j]                                   # x' - x
        c = np.where(dxm >= 0, tf*dxm, -ta*dxm)          # x' ahead (aft?) : x' > x means the hardware is aft of this station -> fore growth slope kf
        out[j] = np.maximum((E-c[:, None]).max(0), 0)
    return out
def smooth(E, X, L, dx):
    n = int(round(L/dx)); w = 0.5-0.5*np.cos(np.pi*np.arange(1, 2*n)/(2*n)*2) if False else np.hanning(2*n+1)[1:-1]; w /= w.sum()
    Ep = np.pad(E, ((n-1, n-1), (0, 0)), mode='edge'); return np.stack([np.convolve(Ep[:, k], w, mode='valid') for k in range(E.shape[1])], 1)
def field(g, p=PAR6):
    X = np.arange(p["x0"], p["x1"]+1e-9, p["dx"]); Hhw = hw_support(g, p, X); Hd = dilate(Hhw, X, p["kf"], p["ka"]); Hs = smooth(Hd, X, p["L"], p["dx"])
    for it in range(12):                                     # ratchet: the filtered support never falls below the hardware support
        d = np.maximum(Hhw-Hs, 0)
        if d.max() < 5e-5: break
        Hd = Hd+d; Hs = smooth(Hd, X, p["L"], p["dx"])
    return X, Hhw, Hs
def convexify(H, th):
    H = H.copy(); n = len(H); dth = th[1]-th[0]
    for _ in range(200):
        lim = (np.roll(H, 1)+np.roll(H, -1))/(2*math.cos(dth)); new = np.minimum(H, lim)
        if np.abs(new-H).max() < 1e-7: break
        H = new
    return H
def hull_poly(x, X, Hs, th, D):
    """closed convex section: vertex i = intersection of the tangent lines of directions i and i+1 (duplicates where a direction is redundant)"""
    H = convexify(np.array([np.interp(x, X, Hs[:, i]) for i in range(len(th))]), th); n = len(th)
    return np.array([np.linalg.solve(np.array([D[i], D[(i+1) % n]]), [H[i], H[(i+1) % n]]) for i in range(n)])
def station_polys(g, p=PAR6, F=None):
    X, Hhw, Hs = F if F is not None else field(g, p); th, D = dirs(p); R = lambda xx: float(np.interp(xx, g.x, g.oml)); xw0 = p["x_w0"]
    xs = np.arange(p["x0"], xw0, 0.01); exp = np.array([np.hypot(*hull_poly(x, X, Hs, th, D).T).max()-R(x) for x in xs])
    k = int(np.argmax(exp > 0.0002)); xa = float(xs[max(k-1, 0)])     # last station before the pod leaves the body (no blunt start face)
    Xs = np.unique(np.r_[xa, np.arange(np.ceil(xa/p["dst"])*p["dst"]+0.0013, p["x_end"], p["dst"]), p["x_end"]]); out = []; Vw0 = hull_poly(xw0, X, Hs, th, D)
    for x in Xs:
        if x <= xw0: V = hull_poly(x, X, Hs, th, D)
        else:                                                # aft of the wheel: the x_w0 section is squeezed onto the wing lower surface (smootherstep, C2) ending at the wing trailing edge (x 2.317)
            u = float(np.clip((x-xw0)/(p["x_end"]-xw0), 0, 1)); e = 0.2; gg = u*u/(2*e*(1-e)) if u < e else ((2*u-e)/(2*(1-e)) if u <= 1-e else 1-(1-u)**2/(2*e*(1-e))); f = max(1-gg, p["fmin"]); V = Vw0.copy(); Rw = R(xw0)       # trapezoid slope profile: constant slope in the middle (1.25 x mean), eased (C1) at both ends; V = Vw0.copy(); Rw = R(xw0)
            for q in range(len(V)):
                if math.hypot(*V[q]) > Rw+5e-4:
                    zw = -float(wing_half_t(x, V[q, 0])); zw0 = -float(wing_half_t(xw0, V[q, 0])); V[q, 1] = zw+f*(V[q, 1]-zw0)
        for q in range(len(V)):                              # nothing sticks out of the wing upper surface
            wt = float(wing_half_t(x, V[q, 0]))
            if wt > 0: V[q, 1] = min(V[q, 1], wt-0.002)
        out.append(V)
    return Xs, out
def build(g, sg, p=PAR6, F=None):
    """OCC ruled loft (slow with this many points: minutes); build_mesh is the fast STL path"""
    Xs, polys = station_polys(g, p, F); ws = []
    for x, P in zip(Xs, polys):
        pts = [cq.Vector(x*S, sg*yy*S, zz*S) for yy, zz in P]; pts = pts[::-1] if sg < 0 else pts; ws.append(cq.Wire.makePolygon(pts, close=True))
    return cq.Solid.makeLoft(ws, True), Xs
def build_mesh(g, sg, p=PAR6, F=None):
    import trimesh
    from shapely.geometry import Polygon
    Xs, polys = station_polys(g, p, F); n = len(polys[0]); V = np.array([[x*S, sg*yy*S, zz*S] for x, P in zip(Xs, polys) for yy, zz in P]); Fc = []
    for k in range(len(Xs)-1):
        for i in range(n):
            a, b, c, d = k*n+i, k*n+(i+1) % n, (k+1)*n+i, (k+1)*n+(i+1) % n; Fc += [[a, b, d], [a, d, c]]
    V = list(V)
    for k, flip in ((0, True), (len(Xs)-1, False)):                    # caps: fan from the centroid of the (convex, or nearly) section
        P = polys[k]; c = P.mean(0); ci = len(V); V.append([Xs[k]*S, sg*c[0]*S, c[1]*S])
        for i in range(n):
            a_, b_ = k*n+i, k*n+(i+1) % n; Fc.append([ci, a_, b_] if flip else [ci, b_, a_])
    V = np.array(V)
    m = trimesh.Trimesh(np.round(V, 4), np.array(Fc), process=False); m.merge_vertices(); m.update_faces(m.nondegenerate_faces()); m.update_faces(m.unique_faces()); m.merge_vertices(); m.remove_unreferenced_vertices(); m.fix_normals()
    if m.volume < 0: m.invert()                                  # mirrored side came out with inverted winding (CFD found negative volume on the L STLs)
    return m, Xs

PH6 = dict(PAR6)                                        # d3h6: fore 6 deg, aft 4 deg, smoothing half-width 50 mm
PH7 = dict(PAR6, kf=5.0, ka=4.0, L=0.06)                 # d3h7: fore cone 5 deg, smoothing half-width 60 mm, pivot axis 6.5 mm over the skin (set_axis 1.5 mm)
PH8 = dict(PAR6, kf=6.0, ka=4.0, L=0.05)                  # d3h8: as d3h6 without the roof guide
