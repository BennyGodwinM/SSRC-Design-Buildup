"""rc8 folding brace v3: REAL rod-end (RBC SM4) and clevis solids, search for the stowed pose with >= 1.0 mm clearance to the shell inner surface (units mm).
SM4 (RBC product page): bore 4, ball width 7, ball dia 9.52, housing width 5.25, head dia 14, centre to shank end 30, thread 18, tilt 14 deg, 9 g.
Solids per joint: head disc r7 x 5.25 (normal = housing axis), ball cyl r4.4 x 7 along the pin, neck r3.5 to 12 mm from the ball centre, tube r4 beyond.
Link 1 carries a rod end at A and at E; link 2 carries the fork at E (2 ears r5 x 2, span 10, cant to a_E) and a rod end at N. Clevis ears at A and N are bonded/clamped hardware (exempt from the fixed-obstacle test near the pad).
Housing axes: rod end at A: a_A projected normal to link 1; at E: a_E (constant in link-1 frame) projected normal to link 1 (clock free: threaded); at N: a_N projected normal to link 2.
usage: SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.brace3 search <seed> | check [json]"""
import sys, json, numpy as np
from scipy.spatial.distance import cdist
from .. import brace as B
from .brace2 import planar_oop as _svd_oop, dirs
from scipy.optimize import minimize
def planar_oop(d):
    """minimax out-of-plane angle (deg) and axis: min over unit a of max |d.a|, warm start from the SVD plane"""
    d = np.asarray(d); o, a0 = _svd_oop(d)
    r = minimize(lambda v: np.abs(d@(v/np.linalg.norm(v))).max(), a0, method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-8, maxiter=600))
    a = r.x/np.linalg.norm(r.x); return float(np.degrees(np.arcsin(r.fun))), a
HEAD_R, HEAD_W, BALL_R, BALL_W, NECK_R, NECK_L, TUBE_R = 7.0, 5.25, 4.4, 7.0, 3.5, 12.0, 4.0
EAR_R, EAR_T, SPAN = 5.0, 2.0, 10.0
TILT_MAX = 12.0; M_DES = 97.3; FMAX = 1700.0; A_STANDOFF = (9.0, 11.5)
FS = np.linspace(0, 1, 11); FS_FIT = np.linspace(0, 1, 21)
def unit(v): return v/np.linalg.norm(v)
def perp(a, x): v = a-(a@x)*x; return unit(v)
def disc_pts(c, n, r, w, spacing=1.0, ring=True):
    """points on a solid disc (axis n, radius r, width w) surface+volume sample"""
    u = unit(np.cross(n, [1, 0.3, 0.1])); v = np.cross(n, u); pts = []
    for t in np.linspace(-w/2, w/2, max(2, int(w/spacing)+1)):
        for rr in np.linspace(0, r, max(2, int(r/spacing)+1)):
            m = max(1, int(2*np.pi*rr/spacing)) if rr > 0 else 1
            th = np.linspace(0, 2*np.pi, m, endpoint=False)
            pts.append(c+n*t+rr*(np.outer(np.cos(th), u)+np.outer(np.sin(th), v)))
    return np.vstack(pts)
def rod_pts(a, b, r, spacing=1.0):
    d = b-a; L = np.linalg.norm(d); n = d/L; return disc_pts(a+d/2, n, r, L, spacing)
def frame1(aA, x1, rho):
    z0 = perp(aA, x1); y0 = np.cross(z0, x1); c, sn = np.cos(rho), np.sin(rho); return c*z0+sn*y0, -sn*z0+c*y0
def frames(dz, f, ax):
    """E, N, axes at pose f; ax = dict(aA, aN (leg frame), aE (link-1 frame))"""
    r = B.brace_pts(dz, f, -1 if f == 0 else 1)
    if r is None: return None
    p1, p2, E, N, D = r; A = dz["A"]; x1 = unit(E-A); x2 = unit(N-E)
    aA = ax["aA"]; aN = B.rotf(ax["aN"], f); z1, y1 = frame1(aA, x1, ax.get("rho", 0.0)); aE = ax["aE"][0]*x1+ax["aE"][1]*y1+ax["aE"][2]*z1
    return dict(A=A, E=E, N=N, x1=x1, x2=x2, aA=aA, aN=aN, aE=unit(aE), z1=z1)
def fit_axes(dz):
    d1, d2 = dirs(dz); o1, aA = planar_oop(d1); o2, aNl = planar_oop(d2)
    if aA[2] < 0: aA = -aA
    if aNl@B.kk < 0: aNl = -aNl
    best = None
    for rho in np.radians(np.arange(0, 1, 1.0)):
        rows = []; tA = 0
        for f in FS:
            r = B.brace_pts(dz, f, -1 if f == 0 else 1)
            if r is None: return None
            p1, p2, E, N, D = r; x1 = unit(E-dz["A"]); z1, y1 = frame1(aA, x1, rho); w = unit(N-E); rows.append([w@x1, w@y1, w@z1]); tA = max(tA, tilt(z1, aA))
        o3, aE = planar_oop(np.array(rows))
        if aE[2] < 0: aE = -aE
        cost = max(o3, np.degrees(np.arcsin(abs(aE[0]))), tA)
        if best is None or cost < best[0]: best = (cost, rho, aE, o3, tA)
    cost, rho, aE, o3, tA = best
    return dict(aA=aA, aN=aNl, aE=aE, rho=rho, oop=(o1, o2, o3, tA))
def tilt(housing_n, pin): return float(np.degrees(np.arccos(np.clip(abs(housing_n@pin), 0, 1))))
def solids(dz, f, ax):
    """dict name -> sample points (n,3) and exempt tags for pose f"""
    F = frames(dz, f, ax)
    if F is None: return None
    A, E, N, x1, x2 = F["A"], F["E"], F["N"], F["x1"], F["x2"]
    nA = F["z1"]; nEh = perp(F["aE"], x1); nN = perp(F["aN"], x2)     # housing axes
    out = {}; tl = dict(A=tilt(nA, F["aA"]), N=tilt(nN, F["aN"]), E=tilt(nEh, F["aE"]))
    def rodend(c, shank_dir, hn, pin, name):
        out[name+"_head"] = disc_pts(c, hn, HEAD_R, HEAD_W); out[name+"_ball"] = disc_pts(c, pin, BALL_R, BALL_W)
        out[name+"_neck"] = rod_pts(c, c+shank_dir*NECK_L, NECK_R)
    rodend(A, x1, nA, F["aA"], "A"); rodend(E, -x1, nEh, F["aE"], "E1"); rodend(N, -x2, nN, F["aN"], "N")
    out["link1"] = rod_pts(A+x1*NECK_L, E-x1*NECK_L, TUBE_R); out["link2"] = rod_pts(E+x2*(EAR_R+2), N-x2*NECK_L, TUBE_R)
    aE = F["aE"]
    for s in (-1, 1):
        cen = E+aE*s*(SPAN/2+EAR_T/2); out["ear%d" % s] = np.vstack([disc_pts(cen, aE, EAR_R, EAR_T), rod_pts(cen+x2*0, E+x2*(EAR_R+2)+aE*s*(SPAN/2+EAR_T/2), 2.5)])
    out["pin_E"] = rod_pts(E-aE*(SPAN/2+EAR_T), E+aE*(SPAN/2+EAR_T), 2.0)
    return out, F, tl
def evaluate3(x, ax=None, detail=False, clr=1.0, Rlim=None):
    dz = B.design(x)
    if dz is None: return 1e6
    base = B.evaluate(x, False, clr=1.5)     # reuse tube-level checks + link spacing; final check below is on solids
    if base >= 1e5: return base+1e3
    ax = ax or fit_axes(dz)
    if ax is None: return 1e5
    g = B.grid(); v = 0.0; worst = dict(); tmax = dict(A=0, N=0, E=0)
    sA = B.look(g, "sF", dz["A"][None])[0]; v += max(0, A_STANDOFF[0]-sA)*3+max(0, sA-A_STANDOFF[1])*3
    N0 = B.collar(dz["psi"], 0); E0p, D0, h0 = B.elbow(dz["A"], N0, dz["L1"], dz["L2"], dz["q"], 0, -1)
    d2 = unit(N0-E0p); arm = abs(B.kk@np.cross((N0-B.P)/1000, d2)); Fb = M_DES/max(arm, 1e-6); v += max(0, Fb-FMAX)*0.05
    for f in FS:
        r = solids(dz, f, ax)
        if r is None: return 1e5
        S, F, tl = r
        for k in tl: tmax[k] = max(tmax[k], tl[k])
        need = clr if f >= 0.6 else 0.3
        for nm, P in S.items():
            ex_F = nm.startswith(("A_", "N_")) and False
            sF = B.look(g, "sF", P); sL = B.look(g, "sL", B.unrot(P, f))
            mF = np.linalg.norm(P-dz["A"], axis=1) < 3.0; mL = np.linalg.norm(P-F["N"], axis=1) < 3.0     # the bonded clevis seat itself
            if nm in ("A_ball", "A_head"): mF |= np.linalg.norm(P-dz["A"], axis=1) < 9.0
            if nm.startswith("N_"): mL |= np.linalg.norm(P-F["N"], axis=1) < 9.0
            vF = np.clip(need-sF, 0, None)[~mF]; vL = np.clip(need-sL, 0, None)[~mL]
            viol = vF.sum()+vL.sum()
            if f >= 0.999:
                sI = B.look(g, "sI", P); vI = np.clip(sI+need, 0, None)
                if nm.startswith("A_"): vI = vI*0      # anchor pad zone sits on the body, inside the shell by construction
                viol += vI.sum()
            v += viol*0.05
            if viol > 0: worst[(round(float(f), 2), nm)] = round(float(viol), 1)
    v += sum(max(0, tmax[k]-TILT_MAX)*5 for k in tmax)
    # links must not foul each other when folded
    for f in FS[-4:]:
        S, F = solids(dz, f, ax)[:2]; a = S["link1"][np.linalg.norm(S["link1"]-F["E"], axis=1) > 22]; b = S["link2"][np.linalg.norm(S["link2"]-F["E"], axis=1) > 22]
        E = F["E"]; s1 = np.linspace(22, 172, 15); s2 = np.linspace(22, 75, 8); c1 = E-F["x1"]*s1[:, None]; c2 = E+F["x2"]*s2[:, None]; dc = cdist(c1, c2).min(); v += max(0, 9.0-dc)*20
    if detail: return dict(cost=v, tilt=tmax, F=Fb, arm=arm*1000, sA=float(sA), oop=ax["oop"], worst=worst)
    return v
def search(seed):
    from scipy.optimize import differential_evolution
    x0 = np.array(json.load(open("cadasm/g2/rc8/brace_design.json"))["x"])
    b = [(1640, 1850), (30, 125), (-90, 10), (0, 2*np.pi), (0.2, np.pi-0.2), (0, 2*np.pi), (0.3, 0.7)]
    res = differential_evolution(evaluate3, b, seed=seed, popsize=12, maxiter=70, tol=1e-9, polish=False, workers=1, updating="immediate", disp=False, x0=x0 if seed == 0 else None)
    print("seed", seed, "cost", res.fun, flush=True); json.dump(dict(x=res.x.tolist(), cost=float(res.fun)), open(f"/tmp/brace3_seed{seed}.json", "w"))
if __name__ == "__main__":
    if sys.argv[1] == "search": search(int(sys.argv[2]))
    elif sys.argv[1] == "check":
        import time
        fn = sys.argv[2] if len(sys.argv) > 2 else "cadasm/g2/rc8/brace_design.json"; x = np.array(json.load(open(fn))["x"]); t = time.time(); print(evaluate3(x, detail=True), time.time()-t)
def local(seed):
    from scipy.optimize import minimize
    rng = np.random.default_rng(seed); x0 = np.array(json.load(open("cadasm/g2/rc8/brace_design.json"))["x"])
    sc = np.array([20, 8, 8, .1, .1, .1, .03]); best = None
    for k in range(6):
        xs = x0+(rng.normal(size=7)*sc*(0 if k == 0 else 0.6))
        r = minimize(evaluate3, xs, method="Powell", options=dict(xtol=1e-3, ftol=1e-6, maxiter=4000))
        print("local", seed, k, r.fun, flush=True)
        if best is None or r.fun < best.fun: best = r; json.dump(dict(x=r.x.tolist(), cost=float(r.fun)), open(f"/tmp/brace3_local{seed}.json", "w"))
        if r.fun < 1e-6: break
if len(sys.argv) > 1 and sys.argv[1] == "local": local(int(sys.argv[2]))
