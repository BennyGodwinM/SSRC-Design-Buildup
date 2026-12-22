"""Liner lever sweep: wall thickness x wall-gas rise fraction w x fuel jacket x burn time. Uses thermal.run (method 1 film model, 2 % bleed film kept).  -> out/thermal2.json, figs/figT1,T2"""
import json, os, numpy as np, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import thermal as T
HERE = T.HERE; RHO = T.RHO_W
# wall-gas rise fraction w: patch gas_T so that gas next to the wall rises only w of the bulk rise (unfueled outer annulus, ASSUMED mixing)
orig = T.gas_T
def with_w(w):
    T.gas_T = lambda x, eta: T.TT5+w*(orig(x, eta)-T.TT5)
res = {}
for w in (1.0, 0.8, 0.6):
    with_w(w)
    for t in (0.5, 0.8, 1.0, 1.2):
        for jk in (0.0, 12.0):
            for tb in (13.0, 18.0):
                cfg = dict(t=t, bleed=0.02, Tc=466, fuel_jacket_kW=jk)
                r = {}
                for lab, kw in (("nom", {}), ("hot", dict(eta_b=1.0, hmul=1.25, eps_g=0.18))):
                    x, pk, _ = T.run(cfg, 1, t_burn=tb, **kw); r[lab] = float(pk.max())
                res[f"w{w}_t{t}_j{int(jk)}_b{int(tb)}"] = dict(w=w, t=t, jacket=jk, burn=tb, **r, mass_liner=float(np.pi*T.D*T.L*t/1e3*RHO))
T.gas_T = orig
json.dump(res, open(os.path.join(HERE, "out", "thermal2.json"), "w"), indent=1)
# first-compliant tables: nominal <=1350 K (IN625 short) and hot <= 1450 K
for w in (1.0, 0.8, 0.6):
    for jk in (0.0, 12.0):
        for tb in (13, 18):
            ok = [(v["t"]) for k, v in res.items() if v["w"] == w and v["jacket"] == jk and v["burn"] == tb and v["nom"] <= 1350]
            okh = [(v["t"]) for k, v in res.items() if v["w"] == w and v["jacket"] == jk and v["burn"] == tb and v["hot"] <= 1450]
            print(f"w={w} jacket={jk} burn={tb}: min t nominal {min(ok) if ok else None}  min t hot-case {min(okh) if okh else None}")
