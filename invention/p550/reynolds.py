"""Reynolds-index thrust loss for the P550 (and P1000) vs altitude at M1.05: derivation with the project's generic cycle.
RNI = (pt2/101.325 kPa)/(mu_rel sqrt(theta2)).  Component efficiency loss d_eta = 1 - (Re_eff/Re_crit)^n for Re_eff < Re_crit, Re_eff = RNI x (D/D_ref), Re_crit at RNI 0.5 for the D_ref engine
(NASA TM X-3463, Dengler & Macioce 1976, 59 kg axial turbojet: airflow and efficiency collapse for RNI >= 0.5, fall below).  n 0.1-0.3 (Wassell/Kappler-type exponents, ASSUMED range).
Airflow scales with (1 - d_eta).  Thrust ratio from ssrc.engine generic cycle with eta_c, eta_t reduced and mdot x (1-d_eta).  Run: SSRC_REV=F2 python3 invention/p550/reynolds.py"""
import sys, json, dataclasses
sys.path[:0] = ["/home/user/ssrc/src"]
import numpy as np
from ssrc.engine import ENGINES
from ssrc.atmos import isa
def rni(M, h):
    T0, p0, rho, a, mu = isa(h); T0 = float(T0); Tt = T0*(1+0.2*M*M); pt = float(p0)*(1+0.2*M*M)**3.5*0.985
    mu_rel = (Tt/288.15)**0.7; return (pt/101325.0)/(mu_rel*np.sqrt(Tt/288.15))
Dref = 0.30   # m, ASSUMED diameter of the 59 kg engine of TM X-3463 (about 1,640 N class, not stated in the fetched summary)
out = {}
for name in ("P550", "P1000"):
    e = ENGINES[name]; D = e.diameter
    for h in (4000, 6000, 8000, 9000, 10000):
        M = 1.05; R = rni(M, h); F0 = e.perf(M, h, install=1.0)[0]; row = {}
        for n in (0.1, 0.2, 0.3):
            re_eff = R*D/Dref/0.5; d = max(0.0, 1 - re_eff**n) if re_eff < 1 else 0.0
            import copy; e2 = copy.copy(e); e2.eta_c = e.eta_c*(1-d); e2.eta_t = e.eta_t*(1-d)
            F1 = e2.perf(M, h, install=1.0)[0]*(1-d)       # airflow x (1-d)
            row[str(n)] = dict(d_eta=float(d), thrust_loss=float(1 - F1/F0))
        out[f"{name}_{h}"] = dict(RNI=float(R), **row)
        print(name, h, "RNI %.2f" % R, " ".join(f"n{n}: d_eta {row[str(n)]['d_eta']*100:4.1f}% F loss {row[str(n)]['thrust_loss']*100:4.1f}%" for n in (0.1, 0.2, 0.3)))
json.dump(out, open("/home/user/ssrc/invention/p550/out/reynolds.json", "w"), indent=1)
