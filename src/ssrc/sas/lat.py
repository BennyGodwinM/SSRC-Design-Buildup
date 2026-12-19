"""Roll / yaw SAS: roll-rate-command PI on the wing elevons (aileron mode) + yaw damper (washed-out r) with lateral-acceleration (sideslip) feedback on the fin rudder.
 da_cmd = -(Kp p_f + Kip int(p_f - p_c));  dr_cmd = -(Kr r_wo + Kay ay_f)   [rad; p rad/s; ay g].  Sign convention here: da > 0 rolls right, dr > 0 yaws right
(Rev E stability.py carries Cl_da < 0 and Cy_dr with the wrong sign for a fin behind the CG; both are corrected here: Cl_da -> |Cl_da|, Cy_dr = -Cn_dr b / l_v)."""
import numpy as np
from scipy.optimize import differential_evolution, minimize
from . import loops as L
from ..atmos import G0

W_NOTCH = 2*np.pi*59.0   # fuselage bending notch (59 Hz, PR #23)
W_G = 400.0; TAU_W = 1.0; TAU_DELAY = 0.0077; ZA = 0.7   # TAU: avionics PR #21 latency budget (gyro filter 2.0 + loop 2.5 + PWM 3.0 + wire 0.2 ms); servo dynamics modelled separately

def build_ss(p, wa=150.0, tau=TAU_DELAY):
    A4 = p.A_lat(); B4 = p.B_lat().copy(); B4[:, 0] = abs(B4[:, 0])        # aileron: positive = roll right
    B4[0, 1] = -abs(B4[0, 1])                                              # fin behind CG: +dr gives +N (Cn_dr>0) and -... side force: see header
    # chain per input: delay -> actuator
    ch = L.series(L.series(L.notch(W_NOTCH), L.pade(tau)), L.act2(wa, ZA)); nc = ch[0].shape[0]
    n4 = 4; N = n4+2*nc+5; A = np.zeros((N, N)); B = np.zeros((N, 2))
    A[:4, :4] = A4
    for j in range(2):
        s = 4+j*nc; A[s:s+nc, s:s+nc] = ch[0]; B[s:s+nc, j:j+1] = ch[1]
        A[:4, s:s+nc] += B4[:, j:j+1]@ch[2]          # delta = C x (no feedthrough)
    ip, ir, iw, iay, ixi = 4+2*nc, 4+2*nc+1, 4+2*nc+2, 4+2*nc+3, 4+2*nc+4
    A[ip, 1] = W_G; A[ip, ip] = -W_G                    # p_f
    A[ir, 2] = W_G; A[ir, ir] = -W_G                    # r_f
    A[iw, ir] = 1.0; A[iw, iw] = -1/TAU_W               # washout state: r_wo = r_f - xw  (xw' = (r_f - xw)/tau)
    A[iw, ir] = 1/TAU_W
    # ay [g] = (q S/(m g)) (Cy_b beta + Cy_dr dr)  -> 1st order lag 200
    ka = p.q*p.S/(p.m*G0); dr_row = np.zeros(N); s = 4+nc; dr_row[:] = 0.0; dr_row[s:s+nc] = ch[2][0]
    Cy_dr = -abs(p.Cn_dr)*p.b/max(p.x_v_lever, 1e-3) if hasattr(p, "x_v_lever") else -abs(p.Cy_dr)
    A[iay, 0] = 200*ka*p.Cy_b; A[iay, :] += 200*ka*Cy_dr*dr_row; A[iay, iay] = -200
    A[ixi, ip] = 1.0; A[ixi, ixi] = -0.01      # leaky integrator (xi and phi both integrate p: removes the structural zero eigenvalue; 0.01/s leak is negligible)
    idx = dict(p_f=ip, r_f=ir, xw=iw, ay_f=iay, xi=ixi, beta=0, p=1, r=2, phi=3)
    return A, B, idx

def K_mat(idx, N, Kp, Kip, Kr, Kay):
    K = np.zeros((2, N)); K[0, idx["p_f"]] = Kp; K[0, idx["xi"]] = Kip
    K[1, idx["r_f"]] = Kr; K[1, idx["xw"]] = -Kr; K[1, idx["ay_f"]] = Kay; return K

def roll_step(A, B, K, idx, T=2.0, n=800):
    from scipy.signal import StateSpace, step as sstep
    N = A.shape[0]; Acl = A-B@K; Bc = np.zeros((N, 1)); Bc[idx["xi"], 0] = -1.0; Bc[:, 0] += B[:, 0]*(K[0, idx["p_f"]])   # p_c feed-forward Kp
    C = np.zeros((2, N)); C[0, idx["p"]] = 1.0; C[1, idx["beta"]] = 1.0
    t = np.linspace(0, T, n); _, y = sstep(StateSpace(Acl, Bc, C, np.zeros((2, 1))), T=t)
    yp = y[:, 0]; yb = y[:, 1]
    ok = abs(yp[-1]-1) < 0.08
    tr = float(t[np.argmax(yp > 0.9)]) if (yp > 0.9).any() else T
    return dict(rise_s=tr, overshoot_pct=float(max(0, yp.max()-1)*100) if ok else 100.0, final=float(yp[-1]), beta_peak_per_unit_p=float(abs(yb).max()))

def cost(lg, p, wa, spec, tau=TAU_DELAY, ret=False):
    g = 10**np.asarray(lg); A, B, idx = build_ss(p, wa, tau); K = K_mat(idx, A.shape[0], *g)
    Acl = A-B@K
    if not L.stable(Acl): return 1e3 if not ret else None
    m0 = L.margins(A, B, K, 0, np.logspace(0, 2.7, 90)); m1 = L.margins(A, B, K, 1, np.logspace(0, 2.7, 90))
    ev = np.linalg.eigvals(Acl); osc = [e for e in ev if e.imag > 1e-6 and abs(e) < 80]
    zmin = min([-e.real/abs(e) for e in osc]) if osc else 1.0
    ms = min(min(m["GM_dn_dB"]/spec["gm"], m["GM_up_dB"]/spec["gm"], m["PM_deg"]/spec["pm"]) for m in (m0, m1))
    rs = roll_step(A, B, K, idx, 2.0, 500)
    J = 10*max(0, spec["margin_target"]-ms) + 4*max(0, spec["zeta"]-zmin) + 2*max(0, rs["rise_s"]-spec["rise"])/spec["rise"] + 0.05*max(0, rs["overshoot_pct"]-spec["overshoot"])+ 0.5*rs["beta_peak_per_unit_p"]
    if ret: return dict(g=g, mg_da=m0, mg_dr=m1, zeta_min=zmin, roll=rs, m=ms, J=J)
    return J

SPEC = dict(gm=6.0, pm=45.0, zeta=0.5, overshoot=20.0, rise=0.30, margin_target=1.25)

def design(p, wa=150.0, tau=TAU_DELAY, spec=SPEC, seed=2):
    ala = abs(p.Lda()); ndr = abs(p.q*p.S*p.b*p.Cn_dr/p.Izz)       # effectiveness scalings [rad/s^2 per rad]
    nb = abs(p.q*p.S*p.b*p.Cn_b/p.Izz); ka = p.q*p.S/(p.m*G0); cyb = abs(p.Cy_b)
    lo, hi = np.log10(0.2), np.log10(300.0)
    bounds = [(np.log10(1/ala)+lo, np.log10(1/ala)+hi), (np.log10(1/ala)+lo, np.log10(1/ala)+hi+1), (np.log10(1/ndr)+lo, np.log10(1/ndr)+hi), (np.log10(0.01*nb/ndr/(ka*cyb)), np.log10(5*nb/ndr/(ka*cyb)))]
    f = lambda lg: cost(lg, p, wa, spec, tau)
    r = differential_evolution(f, bounds, seed=seed, maxiter=14, popsize=8, tol=1e-6, polish=False, init="sobol")
    r2 = minimize(f, r.x, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-6, maxiter=120))
    x = r2.x if r2.fun <= r.fun else r.x
    return cost(x, p, wa, spec, tau, ret=True)

def feasible(o, spec=SPEC):
    if o is None: return False
    ok = lambda m: m["stable"] and m["GM_dn_dB"] >= spec["gm"] and m["GM_up_dB"] >= spec["gm"] and m["PM_deg"] >= spec["pm"]
    return bool(ok(o["mg_da"]) and ok(o["mg_dr"]) and o["zeta_min"] >= 0.45)

if __name__ == "__main__":
    import sys, time
    from .plant import envelope
    env = envelope()
    for n in sys.argv[1:] or ["dash_1.1_60"]:
        t0 = time.time(); p = env[n]; o = design(p)
        print(n, np.round(o["g"], 4), "da", {k: round(v, 1) for k, v in o["mg_da"].items() if isinstance(v, float)}, "dr", {k: round(v, 1) for k, v in o["mg_dr"].items() if isinstance(v, float)}, "z %.2f" % o["zeta_min"], o["roll"], feasible(o), "%.0fs" % (time.time()-t0))
