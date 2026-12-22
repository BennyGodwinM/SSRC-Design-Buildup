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

# ---------------------------------------------------------------------------------------------------------------- loop margins from the nonlinear sim
def loop_margins(M, h, fuel, loop="pitch", amp_deg=0.15, T0=16.0, settle=6.0, dt=0.0025, unc=None, ctrl_kw=None):
    """Middlebrook break at the SAS output (canard command for pitch, antisymmetric elevon command for roll/yaw): multisine injection d, return ratio L(jw) = -Uc/Up
    measured in the full nonlinear 6-DOF with sensors lags, notch, delay, servo dynamics and rate limits in the loop (no noise/turbulence).  Small amplitude keeps servos off their limits."""
    from .ctrl import Hold, Cmd, SAS
    ns = [2, 3, 4, 6, 8, 11, 15, 20, 27, 36, 48, 64, 84, 110, 145, 190, 250, 330, 420, 520, 640]
    ns = [n for n in ns if 2*np.pi*n/T0 < 0.8*np.pi/dt/2*1.0 and 2*np.pi*n/T0 < 330.0]; w = 2*np.pi*np.array(ns)/T0; ph0 = np.random.default_rng(5).uniform(0, 2*np.pi, len(w))
    ctrl = Hold(sas=SAS(**(ctrl_kw or {})), cmd=Cmd(), M_target=None); sim = Sim(ctrl=ctrl, dt=dt, noise=False, unc=unc); tr = sim.init_flight(M, h, fuel); ctrl.thr = tr["thr"]
    amp = np.radians(amp_deg)/np.sqrt(len(w))*2.0; key = "dc" if loop == "pitch" else "da"; store = {"uc": [], "up": []}
    def inj(t, o):
        d = 0.0
        if t >= settle: d = float(np.sum(amp*np.sin(w*(t-settle)+ph0)*(1.0/np.maximum(1.0, w/30.0))))
        store["uc"].append(o[key]); o[key] = o[key]+d; store["up"].append(o[key]); return o
    ctrl.loop_inject = inj; n = int((settle+T0)/dt); sim._prime()
    for i in range(n): sim.step()
    uc = np.array(store["uc"]); up = np.array(store["up"]); t = np.arange(len(uc))*dt; m = t >= settle; tt = t[m]-settle; uc = uc[m]; up = up[m]
    bias = np.mean(uc); L = []
    for wk in w:
        e = np.exp(-1j*wk*tt); Uc = np.sum((uc-bias)*e); Up = np.sum((up-np.mean(up))*e); L.append(-Uc/Up)
    L = np.array(L); mag = np.abs(L); ph = np.unwrap(np.angle(L)); S = np.abs(1.0/(1.0+L))
    out = dict(w=w.tolist(), mag=mag.tolist(), phase_deg=np.degrees(ph).tolist(), Ms=float(S.max()), Ms_w=float(w[np.argmax(S)]), min_dist=float(np.min(np.abs(1+L))))
    # classical margins on the interpolated response (crossings of |L|=1 and phase = -180 mod 360)
    lw = np.log(w); lm = np.log(mag); pm = None; wc = None
    for k in range(len(w)-1):
        if (lm[k] > 0) != (lm[k+1] > 0):
            f = lm[k]/(lm[k]-lm[k+1]); wc_ = float(np.exp(lw[k]+f*(lw[k+1]-lw[k]))); p_ = float(np.degrees(np.angle(np.exp(1j*(ph[k]+f*(ph[k+1]-ph[k])))))); pm_ = 180.0+p_ if p_ < 0 else p_-180.0
            pm = pm_ if pm is None else min(pm, pm_); wc = wc_ if wc is None else wc
    gm_up = gm_dn = None
    for k in range(len(w)-1):
        a, b = np.degrees(ph[k]) % 360, np.degrees(ph[k+1]) % 360
        if (a-180)*(b-180) < 0 and abs(a-b) < 180:
            f = (180-a)/(b-a); mg = float(np.exp(lm[k]+f*(lm[k+1]-lm[k]))); db = -20*np.log10(mg)
            if mg < 1: gm_up = db if gm_up is None else min(gm_up, db)
            else: gm_dn = -db if gm_dn is None else min(gm_dn, -db)
    out.update(PM_deg=pm, wc=wc, GM_up_dB=gm_up, GM_dn_dB=gm_dn); return out
