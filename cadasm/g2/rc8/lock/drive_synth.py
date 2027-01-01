"""rc8 retract drive synthesis (thread "Design gear retract drive linkage"). Spatial RSSR: servo crank (radius rc about the X10 shaft axis) -> ball link L -> drive arm (radius ra, coaxial with the leg skew axis, free on the pivot collar) -> slot/pin lost motion -> leg.
Arm angle psi: 0 = leg at the down stop, -25 deg = drive rest (lost motion, leg fixed), psi = leg angle phi for psi >= 0 up to Th = 113.16 deg (stowed). R(psi) = T_arm/T_servo = |dphi_crank/dpsi| (virtual work).
Demand: see demand(). Clearance: brace_grid lookups (sI < 0 inside the shell, sF fixed hardware, sL leg hardware in leg frame). usage (env as drive_link.py): python3 -m cadasm.g2.rc8.lock.drive_synth [search|eval file]"""
import os, sys, json, numpy as np
from .. import brace as B, shell as S
from . import unlock_rc8 as U
P = np.array(S.P); kk = np.array(S.kk); Th = float(S.Th); We = np.array(S.We); PSI0 = np.radians(-25.0)
TS = 1.029; TS84 = 1.127; ETA = 0.90; DERATE = 0.80
PSI = np.linspace(PSI0, Th, 60); PHI = np.clip(PSI, 0, Th)
def rotk(v, a): return v*np.cos(a)+np.cross(kk, v)*np.sin(a)+kk*(kk@v)*(1-np.cos(a))
def demand(V=140.0, kaero=1.52, fr=0.2, m=0.30, sl=0.63, CdAw=0.0010, CdAl=0.0005, rho=1.225):
    """torque about the skew axis (N m), extension (+) positive resisting: aero opposes extension (leg swings aft = stow), gravity assists extension. Retraction: gravity + friction only (aero assists, ignored)."""
    q = 0.5*rho*(V*0.5144)**2; ext = []; ret = []
    for a in PHI:
        rw = rotk(We-P, a)/1000; Fw = q*CdAw*np.array([1.0, 0, 0]); Fl = q*CdAl*np.array([1.0, 0, 0])
        Ma = kaero*(np.cross(rw, Fw)+np.cross(rw*0.5, Fl))@kk; Mg = np.cross(rw*sl, [0, 0, -m*9.81])@kk
        ext.append(max(0.0, Ma-(-Mg))+fr); ret.append(max(0.0, -Mg)+fr)
    return np.array(ext), np.array(ret)
_ctx = {}
def ctx():
    if not _ctx:
        dz, ax, ctr, nax, face = U.setup(); g = B.grid(); _ctx.update(face=face, nax=nax, g=g, ctr=ctr)
        u1 = (P-face); u1 = u1-(u1@nax)*nax; u1 /= np.linalg.norm(u1); _ctx.update(u1=u1, u2=np.cross(nax, u1))
        a1 = np.cross(kk, [0, 0, 1.0]); a1 /= np.linalg.norm(a1); _ctx.update(a1=a1, a2=np.cross(kk, a1))
        _ctx["ext"], _ctx["ret"] = demand(); _ctx["ext0"] = _ctx["ext"]
    return _ctx
def kin(x, c=None):
    """x = [h, ra, alpha0, g, rc, L, branch(+-1)]; returns arm tip Q(psi), crank angle phi(psi), crank tip, or None"""
    c = c or ctx(); h, ra, al, gg, rc, L, br = x; al = np.radians(al)
    Q = np.array([P+h*kk+ra*(np.cos(al+p)*c["a1"]+np.sin(al+p)*c["a2"]) for p in PSI])
    S0 = c["face"]+gg*c["nax"]; d = Q-S0; dn = d@c["nax"]; dp = d-np.outer(dn, c["nax"]); rho = np.linalg.norm(dp, axis=1)
    Kc = (np.sum(d*d, 1)+rc*rc-L*L)/(2*rc)   # Q-S0 . e(phi) ... includes normal comp: |Q-C|^2 = |d|^2 + rc^2 - 2 rc dp.e
    cosv = Kc/rho
    if (np.abs(cosv) > 0.985).any(): return None
    gam = np.arctan2(dp@c["u2"], dp@c["u1"]); phi = gam+br*np.arccos(cosv); phi = np.unwrap(phi)
    C = S0+rc*(np.cos(phi)[:, None]*c["u1"]+np.sin(phi)[:, None]*c["u2"])
    return Q, phi, C, S0
def evaluate(x, detail=False):
    c = ctx(); k = kin(x, c)
    if k is None: return 1e6 if not detail else None
    Q, phi, C, S0 = k; dphi = np.gradient(phi, PSI)
    if not (np.all(dphi > 0) or np.all(dphi < 0)): return 5e5 if not detail else None
    R = np.abs(dphi); rng = np.ptp(np.degrees(phi)); cab = abs(np.degrees(phi[np.argmin(abs(PSI))]-phi[0]))
    viol = max(0, rng-112.0)*0.5+max(0, 29.0-cab)*0.5
    L = x[5]; rc = x[4]; ra = x[1]; h = x[0]; P_h = P+h*kk
    need = c["ext"]*1.25; m_ext = ETA*DERATE*TS*R/np.maximum(need/1.25, 1e-3)
    m_ret = ETA*DERATE*TS*R/np.maximum(c["ret"], 1e-3)
    mm = np.minimum(m_ext, m_ret); worst = float(mm[PSI >= 0].min()); viol += 0
    ld = (Q-C)/L; oop = np.maximum(np.abs(ld@kk), np.abs(ld@c['nax'])); viol += max(0, oop.max()-0.42)*100
    g = c["g"]; clr = []
    for i in range(len(PSI)):
        f = PHI[i]/Th; ph = np.linspace(0, 1, 7)[:, None]
        arm = P_h+(Q[i]-P_h)*ph; crank = S0+(C[i]-S0)*ph; link = C[i]+(Q[i]-C[i])*np.linspace(0.08, 0.92, 14)[:, None]
        ends = np.vstack([Q[i][None], C[i][None]])
        arm = arm[np.linalg.norm(np.cross(arm-P, kk), axis=1) > 5.5]; crank = crank[np.linalg.norm(np.cross(crank-S0, c['nax']), axis=1) > 4.0]
        if len(arm) == 0: arm = Q[i][None]
        if len(crank) == 0: crank = C[i][None]
        for pts, rad, key in ((link, 1.0, 'link'), (ends, 1.8, 'ball'), (arm, 1.0, 'arm'), (crank, 1.0, 'crank')):
            sI = B.look(g, "sI", pts); sF = B.look(g, "sF", pts); sL = B.look(g, "sL", B.unrot(pts, f))
            cl_I = float((-sI-rad).min()); cl_F = float((sF-rad).min()) if key != 'crank' else 9.0; cl_L = float((sL-rad).min())
            clr.append((PSI[i], key, cl_I, cl_F, cl_L))
    cI = min(r[2] for r in clr); cF = min(r[3] for r in clr); cL = min(r[4] for r in clr)
    viol += max(0, 1.0-cI)*40+max(0, -0.5-cF)*40+max(0, 0.0-cL)*20
    cost = viol-min(worst, 1.25)*3
    if detail: return dict(oop=float(oop.max()), cost=cost, worst_margin_ratio=worst, crank_range_deg=rng, cable_deg=cab, clr_shell=cI, clr_fixed=cF, clr_leg=cL, R=R, phi=np.degrees(phi), psi=np.degrees(PSI), m_ext=m_ext, m_ret=m_ret, Q=Q, C=C, S0=S0, clr=clr)
    return cost
BOUNDS = [(-12, 12), (4, 25), (0, 360), (0, 3.0), (4, 9), (15, 70), (-1, 1)]
def search(seed=0, it=120):
    from scipy.optimize import differential_evolution
    def f(v): 
        x = list(v); x[6] = 1.0 if v[6] >= 0 else -1.0; return evaluate(x)
    r = differential_evolution(f, BOUNDS, seed=seed, maxiter=it, popsize=25, tol=1e-6, polish=False, workers=1, disp=False)
    x = list(r.x); x[6] = 1.0 if x[6] >= 0 else -1.0; return x, r.fun
if __name__ == "__main__":
    if sys.argv[1] == "search":
        seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        x, fun = search(seed); d = evaluate(x, True)
        print(json.dumps(dict(x=x, cost=fun, worst=d and d["worst_margin_ratio"], rng=d and d["crank_range_deg"], shell=d and d["clr_shell"], fixed=d and d["clr_fixed"], leg=d and d["clr_leg"])))
        json.dump(dict(x=x, cost=float(fun)), open("/tmp/drive_x_%d.json" % seed, "w"))
