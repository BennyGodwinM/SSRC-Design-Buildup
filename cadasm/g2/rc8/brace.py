"""rc8 folding down-lock brace MG-106 (two links 8 x 1, rod-end at the anchor A and at a collar on the leg, hinge at the elbow E). Units mm.
Kinematics: leg (and collar) rotate about the skew axis (P, kk) by f*Th, f = 0 extended ... 1 stowed. Elbow offset from the A-N line along e = unit(q minus its component along A-N); at f = 0 the elbow is over-centre by e0 on the -e side (stop), after the unlock it folds to +e.
search: python3 -m cadasm.g2.rc8.brace search   (needs /tmp/brace_grid.npz from brace_grid)"""
import numpy as np, json, sys
from . import shell as S
P = S.P; kk = S.kk; Th = S.Th; le = (S.We-P)/np.linalg.norm(S.We-P); S_N = 209.0; RHO = 10.0; RT = 4.0; E0 = 2.0
F_PROOF = np.array([0, 257, 578.0]); TC = S.We+np.array([0, 0, -25.0]); M_PROOF = float(abs(kk@np.cross((TC-P)/1000, F_PROOF)))   # N m about the skew axis
def rotf(v, f):
    th = f*Th; return v*np.cos(th)+np.cross(kk, v)*np.sin(th)+kk*(kk@v)*(1-np.cos(th))
def perp_basis():
    a = np.cross(le, [0, 0, 1.0]); a /= np.linalg.norm(a); b = np.cross(le, a); return a, b
PA, PB = perp_basis()
def collar(psi, f):
    m = np.cos(psi)*PA+np.sin(psi)*PB; return P+S_N*rotf(le, f)+RHO*rotf(m, f)
def elbow(A, N, L1, L2, q, f, sgn):
    d = N-A; D = np.linalg.norm(d); dh = d/D; a = (L1**2-L2**2+D**2)/(2*D); h2 = L1**2-a**2
    if h2 < 0 or D > L1+L2 or D < abs(L1-L2): return None, D, 0.0
    e = q-(q@dh)*dh; e /= np.linalg.norm(e); h = np.sqrt(h2); return A+a*dh+sgn*h*e, D, h
def design(x):
    A = x[0:3]; psi = x[3]; q = np.array([np.sin(x[4])*np.cos(x[5]), np.sin(x[4])*np.sin(x[5]), np.cos(x[4])]); r = x[6]
    N0 = collar(psi, 0.0); D0 = np.linalg.norm(N0-A); Lt = 2*np.sqrt((D0/2)**2+E0**2)
    # L1+L2 = 2*sqrt((D0/2)^2+e0^2) approx for equal; for unequal keep total and set h0 = E0 numerically
    L1 = r*Lt*1.0; L2 = Lt-L1
    # adjust total so that the elbow offset at f=0 equals E0
    from scipy.optimize import brentq
    def h0(T): 
        l1 = r*T; l2 = T-l1; a = (l1**2-l2**2+D0**2)/(2*D0); v = l1**2-a**2; return np.sqrt(max(v, 0))-E0
    try: T = brentq(h0, D0+1e-6, D0*1.5)
    except Exception: return None
    return dict(A=A, psi=psi, q=q, L1=r*T, L2=T-r*T, D0=D0)
def brace_pts(dz, f, sgn, n=4.0):
    A, q, L1, L2 = dz["A"], dz["q"], dz["L1"], dz["L2"]; N = collar(dz["psi"], f); E, D, h = elbow(A, N, L1, L2, q, f, sgn)
    if E is None: return None
    p1 = A+(E-A)*np.linspace(0, 1, max(3, int(L1/n)))[:, None]; p2 = E+(N-E)*np.linspace(0, 1, max(3, int(L2/n)))[:, None]; return p1, p2, E, N, D
FS = np.linspace(0, 1, 11)
_G = None
def grid():
    global _G
    if _G is None:
        z = np.load("/tmp/brace_grid.npz"); _G = dict(sI=z["sI"], sF=z["sF"], sL=z["sL"], org=z["org"], h=float(z["h"]))
    return _G
def look(g, key, pts):
    i = np.round((pts-g["org"])/g["h"]-0.5).astype(int); sh = g[key].shape; out = np.full(len(pts), 99.0, np.float32)
    ok = (i >= 0).all(1) & (i < np.array(sh)).all(1); ii = i[ok]; out[ok] = g[key][ii[:, 0], ii[:, 1], ii[:, 2]]; return out
def unrot(pts, f):
    v = pts-P; th = -f*Th; k = kk
    return P+v*np.cos(th)+np.cross(k, v)*np.sin(th)+np.outer(v@k, k)*(1-np.cos(th))
def evaluate(x, detail=False, clr=2.0):
    dz = design(x)
    if dz is None: return 1e6
    g = grid(); viol = 0.0; rows = []
    # arm and force at f = 0 (lock), link 2 force line
    sg = -1
    N0 = collar(dz["psi"], 0); E0p, D0, h0 = elbow(dz["A"], N0, dz["L1"], dz["L2"], dz["q"], 0, -1)
    d2 = (N0-E0p)/np.linalg.norm(N0-E0p); arm = abs(kk@np.cross((N0-P)/1000, d2)); Fb = M_PROOF/max(arm, 1e-6)
    viol += max(0, Fb-1200.0)*0.05
    sA = look(g, 'sF', dz['A'][None])[0]; sAI = look(g, 'sI', dz['A'][None])[0]
    viol += max(0, 3-sA)*2+max(0, sA-9)*2+max(0, sAI+5)*2   # anchor pad: 3-9 mm off a fixed surface, inside the shell
    for f in FS:
        sgn = -1 if f == 0 else 1
        r = brace_pts(dz, f, sgn)
        if r is None: return 1e5+viol+ (1 if f == 0 else 0)
        p1, p2, E, N, D = r; pts = np.vstack([p1, p2]); near_end = np.r_[np.linalg.norm(p1-dz["A"], axis=1) < 16, np.linalg.norm(p2-N, axis=1) < 16]
        need = RT+clr if f >= 0.6 else RT+0.5
        sF = look(g, "sF", pts); viol += np.clip(need-sF, 0, None)[~(np.linalg.norm(pts-dz["A"], axis=1) < 16)].sum()*0.2
        sL = look(g, "sL", unrot(pts, f)); viol += np.clip(need-sL, 0, None)[~near_end].sum()*0.2
        if f >= 0.95:
            sI = look(g, "sI", pts); viol += np.clip(sI+need, 0, None).sum()*0.2      # inside inner volume by RT+clr (sI negative inside)
        # two links must not pile on each other over the last part of the fold
        if f >= 0.6:
            from scipy.spatial.distance import cdist
            a = p1[np.linalg.norm(p1-E, axis=1) > 20]; b = p2[np.linalg.norm(p2-E, axis=1) > 20]
            if len(a) and len(b): viol += max(0, 2*RT+1.0-cdist(a, b).min())*3
        rows.append((float(f), float(D)))
    if detail: return dict(dz=dz, arm_mm=arm*1000, F_N=Fb, rows=rows, viol=viol)
    return viol
def search(seed=0, pop=40, it=300):
    from scipy.optimize import differential_evolution
    b = [(1640, 1850), (30, 125), (-90, 10), (0, 2*np.pi), (0.2, np.pi-0.2), (0, 2*np.pi), (0.3, 0.7)]
    res = differential_evolution(evaluate, b, seed=seed, popsize=pop, maxiter=it, tol=1e-9, polish=False, workers=1, updating="immediate", disp=False); return res
if __name__ == "__main__":
    if sys.argv[1] == "search":
        import time; t = time.time(); seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        r = search(seed=seed, pop=60, it=400); d = evaluate(r.x, True)
        print(seed, "cost", r.fun, "time", time.time()-t); print(json.dumps(dict(x=list(r.x), arm=d and d["arm_mm"], F=d and d["F_N"]), default=float))
        json.dump(dict(x=list(r.x), cost=float(r.fun)), open("/tmp/w/brace_best_%d.json" % seed, "w"))

# ---- planar variant: anchor in the plane through the collar circle, normal kk, so all three hinge axes are parallel to kk (revolute joints only)
CLR = 1.5
_e1 = np.cross(kk, [1.0, 0, 0]); _e1 /= np.linalg.norm(_e1); _e2 = np.cross(kk, _e1)
def planar_to_full(y):
    u, v, psi, phi, r = y; w = (collar(psi, 0.0)-P)@kk; A = P+w*kk+u*_e1+v*_e2; q = np.cos(phi)*_e1+np.sin(phi)*_e2
    return np.array([A[0], A[1], A[2], psi, np.arccos(q[2]), np.arctan2(q[1], q[0]) % (2*np.pi), r])
def evaluate_planar(y):
    global RHO
    RHO = y[5]; return evaluate(planar_to_full(y[:5]), clr=CLR)
def search_planar(seed=0, pop=60, it=400):
    from scipy.optimize import differential_evolution
    b = [(-250, 250), (-250, 250), (0, 2*np.pi), (0, 2*np.pi), (0.3, 0.75), (9.0, 16.0)]
    return differential_evolution(evaluate_planar, b, seed=seed, popsize=pop, maxiter=it, tol=1e-9, polish=False, updating="immediate", disp=False)
if __name__ == "__main__" and sys.argv[1] == "planar":
    seed = int(sys.argv[2]); r = search_planar(seed); RHO = r.x[5]; x = planar_to_full(r.x[:5]); d = evaluate(x, True, clr=CLR); x = np.r_[x, RHO]
    print(seed, "cost", r.fun); print(json.dumps(dict(x=list(x), arm=d and d["arm_mm"], F=d and d["F_N"]), default=float)); json.dump(dict(x=list(x), cost=float(r.fun)), open("/tmp/w/planar_best_%d.json" % seed, "w"))
