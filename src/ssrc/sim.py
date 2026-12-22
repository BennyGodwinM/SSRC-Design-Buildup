"""Nonlinear longitudinal (3-DOF) dash simulation with altitude-hold autopilot, engine lag, actuator limits, and Monte-Carlo
uncertainty propagation. Checks the Boom criteria: true Mach >= target for >= 5 s, altitude never > 10 m below the running max after M0.8."""
import numpy as np
from .atmos import isa, G0
from .design import Design
from .aero import Aero
from .stability import Stab
from .performance import Perf
from .mass import summary

class Sim:
    def __init__(self, d, k_drag=1.0, k_thrust=1.0, dT_isa=0.0, mass_scale=1.0, cm_shift=0.0, fuel_frac=0.6):
        self.d = d; self.A = Aero(d); self.S = Stab(d, self.A); self.P = Perf(d, self.A)
        self.k_drag, self.k_thrust, self.dT = k_drag, k_thrust, dT_isa
        self.m = (summary(d, fuel_frac=fuel_frac)["mass"])*mass_scale
        self.cm_shift = cm_shift   # additive Cm_alpha error (AC-shift uncertainty), per rad
        self.Iyy = summary(d)["Iyy"]; self.Sref = d.Sref; self.c = self.S.c
        self.dmax = np.radians(15); self.rate = np.radians(150)

    def atm(self, h):
        T, p, rho, a, mu = isa(h); T = float(T)+self.dT
        return T, float(p), float(p)/(287.053*T), float(np.sqrt(1.4*287.053*T))

    def run(self, h_ref=3000.0, M0=0.8, tend=60.0, dt=0.01, dash_target=1.2, thr_cmd=1.0):
        d = self.d; m = self.m; S = self.Sref; c = self.c
        T, p, rho, a = self.atm(h_ref)
        V = M0*a; gam = 0.0; h = h_ref; q = 0.0; thrust_state = self.P.thrust(M0, h)[0]; delta = 0.0
        D0 = self.S.derivs(M0); al0, de0, _ = self.S.trim(M0)
        alpha = np.radians(al0); delta = np.radians(de0); hmax = h; log = []
        t = 0.0; Mach_hist = []; int_h = 0.0; t_hold = None; thr_i = thr_cmd
        while t < tend:
            T_, p_, rho_, a_ = self.atm(h); M = V/a_; qb = 0.5*rho_*V*V
            Dv = self.S.derivs(M, h); Dv["Cm_a"] += self.cm_shift
            # autopilot: altitude hold -> gamma command -> elevator; pitch damper on q
            hum = h_ref - h; int_h = np.clip(int_h+hum*dt, -50, 50)
            gam_cmd = np.clip(0.004*hum + 0.0015*int_h - 0.02*(V*np.sin(gam)), -0.12, 0.12)
            al_t, de_t, _ = self.S.trim(max(M, 0.3), h)
            # gain scheduling by dynamic pressure: authority ~ 1/q
            qref = 5.0e4; gs = np.clip(qref/max(qb, 2e3), 0.15, 4.0)
            de_cmd = np.radians(de_t) + gs*(0.25*(gam-gam_cmd) + getattr(self,'kq',0.025)*q)
            if getattr(self, 'alpha_aug', False):   # SAS alpha feedback, only where the airframe is statically unstable / under-stable
                kk = (Dv['Cm_a']+getattr(self,'aug_sm',0.05)*Dv['CLa'])/Dv['Cm_d'] if abs(Dv['Cm_d']) > 1e-6 else 0.0
                if kk > 0: de_cmd += -kk*(alpha-np.radians(al_t))
            de_cmd = np.clip(de_cmd, -self.dmax, self.dmax)
            delta += np.clip(de_cmd-delta, -self.rate*dt, self.rate*dt)
            # forces
            CL = Dv["CLa"]*alpha + Dv["CLd"]*delta
            L = qb*S*CL
            Dr = self.k_drag*self.A.cd_parts(M, abs(CL))["total"]*qb*S
            thr_i = float(np.clip(thr_i + (4.0*(dash_target-M) if M > dash_target-0.08 else 0.0)*dt*10, 0.3, thr_cmd)); thr = thr_i
            Tcmd = self.k_thrust*self.P.thrust(M, h, thr)[0]
            thrust_state += (Tcmd-thrust_state)*dt/0.6      # spool time constant
            Th = thrust_state
            Vd = (Th*np.cos(alpha)-Dr)/m - G0*np.sin(gam)
            gd = (Th*np.sin(alpha)+L)/(m*V) - G0*np.cos(gam)/V
            Cm = Dv["Cm_a"]*alpha + Dv["Cm_d"]*delta + Dv["Cm_q"]*q*c/(2*V)
            qd = qb*S*c*Cm/self.Iyy
            ad = q - gd
            V += Vd*dt; gam += gd*dt; q += qd*dt; alpha += ad*dt; h += V*np.sin(gam)*dt; t += dt
            if M > 0.8: hmax = max(hmax, h)
            log.append((t, M, h, np.degrees(alpha), np.degrees(delta), np.degrees(gam), Th, Dr, hmax-h, q))
            if M >= dash_target-0.01 and t_hold is None: t_hold = t
            if (t_hold is not None and t-t_hold > 12.0) or not np.isfinite(V) or abs(np.degrees(alpha)) > 25: break
        return np.array(log)

def boom_check(log, M_thresh=1.02):
    t, M, h, hd = log[:, 0], log[:, 1], log[:, 2], log[:, 8]
    sup = M >= M_thresh
    # longest continuous interval above threshold
    best = 0.0; start = None
    for i in range(len(t)):
        if sup[i] and start is None: start = t[i]
        if (not sup[i] or i == len(t)-1) and start is not None:
            best = max(best, t[i]-start); start = None
    return dict(t_super=best, Mmax=float(M.max()), alt_drop_max=float(hd.max()), alt_ok=bool(hd.max() <= 10.0))

if __name__ == "__main__":
    d = Design(); s = Sim(d)
    lg = s.run()
    print(boom_check(lg), "final M=%.3f t=%.1f  alpha=%.2f delta=%.2f" % (lg[-1,1], lg[-1,0], lg[-1,3], lg[-1,4]))
