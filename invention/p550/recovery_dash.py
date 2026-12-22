"""Dash probability vs absolute drag at M1.05, 9 km (CFD 440 N, chain 357 N), altitude, Mach and thrust options (reheat Tt7, rating).  Uses closeout.py's dash() with kdrag = D_target / chain drag(M1.05, 9 km).
Run: SSRC_REV=F2 PROP82=/tmp/p82 python3 invention/p550/recovery_dash.py -> out/recovery_dash.json"""
import json, os
src = open("/home/user/ssrc/invention/p550/closeout.py").read().split("LEV = {")[0]
exec(src)
D9 = tb.drag(1.05, 9000, W); res = {"D_chain_F2tables": float(D9), "rows": []}
def run(h, M, Dt, **kw): return dash(h, M=M, kdrag=Dt/D9, **kw)
print("chain tables drag at 9 km M1.05: %.0f N" % D9)
for Dt in (440, 400, 360, 320):
    for h in (7000, 8000, 9000, 10000):
        for M in (1.03, 1.05):
            p = run(h, M, Dt); res["rows"].append(dict(Dt=Dt, h=h, M=M, opt="base", P=p))
    print(Dt, {h: round(run(h, 1.05, Dt), 2) for h in (7000, 8000, 9000, 10000)}, "M1.03:", {h: round(run(h, 1.03, Dt), 2) for h in (8000, 9000)}, flush=True)
# thrust options at 440 N and 400 N, 9 km M1.05 and 8 km
for lab, kw in (("rating 1.06 -> 1.10 (8 %)", dict(rating=(1.04, 1.10, 1.16))), ("rating 1.12 (10 %)", dict(rating=(1.06, 1.12, 1.18))), ("reheat gain realised 0.92 -> 1.05", dict(reheat_gain=(0.9, 1.05, 1.2)))):
    for Dt in (440, 400):
        for h in (8000, 9000):
            p = run(h, 1.05, Dt, **kw); res["rows"].append(dict(Dt=Dt, h=h, M=1.05, opt=lab, P=p)); print(lab, Dt, h, round(p, 2))
# reheat 2200 K (phi ~1.0): swap the reheat engine
import copy as _c
e550ab_save = e550ab
for T in (2100.0, 2200.0):
    e550ab = ab_engine(T)
    for Dt in (440, 400):
        for h in (8000, 9000):
            p = run(h, 1.05, Dt); res["rows"].append(dict(Dt=Dt, h=h, M=1.05, opt="reheat %d K" % T, P=p)); print("reheat", T, Dt, h, round(p, 2))
    f550 = E550.perf(1.05, 9000, install=1.0)[0]; print("thrust ratio reheat", T, "%.3f" % (e550ab.perf(1.05, 9000, install=1.0)[0]/e550ab_save.perf(1.05, 9000, install=1.0)[0]))
e550ab = e550ab_save
json.dump(res, open(os.path.join(OUT, "recovery_dash.json"), "w"), indent=1)
