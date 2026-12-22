"""Nonlinear 6-DOF simulation of Rev E with the SAS, servo dynamics (2nd order, rate limit, q-scheduled authority limit, optional free-play), sensor lags and delay.
Aero: coefficient tables vs Mach from the same Rev E stability model as the linear design (plant.build), made nonlinear by (i) soft saturation of lift/moment with alpha
(CLa linear to ~12 deg, 50 % at 25 deg), (ii) optional pitching-moment stiffening/softening ``cm_nl`` (ASSUMED, no data), (iii) drag polar from the Rev E performance model, (iv) full rigid-body
kinematics incl. inertia coupling (Ixx = 0.19 kg m^2 << Iyy = 11 kg m^2), gravity, thrust with auto-throttle.  Products of inertia are neglected (Ixz = -0.18 kg m^2, tilt 0.9 deg: small).
Body axes x fwd, y right, z down.  No data validate this model: it checks the CONTROL LAW, not the aircraft."""
import numpy as np, json, os
from dataclasses import dataclass
from .plant import build, envelope, ENVELOPE
from . import actuators as ACT
from ..atmos import isa, G0

MGRID = np.array([0.20, 0.30, 0.45, 0.60, 0.80, 0.90, 0.95, 1.00, 1.05, 1.10, 1.20, 1.30, 1.40])

class Aero:
    def __init__(self, h, frac, cm_nl=0.0):
        self.h, self.frac, self.cm_nl = h, frac, cm_nl
        self.P = [build("g", float(M), h, 0.0, frac) for M in MGRID]; p0 = self.P[0]; self.S, self.b, self.c = p0.S, p0.b, p0.c
        keys = ["CLa", "CLd", "Cm_a", "Cm_d", "Cm_q", "Cy_b", "Cl_b", "Cn_b", "Cl_p", "Cn_r", "Cl_r", "Cn_p", "Cl_da", "Cn_dr", "Cy_dr"]
        self.T = {k: np.array([getattr(p, k) for p in self.P]) for k in keys}
        self.m, self.Ixx, self.Iyy, self.Izz = p0.m, p0.Ixx, p0.Iyy, p0.Izz
    def co(self, M):
        return {k: float(np.interp(M, MGRID, v)) for k, v in self.T.items()}

def sat_alpha(a, a_lin=0.21, a_max=0.44):
    """soft saturation: linear to ~12 deg, asymptote a_max (25 deg)"""
    return a_max*np.tanh(a/a_max) if abs(a) > 0 else 0.0

@dataclass
class Faults:
    freeplay_deg: float = 0.0; hardover: tuple = None; wind_gust: tuple = None   # gust: (t0, T, alpha_deg_peak, beta_deg_peak)

def actuator_step(st, cmd, dt, surf, q, free_deg, rate_scale=1.0, wa=None):
    """st=[delta, ddot, hub] rad; 2nd-order servo with rate and q-scheduled position limit, free-play (hysteresis) between servo output and surface."""
    s = ACT.SERVO[surf]; wa = wa or s["wa"]; dmax = np.radians(ACT.dmax_deg(surf, q)); rl = np.radians(s["rate_dps"])*rate_scale
    cmd = np.clip(cmd, -dmax, dmax); d, dd = st[0], st[1]
    acc = wa*wa*(cmd-d)-2*0.7*wa*dd; dd = np.clip(dd+acc*dt, -rl, rl); d = np.clip(d+dd*dt, -dmax, dmax)
    # free-play: surface follows the servo output only after the gap (+-free/2) is taken up
    gap = np.radians(free_deg)/2; hub = st[2]
    if d > hub+gap: hub = d-gap
    elif d < hub-gap: hub = d+gap
    st[0], st[1], st[2] = d, dd, hub; return hub if free_deg > 0 else d    # surface position

def run(scn):
    """scn: dict(M0,h,frac,T,dt,sched,cmd(t)->(nz_c, p_c|phi_c...),faults,cm_nl,k_unc,...) -> dict of arrays"""
    M0, h0, frac = scn["M0"], scn["h"], scn["frac"]; T = scn.get("T", 8.0); dt = scn.get("dt", 0.0005); A = Aero(h0, frac, scn.get("cm_nl", 0.0))
    unc = scn.get("unc", {}); ctrl = scn["ctrl"]; faults = scn.get("faults", Faults())
    m, Ixx, Iyy, Izz = A.m, A.Ixx, A.Iyy, A.Izz; S, b, c = A.S, A.b, A.c; Tm, p_, rho, a, mu = isa(h0); V = M0*float(a)
    # ---- trim at (M0,h0): level, solve alpha, canard, thrust
    from scipy.optimize import fsolve
    co = A.co(M0); q0 = 0.5*float(rho)*V*V; cd0 = scn["cd0"](M0, h0); kk = scn.get("kind", 0.28)
    def force_res(x):
        al, de = x; ae = sat_alpha(al); CL = co["CLa"]*ae+co["CLd"]*de; Cm = co["Cm_a"]*ae*scn.get("k_cm", 1.0)+co["Cm_d"]*de+scn.get("cm0", 0.0)
        return [q0*S*CL*np.cos(al)-m*G0+0*np.sin(al), Cm]
    al0, de0 = fsolve(force_res, [0.03, 0.0]); CD = cd0+kk*(co["CLa"]*sat_alpha(al0)+co["CLd"]*de0)**2; Dtrim = q0*S*CD*(1+0*np.cos(al0))
    state = np.zeros(12); u, w = V*np.cos(al0), V*np.sin(al0)
    # state: u v w p q r phi theta psi x y h
    state[:] = [u, 0, w, 0, 0, 0, 0, al0, 0, 0, 0, h0]
    Tmax = scn["thrust"](M0, h0); thr = Dtrim/Tmax; M_target = scn.get("M_target", M0)
    # actuators [delta, ddot, hub]
    act = {k: np.array([v, 0.0, v]) for k, v in dict(canard=de0, elevon=0.0, rudder=0.0).items()}
    ctrl.reset(de0, M0, h0, frac, A)
    n = int(T/dt); rec = []; buf = {k: [0.0]*max(int(ACT_DELAY/dt), 1) for k in act}
    cmd_prev = dict(canard=de0, elevon=0.0, rudder=0.0)
    for i in range(n):
        t = i*dt; u, v, w, pp, qq, rr, ph, th, ps, xx, yy, hh = state
        Tm, p_, rho, a, mu = isa(hh); V = float(np.sqrt(u*u+v*v+w*w)); M = V/float(a); qd = 0.5*float(rho)*V*V
        al = np.arctan2(w, u); be = np.arcsin(np.clip(v/V, -0.9, 0.9)); co = A.co(M)
        ag = bg = 0.0
        if faults.wind_gust:
            t0, TT, ap, bp = faults.wind_gust
            if t0 <= t <= t0+TT: f = 0.5*(1-np.cos(2*np.pi*(t-t0)/TT)); ag = np.radians(ap)*f; bg = np.radians(bp)*f
        al_a, be_a = al+ag, be+bg        # gust adds to the aerodynamic angles
        k = lambda name: unc.get(name, 1.0)
        dc, de_, dr_ = act["canard"][2] if faults.freeplay_deg > 0 else act["canard"][0], act["elevon"][2] if faults.freeplay_deg > 0 else act["elevon"][0], act["rudder"][2] if faults.freeplay_deg > 0 else act["rudder"][0]
        if faults.hardover and t >= faults.hardover[1]: 
            if faults.hardover[0] == "canard": dc = np.radians(faults.hardover[2])
        ae = sat_alpha(al_a)
        CL = co["CLa"]*k("k_cla")*ae+co["CLd"]*k("k_md")*dc
        Cm = (-(( -co["Cm_a"]/co["CLa"])+unc.get("dSM", 0.0))*co["CLa"]*k("k_cla")*ae if True else 0.0)+co["Cm_d"]*k("k_md")*dc+co["Cm_q"]*k("k_mq")*qq*c/(2*V)+A.cm_nl*co["Cm_a"]*ae**3/0.2**2+scn.get("cm0", 0.0)
        CD = cd0v(scn, M, hh)+kk*CL**2
        CY = co["Cy_b"]*be_a+co["Cy_dr"]*dr_; Cl = co["Cl_b"]*be_a*k("k_lat")+co["Cl_p"]*k("k_lat")*pp*b/(2*V)+co["Cl_r"]*rr*b/(2*V)+abs(co["Cl_da"])*de_*k("k_da")
        Cn = co["Cn_b"]*be_a*k("k_lat")+co["Cn_p"]*pp*b/(2*V)+co["Cn_r"]*rr*b/(2*V)*k("k_lat")+co["Cn_dr"]*dr_
        Lft, Drg, Y = qd*S*CL, qd*S*CD, qd*S*CY
        Fx = -Drg*np.cos(al)*np.cos(be)-Y*np.cos(al)*np.sin(be)+Lft*np.sin(al); Fy = Y*np.cos(be)-Drg*np.sin(be); Fz = -Drg*np.sin(al)*np.cos(be)-Y*np.sin(al)*np.sin(be)-Lft*np.cos(al)
        Tt = thr*scn["thrust"](M, hh); Fx += Tt
        nz_meas = -Fz/(m*G0); ay_meas = Fy/(m*G0)           # specific force along -z and y [g]
        # ---- controller
        out = ctrl.step(t, dt, dict(q=qq, p=pp, r=rr, phi=ph, theta=th, nz=nz_meas, ay=ay_meas, M=M, h=hh, qbar=qd, alpha=al, beta=be, V=V), scn)
        for kname, cname in (("canard", "dc"), ("elevon", "da"), ("rudder", "dr")): cmd_prev[kname] = out[cname]
        # actuators (with transport delay)
        for kname in act:
            buf[kname].append(cmd_prev[kname]); cm = buf[kname].pop(0)
            actuator_step(act[kname], cm, dt, kname, qd, faults.freeplay_deg, rate_scale=scn.get("rate_scale", 1.0), wa=scn.get("wa"))
        thr = np.clip(thr+dt*(scn.get("Kthr", 0.5)*(M_target-M)*1.0+0.0*0), 0.1, 1.0) if scn.get("autothrottle", True) else thr
        # ---- rigid body
        ud = rr*v-qq*w+Fx/m-G0*np.sin(th); vd = pp*w-rr*u+Fy/m+G0*np.cos(th)*np.sin(ph); wd = qq*u-pp*v+Fz/m+G0*np.cos(th)*np.cos(ph)
        pd = (qd*S*b*Cl+(Iyy-Izz)*qq*rr)/Ixx; qd_ = (qd*S*c*Cm+(Izz-Ixx)*pp*rr)/Iyy; rd = (qd*S*b*Cn+(Ixx-Iyy)*pp*qq)/Izz
        phd = pp+np.tan(th)*(qq*np.sin(ph)+rr*np.cos(ph)); thd = qq*np.cos(ph)-rr*np.sin(ph); psd = (qq*np.sin(ph)+rr*np.cos(ph))/np.cos(th)
        hd = u*np.sin(th)-v*np.sin(ph)*np.cos(th)-w*np.cos(ph)*np.cos(th)
        d = np.array([ud, vd, wd, pd, qd_, rd, phd, thd, psd, 0, 0, hd]); state = state+dt*d
        if i % 10 == 0:
            rec.append([t, M, hh, np.degrees(al), np.degrees(be), np.degrees(pp), np.degrees(qq), np.degrees(rr), np.degrees(ph), np.degrees(th), nz_meas, ay_meas,
                        np.degrees(act["canard"][0]), np.degrees(act["elevon"][0]), np.degrees(act["rudder"][0]), np.degrees(cmd_prev["canard"]), thr, np.degrees(act["canard"][1]), qd])
        if not np.all(np.isfinite(state)) or abs(np.degrees(al)) > 60 or hh < -100: break
    R = np.array(rec); names = "t M h alpha beta p q r phi theta nz ay d_canard d_elevon d_rudder cmd_canard thr canard_rate qbar".split()
    return dict(names=names, data=R, trim=dict(alpha_deg=float(np.degrees(al0)), canard_deg=float(np.degrees(de0)), thr=float(Dtrim/Tmax)))

ACT_DELAY = 0.0077
def cd0v(scn, M, h): return scn["cd0"](M, h)
