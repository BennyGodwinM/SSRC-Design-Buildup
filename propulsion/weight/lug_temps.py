"""Engine-bay / aft-tube temperatures at the Rev F.2 wing aft-root lug station (x about 2.28 m: wing LE 1.64 m + root chord 0.72 m = TE 2.36 m, lug about 0.08 m ahead of TE;
0.28 m behind the engine exit (x 2.0 m) i.e. over the 0.5 m shroud). Run from repo root: python3 propulsion/weight/lug_temps.py -> out/lug_temps.json
Steady: inlet_nozzle/thermal_analysis.py solve() with the PR #82 stack (shroud r 62.5 mm 0.3 mm IN625 hot wall, 1 mm gap, blanket, Ti 0.4 mm skin).
Soak-back: implicit 1-D model, drive temperature decaying exp(-t/tau) from the stated start (casing lumped 3 kg, ASSUMED)."""
import json, math, os, sys, io, contextlib
import numpy as np
from scipy.linalg import solve_banded
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "inlet_nozzle"))
with contextlib.redirect_stdout(io.StringIO()):
    import thermal_analysis as T
F = lambda K: (K-273.15)*1.8+32
out = {"steady": [], "soak": []}
for Th in (900.0, 1050.0):
    for ti in (0.004, 0.003):
        for lab, kw in (("flight M1.1 4 km", dict(M=1.1, h=4000.0)), ("flight M0.6 1 km", dict(M=0.6, h=1000.0)), ("ground still air", dict(M=0.3, h=0.0, ground=True)), ("ground fan 25 m/s (h 70)", None)):
            if kw is None:
                o = T.h_ext; T.h_ext = lambda M_, h_, x=1.5: (70.0, 308.15); r = T.solve(Th, 0.0625, 0.001, 0.85, 0.15, ti, 0.0004, 0.3, 0.0); T.h_ext = o
            else: r = T.solve(Th, 0.0625, 0.001, 0.85, 0.15, ti, 0.0004, **kw)
            out["steady"].append(dict(T_hot_K=Th, blanket_mm=ti*1e3, case=lab, T_blanket_hot_K=r["T_shield"], T_skin_K=r["T_skin"], T_skin_C=r["T_skin"]-273.15, T_skin_F=F(r["T_skin"])))
L = [("in625", 0.0003, 15., 8440., 560., 2), ("gap", 0.001, 0.06, 1., 1000., 2), ("blanket", 0.004, 0.04, 190., 1000., 6), ("ti", 0.0004, 7., 4430., 580., 2)]
dx = []; k = []; rc = []; nm = []
for n, t, kk, rho, c, m in L:
    for _ in range(m): dx.append(t/m); k.append(kk); rc.append(rho*c); nm.append(n)
dx = np.array(dx); k = np.array(k); rc = np.array(rc); N = len(dx)
G = np.array([1/(dx[i]/(2*k[i])+dx[i+1]/(2*k[i+1]))+(8.0 if (nm[i] == "gap" or nm[i+1] == "gap") else 0) for i in range(N-1)]); C = rc*dx
def sim(Th0, tau, h_ext, Tamb=308.15, tend=3600, dt=0.5, hin=40.0):
    T0 = np.full(N, Tamb); T0[:2] = Th0-50; peak = dict(skin=0, blanket=0, t=0); t = 0
    ab = np.zeros((3, N)); diag = (C/dt).copy(); diag[0] += hin; diag[-1] += h_ext; diag[:-1] += G; diag[1:] += G; ab[1] = diag; ab[0, 1:] = -G; ab[2, :-1] = -G
    while t < tend:
        t += dt; Td = Tamb+(Th0-Tamb)*math.exp(-t/tau); rhs = C/dt*T0; rhs[0] += hin*Td; rhs[-1] += h_ext*Tamb; T0 = solve_banded((1, 1), ab, rhs)
        if T0[-1] > peak["skin"]: peak = dict(skin=float(T0[-1]), blanket=float(T0[nm.index("blanket")]), t=t)
    return peak
for Th0, tau, h in ((900, 250, 15), (1050, 250, 15), (900, 250, 40), (1050, 500, 15), (1050, 500, 40)):
    p = sim(Th0, tau, h); out["soak"].append(dict(start_K=Th0, tau_s=tau, h_ext=h, skin_peak_C=p["skin"]-273.15, skin_peak_F=F(p["skin"]), t_peak_s=p["t"], blanket_hot_face_K=p["blanket"]))
json.dump(out, open(os.path.join(HERE, "out/lug_temps.json"), "w"), indent=1)
for r in out["steady"]: print("steady", r["T_hot_K"], r["blanket_mm"], r["case"], round(r["T_skin_C"]), "C", round(r["T_skin_F"]), "F")
for r in out["soak"]: print("soak", r)
