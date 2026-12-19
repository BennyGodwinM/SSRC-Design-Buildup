"""Pitch / normal-acceleration SAS: g-command PI + pitch-rate damper on the canard.
 u (canard command) = -(Kq*q_f + Kn*(nz_f - nz_c) + Ki*int(nz_f - nz_c));  nz = load factor increment [g]; canard cmd [rad]; q [rad/s].
Sensors: rate gyro (1st order, 400 rad/s), accelerometer (2nd order, 200 rad/s, 0.7), computation + transport delay (Pade-2).
The physical airframe is unstable at transonic/supersonic dash and in landing (static margin < 0), so the loop must hold stability with a gain-REDUCTION margin
as well as a gain-INCREASE margin (both >= 6 dB per the project target); PM >= 45 deg at the canard-command break point."""
import numpy as np
from scipy.optimize import differential_evolution, minimize
from . import loops as L

W_NOTCH = 2*np.pi*59.0   # fuselage first bending 59 Hz free-free (fuselage PR #23); notch on the command path
W_GYRO = 400.0; W_ACC = 200.0; TAU_DELAY = 0.0077; ZA = 0.7   # TAU: avionics PR #21 latency budget (gyro filter 2.0 + loop 2.5 + PWM 3.0 + wire 0.2 ms); servo dynamics modelled separately

def build_ss(p, wa=150.0, tau=TAU_DELAY, w_g=W_GYRO, w_acc=W_ACC):
    """Open-loop augmented system, input = canard command [rad]; states [alpha, q | delta, ddot | pade(2) | q_f | nz_f(2) | xi]; K picks [q_f, nz_f, xi]."""
    # plant with canard deflection as input; outputs q, nz
    Ap = p.A_sp(); Bp = p.B_sp(); Cp = np.array([[0, 1.0], [p.nz_a, 0.0]]); Dp = np.array([[0.0], [p.nz_d]])
    dly = L.series(L.notch(W_NOTCH), L.pade(tau)); act = L.act2(wa, ZA); n = 2+2+2
    # chain: cmd -> delay -> actuator -> plant (alpha,q) ; plant outputs
    A1, B1, C1, D1 = L.series(dly, act)           # y = delta
    ny = A1.shape[0]
    # plant driven by delta = C1 x1 + D1 u1
    Afull = np.block([[A1, np.zeros((ny, 2))], [Bp@C1, Ap]]); Bfull = np.vstack([B1, Bp@D1])
    # outputs: q, nz (algebraic from delta)
    Cq = np.hstack([np.zeros((1, ny)), np.array([[0, 1.0]])]); Cn = np.hstack([p.nz_d*C1, np.array([[p.nz_a, 0.0]])]); Dn = p.nz_d*D1
    # sensors: gyro lag, accel 2nd order, integrator of nz_f
    ns = 1+2+1; N = ny+2+ns; A = np.zeros((N, N)); B = np.zeros((N, 1)); A[:ny+2, :ny+2] = Afull; B[:ny+2] = Bfull
    iq = ny+2; ia = iq+1; ii = ia+2
    A[iq, :ny+2] = w_g*Cq[0]; A[iq, iq] = -w_g                                  # q_f dot = wg (q - q_f)
    # accel: xs'' = wn^2(nz - xs) - 2 z wn xs'
    A[ia, ia+1] = 1.0; A[ia+1, :ny+2] = w_acc**2*Cn[0]; A[ia+1, ia] = -w_acc**2; A[ia+1, ia+1] = -2*0.7*w_acc; B[ia+1, 0] = w_acc**2*Dn[0, 0]
    A[ii, ia] = 1.0                                                              # xi dot = nz_f
    idx = dict(q_f=iq, nz_f=ia, xi=ii, alpha=ny, q=ny+1, delta=4)
    return A, B, idx

def K_row(idx, N, Kq, Kn, Ki):
    K = np.zeros((1, N)); K[0, idx["q_f"]] = Kq; K[0, idx["nz_f"]] = Kn; K[0, idx["xi"]] = Ki; return K

def closed(p, g, wa=150.0, tau=TAU_DELAY):
    A, B, idx = build_ss(p, wa, tau); K = K_row(idx, A.shape[0], *g); return A, B, K, idx

def step_metrics(A, B, K, idx, T=3.0, n=1500):
    """nz command step (1 g): closed loop with u = -K x + Kn*nz_c + (xi sees -nz_c): PI-on-error 2-DOF with Kn feed-forward from command; returns rise time, overshoot, settling, nz_peak."""
    N = A.shape[0]; Acl = A-B@K; Bc = np.zeros((N, 1)); Bc[idx["xi"], 0] = -1.0; Bc = Bc+(-B@np.array([[-K[0, idx["nz_f"]]]]))   # nz_c enters via xi' = nz_f - nz_c and u = ... + Kn nz_c
    from scipy.signal import StateSpace, step as sstep
    C = np.zeros((1, N)); C[0, idx["nz_f"]] = 1.0
    t = np.linspace(0, T, n); t_, y = sstep(StateSpace(Acl, Bc, C, np.zeros((1, 1))), T=t); y = y.ravel()
    yf = y[-1]; ok = abs(yf-1) < 0.05
    ov = max(0.0, (y.max()-1.0))*100 if ok else 100.0
    tr = float(t_[np.argmax(y > 0.9)]) if (y > 0.9).any() else T
    st = float(t_[np.where(abs(y-1) > 0.05)[0][-1]]) if (abs(y-1) > 0.05).any() else 0.0
    return dict(rise_s=tr, overshoot_pct=float(ov), settle_s=st, final=float(yf))

def cost(lg, p, wa, spec, tau=TAU_DELAY, ret=False):
    g = 10**np.asarray(lg); A, B, K, idx = closed(p, g, wa, tau)
    if not L.stable(A-B@K): return 1e3 if not ret else None
    mg = L.margins(A, B, K, 0, np.logspace(0, 2.7, 110)); m = min(mg["GM_dn_dB"]/spec["gm"], mg["GM_up_dB"]/spec["gm"], mg["PM_deg"]/spec["pm"])
    ev = np.linalg.eigvals(A-B@K); osc = [e for e in ev if e.imag > 1e-6 and abs(e) < 60]
    zmin = min([-e.real/abs(e) for e in osc]) if osc else 1.0
    sm = step_metrics(A, B, K, idx, T=2.5, n=600)
    J = 10*max(0, spec["margin_target"]-m) + 3*max(0, spec["zeta"]-zmin) + 0.5*max(0, sm["overshoot_pct"]-spec["overshoot"])/10 + 2*max(0, sm["rise_s"]-spec["rise"])/spec["rise"]
    J += 8*max(0, mg["Ms"]-spec["ms_target"])      # peak sensitivity: spec Ms <= 2, target 1.7
    J += 0.02*np.log10(g[0]/g[0]*(1+g[0]*g[1]))*0 + 0.01*mg["wc"]/50       # prefer lower crossover
    if ret: return dict(g=g, mg=mg, zeta=zmin, step=sm, m=m, J=J)
    return J

SPEC = dict(gm=6.0, pm=45.0, zeta=0.6, overshoot=20.0, rise=0.25, margin_target=1.25, ms=2.0, ms_target=1.7)

def design(p, wa=150.0, tau=TAU_DELAY, spec=SPEC, seed=1, warm=None):
    # gain scale: Md ~ canard authority -> normalised gain guesses
    Mdv = max(abs(p.Md), 1.0); kn0 = max(p.Ma, 1.0)/Mdv/max(p.nz_a, 1e-3)    # rad canard per g: cancels |Ma|
    bounds = [(-3, 1.5), (np.log10(kn0)-1.5, np.log10(kn0)+2.5), (-3.0, 1.5)]
    f = lambda lg: cost(lg, p, wa, spec, tau)
    best = None
    starts = ([np.log10(warm)] if warm is not None else [])
    r = differential_evolution(f, bounds, seed=seed, maxiter=25, popsize=10, tol=1e-6, polish=False, init="sobol", x0=starts[0] if starts else None)
    r2 = minimize(f, r.x, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-6, maxiter=150))
    x = r2.x if r2.fun <= r.fun else r.x
    out = cost(x, p, wa, spec, tau, ret=True)
    return out

def feasible(out, spec=SPEC):
    if out is None: return False
    mg = out["mg"]; return bool(mg["stable"] and mg["GM_dn_dB"] >= spec["gm"] and mg["GM_up_dB"] >= spec["gm"] and mg["PM_deg"] >= spec["pm"] and mg["Ms"] <= spec["ms"] and out["zeta"] >= 0.5)

if __name__ == "__main__":
    import sys, time
    from .plant import envelope
    env = envelope()
    for n in sys.argv[1:] or ["dash_1.1_60", "takeoff", "landing_app", "dash_1.05_60"]:
        t0 = time.time(); p = env[n]; o = design(p)
        print(n, "SM%.1f%%" % (100*p.SM), "K", np.round(o["g"], 4), {k: round(v, 2) for k, v in o["mg"].items() if isinstance(v, float)}, "zeta %.2f" % o["zeta"], o["step"], "feasible", feasible(o), "%.0fs" % (time.time()-t0))
