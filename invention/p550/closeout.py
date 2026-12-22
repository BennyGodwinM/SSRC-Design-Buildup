"""Close the gap between the Rev G thread (63-77 % joint) and the Rev F owner's G.0 numbers (P50 25.77 kg, P(<=25) 26 %, dash 76-82 %): lever ledger, physical Reynolds loss, altitude choice.
Mass: owner's G.0 Monte-Carlo quantiles (P10 24.36, P(<=25) .259, P50 25.77, P(<=26) .566, P80 27.28, P90 28.10 kg) shifted by the booked levers (piecewise-linear CDF).
Dash: PR #82 engine draws x P550/P1000 cycle ratio x reheat gain tri(.75,.92,1.08) (owner's) x rating x tri(1,1.06,1.12)... x Reynolds loss from reynolds.py with exponent n ~ U(0.1,0.3) and Dref U(0.25,0.35) x drag (G.0 chain, sigma 6 %).
Run: SSRC_REV=F2 PROP82=/tmp/p82 python3 invention/p550/closeout.py -> out/closeout.json"""
import os, sys, json, copy
import numpy as np
sys.path[:0] = ["/home/user/ssrc/invention/p550", "/home/user/ssrc/mission", "/home/user/ssrc/src", "/tmp/p82/propulsion", "/tmp/p82/propulsion/weight"]
from prop550 import *
from reynolds import rni
from engine_uncertainty import draw
OUT = "/home/user/ssrc/invention/p550/out"
T0 = build_tables(); tb = Tables(T0); S = draw(400, 11); ne = S["n"]; rng = np.random.default_rng(2026); N = 40000; W = 19.5*9.80665
e550ab = ab_engine(2000.0)
def reloss_vec(M, h, n, Dref):
    R = rni(M, h); re = R*E550.diameter/Dref/0.5; d = np.where(re < 1, 1 - np.minimum(re, 1)**n, 0.0)
    out = np.zeros(len(n)); base = E550.perf(M, h, install=1.0)[0]
    # thrust response to eta/airflow reduction d: tabulate on a grid and interpolate
    ds = np.linspace(0, 0.15, 16); F = []
    for dd in ds:
        e2 = copy.copy(E550); e2.eta_c = E550.eta_c*(1-dd); e2.eta_t = E550.eta_t*(1-dd); F.append(e2.perf(M, h, install=1.0)[0]*(1-dd)/base)
    return 1 - np.interp(d, ds, F)
def dash(h, M=1.05, kdrag=0.915, reheat_gain=(0.75, 0.92, 1.08), rating=(1.0, 1.06, 1.12), reynolds=True, extra_margin=1.0):
    idx = rng.integers(0, ne, N); g = rng.triangular(*reheat_gain, N); rt = rng.triangular(*rating, N); dn = np.clip(rng.normal(1, 0.06, N), 0.5, None)
    n = rng.uniform(0.1, 0.3, N); Dref = rng.uniform(0.25, 0.35, N)
    def F(Mx):
        f550 = E550.perf(Mx, h, install=1.0)[0]; f1000 = E1000.perf(Mx, h, install=1.0)[0]; fab = e550ab.perf(Mx, h, install=1.0)[0]
        F1 = np.array([f(Mx, h)["F"] for f in S["eng"]])*S["inst"]; F1 = np.where(np.isfinite(F1), F1, np.nanmedian(F1))
        rl = reloss_vec(Mx, h, n, Dref) if reynolds else 0.0
        return F1[idx]*(f550/f1000)*(1 + g*(fab/f550 - 1))*rt*(1 - rl)
    ok = np.ones(N, bool)
    for Mx in (1.0, M): ok &= F(Mx) >= tb.drag(Mx, h, W)*kdrag*dn/extra_margin
    return float(ok.mean())
# owner's G.0 mass CDF
Q = np.array([[24.36, .10], [25.0, .259], [25.77, .50], [26.0, .566], [27.28, .80], [28.10, .90], [30.0, .985], [23.0, .02]]); Q = Q[np.argsort(Q[:, 0])]
def P_mass(shift): return float(np.interp(25.0 + shift, Q[:, 0], Q[:, 1]))     # shift = booked saving (kg): P(m - shift <= 25)
LEV = {"down_fins": -0.15, "hatches": -0.12, "fin_skin": -0.05, "liner_0.6mm": -0.40, "servos_DA15": -0.20, "alt_7_8km_fuel": -0.30}
out = dict(levers=LEV, rows=[])
drag_f = {"G.0 as frozen": 0.915, "+ down fins deleted (-2.1 %)": 0.915*0.979, "+ excrescence 8 % -> 5 % (-1.05 %)": 0.915*0.979*0.9895}
for h in (6000, 7000, 8000, 9000):
    for lab, kd in drag_f.items():
        for rey in (True, False):
            if not rey and lab != "G.0 as frozen": continue
            out["rows"].append(dict(h=h, case=lab, reynolds=rey, Pdash=dash(h, kdrag=kd, reynolds=rey)))
            print(h, lab, "Re" if rey else "noRe", round(out["rows"][-1]["Pdash"], 2), flush=True)
sh = {"none (G.0)": 0.0, "+ down fins, hatches (analysed)": 0.27, "+ fin skin, liner 0.6 mm, servos (conditional)": 0.27+0.65, "+ altitude fuel 7-8 km": 0.27+0.65+0.30}
for k, v in sh.items(): out.setdefault("Pmass", {})[k] = dict(shift=v, P=P_mass(v), P50=25.77-v)
print({k: (round(v["P50"], 2), round(v["P"], 2)) for k, v in out["Pmass"].items()})
json.dump(out, open(os.path.join(OUT, "closeout.json"), "w"), indent=1)
