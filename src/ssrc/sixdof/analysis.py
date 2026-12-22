"""Linearisation of the 6-DOF sim about trim (finite differences of the same nonlinear code), mode extraction and MIL-STD-1797 style handling-quality checks."""
import math, numpy as np
from .sim import Sim, q_from_euler
from .aero import DEG
from ..atmos import G0

def trim_state(sim, M, h, fuel_frac, gamma=0.0):
    tr = sim.init_flight(M, h, fuel_frac, 0.0, gamma/DEG); return tr
def _f(sim, xs, surf, thr_F):
    """xs=[u v w p q r phi theta]; returns time derivatives of the same 8 states"""
    u, v, w, p, q, r, ph, th = xs; x = np.array([0, 0, -sim._h, u, v, w, *q_from_euler(ph, th, 0.0), p, q, r])
    mp = sim.veh.mass_props(sim.fuel); rho, a = sim.env.atm(sim._h)
    cx = dict(m=mp["m"], Ixx=mp["Ixx"], Iyy=mp["Iyy"], Izz=mp["Izz"], xcg=mp["x_cg"], rho=rho, a=a, wind=(0, 0, 0), gust=(0, 0, 0), steer=0.0, brake=0.0, dc=surf[0], dsym=surf[1], da=surf[2], F=thr_F, row=sim.veh.row(math.sqrt(u*u+v*v+w*w)/a))
    d = sim.deriv(x, cx); thd = q*math.cos(ph)-r*math.sin(ph); phd = p+math.tan(th)*(q*math.sin(ph)+r*math.cos(ph))
    return np.array([d[3], d[4], d[5], d[10], d[11], d[12], phd, thd])
def linearize(sim, M, h, fuel_frac, gamma=0.0):
    tr = trim_state(sim, M, h, fuel_frac, gamma); sim._h = h; sim.gear_down = sim.gear_down
    x0 = np.array([sim.x[3], sim.x[4], sim.x[5], 0, 0, 0, 0, euler_theta(sim)]); surf0 = np.array([tr["dc"], 0.0, 0.0]); F0 = tr["F"]
    n = 8; A = np.zeros((n, n)); B = np.zeros((n, 3))
    for i in range(n):
        e = 1e-4*max(1.0, abs(x0[i])) if i < 3 else 1e-5; xp = x0.copy(); xm = x0.copy(); xp[i] += e; xm[i] -= e; A[:, i] = (_f(sim, xp, surf0, F0)-_f(sim, xm, surf0, F0))/(2*e)
    for j in range(3):
        e = 1e-4; sp = surf0.copy(); sm = surf0.copy(); sp[j] += e; sm[j] -= e; B[:, j] = (_f(sim, x0, sp, F0)-_f(sim, x0, sm, F0))/(2*e)
    return A, B, x0, tr
def euler_theta(sim):
    from .sim import euler; return euler(sim.x[6:10])[1]
def modes(A):
    """longitudinal [u w q th] idx (0,2,4,7), lateral [v p r phi] idx (1,3,5,6).  Returns dict of damping/frequency of short period, phugoid, dutch roll, roll, spiral."""
    L = A[np.ix_([0, 2, 4, 7], [0, 2, 4, 7])]; T = A[np.ix_([1, 3, 5, 6], [1, 3, 5, 6])]; out = {}
    def pairs(ev):
        o = []
        for e in ev:
            if e.imag > 1e-6: o.append(dict(wn=abs(e), zeta=-e.real/abs(e), re=e.real, im=e.imag))
        return sorted(o, key=lambda d: -d["wn"])
    ev = np.linalg.eigvals(L); pr = pairs(ev); out["long_eig"] = ev
    if pr: out["sp"] = pr[0]
    if len(pr) > 1: out["ph"] = pr[-1]
    ev2 = np.linalg.eigvals(T); out["lat_eig"] = ev2; pr2 = pairs(ev2)
    if pr2: out["dr"] = pr2[0]
    real = sorted([e.real for e in ev2 if abs(e.imag) < 1e-6]); out["real_lat"] = real
    if real: out["roll_tau"] = -1.0/real[0] if real[0] < 0 else float("inf"); out["spiral"] = real[-1]
    return out
