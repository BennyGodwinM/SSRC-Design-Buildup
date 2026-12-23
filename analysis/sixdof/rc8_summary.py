"""Summarise rc8 fuel MC sets: python3 analysis/sixdof/rc8_summary.py [tags...]"""
import json, sys, glob, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__))
tags = sys.argv[1:] or sorted(os.path.basename(f)[7:-5] for f in glob.glob(D+"/rc8_mc_d*.json"))
print("tag  n  boom  boom&land  rh_s P50/P90/max  >20s  burn P50/P90/max  dry")
for t in tags:
    d = json.load(open(f"{D}/rc8_mc_{t}.json")); rh = [r["reheat_s"] for r in d]; b = [r["burn"] for r in d]
    print(t, len(d), sum(r["boom"] for r in d), sum(r["boom"] and r["landed"] for r in d), np.percentile(rh, [50, 90]).round(1).tolist(), round(max(rh), 1), sum(x > 20.05 for x in rh),
          np.percentile(b, [50, 90]).round(2).tolist(), round(max(b), 2), sum(r["burn"] > 4.89 for r in d))
