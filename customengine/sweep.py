"""Family sweeps -> out/sweep.json.  python3 customengine/sweep.py"""
import json, os, sys, itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concepts import evaluate, HERE
rows = []
S_ = [0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.9, 1.0]
for s in S_:
    for tt7 in (None, 1550, 1800, 2000):
        for ob in (0.0, 0.03, 0.05):
            for Ac in (0.0, 0.002, 0.003, 0.004, 0.0055):
                if tt7 and Ac: continue
                r = evaluate(dict(name="x", s=s, tt7=tt7, ob=ob, ram_Ac=Ac))
                rows.append(dict(s=s, tt7=tt7, ob=ob, Ac=Ac, mtow=r["mtow"], p50=r["mtow_p"][1], p80m=r["mtow_p"][2], P4=r["p"]["1.1_4000"], P3=r["p"]["1.1_3000"], P5=r["p"]["1.1_5000"], P102=r["p"]["1.02_4000"], pm25=r["p_mass25"], fuel=r["fuel"], grp=r["engine_group"]))
json.dump(rows, open(os.path.join(HERE, "out", "sweep.json"), "w"))
ok = [r for r in rows if r["P4"] >= 0.8 and r["P102"] >= 0.8]
ok.sort(key=lambda r: r["mtow"])
print(len(rows), "evaluated;", len(ok), "with P(dash 4 km)>=0.8 and P(M1.02)>=0.8")
for r in ok[:14]: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
for fam, f in (("reheat only", lambda r: r["tt7"] and r["ob"] == 0), ("overspeed only", lambda r: not r["tt7"] and r["Ac"] == 0 and r["ob"] > 0), ("ramjet only", lambda r: r["Ac"] > 0 and r["ob"] == 0), ("dry", lambda r: not r["tt7"] and r["Ac"] == 0 and r["ob"] == 0)):
    o = [r for r in ok if f(r)]; print("BEST", fam, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in o[0].items()} if o else None)
