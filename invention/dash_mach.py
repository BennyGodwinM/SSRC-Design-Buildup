"""Second pass: dash Mach target, P1000 uprate, altitude, relight envelope, and control authority at low q.
Run: SSRC_REV=F2 PROP82=/tmp/p82 python3 invention/dash_mach.py -> invention/out/dash_mach.json
(a) P(T/D>=1) over M x altitude for thrust factor k = 1.00 (P1000) and k = 1.12 (customengine PR #92 uprate: rpm +4 %, EGT +55 K; k INFERRED from its '34 -> 78 % at 4 km': k=1.12 reproduces 78 % on this MC)
(b) mission fuel burn vs dash Mach and altitude (mission_model_hi)
(c) where T/D is binding in Mach (peak drag) at 8 km
(d) dimensional control power and trim at low q"""
import os, sys, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PROP = os.environ.get("PROP82", "/tmp/p82")
for p in (os.path.join(ROOT, "mission"), os.path.join(ROOT, "src"), os.path.join(PROP, "propulsion"), os.path.join(PROP, "propulsion", "weight")): sys.path.insert(0, p)
from mission_model_hi import Tables, build_tables, fly
from engine_uncertainty import draw
from ssrc.atmos import isa
tb = Tables(build_tables()); S = draw(400, 11); n = S["n"]; rng = np.random.default_rng(7); W = 24.0*9.80665; R = {}
# (a)
Ms = [0.95, 1.0, 1.02, 1.03, 1.05, 1.08, 1.10, 1.15, 1.2]; Hs = [4000, 5000, 6000, 7000, 8000, 9000]
for k in (1.0, 1.12):
    tab = {}
    for M in Ms:
        for h in Hs:
            F = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]*k; ok = np.isfinite(F); D = tb.drag(M, h, W)*np.clip(rng.normal(1, 0.06, n), 0.5, None)
            tab[f"{M}_{h}"] = dict(P=float(((F/D)[ok] >= 1).mean()), TD50=float(np.median((F/D)[ok])))
    R[f"k{k}"] = tab
    print("k", k)
    for M in Ms: print(f"  M{M:5}", " ".join(f"{tab[f'{M}_{h}']['P']:.2f}" for h in Hs))
# (b)
fb = {}
for h in (6000, 8000):
    for M in (1.03, 1.05, 1.10):
        r = fly(5.2, tb, h_dash=h, M_dash=M, t_dash=5.0); fb[f"{h}_{M}"] = float(r["burn_kg"])
R["burn"] = fb; print("burn", {k: round(v, 2) for k, v in fb.items()})
# (c) drag/thrust vs M at 8 km (median thrust, chain drag)
c = {}
Fm = {M: np.nanmedian([f(M, 8000)["F"] for f in S["eng"]])*0.935 for M in (0.9, 0.95, 1.0, 1.05, 1.1, 1.2)}
for M in Fm: c[str(M)] = dict(F=float(Fm[M]), D=float(tb.drag(M, 8000, W)), TD=float(Fm[M]/tb.drag(M, 8000, W)))
R["binding_8km"] = c; print("TD(M) 8 km", {k: round(v["TD"], 2) for k, v in c.items()})
# (d) q, trim CL, relative control power
from ssrc.reve import load_E, RevE
P = load_E(); Rv = RevE(P, 0.0); Rv.set_fuel(0.0, 0.5); d = {}
for h in (4000, 6000, 8000):
    T, p, rho, a, mu = isa(h); q = 0.7*float(p)*1.1**2; CL = W/(q*0.25); pt = Rv.pitch(1.1, h)
    dtrim = -pt["Cm_a"]/pt["Cm_d"]*CL/pt["CLa"]
    d[h] = dict(q_kPa=q/1e3, CL_trim=float(CL), delta_trim_deg=float(np.degrees(dtrim)), rel_control_power=float(q/(0.7*isa(4000)[1]*1.21)), SM=float(pt["SM"]), nmax_alpha8=float(q*0.25*pt["CLa"]*np.radians(8)/W))
R["lowq"] = {str(k): {a: float(b) for a, b in v.items()} for k, v in d.items()}; print(json.dumps(R["lowq"]))
json.dump(R, open(os.path.join(ROOT, "invention", "out", "dash_mach.json"), "w"), indent=1)
