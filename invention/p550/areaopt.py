"""Area-rule shaping of the Rev G.2 body: minimise von Karman wave drag over the outer radius profile subject to r >= r_min (duct + engine envelope), upper bound current r (+ dr_up).
Run: SM=10 SSRC_REV=G2 python3 invention/p550/areaopt.py -> out/areaopt_sm*.json"""
import os, sys, json
sys.path[:0] = ["/home/user/ssrc/invention/p550", "/tmp/gwt/src"]
import numpy as np
from scipy.optimize import minimize
from scipy.interpolate import PchipInterpolator
import areaRule as A
from ssrc.reve import load_E, RevE
A.SM = int(os.environ.get("SM", 10)); q = 23700.0
P = load_E(); R = RevE(P, 0.0); R.set_fuel(0.0, 0.4); d = R.d; L = d.L
x = np.linspace(0, L, 1201); r0 = np.interp(x, d.x, d.r); rmin = np.interp(x, d.x, d.r_min(baseline=True))
print("slack r - r_min: max %.4f m, mean %.4f m, at x=%s" % ((r0-rmin).max(), (r0-rmin).mean(), x[np.argmax(r0-rmin)].round(2)))
kn = np.linspace(0, L, 26); idx = [np.argmin(abs(x-k)) for k in kn]
def prof(v, up): return np.interp(x, kn, v)
def total(v):
    class D_: pass
    dd = D_(); dd.L = L; dd.x = x; dd.r = np.interp(x, kn, v)
    xx, Sb, Sw, Sc, Sf = A.build(P, dd, swell=(0.0, 0, 1)); return A.vk(xx, Sb+Sw+Sc+Sf)
base = total(r0[idx]); print("baseline %.1f N" % (base*q))
res = {"baseline_N": base*q}
for lab, up in (("shrink only", 0.0), ("shrink or grow <= 10 mm", 0.010), ("shrink or grow <= 20 mm", 0.020)):
    lo = rmin[idx]; hi = r0[idx] + up; v0 = np.clip(r0[idx], lo, hi)
    out = minimize(lambda v: total(v)*1e3, v0, bounds=list(zip(lo, hi)), method="L-BFGS-B", options=dict(maxiter=80))
    v = out.x; D = total(v)*q; vol = np.trapezoid(np.pi*np.interp(x, kn, v)**2, x) - np.trapezoid(np.pi*r0**2, x)
    res[lab] = dict(D=D, delta=D-base*q, dvol_L=vol*1e3, r=[float(t) for t in v], r0=[float(t) for t in r0[idx]], x=[float(t) for t in kn])
    print(f"{lab:26s} D {D:6.1f} N  delta {D-base*q:+6.1f} N  volume change {vol*1e3:+.2f} L")
json.dump(res, open("/home/user/ssrc/invention/p550/out/areaopt_sm%d.json" % A.SM, "w"), indent=1)
