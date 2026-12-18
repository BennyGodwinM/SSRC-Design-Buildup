"""Free-play (backlash) limit-cycle check of the linear SAS loops: closed-loop linear ODE with a backlash element (total gap = free-play) between each servo output and its surface.
Method: nonlinear time simulation (RK-free Euler, dt = 0.1 ms) from a small initial disturbance, amplitude of surface and attitude oscillation measured over the last 2 s.
A sustained oscillation (amplitude not decaying below the free-play) is a limit cycle.  Describing-function cross-check: backlash reduces the effective loop gain/phase at small amplitude (Gelb & Vander Velde 1968, Ch. 2)."""
import numpy as np
from . import pitch as PI, lat as LT

def _hub(d, hub, gap):
    if d > hub+gap: return d-gap
    if d < hub-gap: return d+gap
    return hub

def pitch_cycle(p, g, wa, free_deg, a0_deg=0.5, T=8.0, dt=1e-4, nz_db=0.0):
    A, B, idx = PI.build_ss(p, wa); K = PI.K_row(idx, A.shape[0], *g); Acl = A-B@K; N = A.shape[0]
    x = np.zeros(N); x[idx["alpha"]] = np.radians(a0_deg); x[idx["nz_f"]] = 0.0; x[idx["nz_f"]] = p.nz_a*x[idx["alpha"]]
    gap = np.radians(free_deg)/2; hub = 0.0; n = int(T/dt); rec = []
    Bp = p.B_sp().ravel(); acc_row = idx["nz_f"]+1
    for i in range(n):
        d = x[idx["delta"]]; hub = _hub(d, hub, gap) if free_deg > 0 else d; e = hub-d
        dx = Acl@x
        if nz_db > 0: ez = x[idx["nz_f"]]; dx[idx["xi"]] = 0.0 if abs(ez) < nz_db else ez-np.sign(ez)*nz_db      # integrator dead-zone (anti-hunting)
        dx[idx["alpha"]] += Bp[0]*e; dx[idx["q"]] += Bp[1]*e; dx[acc_row] += PI.W_ACC**2*p.nz_d*e
        x = x+dt*dx
        if i % 20 == 0: rec.append((i*dt, np.degrees(x[idx["alpha"]]), np.degrees(hub), x[idx["alpha"]]))
        if abs(x[idx["alpha"]]) > 0.6: return dict(diverged=True, amp_alpha=99.0, amp_delta=99.0)
    R = np.array(rec); tail = R[R[:, 0] > T-2.0]
    a = tail[:, 1]; z = np.where(np.diff(np.sign(a-a.mean())) > 0)[0]
    return dict(diverged=False, amp_alpha=float(0.5*(a.max()-a.min())), amp_delta=float(0.5*(tail[:, 2].max()-tail[:, 2].min())), amp_nz_g=float(p.nz_a*np.radians(0.5*(a.max()-a.min()))), freq_hz=float(len(z)/2.0))

def lat_cycle(p, g, wa, free_deg, p0_dps=5.0, T=8.0, dt=1e-4):
    A, B, idx = LT.build_ss(p, wa); K = LT.K_mat(idx, A.shape[0], *g); Acl = A-B@K; N = A.shape[0]
    # surface states: chain output = first state after the 4-state delay+notch block of each chain
    nc = 6; s_a = 4; s_r = 4+nc; ia, ir = s_a+4, s_r+4        # actuator displacement states (chain = notch2 + pade2 + act2)
    B4 = p.B_lat().copy(); B4[:, 0] = abs(B4[:, 0]); B4[0, 1] = -abs(B4[0, 1])
    ka = p.q*p.S/(p.m*9.80665); Cy_dr = -abs(p.Cy_dr)
    x = np.zeros(N); x[1] = np.radians(p0_dps); x[idx["p_f"]] = x[1]
    gap = np.radians(free_deg)/2; hub = [0.0, 0.0]; n = int(T/dt); rec = []
    for i in range(n):
        d = [x[ia], x[ir]]; e = []
        for j in range(2): hub[j] = _hub(d[j], hub[j], gap) if free_deg > 0 else d[j]; e.append(hub[j]-d[j])
        dx = Acl@x; dx[:4] += B4[:, 0]*e[0]+B4[:, 1]*e[1]; dx[idx["ay_f"]] += 200*ka*Cy_dr*e[1]
        x = x+dt*dx
        if i % 20 == 0: rec.append((i*dt, np.degrees(x[1]), np.degrees(hub[0]), np.degrees(hub[1]), np.degrees(x[0]), np.degrees(x[2])))
        if abs(x[1]) > 3: return dict(diverged=True, amp_p=99.0, amp_da=99.0, amp_dr=99.0)
    R = np.array(rec); t = R[R[:, 0] > T-2.0]
    amp = lambda c: float(0.5*(t[:, c].max()-t[:, c].min()))
    return dict(diverged=False, amp_p=amp(1), amp_da=amp(2), amp_dr=amp(3), amp_beta=amp(4))
