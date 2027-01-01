"""rc8 second retract servo: bay search + spatial RSSR synthesis for servo S2 placed anywhere (free volume from bay_free.py), coaxial arm on the leg skew axis.
Servo frame: S0 = shaft axis point on the case end face, n = shaft axis (away from case), e1 = 30 mm dimension direction (shaft 6.0 mm from one short end: case spans e1 -6..+24), e2 = 10 mm dimension (+-5), case extends -n 0..depth (33.5 X10 Pro, 27.5 X12).
usage: python3 -m cadasm.g2.rc8.lock.drive2 search SEED [tag] | eval file"""
import sys, json, numpy as np
from scipy.ndimage import distance_transform_edt as edt
from .. import brace as B, shell as S
from . import drive_synth as D
P, kk, Th, PSI, PHI = D.P, D.kk, D.Th, D.PSI, D.PHI
c0 = D.ctx(); A1, A2 = c0["a1"], c0["a2"]; EXT = c0["ext"]; RET = c0["ret"]
K = D.ETA*D.DERATE*D.TS
_fz = np.load("/tmp/bay_free.npz"); _free = _fz["free"]; _org = _fz["org"]
_dfree = (edt(_free)-edt(~_free)).astype(np.float32)
def dfree(pts):
    i = np.round((pts-_org)/1.0-0.5).astype(int); out = np.full(len(pts), -9.0, np.float32)
    ok = (i >= 0).all(1) & (i < np.array(_free.shape)).all(1); ii = i[ok]; out[ok] = _dfree[ii[:, 0], ii[:, 1], ii[:, 2]]; return out
def frame(s):
    """s = [x,y,z,th,ph,be] -> S0, n, e1, e2"""
    S0 = np.array(s[:3]); th, ph, be = np.radians(s[3:6])
    n = np.array([np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph), np.cos(th)])
    t = np.cross(n, [0, 0, 1.0]); 
    if np.linalg.norm(t) < 1e-6: t = np.cross(n, [1.0, 0, 0])
    t /= np.linalg.norm(t); t2 = np.cross(n, t); e1 = np.cos(be)*t+np.sin(be)*t2; e2 = np.cross(n, e1); return S0, n, e1, e2
def box_pts(fr, depth=33.5, step=3.0, pad=0.0):
    S0, n, e1, e2 = fr
    d = np.linspace(0, depth, max(2, int(depth/step)+1)); a = np.linspace(-6, 24, 11); b = np.linspace(-5, 5, 3)
    G = np.array(np.meshgrid(d, a, b, indexing="ij")).reshape(3, -1).T
    return S0-np.outer(G[:, 0], n)+np.outer(G[:, 1], e1)+np.outer(G[:, 2], e2)
def kin(x, fr, Rshift=0):
    """x = [h, ra, alpha0, gg, rc, L, br]; crank plane at gg above the case face"""
    h, ra, al, gg, rc, L, br = x; al = np.radians(al); S0, n, e1, e2 = fr; S0 = S0+gg*n
    Q = np.array([P+h*kk+ra*(np.cos(al+p)*A1+np.sin(al+p)*A2) for p in PSI])
    d = Q-S0; dn = d@n; dp = d-np.outer(dn, n); rho = np.linalg.norm(dp, axis=1)
    L = float(np.sqrt(np.mean(np.sum(d*d, 1))))+L   # x[5] is now an offset from the RMS distance
    Kc = (np.sum(d*d, 1)+rc*rc-L*L)/(2*rc); cosv = Kc/rho
    if (np.abs(cosv) > 0.985).any() or (rho < 1e-6).any(): return None
    gam = np.arctan2(dp@e2, dp@e1); phi = np.unwrap(gam+br*np.arccos(cosv))
    C = S0+rc*(np.cos(phi)[:, None]*e1+np.sin(phi)[:, None]*e2); return Q, phi, C, S0, L
def clear_moving(x, fr, Q, C, S0):
    g = c0["g"]; h, ra, rc = x[0], x[1], x[4]; P_h = P+h*kk; n = fr[1]; out = []
    for i in range(len(PSI)):
        f = PHI[i]/Th; ph = np.linspace(0, 1, 7)[:, None]
        arm = P_h+(Q[i]-P_h)*ph; crank = S0+(C[i]-S0)*ph; link = C[i]+(Q[i]-C[i])*np.linspace(0.08, 0.92, 14)[:, None]; ends = np.vstack([Q[i][None], C[i][None]])
        arm = arm[np.linalg.norm(np.cross(arm-P, kk), axis=1) > 5.5]; crank = crank[np.linalg.norm(np.cross(crank-S0, n), axis=1) > 2.0]
        if len(arm) == 0: arm = Q[i][None]
        if len(crank) == 0: crank = C[i][None]
        for pts, rad, key in ((link, 1.0, 'link'), (ends, 1.8, 'ball'), (arm, 1.0, 'arm'), (crank, 1.0, 'crank')):
            sI = B.look(g, "sI", pts); sF = B.look(g, "sF", pts); sL = B.look(g, "sL", B.unrot(pts, f))
            out.append((PSI[i], key, float((-sI-rad).min()), float((sF-rad).min()), float((sL-rad).min())))
    return out
def evaluate(v, R1=None, detail=False, clmin=1.0):
    fr = frame(v[:6]); x = list(v[6:13]); x[6] = 1.0 if x[6] >= 0 else -1.0
    bp = box_pts(fr); viol = max(0.0, 0.5-float(dfree(bp).min()))*30
    k = kin(x, fr)
    if k is None: return 1e6 if not detail else None
    Q, phi, C, S0, Lact = k; dphi = np.gradient(phi, PSI)
    if not (np.all(dphi > 0) or np.all(dphi < 0)): return 5e5 if not detail else None
    R = np.abs(dphi); rng = np.ptp(np.degrees(phi)); viol += max(0, rng-112.0)*0.5
    Rt = R if R1 is None else R+R1; mk = PSI >= 0
    m = K*Rt/np.maximum(EXT, 1e-3); mr = K*Rt/np.maximum(RET, 1e-3); worst = float(np.minimum(m, mr)[mk].min())
    ld = (Q-C)/np.linalg.norm(Q-C, axis=1)[:, None]; x = x[:5]+[Lact]+x[6:]; oop = np.maximum(np.abs(ld@kk), np.abs(ld@fr[1])); viol += max(0, oop.max()-0.42)*100
    clr = clear_moving(x, fr, Q, C, S0); cI = min(r[2] for r in clr); cF = min(r[3] for r in clr); cL = min(r[4] for r in clr)
    viol += max(0, clmin-cI)*40+max(0, clmin-cF)*40+max(0, 0.0-cL)*20
    cost = viol-min(worst, 1.6)*3
    if detail: return dict(cost=cost, worst=worst, rng=rng, oop=float(oop.max()), clI=cI, clF=cF, clL=cL, box_d=float(dfree(bp).min()), R=R, phi=np.degrees(phi), Q=Q, C=C, S0=S0, fr=fr, x=x)
    return cost
BOUNDS = [(1650, 2100), (40, 140), (-80, 5), (0, 180), (0, 360), (0, 360), (-12, 12), (4, 25), (0, 360), (1.8, 3.0), (4, 10), (-14, 14), (-1, 1)]
def R1_of(x1):
    d = D.evaluate(x1, True); return d["R"]
def search(seed, R1=None, it=150):
    from scipy.optimize import differential_evolution
    r = differential_evolution(lambda v: evaluate(v, R1), BOUNDS, seed=seed, maxiter=it, popsize=18, tol=1e-7, polish=False, disp=False); return list(r.x), r.fun

def to_params(S0, n, e1):
    th = np.degrees(np.arccos(np.clip(n[2], -1, 1))); ph = np.degrees(np.arctan2(n[1], n[0])) % 360
    n = n/np.linalg.norm(n)
    if abs(n[2]) > 0.9999: n = n+np.array([1e-3, 0, 0]); n /= np.linalg.norm(n); th = np.degrees(np.arccos(np.clip(n[2], -1, 1))); ph = np.degrees(np.arctan2(n[1], n[0])) % 360
    t = np.cross(n, [0, 0, 1.0]); t /= np.linalg.norm(t); t2 = np.cross(n, t); be = np.degrees(np.arctan2(e1@t2, e1@t)) % 360
    return [*S0, th, ph, be]
def seeds_from_boxes(fn, depth=33.5, num=400, rng=None):
    ok = np.load(fn); rng = rng or np.random.default_rng(0); out = []
    dv = P-ok[:, :3]; dv /= np.linalg.norm(dv, axis=1)[:, None]; ok = ok[np.abs(np.einsum('ij,ij->i', ok[:, 3:12].reshape(-1, 3, 3)[:, :, 2], dv)) < 0.3]
    for i in rng.integers(len(ok), size=num):
        cen = ok[i, :3]; Rm = ok[i, 3:12].reshape(3, 3); sn = rng.choice([-1, 1]); se = rng.choice([-1, 1])
        n = sn*Rm[:, 2]; e1 = se*Rm[:, 0]; S0 = cen+n*depth/2-9*e1; out.append(to_params(S0, n, e1))
    return out
def search_seeded(seed, R1=None, fn="/tmp/bay_ok2_33.npy", it=120, pop=16):
    from scipy.optimize import differential_evolution
    rng = np.random.default_rng(seed); npop = pop*len(BOUNDS); fr = seeds_from_boxes(fn, num=npop, rng=rng)
    init = np.array([[*f, *[rng.uniform(a, b) for a, b in BOUNDS[6:]]] for f in fr])
    for j, (a, b) in enumerate(BOUNDS): init[:, j] = np.clip(init[:, j], a, b)
    r = differential_evolution(lambda v: evaluate(v, R1), BOUNDS, seed=seed, maxiter=it, popsize=pop, init=init, tol=1e-7, polish=False, disp=False); return list(r.x), r.fun

if __name__ == "__main__":
    if sys.argv[1] == "search":
        seed = int(sys.argv[2]); tag = sys.argv[3] if len(sys.argv) > 3 else "s2"
        x1 = json.load(open("/tmp/x1.json"))["x"] if len(sys.argv) > 4 else None
        R1 = R1_of(np.array(x1)) if x1 else None
        v, f = search_seeded(seed, R1); d = evaluate(v, R1, True)
        json.dump(dict(v=v, cost=float(f)), open("/tmp/%s_%d.json" % (tag, seed), "w"))
        print(seed, f, d and dict(worst=d["worst"], rng=d["rng"], clI=d["clI"], clF=d["clF"], clL=d["clL"], box=d["box_d"], oop=d["oop"]))
