"""Integrated Rev G vehicle around the single P550 + 2000 K dash reheat: joint mass x dash Monte-Carlo for dash targets M1.03/1.05/1.10, altitudes 8-10 km, ratings 0/4/6 %.
Mass = F.2 bill 27.522 + growth + spiral x (engine swap + reheat module + resize + levers) + (tank - 5.2).  Tank from the mission burn grid (burn_grid.py), thrust draw by draw.
Run: SSRC_REV=F2 PROP82=/tmp/p82 python3 invention/p550/mc550.py -> invention/p550/out/mc550.json"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(HERE)); PROP = os.environ.get("PROP82", "/tmp/p82")
for p in (os.path.join(PROP, "propulsion"), os.path.join(PROP, "propulsion", "weight")): sys.path.insert(0, p)
from prop550 import *
from engine_uncertainty import draw
from scipy.interpolate import RegularGridInterpolator as RGI
exec(open(os.path.join(ROOT, "invention", "rev_g.py")).read().split("steps = [")[0].replace("rng = np.random.default_rng(20261222)", "rng = np.random.default_rng(550550)"))   # N, G, SP, lev, L, TRK, NEW, tank_hw, rng
ROOT = "/home/user/ssrc"; OUT = os.path.join(ROOT, "invention", "p550", "out")
T0 = build_tables(); Gd = grids(T0); tbn = p550_tables(T0, Gd, reheat=True, method=2); S = draw(400, 11); ne = S["n"]; Wd = 19.5*9.80665
BG = json.load(open(os.path.join(OUT, "burn_grid.json"))); KT, KD = BG["KT"], BG["KD"]
def grid(h, key):
    A = np.array([[np.nan if BG["R"][f"{h}_{kd}_{kt}"][key] is None else BG["R"][f"{h}_{kd}_{kt}"][key] for kt in KT] for kd in KD], float)
    return A
def burn_fn(h, key="burn"):
    A = grid(h, key); A = np.where(np.isnan(A), np.nanmax(A)+0.0, A)   # failed points: filled high, those draws fail the dash anyway
    f = RGI((KD, KT), A, bounds_error=False, fill_value=None); return lambda kd, kt: f(np.column_stack([np.full_like(kt, kd), np.clip(kt, 0.8, 1.3)]))
# cycle ratios and reheat cycle gain
e550ab = ab_engine(2000.0)
def cyc(M, h): return E550.perf(M, h, install=1.0)[0], E1000.perf(M, h, install=1.0)[0], e550ab.perf(M, h, install=1.0)[0]
RES = {}
def thrust(M, h, rating, rr, g, reloss, kk, rho):
    f550, f1000, fab = cyc(M, h); F1 = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]; F1 = np.where(np.isfinite(F1), F1, np.nanmedian(F1)); idx = rr
    base = F1[idx]*(f550/f1000)*(1 - reloss)
    wet = base*(1 + g*(fab/f550 - 1))
    return wet*(1 + rho*kk*rating), base
RESIZE = {"none": 1.0, "body": 0.936, "body+wing0.20": 0.915}
rows = []
rng2 = np.random.default_rng(99)
NN = N
for h in (8000, 9000, 10000):
    cH = {8000: 0.07, 9000: 0.12, 10000: 0.14}[h]
    idx = rng2.integers(0, ne, NN); g = rng2.triangular(0.65, 0.9, 1.15, NN); rl = rng2.uniform(0, 1, NN)*cH*1.3; kk = rng2.uniform(2.0, 4.5, NN); rho = rng2.uniform(0.5, 1.0, NN); dn = np.clip(rng2.normal(1, 0.06, NN), 0.5, None)
    gap = rng2.triangular(1.0, 1.12, 1.30, NN); floor = rng2.uniform(0.9, 1.7, NN)
    bf = burn_fn(h); bfd = burn_fn(h, "burn_at_dash"); bdesc = burn_fn(h, "descent")
    Fnom = tbn.full(1.1, h)[0]
    for rating in (0.0, 0.04, 0.06):
        F11, base11 = thrust(1.1, h, rating, idx, g, rl, kk, rho)
        for resz, kdf in RESIZE.items():
            kd_grid = 0.94 if resz != "none" else 1.0
            for Md in (1.03, 1.05, 1.10):
                Fm, _ = thrust(Md, h, rating, idx, g, rl, kk, rho); F10, _ = thrust(1.0, h, rating, idx, g, rl, kk, rho)
                D = lambda M: np.array([tbn.drag(M, h, Wd)]*NN)*kdf*dn
                ok = (Fm >= D(Md)) & (F10 >= D(1.0))
                Keff = (F11/Fnom)/dn; bur = bf(kd_grid, Keff); bad = bfd(kd_grid, Keff); dsc = bdesc(kd_grid, Keff)
                dM = {1.03: -0.12, 1.05: -0.10, 1.10: 0.0}[Md]; bur = bur + dM
                race = rng2.triangular(0.15, 0.30, 0.55, NN); tank = (bur + race)*gap + 0.12 + 0.10 + 0.10 + float(os.environ.get('TADD', 0))                          # reserve, unusable, load margin
                tank_f = np.maximum(tank, bad*gap + floor)                    # stability floor: fuel left at the end of acceleration >= 'floor' kg
                for pol, tk in (("idle return", tank_f), ("dead-stick", tank_f - 0.6*dsc*gap)):   # racetrack: close-in climbing turns (six-DOF thread: straight-out is 30-37 km from the pilot)
                    ENG = rng2.triangular(5.4, 5.8, 6.4, NN) - 11.35; RH = rng2.triangular(3.0, 3.41, 3.9, NN) + rng2.triangular(0.15, 0.3, 0.5, NN)
                    RSZ = {"none": 0.0, "body": rng2.triangular(-0.35, -0.2, -0.05, NN), "body+wing0.20": rng2.triangular(-0.55, -0.38, -0.2, NN)}[resz]
                    er = np.where(rng2.random(NN) < 0.6, rng2.triangular(-0.34, -0.34, -0.2, NN), 0.0); ch = np.where(rng2.random(NN) < 0.7, rng2.triangular(-0.12, -0.08, -0.03, NN), 0.0)
                    lv = sum(lev[k] for k in TRK+NEW if k != "er150") + lev["hal"]
                    mt = BILL + G + SP*(ENG + RH + RSZ + lv + er*(resz != "none") + lev["er150"]*(resz == "none") + ch*(resz != "none") + tank_hw(tk)) + (tk - FUEL_F2)
                    rows.append(dict(h=h, rating=rating, resize=resz, M=Md, policy=pol, Pdash=float(ok.mean()), mtow_P50=float(np.percentile(mt, 50)), mtow_P80=float(np.percentile(mt, 80)), mtow_P90=float(np.percentile(mt, 90)),
                                     Pmass=float((mt <= 25).mean()), joint=float(((mt <= 25) & ok).mean()), tank=float(tk.mean()), floor_binding=float((tank_f > tank).mean())))
json.dump(rows, open(os.path.join(OUT, "mc550%s.json" % os.environ.get("TAG", "")), "w"), indent=1)
for r in rows:
    if r["policy"] == "idle return" and r["resize"] == "body+wing0.20" and r["rating"] in (0.04, 0.06): print(r["h"], r["rating"], r["M"], "dash %.2f P50 %.2f P90 %.2f Pmass %.2f joint %.2f tank %.2f floor %.2f" % (r["Pdash"], r["mtow_P50"], r["mtow_P90"], r["Pmass"], r["joint"], r["tank"], r["floor_binding"]))
