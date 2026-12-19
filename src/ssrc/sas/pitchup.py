"""Low-speed pitch-up (Rev E.6 RANS table, M0.12): 3-DOF longitudinal nonlinear sim of approach, flare, takeoff rotation, with and without an alpha limiter and an elevon nose-down recovery.  python3 -m ssrc.sas.pitchup -> analysis/sas/pitchup.json
CFD table (canard 0): Cm(alpha) below; CLalpha 1.88 /rad.  ASSUMED here: CL0 chosen so alpha = 10 deg at 119 kt, CL capped at 1.6, canard effectiveness fades linearly 1.0 at 12 deg -> 0.3 at 25 deg (CFD only says it fades above 12 deg), elevon Cm_de -0.66 /rad and CL_de +0.88 /rad from the numoco CFD, canard 12 deg stop, elevon 20 deg stop."""
import json, os, numpy as np
from .plant import envelope
from ..design import ROOT
G0 = 9.80665; KT = 0.514444
AL = np.array([0, 8, 12, 15, 20, 25, 30.0]); CM = np.array([-0.005, -0.033, -0.013, 0.026, 0.139, 0.278, 0.452])
p0 = envelope()["landing_app"]; M, IYY, S, C, CMQ, CMD = p0.m, p0.Iyy, p0.S, p0.c, p0.Cm_q, p0.Cm_d; CLA = 1.88; RHO = 1.225
V_AP = 119*KT; CL_AP = M*G0/(0.5*RHO*V_AP**2*S); ALPHA0 = np.radians(10.0)-CL_AP/CLA     # zero-lift angle from alpha=10 deg at approach
import os
if os.environ.get("CM_REF", "numoco") == "numoco":      # DEFAULT (set CM_REF=raw for the untransferred first table): numoco CFD table about x=2.0066 m, transferred to the CG: Cm_cg = Cm_ref - CL (x_ref - x_cg)/MAC
    XCG = float(os.environ.get("XCG", p0.x_cg)); A_ = np.array([0, 8, 12, 15, 20, 25, 30.0]); CL_ = np.array([0.0, 0.302, 0.474, 0.601, 0.800, 1.0, 1.15]); CMREF = np.array([0.0, 0.052, 0.108, 0.168, 0.321, 0.474, 0.63])   # 0, 25, 30 deg extrapolated
    CM = CMREF-CL_*(2.0066-XCG)/C; AL = A_
def cm0(a): return float(np.interp(np.degrees(a), AL, CM, right=CM[-1]+0.0))
def fade(a): return float(np.interp(np.degrees(a), [0, 12, 25, 90], [1.0, 1.0, 0.3, 0.3]))
def cl(a): return float(min(CLA*(a-ALPHA0), 1.6)) if a > ALPHA0 else float(CLA*(a-ALPHA0))
CMDE = -0.66; CLDE = 0.88   # CFD (numoco, PR #34): +10 deg TE-down gives dCm -0.118 and dCL +0.158 at alpha 8, -0.103 / +0.130 at alpha 20; about 12 % less authority at 20 deg
def lim(x, l): return max(-l, min(l, x))

class Ctl:
    def __init__(self, limiter, elevon, kq=0.381*1.93, kn=0.27*1.93, ki=0.623*1.93, a_on=8.0, a_max=12.0):
        self.on = limiter; self.elv = elevon; self.k = (kq, kn, ki); self.xi = 0.0; self.a_on = np.radians(a_on); self.a_max = np.radians(a_max)
    def step(self, dt, a, q, nz, nzc, qc=None, trim=0.0):
        kq, kn, ki = self.k
        if self.on: nzc = 1.0+(nzc-1.0)*float(np.clip((self.a_max-a)/np.radians(4.0), 0.0, 1.0))      # taper the demand toward the limit
        self.xi += (nz-nzc)*dt; xi = float(np.clip(self.xi, -2.0, 2.0)); self.xi = xi
        if qc is None: dc = trim-(kq*q+kn*(nz-nzc)+ki*xi)
        else: dc = trim-(kq*(q-qc)+kn*0.0+ki*0.0)
        de = 0.0
        if self.on:
            ex = max(0.0, a-self.a_on); dc -= 2.5*ex
            if self.elv: de = 3.0*max(0.0, a-np.radians(10.0))+0.8*max(0.0, q)
        return dc, de

def sim(ctl, a0_deg=10.0, V0=V_AP, gam0=-3.0, T=12.0, nz_cmd=lambda t: 1.0, gust=lambda t: 0.0, qcmd=None, dt=0.002, th_lim=None, h0=30.0):
    g0 = np.radians(gam0); a = np.radians(a0_deg); th = g0+a; q = 0.0; V = V0; gam = g0; h = h0
    dcs = dels = 0.0; dc_s = de_s = 0.0; out = dict(t=[], alpha=[], theta=[], q=[], V=[], h=[], nz=[], dc=[], de=[]); n = int(T/dt)
    # trim canard so Cm=0 at the start
    q_ = 0.5*RHO*V**2; trim = -cm0(a)/(CMD*fade(a)); dcs = trim; ctl.xi = 0.0
    for i in range(n):
        t = i*dt; ae = a+gust(t); q_ = 0.5*RHO*V**2
        CL = cl(ae)+0.4068*dcs*fade(ae)+CLDE*dels; CD = 0.05+0.25*CL**2; L = q_*S*CL; D = q_*S*CD; nz = L/(M*G0)
        qc = None if qcmd is None else qcmd(t, th)
        dc_c, de_c = ctl.step(dt, ae, q, nz, nz_cmd(t), qc, trim)
        # servo: rate-limited first order lag
        for nm, cmd, lmt, rate in (("dc", dc_c, np.radians(12.0), np.radians(200.0)), ("de", de_c, np.radians(20.0), np.radians(242.0))):
            cur = dcs if nm == "dc" else dels; tgt = lim(cmd, lmt); rr = lim(100.0*(tgt-cur), rate); cur += rr*dt
            if nm == "dc": dcs = cur
            else: dels = cur
        Cm = cm0(ae)+CMD*fade(ae)*dcs+CMDE*dels+CMQ*q*C/(2*V)
        q += q_*S*C*Cm/IYY*dt; th += q*dt
        T_ = float(np.clip(0.0 if gam0 < 0 else 200.0, 0, 200)); Vd = (T_-D)/M-G0*np.sin(gam)
        # thrust holds speed on approach: simple P on V
        if True: Vd = (np.clip(D+M*G0*np.sin(gam)+20*(V0-V), 0, 200)-D)/M-G0*np.sin(gam)
        V += Vd*dt; gam += (L-M*G0*np.cos(gam))/(M*V)*dt; a = th-gam; h += V*np.sin(gam)*dt
        if i % 25 == 0:
            for k, v in (("t", t), ("alpha", np.degrees(ae)), ("theta", np.degrees(th)), ("q", np.degrees(q)), ("V", V), ("h", h), ("nz", nz), ("dc", np.degrees(dcs)), ("de", np.degrees(dels))): out[k].append(float(v))
        if abs(np.degrees(a)) > 60 or h < -50: break
    return out
def summ(o): return dict(alpha_max=max(o["alpha"]), alpha_min=min(o["alpha"]), nz_max=max(o["nz"]), nz_min=min(o["nz"]), dc_max=max(abs(np.array(o["dc"]))), de_max=max(o["de"]), h_end=o["h"][-1], t_end=o["t"][-1], alpha_end=o["alpha"][-1], V_end=o["V"][-1])
def main():
    R = {}
    gust = lambda t: np.radians(5.0)*0.5*(1-np.cos(2*np.pi*(t-1.0)/1.0)) if 1.0 < t < 2.0 else 0.0
    for lab, kw in (("no limiter", dict(limiter=False, elevon=False)), ("limiter canard only", dict(limiter=True, elevon=False)), ("limiter canard + elevon", dict(limiter=True, elevon=True))):
        R["approach 119 kt, 5 deg alpha gust | "+lab] = summ(sim(Ctl(**kw), gust=gust, T=8.0))
        R["flare nz 1.0 -> 1.5 | "+lab] = summ(sim(Ctl(**kw), V0=61.0, gam0=-3.0, T=8.0, nz_cmd=lambda t: 1.0+(0.5 if 1.0 < t < 5.0 else 0.0)))
        R["approach 105 kt touchdown alpha, nz 1.3 | "+lab] = summ(sim(Ctl(**kw), V0=105*KT, a0_deg=12.5, gam0=-1.0, T=6.0, nz_cmd=lambda t: 1.0+(0.3 if t > 1 else 0.0)))
        R["rotation, 8 deg/s to 12 deg theta | "+lab] = summ(sim(Ctl(**kw), V0=55.0, a0_deg=3.0, gam0=0.0, T=8.0, qcmd=lambda t, th: np.radians(8.0) if (t > 1.0 and th < np.radians(12.0)) else 0.0))
        for a0 in (15.0, 20.0, 25.0):
            o = sim(Ctl(**kw), a0_deg=a0, V0=50.0, gam0=0.0, T=8.0, h0=100.0); s = summ(o); k = np.where(np.array(o["alpha"]) < 12.0)[0]; s["t_to_12deg"] = float(o["t"][k[0]]) if len(k) else None
            R["recovery from alpha %d deg, 50 m/s | %s" % (a0, lab)] = s
    json.dump(R, open(os.path.join(ROOT, "analysis", "sas", "pitchup%s.json" % ("_rawtable" if os.environ.get("CM_REF") == "raw" else "")), "w"), indent=1, default=float)
    for k, v in R.items(): print(k, {a: (round(b, 1) if isinstance(b, float) else b) for a, b in v.items()})
if __name__ == "__main__": main()
