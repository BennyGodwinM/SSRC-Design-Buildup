"""rc6: pitch loop at the approach (landing CG about 0.03 m aft of the neutral point, open-loop unstable) with canard vs elevon-only (symmetric) effector.
Plant [alpha ~ w/V, q] from the sim linearisation at 140 / 125 kt, servo = first order 1/(tau s+1) + pure delay; law u = -(Kq q + Ka alpha); scan gains, report best phase margin / delay margin / gain margins, per effector and per total lag (tau+delay)."""
import numpy as np, math, json
from .sim import Sim
from .analysis import linearize
def loop(P, K, w):
    return None
def run():
    out = []
    for nm, M, h, f in (("approach 140 kt", 0.21, 300.0, 0.10), ("approach 125 kt", 0.19, 300.0, 0.10)):
        s = Sim(noise=False); A, B, x0, tr = linearize(s, M, h, f); rho, a = s.env.atm(h); V = M*a
        idx = [2, 4]; Ap = A[np.ix_(idx, idx)]; Ap = Ap.copy(); Ap[:, 0] /= V; Ap[0, :] *= V   # states [alpha, q]: alpha = w/V
        for eff, col in (("canard", B[idx, 0]), ("elevon sym (TE-up positive = nose-up)", -(B[idx, 1]+B[idx, 2]))):
            Bp = col.copy(); Bp[0] /= V
            for lag in (0.025, 0.040, 0.060):                                                          # servo lag + sensor/delay, lumped as first-order plus delay lag/2 each
                tau = lag*0.5; dly = lag*0.5; best = None
                for Kq in np.linspace(0.0, 1.5, 31):
                    for Ka in np.linspace(0.0, 3.0, 61):
                        # positive effector = nose-up: u = +(Kq q + Ka alpha)?  nose-up effector must oppose nose-up motion: u = -(Kq q + Ka alpha)
                        Ac = Ap; 
                        # stability by Nyquist on the open-loop-unstable plant: check closed-loop eig with Pade(2) of delay and first order lag
                        # closed loop state: [alpha, q, xs, d1, d2] via pade2 delay + lag
                        # delay pade(1): (1-s d/2)/(1+s d/2)
                        a1 = 2.0/dly
                        # actuator chain: u_cmd -> pade -> lag
                        # states: x(2), xp (pade), xl (lag)
                        # pade: y = u - 2 xp ... use transfer (a1 - s)/(a1 + s) = -1 + 2 a1/(s+a1): xp_dot = -a1 xp + a1 u ; y = 2 xp - u
                        # lag: xl_dot = (y - xl)/tau
                        # u = -(Kq q + Ka alpha)
                        Kx = np.array([Ka, Kq])
                        Acl = np.zeros((4, 4)); Acl[:2, :2] = Ap; Acl[:2, 3] = Bp
                        Acl[2, :2] = -a1*Kx; Acl[2, 2] = -a1
                        Acl[3, :2] = (-2*a1*0.0)*Kx; Acl[3, 2] = 2.0/tau; Acl[3, :2] += (Kx/tau)  # y = 2 xp - u = 2 xp + K x
                        Acl[3, 3] = -1.0/tau
                        ev = np.linalg.eigvals(Acl)
                        if ev.real.max() >= -0.5: continue
                        # gain margins via scaling the effectiveness
                        sc = []
                        for gk in np.linspace(0.2, 3.0, 29):
                            Ag = Acl.copy(); Ag[:2, 3] = Bp*gk
                            sc.append(np.linalg.eigvals(Ag).real.max() < 0)
                        lo = min((g for g, ok in zip(np.linspace(0.2, 3.0, 29), sc) if ok), default=None); hi = max((g for g, ok in zip(np.linspace(0.2, 3.0, 29), sc) if ok), default=None)
                        if lo is None: continue
                        gm = (lo, hi); zmin = min([(-e.real/abs(e)) for e in ev if e.imag > 1e-6] or [1.0])
                        score = min(1.0/max(lo, 1e-3), hi/1.0)         # symmetric gain margin (factor)
                        if best is None or score > best[0]: best = (score, Kq, Ka, lo, hi, zmin, float(ev.real.max()))
                out.append(dict(point=nm, effector=eff, lag_ms=lag*1e3, Bq=float(Bp[1]), best=None if best is None else dict(gain_margin_factor=best[0], Kq=best[1], Ka=best[2], gain_lo=best[3], gain_hi=best[4], zeta_min=best[5], max_re=best[6])))
                print(nm, eff, int(lag*1e3), "ms", out[-1]["best"], flush=True)
    from .scenarios import save; save("rc6_canfail", out)
if __name__ == "__main__": run()
