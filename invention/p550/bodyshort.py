"""Short-inlet layout vs nose-duct layout, same area-rule code and constraints (run: SM=10|25 SSRC_REV=G2 python3 invention/p550/bodyshort.py).
Short inlet: no duct forward of the lip x_l; capture area A0 removed from the net area from x_l (6 cm ramp); scoop/diverter fairing area dS added from x_l-0.04 to the engine face; duct equivalent radius grows linearly lip->face (S-duct); fuel + avionics fill the solid forward body (volume to x_l-0.10)."""
import os, sys, json
sys.path[:0] = ["/home/user/ssrc/invention/p550"]
import numpy as np
from scipy.optimize import minimize
import bodyopt as B, areaRule as A
d, P = B.d, B.P
def drag_s(r, xg, L, Ae, xl, dS, xf):
    Aflow = np.where(xg < xl, 0.0, np.where(xg < xf, B.A0*np.clip((xg-xl)/0.06, 0, 1), B.A0+(Ae-B.A0)*np.clip((xg-xf)/(L-xf), 0, 1)))
    ds = np.interp(xg, [xl-0.04, xl+0.05, xf, xf+0.08], [0, dS, dS, 0], left=0, right=0)
    Sb = np.maximum(np.pi*r**2-Aflow+ds, 0.0)
    send = Sb[np.argmin(abs(xg-L))]; clo = np.where(xg > L, send*0.5*(1+np.cos(np.pi*np.clip((xg-L)/0.10, 0, 1))), 0.0); Sb = np.where(xg <= L, Sb, clo)
    Sw, Sc, Sf = B.components(xg, 0.0)
    return A.vk(xg, Sb+Sw+Sc+Sf)*B.q, A.vk(xg, Sb)*B.q
def opt(xl_back, dS, tag, V=B.VG):
    L, xg, xf, env, kn = B.setup(0.0, "E", False); xl = xf-xl_back
    rdd = np.where(xg < xl, 0.0, B.RLIP+(B.REF-B.RLIP)*np.clip((xg-xl)/(xf-xl), 0, 1))
    def mk(v):
        rf = np.interp(xg, kn, v); rf = np.where(xg < 0.4, np.minimum(rf, 0.07*xg+0.02), rf)
        return np.maximum(np.maximum(rf, np.where((xg >= xl)&(xg < xf), rdd+0.0045, 0.0)), env)
    def vol(r):
        m = (xg > 0.30)&(xg < xl-0.10); return float(np.trapezoid(np.where(m, np.pi*(r-0.002)**2, 0), xg))*1e3-0.05
    def obj(z):
        r = mk(z); D = drag_s(r, xg, L, B.A_E_DRY, xl, dS, xf)[0]
        sl = np.gradient(r, xg); return D + 600*max(V-vol(r), 0)**2 + 2e6*np.sum(np.clip(abs(sl)-0.06, 0, None)**2) + 0.05e3*np.sum(np.diff(z, 2)**2)
    z0 = np.interp(kn, d.x, d.r)*0.9; lo = np.zeros(len(kn)); hi = np.full(len(kn), 0.14)
    o = minimize(obj, z0, bounds=list(zip(lo, hi)), method="L-BFGS-B", options=dict(maxiter=60, maxfun=4000))
    r = mk(o.x); D, Db = drag_s(r, xg, L, B.A_E_DRY, xl, dS, xf)
    xs = np.linspace(0, L, 26); tab = [(round(float(a), 3), round(float(np.interp(a, xg, r)), 4)) for a in xs]
    print(f"{tag:44s} D {D:6.1f} N (body {Db:5.1f}) fuel {vol(r):.2f} L  lip x {xl:.2f}  max r {r.max()*1e3:.1f} mm", flush=True)
    xdn = np.linspace(0, L, 101); dense = [(round(float(a), 4), round(float(np.interp(a, xg, r)), 5)) for a in xdn]; rr = np.interp(xg, xdn, np.interp(xdn, xg, r)); Dchk = drag_s(rr, xg, L, B.A_E_DRY, xl, dS, xf)[0]
    return dict(dense=dense, D_dense_check=float(Dchk), D=float(D), D_body=float(Db), fuel_L=vol(r), xl=float(xl), dS_cm2=dS*1e4, table=tab)
if __name__ == "__main__":
    import csv
    rows = list(csv.DictReader(open("/mnt/project-files/cadasm/g2/area_curve_fit.csv"))); x = np.array([float(r["x_m"]) for r in rows]); S = np.array([float(r["S_total_net_m2"]) for r in rows])
    xg = np.linspace(0, x[-1]+0.1, 1401); Sg = np.interp(xg, x, S); Sg = np.where(xg <= x[-1], Sg, Sg[np.argmin(abs(xg-x[-1]))]*0.5*(1+np.cos(np.pi*np.clip((xg-x[-1])/0.10, 0, 1))))
    cad = A.vk(xg, Sg)*B.q; print("CAD G.2 fit curve (bump layout): vk %.1f N (CAD Ward/Hayes 56 N), length %.2f m, Smax %.0f cm2" % (cad, x[-1], S.max()*1e4))
    res = dict(cad_fit=float(cad)); 
    for tag, back, dS in [("short inlet ventral, S-duct 0.30 m, dS 12 cm2", 0.30, 12e-4), ]:
        res[tag] = opt(back, dS, tag)
    json.dump(res, open("/home/user/ssrc/invention/p550/out/bodyshort_sm%d.json" % A.SM, "w"), indent=1)
