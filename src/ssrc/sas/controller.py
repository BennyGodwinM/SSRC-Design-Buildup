"""Flight-control implementation of the SAS (continuous-time Euler integration at the sim step; same structure as the linear design in pitch.py / lat.py).
Pitch:  u_c = d_trim(M) - notch[ Kq q_f + Kn (nz_f - nz_c) + Ki xi ],  xi' = nz_f - nz_c
Roll:   da_c = -notch[ Kp (p_f - p_c) + Kip xi_p ],  p_c = clip(Kphi (phi_c - phi), +-p_max(M,q))
Yaw:    dr_c = -notch[ Kr r_wo + Kay ay_f ]
Gains are scheduled on Mach (table) and scaled by q_ref/q (control effectiveness ~ q).  Notch: 59 Hz fuselage bending."""
import json, os, numpy as np
from .pitch import W_NOTCH, W_GYRO, W_ACC
from .lat import TAU_W

class Notch:
    def __init__(self, w0=W_NOTCH, zn=0.08, zd=0.7): self.w0, self.zn, self.zd = w0, zn, zd; self.x = np.zeros(2)
    def step(self, u, dt):
        w0 = self.w0; x1, x2 = self.x; x2d = -w0*w0*x1-2*self.zd*w0*x2+u; y = u+2*(self.zn-self.zd)*w0*x2
        self.x = np.array([x1+dt*x2, x2+dt*x2d]); return y

class SAS:
    def __init__(self, table, n_tables=None):
        """table: dict(M=[...], q=[...], pitch=[[Kq,Kn,Ki],...], lat=[[Kp,Kip,Kr,Kay],...])  (gains at design q)"""
        self.t = {k: np.array(v) for k, v in table.items()}
    def gains(self, M, qbar):
        T = self.t; Ms = T["M"]; Mc = np.clip(M, Ms[0], Ms[-1])
        g = lambda arr: np.array([np.interp(Mc, Ms, arr[:, j]) for j in range(arr.shape[1])])
        sp = np.interp(Mc, Ms, T["qp"])/max(qbar, 500.0); sl = np.interp(Mc, Ms, T["ql"])/max(qbar, 500.0)          # effectiveness scaling ~ 1/q
        return g(T["pitch"])*sp, g(T["lat"])*sl
    def reset(self, de_trim, M0, h0, frac, A):
        self.bias = de_trim; self.qf = 0.0; self.nzf = np.array([1.0, 0.0]); self.xi = 0.0; self.pf = 0.0; self.rf = 0.0; self.xw = 0.0; self.ayf = 0.0; self.xip = 0.0
        self.nt = {k: Notch() for k in ("c", "a", "r")}; self.A = A; self.frac = frac
        self.trim_tab = None
    def step(self, t, dt, s, scn):
        Kp_, Kl_ = self.gains(s["M"], s["qbar"]); Kq, Kn, Ki = Kp_; Kp, Kip, Kr, Kay = Kl_
        cmd = scn["cmd"](t); phi_c = cmd.get("phi", 0.0); nz_c = cmd.get("nz", 1.0)/max(np.cos(phi_c), 0.2); pmax = np.radians(cmd.get("pmax", 360.0))
        # sensors
        self.qf += dt*W_GYRO*(s["q"]-self.qf)
        n0, n1 = self.nzf; n1d = W_ACC**2*(s["nz"]-n0)-2*0.7*W_ACC*n1; self.nzf = np.array([n0+dt*n1, n1+dt*n1d]); nzf = self.nzf[0]
        self.pf += dt*W_GYRO*(s["p"]-self.pf); self.rf += dt*W_GYRO*(s["r"]-self.rf); self.xw += dt*(self.rf-self.xw)/TAU_W
        self.ayf += dt*200.0*(s["ay"]-self.ayf)
        # pitch
        e = nzf-nz_c; self.xi += dt*e
        self.xi = np.clip(self.xi, -2.0, 2.0)                                                  # anti-windup clamp
        u = -(Kq*self.qf+Kn*e+Ki*self.xi)
        dc = self.bias+self.nt["c"].step(u, dt)
        # roll
        pc = np.clip(cmd.get("Kphi", 4.0)*(phi_c-s["phi"]), -pmax, pmax) if "phi" in cmd else np.radians(cmd.get("p", 0.0))
        self.xip += dt*(self.pf-pc); self.xip = np.clip(self.xip, -3, 3)
        da = -self.nt["a"].step(Kp*(self.pf-pc)+Kip*self.xip, dt)
        dr = -self.nt["r"].step(Kr*(self.rf-self.xw)+Kay*self.ayf, dt)
        return dict(dc=dc, da=da, dr=dr)
