"""Brace search v2 for the rc8 down-lock: same kinematics/obstacles as rc8/brace.py, plus (1) rod-end heads: elbow zone needs RH+clr (SM4 head 14 mm = r7), (2) planarity: link directions must stay within OOP deg of one hinge plane at A (body frame) and at N (leg frame) so clevis + rod end replaces a ball joint, (3) the V+D design moment (97.3 N m) sets the force.
usage: SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.brace2 search <seed> | check"""
import sys, json, numpy as np
from scipy.spatial.distance import cdist
from .. import brace as B
RH = 7.5; OOP = 8.0; OOP_E = 9.0; M_DES = 97.3; FMAX = 1700.0
def planar_oop(d):
    d = np.asarray(d); u, s, vt = np.linalg.svd(d, full_matrices=False); a = vt[-1]; return float(np.degrees(np.arcsin(np.clip(np.abs(d@a).max(), 0, 1)))), a
def dirs(dz):
    d1 = []; d2 = []
    for f in B.FS:
        r = B.brace_pts(dz, f, -1 if f == 0 else 1)
        if r is None: return None
        p1, p2, E, N, D = r; a = E-dz["A"]; a /= np.linalg.norm(a); b = (E-N); b /= np.linalg.norm(b)
        d1.append(a); d2.append(B.unrot(N+b, f).reshape(-1)[-3:]-B.unrot(N, f).reshape(-1)[-3:])
    d2 = np.array(d2); d2 /= np.linalg.norm(d2, axis=1)[:, None]; return np.array(d1), d2
def evaluate2(x, detail=False, clr=2.0):
    base = B.evaluate(x, False, clr=clr)
    if base >= 1e5: return base
    dz = B.design(x); g = B.grid(); v = base
    # elbow head
    for f in B.FS:
        r = B.brace_pts(dz, f, -1 if f == 0 else 1)
        if r is None: return 1e5
        p1, p2, E, N, D = r; need = RH+clr if f >= 0.6 else RH+0.5
        sF = B.look(g, "sF", E[None])[0]; v += max(0, need-sF)*2
        if f >= 0.95: sI = B.look(g, "sI", E[None])[0]; v += max(0, sI+need)*2
        if f == 0: N0 = N; E0 = E
    # force at the design moment
    d2 = (N0-E0)/np.linalg.norm(N0-E0); arm = abs(B.kk@np.cross((N0-B.P)/1000, d2)); F = M_DES/max(arm, 1e-6)*1.0; v += max(0, F-FMAX)*0.05
    dd = dirs(dz)
    if dd is None: return 1e5
    o1, a1 = planar_oop(dd[0]); o2, _ = planar_oop(dd[1]); v += max(0, o1-OOP)*3+max(0, o2-OOP)*3
    d12 = []
    for f in B.FS:
        r = B.brace_pts(dz, f, -1 if f == 0 else 1); p1, p2, E, N, D = r
        x1 = E-dz["A"]; x1 /= np.linalg.norm(x1); z1 = a1-(a1@x1)*x1; z1 /= np.linalg.norm(z1); y1 = np.cross(z1, x1)
        w = N-E; w /= np.linalg.norm(w); d12.append([w@x1, w@y1, w@z1])
    o3, _ = planar_oop(np.array(d12)); v += max(0, o3-OOP_E)*3
    if detail: return dict(base=base, oop_anchor=o1, oop_collar=o2, oop_elbow=o3, F=F, arm=arm*1000)
    return v
def search(seed):
    from scipy.optimize import differential_evolution
    x0 = np.array(json.load(open("cadasm/g2/rc8/brace_design.json"))["x"])
    b = [(1640, 1850), (30, 125), (-90, 10), (0, 2*np.pi), (0.2, np.pi-0.2), (0, 2*np.pi), (0.3, 0.7)]
    res = differential_evolution(evaluate2, b, seed=seed, popsize=30, maxiter=250, tol=1e-9, polish=False, workers=1, updating="immediate", disp=False, x0=x0 if seed == 0 else None)
    print("seed", seed, "cost", res.fun, flush=True); json.dump(dict(x=res.x.tolist(), cost=float(res.fun)), open(f"/tmp/brace2_seed{seed}.json", "w"))
if __name__ == "__main__":
    if sys.argv[1] == "search": search(int(sys.argv[2]))
    else:
        x = np.array(json.load(open("cadasm/g2/rc8/brace_design.json"))["x"]); import time; t = time.time(); print(evaluate2(x, True), time.time()-t)
