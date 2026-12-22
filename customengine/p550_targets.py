"""Dash target Mach (1.03/1.05/1.1) x rating (0/4/6 %) x altitude table with reheat fuel budgeted per case, plus measurement margin -> out/p550c.json"""
import json, math, os, sys, io, contextlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "propulsion", "propulsion/reheat", "customengine", "mission"): sys.path.insert(0, os.path.join(ROOT, p))
import revg
from revg import P, DA, N, MG, tri, re_ratio
with contextlib.redirect_stdout(io.StringIO()):
    import p550_accel as A
base = dict(Fe=550, me=4.9, d=.1786, sfc=.144, xs=0.04); S = 0.5
D0 = json.load(open(os.path.join(HERE, "out", "p550.json"))); extra0 = max(D0["design"]["extra_mass"], 0.0)
def Dtab(M, h):
    xs = (1.02, 1.05, 1.08, 1.1); ys = [DA["D"][f"{m}_{h}"] for m in xs]; return float(np.interp(M, xs, ys))
def interp(M, key):  # per-draw linear interpolation between M1.02 and M1.10 computed engine data
    a = P[key.format(M="1.02")]; b = P[key.format(M="1.1")]; return a+(b-a)*(M-1.02)/0.08
def pdash(c, M, h, Q=None, seed=7):
    rng = np.random.default_rng(seed); xr = np.clip(rng.normal(1.0, c.get("xs", 0.0), N), 0.8, 1.2) if c.get("xs") else np.ones(N)
    wre = rng.uniform(0, 1, N); k = tri(rng, 2.6, 3.0, 3.5); rhd = tri(rng, 0.85, 1.0, 1.12); dr = np.clip(rng.normal(1, 0.06, N), 0.5, None)
    key = f"{{M}}_{h}"; Fd = interp(M, "Fd_{M}_%d" % h); rr = np.interp(M, (1.02, 1.1), (re_ratio(f"1.02_{h}"), re_ratio(f"1.1_{h}"))); Fd = Fd*(1-wre*(1-rr))
    gain = (1+c.get("ob", 0.0))**k if c.get("ob") else 1.0
    T = c["tt7"]; rat = interp(M, "rat%d_{M}_%d" % (T, h)); ratio = 1+(rat-1)*rhd
    F = S*Fd*gain*ratio*xr*P["inst"]; Dm = Dtab(M, h)*dr
    td = F/Dm; ok = np.isfinite(td); return float((td[ok] >= 1).mean())
# reheat time budget from the pessimistic acceleration (22.5 kg) to the target + 5 s hold + 3 s margin
def budget(ob, M, T=2000):
    r = A.run(22.5, ob, 0.8, tsc=0.93, rh_scale=0.85, dsc=1.10)
    t = {1.03: None, 1.05: None, 1.10: r["t_to_1p10"]}
    # recompute with per-Mach arrays
    tt = 0.0; res = {}
    for i in range(len(A.Ms)-1):
        Mm = 0.5*(A.Ms[i]+A.Ms[i+1]); F = S*A.tb.full(Mm, 9000.0)[0]*(1+ob)**3*0.93; F *= 1+(A.rat(Mm)-1)*0.85
        Dd = A.tb.drag(Mm, 9000.0, 22.5*A.G0)*1.10; ex = F-Dd
        if ex <= 0: return 45.0, False
        tt += 22.5*A.a*(A.Ms[i+1]-A.Ms[i])/ex; res[round(float(A.Ms[i+1]), 2)] = tt
    tm = res.get(round(M, 2)); return (min(tm+8.0, 60.0) if tm else 45.0), tm is not None
out = {"rows": []}
for ob in (0.0, 0.04, 0.06):
    for T in (2000, 1800):
        for M in (1.03, 1.05, 1.10):
            td, reach = budget(ob, M)
            if not reach: td = 45.0
            ex = extra0+0.30+(0.25 if ob else 0.0)
            r = revg.evaluate(dict(id="x", name="x", tt7=T, ob=ob, extra_mass=ex, **base), dict(td=float(td)))
            row = dict(ob=ob, T=T, M=M, td=td, reach=reach, mtow=r["mtow"], p90=r["mtow_p"][3], p25=r["p25"])
            for h in (8000, 9000, 10000):
                pd = pdash(dict(tt7=T, ob=ob, **base), M, h); row[f"p{h}"] = pd; row[f"j{h}"] = pd*r["p25"]
            out["rows"].append(row)
# sanity: M1.1 and 1.02 from the revg composer vs interpolation function
chk = {h: (pdash(dict(tt7=2000, ob=0.06, **base), 1.10, h), revg.evaluate(dict(id="x", name="x", tt7=2000, ob=0.06, **base))["p"][f"1.1_{h}"], pdash(dict(tt7=2000, ob=0.06, **base), 1.02, h), revg.evaluate(dict(id="x", name="x", tt7=2000, ob=0.06, **base))["p"][f"1.02_{h}"]) for h in (8000, 9000, 10000)}
out["check"] = chk
# measurement margin (1-sigma contributions in Mach, ASSUMED): pitot-static, temperature, wind for GNSS, and the effect of two reciprocal runs
a = 295.0; sig = dict(pitot_static=0.015, air_temperature=0.5*3.0/229.7*1.1, wind_single_run=1.1*8.0/a, wind_reciprocal_mean=1.1*2.0/a, gnss_speed=1.1*0.5/a)
out["meas"] = dict(sig=sig, rss_pitot_run=math.hypot(sig["pitot_static"], sig["air_temperature"]), rss_gnss_single=math.hypot(sig["wind_single_run"], sig["air_temperature"], sig["gnss_speed"]), rss_gnss_recip=math.hypot(sig["wind_reciprocal_mean"], sig["air_temperature"], sig["gnss_speed"]))
json.dump(out, open(os.path.join(HERE, "out", "p550c.json"), "w"), indent=1, default=float)
print(out["check"]); print(out["meas"])
for r in out["rows"]: print(r["ob"], r["T"], r["M"], round(r["td"]), r["reach"], round(r["mtow"], 2), round(r["p90"], 2), round(r["p25"], 2), [round(r[f"p{h}"], 2) for h in (8000, 9000, 10000)], [round(r[f"j{h}"], 2) for h in (8000, 9000, 10000)])
