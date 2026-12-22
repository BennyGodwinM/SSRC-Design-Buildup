"""Rev G.2 rc5 (dash on the six-DOF criterion; derived from rc2.py). Success iff (F/F_ref)/g >= k_now/k_BE where F_ref = the Reynolds-mid median thrust of the prior (assumed equal to the six-DOF P50 deck), g = drag scatter N(1,0.06), k_now = 1.24 chain k (9 km M1.05 vs 357.8 N), k_BE = six-DOF break-even k at P50 thrust, 8 km, 20 s burn: 1.31 for the 6 % rating (1.30-1.32), R-lite ASSUMED 1.40 (six-DOF: beyond 1.34; lower bound 1.34 also run). Rev G.2 rc2: joint on recalibrated drag (cfd_inc_scale 1.87), deck-law rating (A: 6 %, B: R-lite 8 % + nozzle Cv +8 N), tank 5.6 kg, mass bases F-policy and audited.
SSRC_REV=G2D PYTHONPATH=src python3 revG2/rc2.py -> revG2/out/rc2.json. Dash: M1.05 at 8/9 km, rig priors flame 0.85, wall 0.99, efficiency 0.92; Reynolds none/mid/full; drag x N(1,0.06); reheat realisation tri(.75,.92,1.08)."""
import os, sys, json
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [os.path.join(R, "src"), os.path.join(R, "propulsion"), os.path.join(R, "propulsion", "weight")]
from engine_uncertainty import draw
from ssrc.design import Design
from ssrc.reve import load_E
from ssrc.performance import Perf
from ssrc.engine import ENGINES, Engine
from ssrc.massprops import model as mp
P = load_E(); d = Design(P); pf = Perf(d); A = pf.A; eng = d.engine; N = 400; S = draw(N, 11); p1000 = ENGINES["P1000"]; dry = Engine("d", 550, 0.93, 5.4, .1786, .416, .144, pr0=3.8)
rows = mp.get(P, 1.0)["rows"]; n = 100000; rng = np.random.default_rng(5); keep = np.array([r["id"] != "C01" for r in rows]); m = np.array([r["kg"] for r in rows])*keep
def mass(ov):
    sg = np.array([ov.get(r["id"], (mp.SIGMA[r["status"]], mp.GROWTH[r["status"]]))[0] for r in rows]); gr = np.array([ov.get(r["id"], (mp.SIGMA[r["status"]], mp.GROWTH[r["status"]]))[1] for r in rows]); G = float((m*gr).sum())
    tot = (m*(1+sg*rng.standard_normal((n, len(rows))))).sum(1); ne = rng.poisson(G/(0.15*np.exp(0.81/2)), n); return tot+np.array([rng.lognormal(np.log(0.15), 0.9, k).sum() for k in ne]), G
aud = {"P08": (0.10, 0.10), "U01": (0.02, 0.0)}
for i in ("G02L", "G02R", "G03L", "G03R", "G04L", "G04R", "G05L", "G05R", "G08"): aud[i] = (0.03, 0.03)
for i in ("Y06", "Y92", "Y95", "Y90", "Y20", "Y10"): aud[i] = (0.05, 0.05)
MB = {"policy_F": mass({}), "audited": mass(aud)}
out = dict(bill_ex_C01=float(m.sum()), mass={k: dict(growth=v[1], p50=float(np.median(v[0])), p80=float(np.percentile(v[0], 80)), p_le_25=float((v[0] <= 25).mean())) for k, v in MB.items()}, dash=[], joint=[])
rey = {8000: .07, 9000: .12}; M = 1.05; mq = pf.m0-0.5*pf.fuel0
CFG = [("A 6% rating", 0.06, 0.0, 0.0, 1.31), ("B R-lite 8%+Cv, k_BE 1.40", 0.08, 8.0, -0.08, 1.40), ("B2 R-lite, k_BE 1.34", 0.08, 8.0, -0.08, 1.34)]; KN = float(os.environ.get('KN', 1.24)); DM0 = float(os.environ.get('DM0', 0.0)); TAG = os.environ.get('TAG', '')
for h in (8000,):
    T, p, rho, a, mu = __import__("ssrc.aero", fromlist=["isa"]).isa(float(h)); A.h = float(h); D, c, q, CL = A.drag(M, mq*9.80665, float(h)); out.setdefault("D", {})[h] = float(D)
    F1 = np.array([f(M, h)["F"] for f in S["eng"]])*S["inst"]; ok = np.isfinite(F1)
    r_dry = dry.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; r_wet = eng.perf(M, h, install=1.0)[0]/p1000.perf(M, h, install=1.0)[0]; gain = r_wet/r_dry/eng.rating_gain
    for nm, r, dT, dm, kbe in CFG:
        rr = np.random.default_rng(3); real = rr.triangular(0.75, 0.92, 1.08, N); k = rr.uniform(2.6, 3.5, N); uu = rr.uniform(0, 1, N)
        Fb = F1*r_dry*(1+(gain-1)*real)*(1+r)**k
        Fref = float(np.median((Fb*(1-uu*rey[h]*1.3*0.5)+dT)[ok]))
        for case, rs in (("none", 0.0), ("mid", 0.5), ("full", 1.0)):
            F = Fb*(1-uu*rey[h]*1.3*rs)+dT; g = np.clip(np.random.default_rng(4).normal(1, .06, N), .5, None); dash = float((((F/Fref)/g)[ok] >= KN/kbe).mean())
            row = dict(h=h, cfg=nm, reynolds=case, D=float(D), F_med=float(np.median(F[ok])), TD=float(np.median(F[ok])/D), kBE=kbe, dash=dash); out["dash"].append(row)
            for mb, (x, G) in MB.items():
                pm = float(((x+dm+DM0) <= 25).mean()); out["joint"].append(dict(h=h, cfg=nm, reynolds=case, basis=mb, p_mass=pm, dash=dash, joint=pm*dash*0.85*0.99*0.92))
json.dump(out, open(os.path.join(R, "revG2", "out", "rc5%s.json" % TAG), "w"), indent=1)
print(out["mass"], out["D"])
for j in out["joint"]:
    if j["reynolds"] == "mid": print(j["h"], j["cfg"], j["basis"], round(j["p_mass"], 2), round(j["dash"], 2), round(j["joint"], 2))
