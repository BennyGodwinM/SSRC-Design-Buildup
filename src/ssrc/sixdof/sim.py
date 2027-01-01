"""Nonlinear 6-DOF rigid-body simulation of SSRC-1 (quaternion attitude, flat-earth NED, RK4) with the SAS in the loop.
Subsystems: aero (aero.py: CFD-calibrated database, alpha limiter physics = low-speed pitch-up table), engine (P1000 deck with spool lag, fuel burn, flameout),
servos (2nd order, rate limit, q-scheduled hinge-moment authority, free-play, delay, jam/hardover), sensors (gyro/accel/air data/alpha vane with noise, bias, lag),
ground contact (3-point gear + tail skid, tyre side force, brakes, nose steering), wind + Dryden turbulence.
State x = [xN yE zD u v w q0 q1 q2 q3 p q r]; fuel mass integrated separately.  Rigid-body RK4 with surfaces/thrust/gust held over each step."""
import math, os, sys, json, numpy as np
from .aero import Veh, forces, static_margin, DEG
from .env import Env
from ..atmos import G0
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "mission"), os.path.join(ROOT, "propulsion")]

# ------------------------------------------------------------------ engine (mission-thread P1000 tables) -------------------------------
_TB = {}
def tables():
    if "t" not in _TB:
        import mission_model as MM
        _TB["t"] = MM.Tables(); _TB["prop"] = MM.prop
    return _TB["t"], _TB["prop"]

class Engine:
    """Thrust fraction command f in [0,1] -> spool (first order, 1.6 s up / 0.9 s down: ASSUMED hobby-turbine values, rig test Q4) -> net thrust and fuel flow from the deck."""
    def __init__(self, k_thrust=1.0, k_fuel=1.0, tau_up=1.6, tau_dn=0.9, f0=0.0, dt_tab=0.04):
        self.tb, self.prop = tables(); self.kt = k_thrust; self.kf = k_fuel; self.tu, self.td = tau_up, tau_dn; self.n = f0; self.t_tab = 0.0; self.dt_tab = dt_tab
        self.F = 0.0; self.mdot = 0.0; self.out = False; self.t_out = None; self.egt_warn = 0.0
    def step(self, cmd, dt, M, h, Vt, rho):
        cmd = min(max(cmd, 0.0), 1.0); tau = self.tu if cmd > self.n else self.td; self.n += dt*(cmd-self.n)/tau
        self.t_tab += dt
        if self.t_tab >= self.dt_tab:
            self.t_tab = 0.0
            if self.out: self.F = -float(os.environ.get('WINDMILL_K', '1.0'))*0.0025*0.5*rho*Vt*Vt*1.1; self.mdot = 0.0                       # flameout: windmill / inlet-pressure drag area 0.0025 m2 (ASSUMED)
            else:
                f = max(self.n, 0.05)
                F, mf = self.prop(self.tb, max(M, 0.0), max(h, 0.0), f, Vt, 1.0) if self.n > 0.06 else self.prop(self.tb, max(M, 0.0), max(h, 0.0), -1.0, Vt, 1.0)
                self.F = F*self.kt; self.mdot = mf*self.kf
        return self.F, self.mdot

# ------------------------------------------------------------------ servos ----------------------------------------------------------------
from ..sas import actuators as ACT
class Servo:
    """2nd-order servo (wa, zeta 0.7), rate limit, q-scheduled position limit, delay (samples), free-play, faults: jam/hardover/slow."""
    def __init__(self, name, delay_n=3, wa=150.0, freeplay_deg=0.0, rate_scale=1.0, pos0=0.0):
        self.name = name; self.key = "elevon" if name.startswith("el") else name; self.wa = wa; self.z = 0.7; self.d = pos0; self.dd = 0.0; self.hub = pos0
        self.buf = [pos0]*max(delay_n, 1); self.fp = math.radians(freeplay_deg)/2; self.rs = rate_scale; self.fault = None; self.cmd_lim = 0.0
        self.rate = math.radians(ACT.SERVO[self.key]["rate_dps"]); self.lim_override = None; self.t_fault = None
    def limit(self, q):
        return self.lim_override if self.lim_override is not None else math.radians(ACT.dmax_deg(self.key, max(q, 1.0)))
    def step(self, cmd, dt, q, t):
        lim = self.limit(q); self.buf.append(cmd); c = self.buf.pop(0)
        if self.fault and t >= self.fault[1]:
            kind = self.fault[0]
            if kind == "jam": return self.hub                                            # frozen at current surface position
            if kind == "hardover": c = math.radians(self.fault[2])
            if kind == "slow": rate_k = 0.2
        rate = self.rate*self.rs*(0.2 if (self.fault and self.fault[0] == "slow" and t >= self.fault[1]) else 1.0)
        c = min(max(c, -lim), lim); acc = self.wa*self.wa*(c-self.d)-2*self.z*self.wa*self.dd
        self.dd = min(max(self.dd+acc*dt, -rate), rate); self.d = min(max(self.d+self.dd*dt, -lim), lim)
        if self.fp > 0:
            if self.d > self.hub+self.fp: self.hub = self.d-self.fp
            elif self.d < self.hub-self.fp: self.hub = self.d+self.fp
        else: self.hub = self.d
        return self.hub

# ------------------------------------------------------------------ sensors ---------------------------------------------------------------
class Sensors:
    """Strapdown IMU (gyro 400 rad/s, accel 200 rad/s lags), alpha vane (25 Hz), air data (50 ms), GNSS/AHRS.  Noise defaults are consumer/tactical MEMS class (ASSUMED, avionics PR #21 part list not specific)."""
    def __init__(self, rng, noise=True, gyro_sigma_dps=0.12, gyro_bias_dps=0.25, acc_sigma_g=0.004, vane_sigma_deg=0.15, vane_bias_deg=0.2, scale_err=0.002):
        self.rng = rng; z = 1.0 if noise else 0.0; self.noise = noise
        self.gb = rng.normal(0, gyro_bias_dps*z, 3)*DEG; self.gs = 1+rng.normal(0, scale_err*z, 3); self.gsig = gyro_sigma_dps*DEG*z; self.asig = acc_sigma_g*z; self.vsig = vane_sigma_deg*DEG*z; self.vb = rng.normal(0, vane_bias_deg*z)*DEG
        self.pqr = np.zeros(3); self.nz = np.array([1.0, 0.0]); self.ay = 0.0; self.alpha = 0.0; self.qbar_f = 0.0; self.h_f = 0.0; self.M_f = 0.0; self.fault = {}
    def step(self, dt, truth):
        w = np.array([truth["p"], truth["q"], truth["r"]]); n = self.rng.standard_normal(3)*self.gsig/math.sqrt(max(dt*400/2, 1.0)) if self.noise else 0.0
        meas = w*self.gs+self.gb+n
        for ax, nm in enumerate(("p", "q", "r")):
            f = self.fault.get("gyro_"+nm)
            if f: meas[ax] = f[0]*meas[ax]+f[1]                                      # (gain, offset): 0,0 = dead; 1,bias = bias fault
        self.pqr += dt*400.0*(meas-self.pqr)
        n0, n1 = self.nz; n1d = 200.0**2*(truth["nz"]+self.rng.normal(0, self.asig)-n0)-2*0.7*200.0*n1; self.nz = np.array([n0+dt*n1, n1+dt*n1d]); self.ay += dt*200.0*(truth["ay"]+self.rng.normal(0, self.asig)-self.ay)
        av = truth["alpha"]+self.vb+self.rng.normal(0, self.vsig)
        if self.fault.get("vane") == "freeze": av = self.alpha
        self.alpha += dt*157.0*(av-self.alpha)
        self.qbar_f += dt*20.0*(truth["qbar"]*(1+(self.rng.normal(0, 0.01) if self.noise else 0))-self.qbar_f); self.h_f += dt*20.0*(truth["h"]+(self.rng.normal(0, 1.5) if self.noise else 0)-self.h_f); self.M_f += dt*20.0*(truth["M"]-self.M_f)
    def read(self, truth):
        return dict(p=self.pqr[0], q=self.pqr[1], r=self.pqr[2], nz=self.nz[0], ay=self.ay, alpha=self.alpha, qbar=self.qbar_f, h=self.h_f, M=self.M_f)

# ------------------------------------------------------------------ quaternion helpers ----------------------------------------------------
def q_from_euler(ph, th, ps):
    cp, sp, ct, st, cs, ss = math.cos(ph/2), math.sin(ph/2), math.cos(th/2), math.sin(th/2), math.cos(ps/2), math.sin(ps/2)
    return (cp*ct*cs+sp*st*ss, sp*ct*cs-cp*st*ss, cp*st*cs+sp*ct*ss, cp*ct*ss-sp*st*cs)
def euler(q):
    q0, q1, q2, q3 = q; ph = math.atan2(2*(q0*q1+q2*q3), 1-2*(q1*q1+q2*q2)); th = math.asin(max(-1.0, min(1.0, 2*(q0*q2-q3*q1)))); ps = math.atan2(2*(q0*q3+q1*q2), 1-2*(q2*q2+q3*q3)); return ph, th, ps
def dcm(q):
    q0, q1, q2, q3 = q
    return ((1-2*(q2*q2+q3*q3), 2*(q1*q2-q0*q3), 2*(q1*q3+q0*q2)), (2*(q1*q2+q0*q3), 1-2*(q1*q1+q3*q3), 2*(q2*q3-q0*q1)), (2*(q1*q3-q0*q2), 2*(q2*q3+q0*q1), 1-2*(q1*q1+q2*q2)))   # body -> NED

class Sim:
    def __init__(self, veh=None, ctrl=None, env=None, dt=0.0025, noise=True, seed=1, unc=None, servo_kw=None, faults=None, engine_kw=None):
        self.veh = veh or Veh(unc=unc); self.ctrl = ctrl; self.dt = dt; self.env = env or Env(dt=dt, seed=seed); self.env.dt = dt; self.rng = np.random.default_rng(seed+1000)
        sk = dict(wa=100.0); sk.update(servo_kw or {})        # Rev F servo set (avionics PR #78, 9imod BLS-HV70KG: no-load 667 deg/s, derated to 300 deg/s; bandwidth 100 rad/s ASSUMED, bench test BT-03 passes at 60)
        self.servos = {"canard": Servo("canard", rate_scale=300.0/200.0, **sk), "elev_L": Servo("elev_L", rate_scale=300.0/242.0, **sk), "elev_R": Servo("elev_R", rate_scale=300.0/242.0, **sk)}
        self.eng = Engine(k_thrust=self.veh.k_thrust, **(engine_kw or {})); self.sens = Sensors(self.rng, noise=noise)
        self.faults = faults or {}; self.t = 0.0; self.fuel = 0.0; self.x = np.zeros(13); self.gear_down = 1.0; self.gear_cmd = 1.0; self.brake = 0.0; self.steer = 0.0; self.thr_cmd = 0.0
        self.events = []; self.rec = []; self.contact = [0.0, 0.0, 0.0, 0.0]; self.max_load = {}; self.fail = None
        g = self.veh.gear; self.gp = dict(xm=g["x_main_m"], xn=g["x_nose_m"], H=g["H_cl_m"], yh=g["half_track_m"], zt=g["H_cl_m"]-math.tan(math.radians(g["tail_scrape_deg"]))*(self.veh.db["mass"][0]["x_cg"]*0+2.8-g["x_main_m"]))
        for k, v in self.faults.items():
            if k.startswith("servo_"): self.servos[k[6:]].fault = v
            elif k == "gyro": self.sens.fault.update(v)
            elif k == "vane": self.sens.fault["vane"] = v
    # ---------------------------------------------------------------- initial conditions
    def init_ground(self, fuel_frac, heading_deg=0.0):
        self.fuel = fuel_frac*self.veh.fuel_full; mp = self.veh.mass_props(self.fuel); H = self.gp["H"]
        self.x = np.array([0, 0, -H+0.0075, 0, 0, 0, *q_from_euler(0, 0, math.radians(heading_deg)), 0, 0, 0], float); self.ground = True
    def init_flight(self, M, h, fuel_frac, heading_deg=0.0, gamma_deg=0.0, trim=True):
        self.fuel = fuel_frac*self.veh.fuel_full; rho, a = self.env.atm(h); Vt = M*a; self.gear_down = 0.0 if M > 0.45 else 1.0; self.gear_cmd = self.gear_down
        al, dc, thr, F = self.trim(M, h, self.fuel, gamma_deg*DEG)
        th = al+gamma_deg*DEG; ps = math.radians(heading_deg); self.x = np.array([0, 0, -h, Vt*math.cos(al), 0, Vt*math.sin(al), *q_from_euler(0, th, ps), 0, 0, 0], float)
        self.trim_state = dict(alpha=al, dc=dc, thr=thr, F=F); self.eng.n = thr; self.eng.F = F
        for n in ("canard",): self.servos[n].d = self.servos[n].hub = dc; self.servos[n].buf = [dc]*len(self.servos[n].buf)
        self.thr_cmd = thr; self.ground = False; return self.trim_state
    def trim(self, M, h, fuel_kg, gamma=0.0):
        """Level/steady-gamma trim: alpha and canard for L = W cos(gamma) and Cm=0, thrust = D + W sin(gamma).  Uses the same nonlinear aero as the sim."""
        from scipy.optimize import fsolve
        mp = self.veh.mass_props(fuel_kg); m = mp["m"]; rho, a = self.env.atm(h); Vt = M*a; q = 0.5*rho*Vt*Vt; row = self.veh.row(M); S = self.veh.S; gd = self.gear_down
        def res(x):
            al, dc = x; CL, CD, CY, Cm, Cl, Cn = forces(self.veh, row, mp["x_cg"], M, Vt, al, 0.0, 0, 0, 0, dc, 0.0, 0.0, gd); return [q*S*CL-m*G0*math.cos(gamma), Cm]
        al, dc = fsolve(res, [0.03, 0.0], xtol=1e-10); CL, CD, *_ = forces(self.veh, row, mp["x_cg"], M, Vt, al, 0.0, 0, 0, 0, dc, 0.0, 0.0, gd)
        D = q*S*CD; Treq = D+m*G0*math.sin(gamma); tb, prop = tables(); Ff = tb.full(M, max(h, 0.0))[0]*self.veh.k_thrust
        return float(al), float(dc), float(min(max(Treq/max(Ff, 1.0), 0.0), 1.0)), float(Treq)
    # ---------------------------------------------------------------- ground
    def ground_forces(self, x, C, mp, vb, om, steer, brake):
        """sum of gear/skid forces and moments in body axes"""
        xc = mp["xcg"]; gp = self.gp; pts = ((xc-gp["xn"], 0.0, gp.get("Hn", gp["H"]), 0), (xc-gp["xm"], gp["yh"], gp["H"], 1), (xc-gp["xm"], -gp["yh"], gp["H"], 1), (xc-2.8, 0.0, gp["zt"], 2))
        Fb = [0.0, 0.0, 0.0]; Mb = [0.0, 0.0, 0.0]; gdn = self.gear_down; pn = [0.0]*4
        for idx, (px, py, pz, kind) in enumerate(pts):
            if kind < 2 and gdn < 0.95: continue
            # point position/velocity in NED
            rN = (C[0][0]*px+C[0][1]*py+C[0][2]*pz, C[1][0]*px+C[1][1]*py+C[1][2]*pz, C[2][0]*px+C[2][1]*py+C[2][2]*pz)
            pen = x[2]+rN[2]
            if pen <= 0: continue
            vp = (vb[0]+om[1]*pz-om[2]*py, vb[1]+om[2]*px-om[0]*pz, vb[2]+om[0]*py-om[1]*px)
            vN = (C[0][0]*vp[0]+C[0][1]*vp[1]+C[0][2]*vp[2], C[1][0]*vp[0]+C[1][1]*vp[1]+C[1][2]*vp[2], C[2][0]*vp[0]+C[2][1]*vp[1]+C[2][2]*vp[2])
            k, c = ((7000.0, 120.0) if kind == 0 else ((20000.0, 450.0) if kind == 1 else (25000.0, 400.0)))
            N = max(k*pen+c*vN[2], 0.0); N = min(N, 4000.0); pn[idx] = N
            psi = math.atan2(C[1][0], C[0][0]) + (steer if kind == 0 else 0.0); ex = (math.cos(psi), math.sin(psi)); ey = (-ex[1], ex[0])
            vl = vN[0]*ex[0]+vN[1]*ex[1]; vt = vN[0]*ey[0]+vN[1]*ey[1]
            if kind < 2:
                mu_r = 0.04+(getattr(self, "brake_mu", 0.45)*brake if kind == 1 else 0.0); Fl = -N*mu_r*math.tanh(vl/0.4); Ft = -N*0.8*math.tanh(vt/0.6)
            else: Fl = -N*0.4*math.tanh(vl/0.3); Ft = -N*0.4*math.tanh(vt/0.3)
            FN = (Fl*ex[0]+Ft*ey[0], Fl*ex[1]+Ft*ey[1], -N)
            fb = (C[0][0]*FN[0]+C[1][0]*FN[1]+C[2][0]*FN[2], C[0][1]*FN[0]+C[1][1]*FN[1]+C[2][1]*FN[2], C[0][2]*FN[0]+C[1][2]*FN[1]+C[2][2]*FN[2])
            Fb[0] += fb[0]; Fb[1] += fb[1]; Fb[2] += fb[2]
            Mb[0] += py*fb[2]-pz*fb[1]; Mb[1] += pz*fb[0]-px*fb[2]; Mb[2] += px*fb[1]-py*fb[0]
        self.contact = pn; return Fb, Mb
    # ---------------------------------------------------------------- derivative
    def deriv(self, x, cx):
        veh = self.veh; m, Ixx, Iyy, Izz, xcg = cx["m"], cx["Ixx"], cx["Iyy"], cx["Izz"], cx["xcg"]
        xN, yE, zD, u, v, w, q0, q1, q2, q3, p, q, r = x
        C = dcm((q0, q1, q2, q3)); wn = cx["wind"]
        # air-relative velocity in body axes
        ua = u-(C[0][0]*wn[0]+C[1][0]*wn[1]+C[2][0]*wn[2])-cx["gust"][0]; va = v-(C[0][1]*wn[0]+C[1][1]*wn[1]+C[2][1]*wn[2])-cx["gust"][1]; wa = w-(C[0][2]*wn[0]+C[1][2]*wn[1]+C[2][2]*wn[2])-cx["gust"][2]
        Vt = math.sqrt(ua*ua+va*va+wa*wa); Vt = max(Vt, 1.0); al = math.atan2(wa, ua); be = math.asin(max(-0.95, min(0.95, va/Vt))); M = Vt/cx["a"]; qd = 0.5*cx["rho"]*Vt*Vt
        from . import aero as _ae; _ae._HAGL[0] = -zD
        CL, CD, CY, Cm, Cl, Cn = forces(veh, cx["row"], xcg, M, Vt, al, be, p, q, r, cx["dc"], cx["dsym"], cx["da"], self.gear_down)
        S, b, c = veh.S, veh.b, veh.c; Lf, Df, Yf = qd*S*CL, qd*S*CD, qd*S*CY
        ca, sa, cb, sb = math.cos(al), math.sin(al), math.cos(be), math.sin(be)
        Fx = -Df*ca*cb-Yf*ca*sb+Lf*sa+cx["F"]; Fy = Yf*cb-Df*sb; Fz = -Df*sa*cb-Yf*sa*sb-Lf*ca
        Lm, Mm, Nm = qd*S*b*Cl, qd*S*c*Cm, qd*S*b*Cn
        Fx -= qd*getattr(self, 'chute_CdA', 0.0)*ua/Vt      # drag parachute (deployed by the scenario after touchdown)
        if self.ground or zD > -2.0:
            Fg, Mg = self.ground_forces(x, C, cx, (u, v, w), (p, q, r), cx["steer"], cx["brake"]); Fx += Fg[0]; Fy += Fg[1]; Fz += Fg[2]; Lm += Mg[0]; Mm += Mg[1]; Nm += Mg[2]
        gx, gy, gz = G0*C[2][0]*-1.0*-1.0, 0, 0
        gb = (C[2][0]*G0, C[2][1]*G0, C[2][2]*G0)                                  # gravity (down in NED) in body axes = third row of body->NED, i.e. C^T [0,0,g]
        du = r*v-q*w+Fx/m+gb[0]; dv = p*w-r*u+Fy/m+gb[1]; dw = q*u-p*v+Fz/m+gb[2]
        dp = (Lm+(Iyy-Izz)*q*r)/Ixx; dq = (Mm+(Izz-Ixx)*p*r)/Iyy; dr = (Nm+(Ixx-Iyy)*p*q)/Izz
        dq0 = 0.5*(-q1*p-q2*q-q3*r); dq1 = 0.5*(q0*p+q2*r-q3*q); dq2 = 0.5*(q0*q-q1*r+q3*p); dq3 = 0.5*(q0*r+q1*q-q2*p)
        dx = C[0][0]*u+C[0][1]*v+C[0][2]*w; dy = C[1][0]*u+C[1][1]*v+C[1][2]*w; dz = C[2][0]*u+C[2][1]*v+C[2][2]*w
        self._aux = (Fx, Fy, Fz, al, be, M, qd, Vt, CL, CD)
        return np.array([dx, dy, dz, du, dv, dw, dq0, dq1, dq2, dq3, dp, dq, dr])
    # ---------------------------------------------------------------- one control/physics step
    def step(self):
        dt = self.dt; x = self.x; t = self.t; veh = self.veh; h = -x[2]; rho, a = self.env.atm(h); mp = veh.mass_props(self.fuel)
        C = dcm(x[6:10]); wn = self.env.wind_ned(h); Vt0 = max(math.sqrt(x[3]**2+x[4]**2+x[5]**2), 5.0)
        gust = self.env.gust_body(h, Vt0)
        # truth for sensors: specific force from last evaluation
        cx = dict(m=mp["m"], Ixx=mp["Ixx"], Iyy=mp["Iyy"], Izz=mp["Izz"], xcg=mp["x_cg"], rho=rho, a=a, wind=wn, gust=gust, steer=self.steer, brake=self.brake)
        # truth quantities at current state (use a derivative call to get aux)
        cx.update(dc=self.servos["canard"].hub, dsym=0.5*(self.servos["elev_L"].hub+self.servos["elev_R"].hub), da=0.5*(self.servos["elev_L"].hub-self.servos["elev_R"].hub), F=self.eng.F, row=None)
        Vtr = Vt0; Mq = Vtr/a; cx["row"] = veh.row(Mq)
        k1 = self.deriv(x, cx); Fx, Fy, Fz, al, be, M, qd, Vt, CL, CD = self._aux
        thr_F = cx["F"]; truth = dict(p=x[10], q=x[11], r=x[12], nz=-(Fz)/(mp["m"]*G0) if not self.ground else -(Fz)/(mp["m"]*G0), ay=Fy/(mp["m"]*G0), alpha=al, qbar=qd, h=h, M=M)
        # specific force = (aero+thrust+gear)/m ; gear included while on ground (accelerometer reads it)
        self.sens.step(dt, truth); S_ = self.sens.read(truth)
        ph, th, ps = euler(x[6:10]); vN = (C[0][0]*x[3]+C[0][1]*x[4]+C[0][2]*x[5], C[1][0]*x[3]+C[1][1]*x[4]+C[1][2]*x[5], C[2][0]*x[3]+C[2][1]*x[4]+C[2][2]*x[5])
        nav = dict(phi=ph, theta=th, psi=ps, x=x[0], y=x[1], h=h, vN=vN[0], vE=vN[1], vD=vN[2], Vg=math.hypot(vN[0], vN[1]), gamma=math.atan2(-vN[2], math.hypot(vN[0], vN[1])), t=t, fuel=self.fuel, Vt=Vt, gear=self.gear_down, wow=float(max(self.contact) > 0 and self.gear_down > 0.9), m=mp["m"])
        if self.ctrl is not None:
            out = self.ctrl.step(t, dt, S_, nav)
            self.servos["canard"].step(out["dc"], dt, qd, t)
            self.servos["elev_L"].step(out["dsym"]+out["da"], dt, qd, t); self.servos["elev_R"].step(out["dsym"]-out["da"], dt, qd, t)
            self.eng.reheat = bool(out.get("reheat"))
            if out.get("shutdown") and not self.eng.out: self.eng.out = True; self.events.append((t, "engine shutdown (planned)"))
            self.thr_cmd = out["thr"]; self.steer = out.get("steer", 0.0); self.brake = out.get("brake", 0.0)
            if out.get("gear") is not None: self.gear_cmd = out["gear"]
        # gear motion (3 s)
        self.gear_down += min(max(self.gear_cmd-self.gear_down, -dt/3.0), dt/3.0)
        for sv in self.servos.values(): pass
        F, mdot = self.eng.step(self.thr_cmd, dt, M, h, Vt, rho); cx["F"] = F; cx["dc"] = self.servos["canard"].hub; cx["dsym"] = 0.5*(self.servos["elev_L"].hub+self.servos["elev_R"].hub); cx["da"] = 0.5*(self.servos["elev_L"].hub-self.servos["elev_R"].hub)
        if self.faults.get("flameout") and t >= self.faults["flameout"] and not self.eng.out: self.eng.out = True; self.events.append((t, "engine flameout"))
        cx["steer"] = self.steer; cx["brake"] = self.brake
        k2 = self.deriv(x+0.5*dt*k1, cx); k3 = self.deriv(x+0.5*dt*k2, cx); k4 = self.deriv(x+dt*k3, cx)
        xn = x+dt/6.0*(k1+2*k2+2*k3+k4); n = math.sqrt(sum(xn[6:10]**2)); xn[6:10] /= n; self.x = xn; self.fuel = max(self.fuel-mdot*dt, 0.0); self.t += dt
        if self.fuel <= 0.0 and not self.eng.out: self.eng.out = True; self.events.append((self.t, "fuel exhausted"))
        self.last = dict(nz=truth["nz"], alpha=al, beta=be, M=M, qbar=qd, CL=CL, CD=CD, F=F, Fz=Fz, h=h, Vt=Vt, mp=mp)
        if xn[2] > 0.05 and not self.ground: pass
        return truth
    def _prime(self):
        x = self.x; h = -x[2]; rho, a = self.env.atm(h); mp = self.veh.mass_props(self.fuel); Vt = max(math.sqrt(x[3]**2+x[4]**2+x[5]**2), 1.0)
        cx = dict(m=mp["m"], Ixx=mp["Ixx"], Iyy=mp["Iyy"], Izz=mp["Izz"], xcg=mp["x_cg"], rho=rho, a=a, wind=(0, 0, 0), gust=(0, 0, 0), steer=0.0, brake=0.0, dc=self.servos["canard"].hub, dsym=0.0, da=0.0, F=self.eng.F, row=self.veh.row(Vt/a))
        self.deriv(x, cx); Fx, Fy, Fz, al, be, M, qd, Vt, CL, CD = self._aux; self.last = dict(nz=-Fz/(mp["m"]*G0), alpha=al, beta=be, M=M, qbar=qd, CL=CL, CD=CD, F=self.eng.F, Fz=Fz, h=h, Vt=Vt, mp=mp)
    def record(self):
        x = self.x; ph, th, ps = euler(x[6:10]); L = self.last; s = self.servos
        self.rec.append((self.t, x[0], x[1], -x[2], L["Vt"], L["M"], math.degrees(L["alpha"]), math.degrees(L["beta"]), math.degrees(x[10]), math.degrees(x[11]), math.degrees(x[12]), math.degrees(ph), math.degrees(th), math.degrees(ps), L["nz"],
                         math.degrees(s["canard"].hub), math.degrees(s["elev_L"].hub), math.degrees(s["elev_R"].hub), L["F"], self.fuel, L["qbar"], self.thr_cmd, self.gear_down, L["mp"]["m"], L["mp"]["x_cg"]))
    NAMES = "t xN yE h V M alpha beta p q r phi theta psi nz d_can d_elL d_elR F fuel qbar thr gear m xcg".split()
    def run(self, T, every=0.05, stop=None, t_end=None):
        n = int(round(T/self.dt)); k = max(int(round(every/self.dt)), 1); self._prime(); self.record()
        for i in range(n):
            self.step()
            if i % k == 0: self.record()
            if not np.all(np.isfinite(self.x)): self.fail = "numerical"; break
            if stop and stop(self): break
        self.record(); return self.result()
    def result(self):
        R = np.array(self.rec); return {k: R[:, i] for i, k in enumerate(self.NAMES)}
