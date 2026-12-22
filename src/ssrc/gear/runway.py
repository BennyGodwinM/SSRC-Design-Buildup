"""Takeoff and landing simulations (2-D rigid body on the gear for the ground phase, point mass in the air).
Ground-phase moment balance about the main-wheel contact; canard is the pitch control (Cm_d from Rev E VLM at M0.15)."""
import json, os
import numpy as np
from ..atmos import isa, G0
from . import common as C
from .common import GP

def _env(h=0.0, dT=0.0):
    T, p, rho, a, mu = isa(h); T2 = T+dT; rho2 = p/(287.053*T2)
    return float(rho2), float(np.sqrt(1.4*287.053*T2))

def takeoff(m_gear=1.0, Vr=None, fuel_frac=1.0, h=0.0, dT=0.0, mu_roll=None, headwind=0.0, alpha_target=12.0, gear_CdA=0.012,
            xm=None, xn=None, H=None, dt=0.002, thrust_scale=1.0, CLscale=1.0, dmax_deg=25.0, Cmd_scale=1.0, verbose=False):
    """Ground roll: moments about the main contact. N_n = -sum(M_other)/s_n while on the nose wheel; nose lifts when N_n<0.
    Positive moment = nose up. Weight, thrust (centerline, height H), drag and D'Alembert force at the CG, lift at CG, aero Cm about CG."""
    G = GP["geometry"]; xm = xm or G["x_main"]; xn = xn or G["x_nose"]; H = H or G["H_cl"]
    mu = GP["ground"]["mu_roll_hard"] if mu_roll is None else mu_roll
    st = C.with_gear(fuel_frac, 0.65*m_gear, 0.35*m_gear, xm, xn); ac = C.aircraft(fuel_frac)
    m = st["m"]; W = m*G0; S = ac["S"]; rho, a = _env(h, dT)
    s_cg = xm-st["x_cg"]; hc = H+st["z_cg"]; Ip = st["Iyy"]+m*(s_cg**2+hc**2); sn = xm-xn
    Cm_a = ac["Cm_a"]+ac["CLa"]*(st["x_cg"]-ac["x_cg"])/ac["mac"]; Cm_d = ac["Cm_d"]*Cmd_scale; dmax = np.radians(dmax_deg)
    th_lim = np.radians(GP["aero_low_speed"]["alpha_max_deg"]); ge = GP["aero_low_speed"]["ground_effect_CL_gain"]
    CLmax = C.CL_alpha(th_lim)*CLscale
    Vr = 40.0 if Vr is None else Vr
    x = V = th = q = t = 0.0; on_nose = True; t_rot = V_rot = None; lift = False; x_nl = V_nl = None
    x_lof = V_lof = t_lof = th_lof = None; Nn_min = 1.0; hist = []; k = 0
    def moments(th, T, Lf, Df, ax, dcmd, q_dyn):
        c, s_ = np.cos(th), np.sin(th)
        def M(r, F): X = r[0]*c-r[1]*s_; Z = r[0]*s_+r[1]*c; return X*F[1]-Z*F[0]
        Mt = M((s_cg, H), (T*c, T*s_)); Mw = M((s_cg, hc), (0, -W)); Ml = M((s_cg, hc), (0, Lf)); Md = M((s_cg, hc), (-Df, 0)); Mi = M((s_cg, hc), (-m*ax, 0))
        Ma = q_dyn*S*ac["mac"]*(Cm_a*th+Cm_d*dcmd)
        return Mt+Mw+Ml+Md+Mi+Ma, dict(Mt=Mt, Mw=Mw, Ma=Ma)
    while t < 40.0 and not lift:
        Vrel = V+headwind; qd = 0.5*rho*Vrel**2; T = C.thrust(max(Vrel, 0), h, dT)*thrust_scale
        CL = C.CL_alpha(th)*CLscale*(1+ge); CD = C.CD_alpha(th, CL, gear_CdA, S); Lf = qd*S*CL; Df = qd*S*CD
        if t_rot is None and V >= Vr: t_rot = t; V_rot = V
        if t_rot is None: dcmd = 0.0
        else: dcmd = dmax if th < np.radians(4) else float(np.clip(5.0*(np.radians(alpha_target)-th)-0.5*q, -dmax, dmax))
        Nm = max(W-Lf-T*np.sin(th), 0.0)
        ax = (T*np.cos(th)-Df-mu*Nm)/m
        Msum, parts = moments(th, T, Lf, Df, ax, dcmd, qd)
        if on_nose:
            Nn = -Msum/sn; Nn_min = min(Nn_min, Nn/W)
            if Nn < 0 and t_rot is not None: on_nose = False; x_nl = x; V_nl = V
            elif Nn < 0 and V > 1: pass
        else:
            qdd = Msum/Ip; q += qdd*dt; th += q*dt
            if th < 0: th = 0.0; q = max(q, 0.0)
            if th > th_lim: th = th_lim; q = min(q, 0.0)
            if W-Lf-T*np.sin(th) <= 0: lift = True; x_lof = x; V_lof = V; t_lof = t; th_lof = th
        k += 1
        if k % 25 == 0: hist.append((t, V, float(np.degrees(th)), float(Nn_min if on_nose else 0.0)))
        V += ax*dt; x += V*dt; t += dt
    dist50 = None
    if lift:
        z = 0.0; Vv = V_lof; xx = x_lof; tt = t_lof; al = max(th_lof, np.radians(8.0)); gam = 0.0
        while tt < t_lof+40:
            qd = 0.5*rho*(Vv+headwind)**2; CL = min(C.CL_alpha(al)*CLscale, CLmax); CD = C.CD_alpha(al, CL, gear_CdA, S); T = C.thrust(max(Vv+headwind, 0), h, dT)*thrust_scale
            Vv += (T*np.cos(al)-qd*S*CD-W*np.sin(gam))/m*dt; gam += (T*np.sin(al)+qd*S*CL-W*np.cos(gam))/(m*max(Vv, 1.0))*dt
            xx += Vv*np.cos(gam)*dt; z += Vv*np.sin(gam)*dt; tt += dt
            if z >= 15.24: dist50 = float(xx); break
    return dict(mass=float(m), Vr=float(Vr), V_rot=V_rot, x_nose_lift=x_nl, V_nose_lift=V_nl, x_lof=x_lof, V_lof=V_lof, t_lof=t_lof, theta_lof_deg=None if th_lof is None else float(np.degrees(th_lof)),
                dist50=dist50, t_rot_to_lof=None if (t_lof is None or t_rot is None) else float(t_lof-t_rot), Nn_min_frac=float(Nn_min), mu=mu, Cm_a=float(Cm_a), hist=hist)

def landing(m_gear=1.0, fuel_frac=0.15, h=0.0, dT=0.0, mu_brake=None, chute=True, headwind=0.0, V_app_factor=1.20, alpha_td_deg=12.0, sink=1.0, brake_start_s=1.5,
            gear_CdA=0.012, dt=0.005, brake_scale=1.0, xm=None, xn=None, H=None, idle_N=0.0, derotate_s=2.0):
    """Touchdown at alpha_td; derotate; brakes + chute. Returns Vtd, ground roll and peak decel."""
    G = GP["geometry"]; xm = xm or G["x_main"]; xn = xn or G["x_nose"]; H = H or G["H_cl"]
    st = C.with_gear(fuel_frac, 0.65*m_gear, 0.35*m_gear, xm, xn); ac = C.aircraft(fuel_frac)
    m = st["m"]; W = m*G0; S = ac["S"]; rho, a = _env(h, dT)
    CLtd = C.CL_alpha(np.radians(alpha_td_deg)); Vs = np.sqrt(2*W/(rho*S*CLtd)); Vtd = V_app_factor*Vs*0.93   # touchdown at ~1.1 Vs after flare
    mub = GP["ground"]["mu_brake_hard"] if mu_brake is None else mu_brake
    mu_r = GP["ground"]["mu_roll_hard"]
    V = Vtd-0.0; x = 0.0; t = 0.0; Vmax_brake = 0.0; E_brake = 0.0; peak_dec = 0.0; qmax = 0
    ch = GP["chute"]; log = []
    while V > 0.5 and t < 120:
        al = np.radians(alpha_td_deg)*max(0.0, 1-t/derotate_s)+np.radians(1.0)*min(1.0, t/derotate_s)*0
        CL = C.CL_alpha(al); CD = C.CD_alpha(al, CL, gear_CdA, S); qd = 0.5*rho*(V+headwind)**2
        Lf = qd*S*CL; Df = qd*S*CD
        Dch = 0.0
        if chute and t >= ch["deploy_delay_s"]: Dch = qd*ch["CdA_m2"]*min(1.0, (t-ch["deploy_delay_s"])/1.0)
        N = max(W-Lf, 0.0)
        Fb = (mub*brake_scale*N if t >= brake_start_s else mu_r*N)
        dec = (Df+Dch+Fb+idle_N)/m
        E_brake += (Fb)*V*dt
        peak_dec = max(peak_dec, dec)
        V -= dec*dt; x += V*dt; t += dt
    return dict(mass=float(m), Vs_td=float(Vs), V_td=float(Vtd), roll=float(x), t_stop=float(t), E_brake_J=float(E_brake), peak_decel_g=float(peak_dec/G0), chute=chute, mu_brake=mub)

def best_Vr(m_gear=1.0, **kw):
    rows = []
    for Vr in np.arange(26, 50, 2.0):
        r = takeoff(m_gear, Vr=float(Vr), **kw); rows.append(dict(Vr=float(Vr), x_lof=r["x_lof"], V_lof=r["V_lof"], dist50=r["dist50"], th=r["theta_lof_deg"], t=r["t_rot_to_lof"]))
    return rows

if __name__ == "__main__":
    for Vr in (30, 36, 40, 44):
        print(takeoff(1.2, Vr=Vr))
    print(landing(1.2)); print(landing(1.2, chute=False))
