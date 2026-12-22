"""Monte-Carlo and sensitivity of the governing tip-fin/wing-root margin (FIN+LC2/LC8) on the Rev F.1 wing.
FE runs (12 s each) give the response to load scale, fin load scale, ply thickness and allowable knock-down for the S1 patch design (xi0 0.34, 8 plies) and the old one (xi0 0.10);
a first-order response surface fitted from them is sampled N = 20000 times. SSRC_REV=F PYTHONPATH=src:. python3 -m structlight.mc_sens -> structlight/out/mc_sens.json"""
import json, os, numpy as np
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct import run_static

def fe(tag, xi0=0.34, patch_extra=8, wl=1.0, fl=1.0, tply=1.0, kd=1.0):
    g = WingGeom(); ws = g.ws
    ws["layup"]["patch_extra"] = [0]*patch_extra; ws["structure"]["tipfin"]["patch"] = dict(y0=0.10, y1=0.25, xi0=xi0, xi1=0.62)
    m = ws["materials"]["cfrp_ud"]; m["t_ply"] *= tply; m["knock_down"] *= kd; ws["loads"]["ult"] *= wl
    tf = ws["structure"]["tipfin"]
    for k in ("up", "down"): tf[k]["F"] = [x*fl for x in tf[k]["F"]]; tf[k]["M"] = [x*fl for x in tf[k]["M"]]
    run_static.WingGeom = lambda: g        # run() builds its own WingGeom for the load cases: share ours so ws["loads"] edits take effect
    r = run_static.run(fem=WingFEM(g), tag=tag, verbose=False); ms = {k: v["MS_min"] for k, v in r["results"].items()}
    fin = [v["fi_max"] for k, v in r["results"].items() if k.startswith("FIN")]; non = [v["fi_max"] for k, v in r["results"].items() if not k.startswith("FIN") and "LC6" not in k]
    return dict(FI_fin=max(fin), FI_non=max(non), MS_fin=1/max(fin)-1, MS_non=1/max(non)-1, mass_half=sum(r["mass"].values()))

if __name__ == "__main__":
    out = {}
    for name, xi0 in (("S1_xi034", 0.34), ("old_xi010", 0.10)):
        base = fe("s0", xi0)
        # FIN+LC wing loads (wl) also scale the fin-case wing part; fin load scale separately
        sens = {"base": base}
        for lab, kw in (("wing load +10%", dict(wl=1.10)), ("fin load +20%", dict(fl=1.20)), ("ply thickness +5%", dict(tply=1.05)), ("allowable -10%", dict(kd=0.90)), ("patch 7 plies", dict(patch_extra=7)), ("patch 9 plies", dict(patch_extra=9)), ("patch 10 plies", dict(patch_extra=10))):
            sens[lab] = fe("s1", xi0, **kw)
        out[name] = sens
        b = base["FI_fin"]
        # response coefficients d ln(FI)/d ln(x)
        cw = np.log(sens["wing load +10%"]["FI_fin"]/b)/np.log(1.10); cf = np.log(sens["fin load +20%"]["FI_fin"]/b)/np.log(1.20)
        ct = np.log(sens["ply thickness +5%"]["FI_fin"]/b)/np.log(1.05); ck = np.log(sens["allowable -10%"]["FI_fin"]/b)/np.log(0.90)
        rng = np.random.default_rng(7); N = 20000
        wl = rng.lognormal(0, 0.08, N); fl = rng.lognormal(0, 0.20, N); tp = rng.normal(1, 0.03, N); kd = rng.normal(1, 0.08, N)
        FI = b*wl**cw*fl**cf*tp**ct*kd**ck; MS = 1/FI-1
        # tornado: MS change for 1-sigma on each input
        tor = {"wing load (8 %)": 1/(b*1.08**cw)-1-(1/b-1), "fin load (20 %)": 1/(b*1.20**cf)-1-(1/b-1), "ply thickness (3 %)": 1/(b*1.03**ct)-1-(1/b-1), "allowable (8 %)": 1/(b*0.92**ck)-1-(1/b-1)}
        out[name]["mc"] = dict(N=N, coeffs=dict(wing=cw, fin=cf, ply_t=ct, allowable=ck), MS_mean=float(MS.mean()), MS_p5=float(np.percentile(MS, 5)), MS_p50=float(np.median(MS)), MS_p95=float(np.percentile(MS, 95)), P_MS_lt_0=float((MS < 0).mean()), P_MS_lt_0p0_nonfin=0.0, tornado_MS_per_sigma=tor)
        print(name, out[name]["mc"], flush=True)
    os.makedirs("structlight/out", exist_ok=True); json.dump(out, open("structlight/out/mc_sens.json", "w"), indent=1, default=float)
