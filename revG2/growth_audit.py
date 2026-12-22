"""G.2 rc1 growth allowance audit: which parts of the 1.69 kg policy growth are still justified item by item. SSRC_REV=G2R PYTHONPATH=src python3 revG2/growth_audit.py -> revG2/out/growth_audit.json
Basis F (row sigma + lumpy growth, mean = growth, events median 0.15 kg), contingency C01 removed. Each step changes (sigma, growth) of the named rows."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from ssrc.reve import load_E
from ssrc.massprops import model as mp
P = load_E(); rows = mp.get(P, 1.0)["rows"]; res = []
def run(over, label, n=100000):
    sg = []; gr = []; keep = []
    for r in rows:
        keep.append(r["id"] != "C01"); s, g = over.get(r["id"], (mp.SIGMA[r["status"]], mp.GROWTH[r["status"]])); sg.append(s); gr.append(g)
    sg = np.array(sg); gr = np.array(gr); keep = np.array(keep); m = np.array([r["kg"] for r in rows])*keep; G = float((m*gr).sum())
    rng = np.random.default_rng(5); tot = (m*(1+sg*rng.standard_normal((n, len(rows))))).sum(1)
    ne = rng.poisson(G/(0.15*np.exp(0.81/2)), n); x = tot+np.array([rng.lognormal(np.log(0.15), 0.9, k).sum() for k in ne])
    d = dict(label=label, growth=G, sd=float(tot.std()), p50=float(np.percentile(x, 50)), p_le_25=float((x <= 25).mean())); res.append(d); print(d); return G
run({}, "policy table (status 2/5/10/15 %)")
ov = {"P08": (0.06, 0.05)}; run(ov, "module bottom-up (sd 6 %, growth 5 %)")
ov["U01"] = (0.02, 0.0); run(ov, "fuel is a load (sd 2 %, growth 0)")
for i in ("G02L", "G02R", "G03L", "G03R", "G04L", "G04R", "G05L", "G05R", "G08"): ov[i] = (0.02, 0.02)
run(ov, "COTS gear rows at vendor masses")
for i in ("Y06", "Y92", "Y95", "Y90", "Y20", "Y10"): ov[i] = (0.03, 0.03)
run(ov, "avionics rows at vendor/bench masses (3 %)")
ov["P01"] = (0.01, 0.0); run(ov, "engine weighed on receipt")
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "growth_audit.json"), "w"), indent=1)
# justified NOW (conservative): module sd 10 % / growth 10 % (never built; ABM ranges are assumed), fuel a load, COTS gear 3 %, avionics 5 %, engine unweighed (VENDOR 2 %)
ov = {"P08": (0.10, 0.10), "U01": (0.02, 0.0)}
for i in ("G02L", "G02R", "G03L", "G03R", "G04L", "G04R", "G05L", "G05R", "G08"): ov[i] = (0.03, 0.03)
for i in ("Y06", "Y92", "Y95", "Y90", "Y20", "Y10"): ov[i] = (0.05, 0.05)
run(ov, "JUSTIFIED NOW: module 10 %, fuel load, COTS gear 3 %, avionics 5 %, engine unweighed")
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "growth_audit.json"), "w"), indent=1)
