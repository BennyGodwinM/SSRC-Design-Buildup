"""Atmosphere, wind and Dryden turbulence (MIL-F-8785C, with the low-altitude model below 1,000 ft and 1,750 ft scale length above 2,000 ft)."""
import math, numpy as np
from ..atmos import isa
FT = 0.3048
class Env:
    def __init__(self, wind_speed=0.0, wind_from_deg=0.0, turb="none", seed=1, dt=0.0025, w20_kt=None, isa_dT=0.0):
        self.ws, self.wd = wind_speed, math.radians(wind_from_deg); self.turb = turb; self.rng = np.random.default_rng(seed); self.dt = dt; self.dT = isa_dT
        self.sig_hi = {"none": 0.0, "light": 1.5, "moderate": 3.0, "severe": 6.0}[turb]; self.w20 = {"none": 0.0, "light": 15.0, "moderate": 30.0, "severe": 45.0}[turb]*0.5144
        self.xu = 0.0; self.xv = np.zeros(2); self.xw = np.zeros(2); self.last = np.zeros(3)
    def atm(self, h):
        T, p, rho, a, mu = isa(max(h, -100.0)); T2 = float(T)+self.dT; return float(p)/(287.053*T2), math.sqrt(1.4*287.053*T2)
    def wind_ned(self, h):
        if self.ws == 0.0: return (0.0, 0.0, 0.0)
        v = self.ws*min(max(h, 1.0)/6.1, 30.0)**(1/7.0) if h < 150.0 else self.ws*(150.0/6.1)**(1/7.0)
        return (-v*math.cos(self.wd), -v*math.sin(self.wd), 0.0)    # wind blowing FROM wd: velocity of air is toward wd+180
    def gust_body(self, h, Vt):
        """Dryden gust (u,v,w) in body axes [m/s]; first-order/second-order shaping filters driven by white noise, updated every call (dt)."""
        if self.turb == "none": return (0.0, 0.0, 0.0)
        dt = self.dt; hf = max(h, 10.0)/FT; Vt = max(Vt, 10.0)
        if hf < 1000.0:
            sw = 0.1*self.w20; su = sw/(0.177+0.000823*hf)**0.4; Lu = hf/(0.177+0.000823*hf)**1.2*FT; Lw = hf*FT
            sv, Lv = su, Lu
        elif hf > 2000.0: sw = su = sv = self.sig_hi; Lu = Lv = Lw = 1750.0*FT
        else:
            f = (hf-1000.0)/1000.0; sw0 = 0.1*self.w20; su0 = sw0/(0.177+0.000823*1000.0)**0.4; Lu0 = 1000.0/(0.177+0.823)**1.2*FT
            su = su0*(1-f)+self.sig_hi*f; sw = sw0*(1-f)+self.sig_hi*f; sv = su; Lu = Lu0*(1-f)+1750.0*FT*f; Lv = Lu; Lw = 1000.0*FT*(1-f)+1750.0*FT*f
        n = self.rng.standard_normal(3)*math.sqrt(math.pi/dt)      # scaled so the filtered output has the stated sigma (checked numerically)
        tu = Lu/Vt; self.xu += dt*(-self.xu+su*math.sqrt(2*tu/math.pi)*n[0])/tu
        out = [self.xu]
        for st, nn, L, sg in ((self.xv, n[1], Lv, sv), (self.xw, n[2], Lw, sw)):
            t = L/Vt; x1, x2 = st; x1n = x1+dt*x2; x2n = x2+dt*(nn-x1-2*t*x2)/(t*t); st[0], st[1] = x1n, x2n
            out.append(sg*math.sqrt(t/math.pi)*(x1n+math.sqrt(3)*t*x2n))
        self.last = np.array(out); return (out[0], out[1], out[2])
