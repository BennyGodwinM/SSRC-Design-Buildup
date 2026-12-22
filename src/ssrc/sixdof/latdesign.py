"""Lateral SAS gain design against the 6-DOF sim's OWN linearisation (so the stability-axis rotation at high alpha and the CG-dependent derivatives are included).
Control law (no rudder): da = -(Kp p_f + Kip xi) + Kr (r_f - xw);  p_f, r_f: 400 rad/s gyro lag, xi' = p_f - 0.01 xi, xw' = (r_f - xw)/1 s; servo 150 rad/s 2nd order + 7.5 ms delay (first-order Pade)."""
import numpy as np, json, os, sys
from scipy.optimize import differential_evolution
from .sim import Sim
from .analysis import linearize
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
def lat_model(M, h, fuel):
    s = Sim(noise=False); A, B, x0, tr = linearize(s, M, h, fuel); V = float(np.hypot(x0[0], x0[2])); q = 0.5*s.env.atm(h)[0]*V*V; idx = [1, 3, 5, 6]
    return A[np.ix_(idx, idx)], B[idx, 2:3], V, q          # states v p r phi, input da
def closed(Al, Bl, g, wa=150.0, tau=0.0075):
    Kp, Kip, Kr = g; n = 4; N = n+2+2+1+1+1   # plant, servo(2), pade(1)->use 1 state, p_f, r_f, xi, xw
    # states: 0-3 plant, 4-5 servo (d, dd), 6 pade, 7 p_f, 8 r_f, 9 xi, 10 xw
    N = 11; A = np.zeros((N, N)); A[:4, :4] = Al; A[:4, 4] = Bl[:, 0]
    A[4, 5] = 1.0; A[5, 4] = -wa**2; A[5, 5] = -2*0.7*wa; A[5, 6] = wa**2*0 ;
    # delay: cmd -> pade1: y = -x + 2 u? use simple first-order lag 2/tau on command
    A[6, 6] = -2.0/tau
    A[5, 6] = wa**2                                        # servo input = delayed command (state 6)
    A[7, 1] = 400.0; A[7, 7] = -400.0; A[8, 2] = 400.0; A[8, 8] = -400.0; A[9, 7] = 1.0; A[9, 9] = -0.01; A[10, 8] = 1.0; A[10, 10] = -1.0
    # command u = -(Kp p_f + Kip xi) + Kr (r_f - xw)  -> state 6 driven: x6' = -2/tau x6 + 2/tau u
    A[6, 7] += -Kp*2.0/tau; A[6, 9] += -Kip*2.0/tau; A[6, 8] += Kr*2.0/tau; A[6, 10] += -Kr*2.0/tau
    return A
def score(g, Al, Bl, ret=False):
    ev = np.linalg.eigvals(closed(Al, Bl, g)); ev = ev[np.abs(ev) < 80]
    if ev.real.max() > 0: return 1e3+ev.real.max()
    z = min([-e.real/abs(e) for e in ev if e.imag > 1e-6] or [1.0]); slow = max(e.real for e in ev if abs(e.imag) < 1e-6 or True)
    if ret: return z, ev
    return -min(z, 0.6)*10 + 0.02*np.log10(1+abs(g[0])+abs(g[1])) + 0.2*max(0.0, slow+0.05)
def design(M, h, fuels=(0.15, 1.0), kr_max=5.0):
    mods = [lat_model(M, h, f) for f in fuels]
    def f(x):
        g = [10**x[0], 10**x[1], x[2]]
        return max(score(g, A, B) for A, B, V, q in mods)
    r = differential_evolution(f, [(-2.5, 0.5), (-2.5, 0.5), (-kr_max, kr_max)], seed=3, maxiter=40, popsize=14, tol=1e-6, polish=False)
    g = [10**r.x[0], 10**r.x[1], r.x[2]]
    return g, [dict(zeta=score(g, A, B, True)[0], eig=[complex(e) for e in score(g, A, B, True)[1] if abs(e) < 40], V=V, q=q, open_eig=[complex(e) for e in np.linalg.eigvals(A)]) for A, B, V, q in mods]
def _job(M):
    g, info = design(M, 500.0 if M < 0.6 else 3000.0, fuels=(0.15, 1.0, 1.35), kr_max=(5.0 if M < 0.4 else 1e-3))      # yaw (Kr) term only where the open-loop DR needs it: above M 0.4 it only adds a poorly damped slow mode and departed in the nonlinear sim      # 1.35 = what-if extended tank used by the mission study
    return M, dict(g=g, q=info[0]["q"], zeta=[i["zeta"] for i in info], open=[[(e.real, e.imag) for e in i["open_eig"]] for i in info])
if __name__ == "__main__":
    from multiprocessing import Pool
    Ms = [float(a) for a in sys.argv[1:]] or [0.19, 0.25, 0.4, 0.6]
    with Pool(4) as p: res = p.map(_job, Ms)
    out = {}
    for M, d in res: out[str(M)] = d; print(M, np.round(d["g"], 4), [round(z, 2) for z in d["zeta"]], "q", round(d["q"]), flush=True)
    json.dump(out, open(os.path.join(ROOT, "sixdof", "lat_design%s.json" % __import__("ssrc.sixdof.vehicle", fromlist=["SFX"]).SFX), "w"), indent=1)
