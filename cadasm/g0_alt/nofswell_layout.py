"""G.0 layout without the +30 mm swell (coordinator 09:19Z): annulus volume vs swell height, tank by length, avionics volume budget, area curve. SSRC_REV=G python3 cadasm/g0_alt/nofswell_layout.py"""
import sys, json, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import numpy as np
from cadasm.ctx import Ctx
c = Ctx(refresh_master=False); out = {}
def swell15(x, dr):   # forward swell: ramps 0.15->0.45, plateau to 0.80, ramp down to 1.00 (no aft ramp to 1.15)
    if x <= 0.15 or x >= 1.0: return 0.0
    if x < 0.45: u = (x-0.15)/0.30; return dr*(3*u*u-2*u**3)
    if x <= 0.80: return dr
    u = (1.0-x)/0.20; return dr*(3*u*u-2*u**3)
def vol(x0, x1, dr, t=0.0012):
    xs = np.linspace(x0, x1, 500); return np.trapezoid([np.pi*max((c._r0(x)+swell15(x, dr)-t)**2-(c.r_env(x)+0.0008)**2, 0) for x in xs], xs)*1e3
tab = []
for xend_off, lab in ((0.15, "tank to x_face-0.15 (G.0)"), (0.05, "tank to x_face-0.05"), (0.0, "tank to engine face")):
    for xf, fl in ((c.x_face, "engine at 1.434"), (c.x_face-0.07, "engine 0.07 m forward")):
        for dr in (0.0, 0.010, 0.015, 0.020):
            v = vol(0.30, xf-xend_off, dr); tab.append(dict(tank=lab, engine=fl, swell_mm=dr*1e3, raw_L=round(v, 2), usable_L=round(v*0.97-0.3, 2)))   # 0.3 L lost to gear-door strip and bulkheads
out["fuel_volume"] = tab
out["need_L"] = dict(fuel=6.9, fuel_plus_10pct=7.6, avionics_flat=0.6)
# annulus net radial gap along x (no swell, +15)
out["gap_mm"] = [dict(x=round(float(x), 2), gap0=round((c._r0(x)-c.r_env(x)-0.002)*1e3, 1), gap15=round((c._r0(x)+swell15(x, 0.015)-c.r_env(x)-0.002)*1e3, 1)) for x in np.arange(0.1, 1.5, 0.1)]
out["area_cm2"] = [dict(x=round(float(x), 3), A_oml0=round(np.pi*c._r0(x)**2*1e4, 1), A_oml_swell15=round(np.pi*(c._r0(x)+swell15(x, 0.015))**2*1e4, 1), A_annulus0=round(np.pi*(c._r0(x)**2-c.r_env(x)**2)*1e4, 1)) for x in list(np.arange(0.0, 0.5, 0.025))+list(np.arange(0.5, 2.51, 0.1))]
# nose smoothing: monotone smooth blend of the OML between 0.12 and 0.25 (cubic Hermite with zero slope jump)
x0, x1 = 0.10, 0.28; r0, r1 = c._r0(x0), c._r0(x1)
s0 = (c._r0(x0)-c._r0(x0-0.02))/0.02; s1 = (c._r0(x1+0.02)-c._r0(x1))/0.02
def herm(x):
    t = (x-x0)/(x1-x0); h = x1-x0
    return (2*t**3-3*t**2+1)*r0+(t**3-2*t**2+t)*h*s0+(-2*t**3+3*t**2)*r1+(t**3-t**2)*h*s1
out["nose_smooth"] = [dict(x=round(float(x), 3), r_current_mm=round(c._r0(x)*1e3, 2), r_smooth_mm=round(herm(x)*1e3, 2), r_duct_mm=round(c.r_env(x)*1e3, 2), net_annulus_cm2=round(np.pi*(herm(x)**2-c.r_env(x)**2)*1e4, 1), net_annulus_current_cm2=round(np.pi*(c._r0(x)**2-c.r_env(x)**2)*1e4, 1)) for x in np.arange(0.10, 0.2801, 0.02)]
json.dump(out, open(os.path.join(os.path.dirname(__file__), "nofswell_layout.json"), "w"), indent=1)
for r in tab:
    if r["engine"].endswith("1.434") or "forward" in r["engine"]: print(r)
for r in out["gap_mm"]: print(r)
for r in out["nose_smooth"]: print(r)
