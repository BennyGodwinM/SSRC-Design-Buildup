import os
"""Flight computer: SAS (pitch nz/q + alpha limiter, roll-rate PI, no-rudder yaw damper on differential elevon) + autopilot/mission sequencer.
Inner-loop gains are the SAS thread's Rev E schedule (analysis/sas/gain_schedule.json, 1/q scaled); yaw gains from its no-rudder CFD design (analysis/sas/norudderCFD_*.json).
Runs at the sim rate (400 Hz).  Uses SENSOR outputs only (gyro/accel/vane/air-data) plus nav (GNSS/AHRS) for guidance."""
import json, os, math, numpy as np
from .aero import Veh, forces, DEG
from ..atmos import G0
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
W_NOTCH = 2*math.pi*59.0; TAU_W = 1.0; KT = 0.514444

class Notch:
    def __init__(self, w0=W_NOTCH, zn=0.08, zd=0.7): self.w0, self.zn, self.zd = w0, zn, zd; self.x = [0.0, 0.0]
    def step(self, u, dt):
        w0 = self.w0; x1, x2 = self.x; x2d = -w0*w0*x1-2*self.zd*w0*x2+u; y = u+2*(self.zn-self.zd)*w0*x2; self.x = [x1+dt*x2, x2+dt*x2d]; return y
    def reset(self): self.x = [0.0, 0.0]

class SAS:
    def __init__(self, nom=None, table=None, lim_on=True, yaw_on=True, pitch_on=True, roll_on=True):
        self.nom = nom or Veh(); self.t = json.load(open(table or os.path.join(ROOT, "analysis", "sas", "gain_schedule.json")))
        self.T = {k: np.array(v) for k, v in self.t.items() if k in ("M", "qp", "ql", "pitch", "lat")}
        self.lim_on, self.yaw_on, self.pitch_on, self.roll_on = lim_on, yaw_on, pitch_on, roll_on; self.a_lim = 12*DEG
        # no-rudder yaw gains (design q, Kr, Kay): takeoff, landing from norudderCFD (mean of +-Cn_da cases)
        d = json.load(open(os.path.join(ROOT, 'sixdof', 'lat_design%s.json' % __import__('ssrc.sixdof.vehicle',fromlist=['SFX']).SFX))); o = sorted(d.values(), key=lambda v: v['q']); self.lat = dict(q=[v['q'] for v in o], Kp=[v['g'][0] for v in o], Kip=[v['g'][1] for v in o], Kr=[v['g'][2] for v in o]); self.dash_yaw = False
        self.yaw = dict(M=[0.25, 0.28, 0.6, 0.8], G=[[2.52, 0.0], [1.54, 0.06], [0.0, 0.0], [0.0, 0.0]], q=[4433.0, 5551.0, 5551.0, 5551.0])
        self.reset()
    def reset(self):
        self.nt = {k: Notch() for k in "car"}; self.xi = 0.0; self.xip = 0.0; self.xw = 0.0; self.rf = 0.0; self.sd = None; self.lim_flag = False
    def gains(self, M, q):
        Ms = self.T["M"]; Mc = min(max(M, Ms[0]), Ms[-1]); qq = max(q, 1500.0)
        gp = np.array([np.interp(Mc, Ms, self.T["pitch"][:, j]) for j in range(3)])*np.interp(Mc, Ms, self.T["qp"])/qq
        if os.environ.get('SSRC_REV') in ('F2', 'G'): gp = gp*0.70     # canard 0.068 m2 (x1.5 moment): keep the pitch loop gain near the Rev E value
        gl = np.array([np.interp(Mc, Ms, self.T["lat"][:, j]) for j in range(4)])*np.interp(Mc, Ms, self.T["ql"])/qq
        Gy = np.array([np.interp(Mc, self.yaw["M"], [g[j] for g in self.yaw["G"]]) for j in range(2)])*np.interp(Mc, self.yaw["M"], self.yaw["q"])/qq
        # lateral (no rudder, differential elevon): gains designed on the sim's own linearisation (latdesign.py), interpolated in log q of the design points
        ld = self.lat; lq = np.log(max(q, ld["q"][0])); g3 = [float(np.interp(lq, np.log(ld["q"]), ld[k])) for k in ("Kp", "Kip", "Kr")]
        fy = 1.0 if M < 0.95 else (0.0 if M > 1.05 or not self.dash_yaw else 1.0)
        if self.dash_yaw is False: fy = 1.0 if M < 0.9 else (0.0 if M > 1.0 else (1.0-M)/0.1)
        gl = np.array([g3[0], g3[1], 0.0, 0.0]); Gy = np.array([g3[2]*fy, 0.0])
        return gp, gl, Gy
    def trim_bias(self, M, q, xcg, m, alpha_hat=0.0):
        """analytic canard bias for 1 g from the nominal model (linearised about alpha = 0)"""
        v = self.nom; row = v.row(M); k = v.k; CLa = row[k["CLa"]]; CLd = row[k["CLd"]]; c = v.c; S = v.S
        wl = 1.0 if M <= 0.4 else (0.0 if M >= 0.6 else (0.6-M)/0.2); lever = (xcg-row[k["x_can"]])/c; Cmd = wl*CLd*lever+(1-wl)*row[k["Cm_dcfd"]]
        Cma = (xcg-row[k["x_np"]])/c*CLa; CLreq = m*G0/(max(q, 800.0)*S); den = CLa-CLd*Cma/Cmd
        a = CLreq/den if abs(den) > 1e-6 else 0.0; return -Cma/Cmd*a
    def step(self, t, dt, s, nz_c, phi_c=None, p_c=0.0, pmax=math.radians(360), nav=None, bias=None, active=True, dsym_extra=0.0):
        qb = max(s["qbar"], 50.0); M = s["M"]; gp, gl, Gy = self.gains(M, qb); Kq, Kn, Ki = gp; Kp, Kip, _, _ = gl
        a = s["alpha"]; out = dict(dc=bias if bias is not None else 0.0, dsym=dsym_extra, da=0.0)
        if nav is not None and os.environ.get("APPR_BIAS") and getattr(self, "appr", False):       # approach/flare nose-down canard bias (rad) and elevon reflex (symmetric, +TE down) added to the schedule
            ab = os.environ["APPR_BIAS"].split(","); bias = (bias or 0.0)+float(ab[0])*DEG; dsym_extra = dsym_extra+float(ab[1])*DEG if len(ab) > 1 else dsym_extra
        if self.lim_on and self.pitch_on:
            nz_c = 1.0+(nz_c-1.0)*min(max((self.a_lim-a)/(4*DEG), 0.0), 1.0) if nz_c > 1.0 else nz_c       # taper demand toward the 12 deg limit
        e = s["nz"]-nz_c
        if active: self.xi = min(max(self.xi+dt*e, -2.0), 2.0)
        if os.environ.get("CANFAIL"): Kn = Kn*float(os.environ.get("CANFAIL_KN", "0.0")); Ki = Ki*float(os.environ.get("CANFAIL_KN", "0.0"))       # elevon-only pitch: lift reverses sign (non-minimum phase), nz feedback is destabilising at full gain
        u = -(Kq*s["q"]+Kn*e+Ki*self.xi) if self.pitch_on else 0.0
        dc = (bias or 0.0)+self.nt["c"].step(u, dt)
        ds = dsym_extra
        if self.lim_on:
            ex = max(0.0, a-(self.a_lim-4*DEG)); dc -= 2.5*ex; ds += 3.0*max(0.0, a-(self.a_lim-2*DEG))+0.8*max(0.0, s["q"]) if a > (self.a_lim-2*DEG) else 0.0
            self.lim_flag = a > (self.a_lim-4*DEG)
        if os.environ.get("CANFAIL"): ds = ds-float(os.environ.get("CANFAIL_R", "1.5"))*dc; dc = 0.0       # canard servo failed/jammed: reallocate the pitch command to symmetric elevon (nose-up = trailing edge up = negative dsym; ratio of Mq effectiveness canard/elevon about 1.5 at the approach)
        out["dc"] = dc; out["dsym"] = ds
        pc = min(max(4.0*(phi_c-nav["phi"]), -pmax), pmax) if phi_c is not None else p_c
        satd = abs(pc) >= pmax-1e-9 if phi_c is not None else False
        if active and not satd: self.xip += dt*(s["p"]-pc)
        self.xip = min(max(self.xip*(1.0-0.01*dt), -1.0), 1.0)                    # leak 0.01/s as in the design model, clamp, freeze while the rate command saturates
        da = -self.nt["a"].step(Kp*(s["p"]-pc)+Kip*self.xip, dt) if self.roll_on else 0.0
        self.xw += dt*(s["r"]-self.xw)/TAU_W
        if self.yaw_on: da += self.nt["r"].step(Gy[0]*(s["r"]-self.xw)-Gy[1]*s["ay"], dt)       # da = -(g2 r_wo + g3 ay), g2 < 0 (norudderCFD)
        out["da"] = da; return out

class Cmd:
    """test-scenario command source"""
    def __init__(self, nz=lambda t: 1.0, phi=None, p=lambda t: 0.0, thr=None, M_hold=None, h_hold=None): self.nz, self.phi, self.p, self.thr = nz, phi, p, thr; self.M_hold = M_hold; self.h_hold = h_hold

class Hold:
    """Controller for trimmed-flight scenarios: SAS + scripted commands + autothrottle on Mach (or fixed throttle)."""
    def __init__(self, sas=None, cmd=None, M_target=None, thr_ff=None, bias_mode="auto", gain_scale=None):
        self.sas = sas or SAS(); self.cmd = cmd or Cmd(); self.Mt = M_target; self.thr = thr_ff; self.ithr = 0.0; self.bias_mode = bias_mode; self.gs = gain_scale or {}
        self.loop_inject = None
    def step(self, t, dt, s, nav):
        nom = self.sas.nom; mp = nom.mass_props(nav["fuel"]); b = self.sas.trim_bias(s["M"], max(s["qbar"], 800.0), mp["x_cg"], mp["m"])
        nz_c = self.cmd.nz(t); phi_c = self.cmd.phi(t) if self.cmd.phi else None
        o = self.sas.step(t, dt, s, nz_c, phi_c, self.cmd.p(t), nav=nav, bias=b)
        if self.loop_inject: o = self.loop_inject(t, o)
        if self.Mt is not None:
            e = self.Mt-s["M"]; self.ithr = min(max(self.ithr+dt*0.15*e, -0.5), 0.5); o["thr"] = min(max((self.thr if self.thr is not None else 0.8)+2.0*e+self.ithr, 0.0), 1.0)
        else: o["thr"] = self.thr if self.thr is not None else 0.8
        return o
