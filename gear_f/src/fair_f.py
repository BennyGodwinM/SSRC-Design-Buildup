"""Gear fairing dimensions (ramp ratio parameterised) and drag at M1.1. SSRC_REV=G PYTHONPATH=src python3 gear_f/src/fair_f.py"""
import json, os, sys, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src")); sys.path.insert(0, os.path.dirname(__file__))
import mass_f
from ssrc.gear import trade
OUT = os.path.join(os.path.dirname(__file__), "..", "out")
def blister(name, plateau, width, depth, ramp, n=1, x_start=None):
    l = plateau+2*ramp*depth
    return dict(name=name, n=n, plateau=plateau, w=width, hh=depth, l=l, ramp_ratio=ramp, x_start=x_start)
def drag(bl, M=1.1, h=3000.0):
    D, rows = mass_f.blister_drag(bl, M, h); return D, rows
def doors_kg(bl):
    Sw = sum(b["n"]*0.5*math.pi*(3*(b["w"]/2+b["hh"])-math.sqrt((3*b["w"]/2+b["hh"])*(b["w"]/2+3*b["hh"])))*b["l"]*2 for b in bl); return mass_f.SKIN_KGM2*Sw
V = {}
# E: 82.5 mm wheel 27 wide, flat; depth 0.040 = wheel width + brake + skin; width 0.095; leg folds inboard (no extra length)
for R in (1.3, 3.0, 4.0, 5.0, 6.0):
    V[f"M82 mains, ramp {R}:1"] = [blister("main", 0.095, 0.095, 0.040, R, 2)]
# legs fold fore/aft (stow forward): plateau = strut 0.27 m + wheel radius + pivot clearance
for R in (1.3, 3.0, 4.0, 5.0, 6.0):
    V[f"L82 mains, leg folded forward, ramp {R}:1"] = [blister("main", 0.351, 0.095, 0.040, R, 2)]
V["L65 mains (65 mm wheels, 0.25 m strut), ramp 5:1"] = [blister("main", 0.305, 0.078, 0.034, 5.0, 2)]
V["M65 mains (65 mm wheels), ramp 5:1"] = [blister("main", 0.078, 0.078, 0.034, 5.0, 2)]
V["N50 nose blister, ramp 5:1 (leg 0.23 m folds fwd)"] = [blister("nose", 0.28, 0.060, 0.034, 5.0, 1)]
V["N50 nose blister, ramp 3:1"] = [blister("nose", 0.28, 0.060, 0.034, 3.0, 1)]
res = dict(variants={}, calibration=None)
for k, bl in V.items():
    D3, rows = drag(bl); D5 = D3*trade.q_at(5000.0, 1.1)[0]/trade.q_at(3000.0, 1.1)[0]
    res["variants"][k] = dict(dims=bl, D3_N=D3, D5_N=D5, doors_kg=doors_kg(bl), length_m=[b["l"] for b in bl])
# pod integration of the nose gear: pod 70 wide, 24 proud, 0.52 long, nose wheel 50 mm x 25 flat needs depth 35 mm over its 0.12 m plateau
pod0 = [dict(name="pod", n=1, l=0.52, w=0.070, hh=0.024)]; pod1 = [dict(name="pod+nose bulge", n=1, l=0.52, w=0.070, hh=0.035)]
d0 = drag(pod0)[0]; d1 = drag(pod1)[0]; res["pod_integration"] = dict(pod_D3_N=d0, pod_with_nose_bulge_D3_N=d1, delta_N=d1-d0, note="whole pod raised to 35 mm is a conservative bound; a local bulge over x 0.55-0.75 costs less")
json.dump(res, open(os.path.join(OUT, "fair_f.json"), "w"), indent=1, default=float)
for k, v in res["variants"].items(): print(k, "l=%s" % [round(x, 3) for x in v["length_m"]], "D3 %.1f N" % v["D3_N"], "doors %.3f kg" % v["doors_kg"])
print(res["pod_integration"])
