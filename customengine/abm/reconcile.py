"""Reconcile my 446 N (P50, M1.05, 9 km) with the owner's 397 N and the chain's deterministic 493 N.  Waterfall from my model to the owner's assumptions (same dry thrust 254 N)."""
import numpy as np, json, math
import thrust_levers as T
H = 9000; M = 1.05
def F(c): 
    r = T.net(c); return r[0] if isinstance(r, tuple) else r
rng = np.random.default_rng(5); N = 400
def sample(fn):
    return float(np.median([fn(dict(k=rng.uniform(2.6, 3.5), eta=float(np.clip(rng.normal(0.88, 0.075), 0.6, 0.98)), cold=rng.uniform(0.012, 0.035), Cv=rng.uniform(0.955, 0.99), re_w=rng.uniform(0, 1), inst=rng.normal(0.937, 0.02))) for _ in range(N)]))
def base(s, **kw): return dict(T.BASE, h=H, k=s["k"], eta=s["eta"], cold=s["cold"], Cv=s["Cv"], re_w=s["re_w"], inst=s["inst"], unfuel_loss=0.008, **kw)
out = {}
# step 0: my model as reported (unfuelled outer layer loss 0.8 % ~ L0), re_w U(0,1)
out["0 mine: k 2.6-3.5, reheat from Cantera + Rayleigh, Re weight U(0,1)"] = sample(lambda s: F(base(s)))
# the dry installed thrust and decomposition (deterministic)
d0 = T.net(dict(T.BASE, h=H, rate=0.0, Cv=0.98), dry=True); out["dry installed thrust, 0 % rating (N)"] = d0
# step 1: Reynolds like owner mid: mean factor 1-0.5*0.12*1.3*U(0,1)  (median 1-0.039) instead of my 1-re_w*(1-0.876)
out["1 Reynolds as owner (mid: 7.8 %*U(0,1)*0.5)"] = sample(lambda s: F(dict(base(s), re_w=0.0))*(1-0.5*0.12*1.3*rng.uniform(0, 1)))
# step 2: rating as owner: 1 + U(0.5,1)*0.12 on dry thrust  -> k such that 1.06^k = 1.09
out["2 + rating uplift as owner (x1.06-1.12 instead of 1.06^k = 1.16-1.22)"] = sample(lambda s: F(dict(base(s), re_w=0.0, k=math.log(1+rng.uniform(0.5, 1.0)*0.12)/math.log(1.06)))*(1-0.5*0.12*1.3*rng.uniform(0, 1)))
# step 3: reheat realisation tri(0.75,0.92,1.08) on the reheat increment
def owner_like(s, real=None):
    k = math.log(1+rng.uniform(0.5, 1.0)*0.12)/math.log(1.06); c = dict(base(s), re_w=0.0, k=k); dry = T.net(dict(c), dry=True); wet = F(c)
    real = rng.triangular(0.75, 0.92, 1.08) if real is None else real
    return (dry+(wet-dry)*real)*(1-0.5*0.12*1.3*rng.uniform(0, 1))
out["3 + reheat increment realised x tri(0.75,0.92,1.08) as owner"] = sample(owner_like)
out["3b same with realisation 1.0 (no haircut)"] = sample(lambda s: owner_like(s, 1.0))
# owner like-for-like for reference, from the PR #74 code (run separately)
out["owner (PR #74 revg_mc style) P50 mid Reynolds"] = 397.0; out["chain deterministic"] = 493.0
json.dump(out, open("out/reconcile.json", "w"), indent=1)
for k, v in out.items(): print(k, round(v, 1))
