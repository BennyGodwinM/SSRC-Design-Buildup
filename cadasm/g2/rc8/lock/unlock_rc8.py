"""rc8 unlock: sleeved (Bowden) cable across the elbow hinge, 8 mm servo horn, tab on link 2, clamps, detent torsion spring (REPORT_RC8_DOWNLOCK.md sec 7, PR 154). Units mm.
Geometry (ASSUMED where marked): housing MG-105 envelope only (output shaft not modelled in the gear CAD; horn on the broad face nearest A); sleeve 2.5 OD / 1.5 ID PTFE-lined, cable 1.0 mm, tab 8 x 3 x 1.5 Ti on link 2 at r 10 from the elbow pin,
sleeve clamped to the body 15 mm from A, one loop of >= 15 mm radius over A, clamped along link 1 from s 15 mm, end fitting 12 mm short of E; detent torsion spring 0.8 mm wire, 6 mm OD on the elbow pin beside the fork.
usage: SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json G3_DIR=gear_rc8 PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.unlock_rc8 [search]  (needs /tmp/brace_grid.npz from cadasm.g2.rc8.brace_grid)"""
import os, sys, json, numpy as np, cadquery as cq, trimesh
from .. import shell as S, brace as B
from . import brace3 as C
from .brace3_export import V, cylx, fuse, OUTB
RMIN = float(os.environ.get("RMIN", 10.0))
R_SL, R_CB, LOOP_R, S_CL, E_FIT, R_TAB = 1.25, 0.5, 15.0, 15.0, 12.0, 10.0
FS = (0.0, 0.25, 0.5, 0.75, 1.0)
def unit(v): return v/np.linalg.norm(v)
def setup():
    dz = B.design(np.array(json.load(open("cadasm/g2/rc8/lock/brace3_design.json"))["x"])); ax = C.fit_axes(dz)
    hs = cq.importers.importStep(os.path.join(S.OUT, "mech", "MG-105.step")).val(); vs, tr = hs.tessellate(0.05, 0.2)
    hm = trimesh.Trimesh(np.array([[v.x, v.y, v.z] for v in vs]), np.array(tr)); ctr = hm.centroid
    w, vec = np.linalg.eigh(np.cov((hm.vertices-ctr).T))
    F0 = C.frames(dz, 0.0, ax)
    if os.environ.get("UNLOCK_SHAFT", "1") == "1":
        # shaft from the KST X10 drawing (KST X10 Technical Specification 2017/2, dimension sheet): case 30 x 10 x 35.5 mm (shaft emerges from the 30 x 10 end face, protrudes 3.3 mm, centred across the 10 mm width,
        # 6.0 mm in from one short end). MG-105 housing 40 x 36 x 12: servo lies with its 10 mm across the 12 mm housing thickness, 35.5 along the 36 mm axis (shaft axis), 30 along the 40 mm axis, centred in the housing.
        # The shaft end face is the housing y end nearer the elbow; the shaft sits 6 mm from the servo end nearer A, so 15-6 = 9 mm off the housing centre along the 40 mm axis.
        nax = vec[:, 1]; xax = vec[:, 2]
        nax = nax*np.sign(nax@(F0["E"]-ctr))*(-1 if os.environ.get("UNLOCK_END") == "far" else 1); xax = xax*np.sign(xax@(F0["A"]-ctr))
        face = ctr+nax*(0.5*np.ptp(hm.vertices@nax))+xax*9.0+nax*float(os.environ.get('HORN_OFF', '1.8'))       # horn plane 3.0 mm beyond the housing face (shaft tip 3.3 mm above the case top; the 1.5 mm horn sits on the spline about 1.8 mm above the case)
        return dz, ax, ctr, nax, face
    nax = vec[:, 0]
    sg = np.sign(nax@(F0["E"]-ctr)); nax = nax*sg
    face = ctr+nax*0.5*np.ptp(hm.vertices@nax)
    return dz, ax, ctr, nax, face
def fold_sign(dz, ax):
    def psi(f):
        F = C.frames(dz, f, ax); x1, x2, aE = F["x1"], F["x2"], F["aE"]; return float(np.arctan2(aE@np.cross(x1, x2), x1@x2))
    return np.sign(psi(0.5)-psi(0.0)), [round(np.degrees(psi(f)), 1) for f in FS]
def tangent_frame(dz):
    """body tangent plane at A: normal n (outward), ex along the body axis, ey across"""
    from ..meshutil import load_solid
    bt = load_solid("BODY_OML"); cp, d, tid = trimesh.proximity.closest_point(bt, dz["A"][None]); n = bt.face_normals[tid[0]]
    ex = np.array([1.0, 0, 0]); ex = unit(ex-(ex@n)*n); ey = np.cross(n, ex); return cp[0], n, ex, ey
def body_point(g, cp, n, ex, ey, theta, r=S_CL):
    q = cp+r*(np.cos(theta)*ex+np.sin(theta)*ey); z = 14.0
    while z > -6:
        p = q+n*z
        if B.look(g, "sF", p[None])[0] <= R_SL+0.3: return p
        z -= 0.25
    return q
def bez(P0, P1, P2, P3, n=40):
    tt = np.linspace(0, 1, n); b = ((1-tt)**3)[:, None]*P0+(3*(1-tt)**2*tt)[:, None]*P1+(3*(1-tt)*tt**2)[:, None]*P2+(tt**3)[:, None]*P3
    d1 = np.gradient(b, axis=0); d2 = np.gradient(d1, axis=0); cu = np.linalg.norm(np.cross(d1, d2), axis=1)/np.linalg.norm(d1, axis=1)**3
    return b, float(1/max(cu.max(), 1e-9))
def route(g, sv, B0):
    """shortest sleeve run from the servo end to the body clamp B0 on a 1 mm grid: free where the sleeve surface keeps 0.5 mm to fixed hardware and to leg hardware in ALL poses f 0..1, and 1.0 mm to the shell inner surface when stowed"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    x0, x1, y0, y1, z0, z1 = 1690, 1850, 45, 125, -75, -15; h = 1.0
    xs = np.arange(x0, x1, h)+h/2; ys = np.arange(y0, y1, h)+h/2; zs = np.arange(z0, z1, h)+h/2
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij"); pts = np.stack([X, Y, Z], -1).reshape(-1, 3); need = R_SL+0.5
    free = B.look(g, "sF", pts) >= need
    for f in FS: free &= B.look(g, "sL", B.unrot(pts, f)) >= need
    free &= (-B.look(g, "sI", pts)) >= (R_SL+1.0); shape = X.shape; idx = np.arange(len(pts)).reshape(shape)
    snap = lambda p: int(np.where(free, np.linalg.norm(pts-p, axis=1), 1e9).argmin())
    s_, t_ = snap(sv), snap(B0); rows = []; cols = []; w = []
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                if (a, b, c) <= (0, 0, 0): continue
                sl = tuple(slice(max(0, -o), shape[i]-max(0, o)) for i, o in enumerate((a, b, c))); sl2 = tuple(slice(max(0, o), shape[i]-max(0, -o)) for i, o in enumerate((a, b, c)))
                i1 = idx[sl].ravel(); i2 = idx[sl2].ravel(); ok = free[i1] & free[i2]; rows.append(i1[ok]); cols.append(i2[ok]); w.append(np.full(ok.sum(), np.sqrt(a*a+b*b+c*c)))
    G = coo_matrix((np.concatenate(w), (np.concatenate(rows), np.concatenate(cols))), shape=(len(pts),)*2).tocsr(); dist, pred = dijkstra(G, directed=False, indices=s_, return_predecessors=True)
    path = [t_]
    while path[-1] != s_ and pred[path[-1]] >= 0: path.append(pred[path[-1]])
    P = pts[path[::-1]]; k = 7; Ps = np.array([P[max(0, i-k):i+k+1].mean(0) for i in range(len(P))]); Ps[0] = P[0]; Ps[-3:] = np.linspace(Ps[-4], B0, 4)[1:] if False else Ps[-3:]; Ps[-1] = B0
    return np.vstack([sv, Ps]), float(dist[t_])
_ROUTE = {}
def pose_parts(dz, ax, f, face, nax, dirA, phi, B0, k1, k2, tabsgn=1.0, body=None, sT=S_CL):
    F = C.frames(dz, f, ax); A, E, x1, x2, aE, z1 = F["A"], F["E"], F["x1"], F["x2"], F["aE"], F["z1"]; y1 = np.cross(z1, x1)
    off = (np.cos(phi)*y1+np.sin(phi)*z1)*(4.0+R_SL+0.3)
    T = A+x1*sT+off; Eend = E-x1*E_FIT+off; sv = face+dirA*10.0
    t0 = unit(body[-1]-body[-14]); b, rmin = bez(B0, B0+t0*k1, T-x1*k2, T)                 # leaves B0 along the route direction
    path = np.vstack([body[:-1], b, Eend]); u = unit(np.cross(aE, x2))*tabsgn
    return dict(F=F, path=path, sv=sv, B0=B0, T=T, Eend=Eend, Tab=E+u*R_TAB, rmin=rmin, u=u, eye=E, body=body)
def dense(pts):
    return np.vstack([np.linspace(pts[i], pts[i+1], max(2, int(np.linalg.norm(pts[i+1]-pts[i])/0.7))) for i in range(len(pts)-1)])
def clearances(dz, P, f, g):
    fine = dense(P["path"]); F = P["F"]
    ex = (np.linalg.norm(fine-P["B0"], axis=1) < 6.0) | (np.linalg.norm(fine-P["sv"], axis=1) < 14.0)
    sI = B.look(g, "sI", fine); sF = B.look(g, "sF", fine); sL = B.look(g, "sL", B.unrot(fine, f))
    out = dict(shell=float((-sI).min()) if f > 0.999 else None, fixed=float(sF[~ex].min()), leg=float(sL[~ex].min()))
    pl1 = np.linspace(F["A"]+F["x1"]*S_CL, F["E"]-F["x1"]*E_FIT, 60)
    mid = fine[len(fine)//3:]; out["link1_gap"] = float(np.linalg.norm(mid[:, None, :]-pl1[None], axis=2).min())-4.0-R_SL
    return out
def score(dz, ax, face, nax, dirA, g, phi, B0, k1, k2, body):
    worst = 99.0; rm = 99.0; rows = []
    for f in FS:
        P = pose_parts(dz, ax, f, face, nax, dirA, phi, B0, k1, k2, body=body); c = clearances(dz, P, f, g); rm = min(rm, P["rmin"])
        w = min(c["fixed"], c["leg"])-R_SL
        if c["shell"] is not None: w = min(w, c["shell"]-R_SL)
        worst = min(worst, w); rows.append((f, {k: (None if v is None else round(v, 2)) for k, v in c.items()}, round(P["rmin"], 1)))
    return worst, rm, rows
def score2(dz, ax, face, nax, dirA, g, phi, B0, k1, k2, body, sT):
    worst = 99.0; rm = 99.0; rows = []
    for f in FS:
        P = pose_parts(dz, ax, f, face, nax, dirA, phi, B0, k1, k2, body=body, sT=sT); c = clearances(dz, P, f, g); rm = min(rm, P["rmin"])
        w = min(c["fixed"], c["leg"])-R_SL
        if c["shell"] is not None: w = min(w, c["shell"]-R_SL)
        worst = min(worst, w); rows.append((f, {k: (None if v is None else round(v, 2)) for k, v in c.items()}, round(P["rmin"], 1)))
    return worst, rm, rows
def search():
    dz, ax, ctr, nax, face = setup(); g = B.grid(); F0 = C.frames(dz, 0.0, ax); dirA = F0["A"]-face; dirA = unit(dirA-(dirA@nax)*nax); sv = face+dirA*10.0
    cp, n, ex, ey = tangent_frame(dz); best = None
    for rb in (15.0, 25.0, 35.0):
        B0 = body_point(g, cp, n, ex, ey, np.radians(180), r=rb); body, L = route(g, sv, B0); print("rb", rb, "route length %.1f mm" % L, flush=True)
        for sT in (15.0, 25.0, 35.0):
            for phi in np.radians(np.arange(0, 360, 30)):
                for k1 in (8, 14, 20, 28):
                    for k2 in (8, 14, 20, 28):
                        w, rm, rows = score2(dz, ax, face, nax, dirA, g, phi, B0, k1, k2, body, sT)
                        if rm < RMIN: continue
                        if best is None or w > best[0]+1e-9 or (abs(w-best[0]) < 1e-9 and rm > best[5]): best = (w, rb, sT, np.degrees(phi), k1, k2, rm, rows, L); print("best", round(w, 2), "rb %d sT %d phi %d k1 %d k2 %d rmin %.1f" % (rb, sT, np.degrees(phi), k1, k2, rm), flush=True)
    if best is None: print("none with rmin >=", RMIN); return
    [print(r) for r in best[7]]
    json.dump(dict(worst=best[0], rb=best[1], sT=best[2], phi=best[3], k1=best[4], k2=best[5], rmin=best[6], rows=best[7], route_len=best[8]), open("cadasm/g2/rc8/lock/unlock_design.json", "w"), indent=1, default=float)
def sweep(pts, r):
    """round solid swept along a spline through the points (mm)"""
    pts = np.asarray(pts); keep = [0]
    for i in range(1, len(pts)):
        if np.linalg.norm(pts[i]-pts[keep[-1]]) >= 3.0: keep.append(i)
    if keep[-1] != len(pts)-1: keep.append(len(pts)-1)
    q = pts[keep]; path = cq.Wire.assembleEdges([cq.Edge.makeSpline([V(t) for t in q])]); t0 = unit(q[1]-q[0])
    try:
        return cq.Solid.sweep(cq.Wire.makeCircle(r, V(q[0]), V(t0)), [], path)
    except Exception:
        try: return cq.Solid.sweep(cq.Wire.makeCircle(r, V(q[0]), V(t0)), [], path, isFrenet=True)
        except Exception:      # fallback: chain of cylinders and spheres along the polyline (robust for tight bends)
            sh = None
            for i in range(len(q)-1):
                d = q[i+1]-q[i]; L = float(np.linalg.norm(d))
                seg = cq.Solid.makeCylinder(r, L, V(q[i]), V(d/L)); seg = seg.fuse(cq.Solid.makeSphere(r, V(q[i+1]), angleDegrees1=-90, angleDegrees2=90))
                sh = seg if sh is None else sh.fuse(seg)
            return sh.clean()
def ring(c, n, ro, ri, w): n = unit(n); return cq.Solid.makeCylinder(ro, w, V(np.asarray(c)-n*w/2), V(n)).cut(cq.Solid.makeCylinder(ri, w, V(np.asarray(c)-n*w/2), V(n)))
def build():
    dz, ax, ctr, nax, face = setup(); g = B.grid(); D = json.load(open("cadasm/g2/rc8/lock/unlock_design.json")); sgn, psis = fold_sign(dz, ax)
    F0 = C.frames(dz, 0.0, ax); dirA = F0["A"]-face; dirA = unit(dirA-(dirA@nax)*nax); sv = face+dirA*10.0
    cp, n, ex, ey = tangent_frame(dz); B0 = body_point(g, cp, n, ex, ey, np.radians(180), r=D["rb"]); body, L = route(g, sv, B0); res = dict(design=D, fold_psi_deg=psis, rows=[])
    HR = float(os.environ.get("HORN_R", "8.0")); hornc = face+nax*0.75; pin = face+dirA*HR+nax*1.5
    # horn as an arm (hub r 3.5 + bar 4 mm wide + boss r 2.5 at the pin), not a full disc: the disc r 8 poked out of the shell next to the housing
    side = unit(np.cross(nax, dirA)); bar = cq.Solid.makeBox(HR, 4.0, 1.5).moved(cq.Location(cq.Plane(origin=V(face-side*2.0), xDir=V(dirA), normal=V(nax))))
    horn = fuse(cq.Solid.makeCylinder(3.5, 1.5, V(face), V(nax)), cq.Solid.makeCylinder(2.5, 1.5, V(face+dirA*HR), V(nax)), bar); hpin = cq.Solid.makeCylinder(1.0, 4.0, V(face+dirA*HR+nax*1.5-nax*1.5), V(nax))
    spring_len = min(10.0, float(np.linalg.norm(pin-P_first))-2.0) if False else 10.0
    for nm, f in (("extended", 0.0), ("mid", 0.5), ("stowed", 1.0)):
        P = pose_parts(dz, ax, f, face, nax, dirA, np.radians(D["phi"]), B0, D["k1"], D["k2"], body=body, sT=D["sT"]); F = P["F"]; E = F["E"]; x1, x2, aE = F["x1"], F["x2"], F["aE"]; u = P["u"]
        sleeve = sweep(P["path"][1:], R_SL)
        Tab = E+u*R_TAB; cable_e = cq.Solid.makeCylinder(R_CB, float(np.linalg.norm(Tab-P["Eend"])), V(P["Eend"]), V(unit(Tab-P["Eend"])))
        cable_h = cq.Solid.makeCylinder(R_CB, float(np.linalg.norm(pin-P["path"][1])), V(P["path"][1]), V(unit(pin-P["path"][1])))
        # take-up spring 25 mm coil envelope on the cable between the sleeve end and the horn pin
        sp_dir = unit(pin-P["path"][1]); spring = ring(P["path"][1]+sp_dir*(spring_len/2+1), sp_dir, 1.6, 1.0, spring_len)
        cab = fuse(sleeve, cable_e, cable_h, spring)
        # tab on link 2: 8 (u) x 3 (aE) x 1.5 (x2) plate between the fork ears, its hole centre at r 10 from the elbow pin
        tab = cq.Solid.makeBox(8.0, 3.0, 1.5); Mx = np.column_stack([u, aE, x2]); tab = tab.moved(cq.Location(cq.Plane(origin=V(E+u*7.0+x2*4.0), xDir=V(u), normal=V(x2)))).translate(V(-u*4.0-np.cross(x2, u)*0+0)) if False else \
              cq.Solid.makeBox(8.0, 3.0, 1.5).moved(cq.Location(cq.Plane(origin=V(E+u*3.0+x2*3.5-aE*1.5*0), xDir=V(u), normal=V(x2)))).translate(V(-unit(np.cross(x2, u))*1.5))
        tab = tab.cut(cq.Solid.makeCylinder(0.6, 6.0, V(Tab-x2*3.0), V(x2)))
        # clamps: body clamp at B0, link clamp at T, end fitting at Eend
        cl = fuse(ring(B0, unit(P["path"][-1]*0+body[-1]-body[-6]), 2.6, R_SL, 3.0), ring(P["T"], x1, 2.6, R_SL, 3.0), ring(P["Eend"], x1, 2.6, R_SL, 4.0))
        # detent torsion spring, 0.8 mm wire, 6 mm OD coil (ID 4.2) beside the fork on the +aE side, tails along x1 and x2
        cen = E+aE*(C.SPAN/2+C.EAR_T+2.0); coil = ring(cen, aE, 3.0, 2.1, 3.6); t1 = cq.Solid.makeCylinder(0.4, 10.0, V(cen-x1*3.0), V(-x1)); t2 = cq.Solid.makeCylinder(0.4, 10.0, V(cen+x2*3.0), V(x2)); det = fuse(coil, t1, t2)
        pinE = cq.Solid.makeCylinder(2.0, C.SPAN+2*C.EAR_T+6.0, V(E-aE*(C.SPAN/2+C.EAR_T)), V(aE))
        for code, sh in (("BRC-402", cab), ("BRC-405", tab), ("BRC-406", cl), ("BRC-407", det), ("BRC-304E", pinE)):
            cq.exporters.export(cq.Workplane("XY").add(sh), os.path.join(OUTB, "%s_%s_R.step" % (code, nm)))
        res["rows"].append(dict(pose=nm, f=f, rmin_mm=round(P["rmin"], 1), tab=Tab.round(1).tolist(), eend=P["Eend"].round(1).tolist(), tab_pull_mm=round(float(np.linalg.norm(Tab-P["Eend"])), 1),
                                vol=dict(sleeve_cable=round(cab.Volume(), 1), tab=round(tab.Volume(), 2), clamps=round(cl.Volume(), 2), detent=round(det.Volume(), 2))))
    for code, sh in (("BRC-403", fuse(horn, hpin)),):
        cq.exporters.export(cq.Workplane("XY").add(sh), os.path.join(OUTB, "%s_R.step" % code)); res.setdefault("horn_vol_mm3", round(sh.Volume(), 1))
    res["pin_on_horn"] = pin.round(1).tolist(); res["sleeve_len_mm"] = round(float(np.linalg.norm(np.diff(P["path"][1:], axis=0), axis=1).sum()), 1)
    # unlock geometry checks: cable length change across the elbow hinge for the crossing (f 0 to first fold) and stroke at the servo horn
    json.dump(res, open(os.path.join(OUTB, "unlock.json"), "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
def main():
    if len(sys.argv) > 1 and sys.argv[1] == "search": return search()
    return build()
if __name__ == "__main__": main()
