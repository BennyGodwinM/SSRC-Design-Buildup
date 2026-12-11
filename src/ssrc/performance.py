"""Point-performance and mission model: thrust-drag excess, level acceleration run, climb, takeoff, landing, fuel, range footprint."""
import numpy as np
from scipy.integrate import solve_ivp
from .atmos import isa, G0
from .design import Design
from .aero import Aero
from .mass import summary

class Perf:
    def __init__(self, d, A=None):
        self.d = d; self.A = A or Aero(d); self.inst = d.p["engine"]["install_loss"]
        self.m0 = summary(d)["mass"]; self.fuel0 = d.p["mass_kg"]["fuel"]

    def thrust(self, M, h, thr=1.0):
        F, mf, md = self.d.engine.perf(M, h, throttle=thr, install=self.inst)
        return F*self.d.n_eng, mf*self.d.n_eng

    def drag(self, M, h, m):
        A = self.A; A_h = A.h; A.h = h; A._wave_cache = A._wave_cache   # wave drag is q-normalised; friction depends on h through Re
        D, c, q, CL = A.drag(M, m*G0, h); A.h = A_h
        return D

    def level_table(self, h, Ms, m=None):
        m = m or (self.m0-0.5*self.fuel0)
        return [(M, self.thrust(M, h)[0], self.drag(M, h, m)) for M in Ms]

    def max_level_mach(self, h, m=None, margin=1.0):
        Ms = np.linspace(0.7, 1.5, 81); m = m or (self.m0-0.5*self.fuel0)
        ex = [self.thrust(M, h)[0]/margin - self.drag(M, h, m) for M in Ms]
        # highest M with positive excess contiguous from M=0.9 onward (must pass the drag-rise hump)
        ok = [M for M, e in zip(Ms, ex) if e > 0]
        # require continuity from 0.9
        top = 0.0
        for M, e in zip(Ms, ex):
            if M < 0.9: continue
            if e > 0: top = M
            else: break
        return top

    def accel_run(self, h, M0=0.6, M1=1.3, m0=None, hold_s=0.0, dt_out=0.5, thr=1.0):
        """Level acceleration at constant altitude h: integrate V(t), x(t), fuel. Returns arrays."""
        m0 = m0 or (self.m0-0.35*self.fuel0)
        T, p, rho, a, mu = isa(h); a = float(a)
        def f(t, y):
            V, x, mf = y; M = V/a
            F, fr = self.thrust(M, h, thr); D = self.drag(M, h, m0-mf)
            return [(F-D)/(m0-mf), V, fr]
        ev = lambda t, y: y[0]/a-M1; ev.terminal = True
        sol = solve_ivp(f, [0, 400], [M0*a, 0.0, 0.0], events=ev, max_step=1.0, rtol=1e-5)
        return sol

    def takeoff_rail(self, v_launch=62.0, L_rail=70.0):
        m = self.m0; F, _ = self.thrust(0.0, 0.0); a = F/m
        return np.sqrt(2*a*L_rail), a/G0

    def stall_speed(self, m, clmax=1.2, h=0.0):
        T, p, rho, a, mu = isa(h); return np.sqrt(2*m*G0/(float(rho)*self.d.Sref*clmax))

def mission(self):
        """Fuel and time budget for one Boom flight (rail launch, climb, level accel, dash, decel, return, landing)."""
        d = self.d; h = d.p["mission"]["altitude_test_m"]; fl = []
        T, p, rho, a, mu = isa(h); a = float(a)
        full = self.thrust(0.2, 0.0)[1]            # kg/s at full thrust near SL
        idle = 0.0073*(d.engine.thrust_sl/1100.0)*d.n_eng   # kg/s idle (P1000 data: 550 ml/min x 0.8 kg/L)
        fl.append(("Start and ground idle on rail (30 s) + start fuel", 30, 0, 30*idle+0.12))
        fl.append(("Rail launch and transition (6 s, full)", 6, 0.4, 6*full))
        # climb energy method at M0.8
        m = self.m0-0.9; V0 = 75.0; V1 = 0.8*a
        dE = 0.5*(V1**2-V0**2) + G0*h
        Mc = 0.55; Tn, ff = self.thrust(Mc, 0.5*h); Dn = self.drag(Mc, 0.5*h, m)
        Pex = max((Tn-Dn)*0.5*(V0+V1), 1.0); tclimb = dE*m/Pex
        fl.append(("Climb to test altitude (energy method)", tclimb, 0.5*(V0+V1)*tclimb/1e3, tclimb*ff))
        sol = self.accel_run(h, 0.8, d.p["mission"]["mach_target"], m0=m-0.4)
        fl.append(("Level acceleration M0.8 to target", sol.t[-1], sol.y[1][-1]/1e3, sol.y[2][-1]))
        Mt = d.p["mission"]["mach_target"]; Tt, fft = self.thrust(Mt, h); Dt = self.drag(Mt, h, m-1.0)
        thr = min(1.0, Dt/Tt) if Tt > 0 else 1.0
        tdash = d.p["mission"]["dash_s"]
        fl.append(("Supersonic dash (hold)", tdash, Mt*a*tdash/1e3, tdash*fft*max(thr, 0.8)))
        fl.append(("Deceleration to M0.8 at idle", 25.0, 6.0, 25*idle))
        Tr, fr = self.thrust(0.6, h); Dr = self.drag(0.6, h, m-2.0)
        tret = d.p["mission"]["return_leg_km"]*1e3/(0.6*a)
        fl.append(("Return leg at M0.6 (T = D)", tret, d.p["mission"]["return_leg_km"], tret*fr*min(1.0, Dr/Tr)))
        fl.append(("Descent, pattern, landing (90 s at idle)", 90, 6.0, 90*idle))
        tot = sum(f[3] for f in fl)
        return fl, tot, tot*(1+d.p["mission"]["reserve_frac"])

Perf.mission = mission

if __name__ == "__main__":
    d = Design(); P = Perf(d)
    print("mass0 %.2f kg" % P.m0)
    for h in (0, 1000, 2000, 3000, 5000):
        print("h=%5d  max level Mach (T>D, ctg from 0.9): %.2f   with 15%% margin: %.2f" % (h, P.max_level_mach(h), P.max_level_mach(h, margin=1.15)))
    print("rail exit speed (70 m): %.1f m/s, a=%.1f g; Vs(1.2,25kg)=%.1f m/s" % (*P.takeoff_rail(), P.stall_speed(P.m0)))
    sol = P.accel_run(1000.0, 0.6, 1.2)
    T = sol.t; V = sol.y[0]; X = sol.y[1]; mf = sol.y[2]; a = float(isa(1000.0)[3])
    print("0.6->%.2f in %.1f s over %.1f km, fuel %.2f kg" % (V[-1]/a, T[-1], X[-1]/1e3, mf[-1]))
    fl, tot, req = P.mission()
    for f in fl: print("  %-52s %6.1f s  %6.1f km  %5.2f kg" % f)
    print("  fuel burned %.2f kg; required with reserve %.2f kg; carried %.2f kg" % (tot, req, d.p["mass_kg"]["fuel"]))
