"""Gas-spring assist search: fixed end A (body frame, mm), moving end B on the leg (leg frame = extended pose), Bansbach mini gas spring (ASSUMED centre-to-centre lengths: extended 2*stroke+26+16, compressed stroke+26+16; force progression 1.3 ASSUMED).
Torque about the skew axis must lie between L(psi) and U(psi) (ext/spring_bounds.py); body (capsule r_s) clear >= 1.0 mm of fixed hardware, shell inner surface, leg hardware (except near B), brace (3 poses, point cloud). usage: python3 -m cadasm.g2.rc8.fair.spring [seed]"""
import sys, os, json, numpy as np
from scipy.optimize import differential_evolution
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ext"))
from .lib import *
from .. import brace as B
import trimesh, cadquery as cq
A_PSI = np.linspace(0, Th, 40)
bd = json.load(open(os.path.join(os.path.dirname(__file__), "..", "ext", "spring_bounds.json"))); _psi = np.radians(bd["psi_deg"])
def prof(key): return [np.interp(A_PSI, _psi, bd[key][w]) for w in ("low", "up")]
LOW, UP = prof("f126_best")
ext_dir = os.path.join(os.path.dirname(__file__), "..", "..", "out", "oml3d", "gear_rc8", "brace3")
def brace_cloud():
    clouds = {}
    for pose, f in (("extended", 0.0), ("mid", None), ("stowed", 1.0)):
        pts = []
        for pn in ("BRC-101", "BRC-102", "BRC-201A", "BRC-201E", "BRC-201N", "BRC-301", "BRC-302", "BRC-303"):
            sh = cq.importers.importStep(os.path.join(ext_dir, f"{pn}_{pose}_R.step")).val(); v, t = sh.tessellate(0.1, 0.3)
            m = trimesh.Trimesh(np.array([[a.x, a.y, a.z] for a in v]), np.array(t)); pts.append(m.sample(3000))
        clouds[pose] = cKDTree(np.vstack(pts))
    return clouds
BC = None
def capsule_pts(A, Bp, n=9): return A+(Bp-A)*np.linspace(0, 1, n)[:, None]
NSP = int(os.environ.get('SP_N', '1'))
_BT = None
def brace_trees_cached():
    global _BT
    if os.environ.get('SP_BRACE', '1') != '1': return None
    if _BT is None:
        from .lib import brace_trees; _BT = brace_trees()
    return _BT
def decode(x):
    A = x[0:3]; s, rho, th = x[3], x[4], np.radians(x[5]); stroke, F1 = x[6], x[7]
    b0 = P+s*le+rho*(np.cos(th)*PA+np.sin(th)*PB); return A, b0, stroke, F1
def rk(v, a): return v*np.cos(a)+np.cross(kk, v)*np.sin(a)+kk*(kk@v)*(1-np.cos(a))
RS = float(os.environ.get('SP_RS', '4.0')); BUMP = float(os.environ.get('SP_BUMP', '0'))
def evaluate(x, detail=False, rs=None, cl=1.0):
    rs = RS if rs is None else rs
    A, b0, stroke, F1 = decode(x); pen = 0.0; d = dict()
    Le = 2*stroke+26+16; Lc = stroke+26+16
    Ts = []; Ls = []
    for a in A_PSI:
        Bp = P+rk(b0-P, a); dv = Bp-A; l = np.linalg.norm(dv); u = dv/l; Ls.append(l)
        Fx = F1*(1+0.3*np.clip((Le-l)/stroke, 0, 1))
        Ts.append(-Fx*(kk@np.cross(Bp-P, u))/1000.0)      # N m toward EXTENSION (spring pushes B away from A)
    Ts = np.array(Ts); Ls = np.array(Ls); d["T"] = Ts; d["L"] = Ls
    pen += 40*np.sum(np.clip(LOW-Ts, 0, None)**2)+40*np.sum(np.clip(Ts-UP, 0, None)**2)
    pen += 0.5*np.sum(np.clip(Ls-Le, 0, None)**2)+0.5*np.sum(np.clip(Lc-Ls, 0, None)**2)     # stay inside the stroke
    # clearance of the capsule centre line to everything at each pose
    cmin = 99.0; PHI = x[8] if len(x) > 8 else 0.0
    # spring body lines: single, or two parallel springs +-4.6 mm about the centre line (offset direction PHI in the plane normal to A->B at f=0)
    d0 = (P+(b0-P))-A; d0 /= np.linalg.norm(d0); e1 = np.cross(d0, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(d0, e1)
    off = [np.zeros(3)] if NSP == 1 else [4.6*(np.cos(PHI)*e1+np.sin(PHI)*e2), -4.6*(np.cos(PHI)*e1+np.sin(PHI)*e2)]
    bt = brace_trees_cached()
    for f in np.linspace(0, 1, 9):
        a = f*Th; Bp0 = P+rk(b0-P, a)
        for o in off:
            Ao = A+o; Bo = Bp0+rk(o, a); pts = capsule_pts(Ao, Bo, 12)
            c2 = min(look("sH", pts[2:-2]).min(), look("sBW", pts[2:-2]).min(), (-look("sI", pts[1:-1])+BUMP).min())
            cmin = min(cmin, c2-rs)
            ptsL = B.unrot(pts[:-3], f); sl = B.look(B.grid(), "sL", ptsL); cmin = min(cmin, sl.min()-rs)
            if bt is not None:
                ds, _ = bt[0].query(ptsL[1:]); dc, _ = bt[1].query(ptsL[1:]); cmin = min(cmin, float(ds.min())-rs, float(dc.min())-rs-4.0)
    if BC is not None:
        pass
    d["clear"] = cmin; pen += 20*max(0, cl-cmin)**2+ 0.02*np.trapezoid(np.clip(Ts, 0, None), A_PSI)
    d["E"] = float(np.trapezoid(np.clip(Ts, 0, None), A_PSI))
    return (pen, d) if detail else pen
if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    lo = P+np.array([-110.0, -60.0, -70.0]); hi = P+np.array([160.0, 70.0, 40.0])
    bnds = [(lo[0], hi[0]), (lo[1], hi[1]), (lo[2], hi[2]), (float(os.environ.get('SP_SMIN','20')), 170), (8, float(os.environ.get('SP_RMAX','22'))), (0, 360), (10, 50), (20, 110*NSP), (0, 2*np.pi)]
    r = differential_evolution(evaluate, bnds, seed=seed, maxiter=300, popsize=25, tol=1e-6, polish=False, workers=1, disp=False)
    pen, d = evaluate(r.x, True); print("seed", seed, "pen %.3f" % pen, "clear %.2f" % d["clear"], "E %.2f J" % d["E"], "x", np.round(r.x, 1).tolist())
    print("T", np.round(d["T"][::4], 2).tolist(), "\nlow", np.round(LOW[::4], 2).tolist(), "\nup", np.round(UP[::4], 2).tolist(), "\nlen", np.round(d["L"][::4], 1).tolist())
    json.dump(dict(x=r.x.tolist(), pen=pen), open("/tmp/spring_n%d_rs%g_b%g_%d.json" % (NSP, RS, BUMP, seed), "w"))
