"""Joint P(MTOW <= 25 kg) and P(dash) for Rev G variants (independent: mass levers and thrust prior share no inputs; mass affects T/D by < 1 %).  Run after rev_g, dash_mach, engine_alt."""
import os, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = os.path.join(ROOT, "invention", "out")
mA = np.load(os.path.join(O, "mtow_G.npy")).astype(float); mB = np.load(os.path.join(O, "mtow_GB.npy")).astype(float); SP = 1.07
dm = json.load(open(os.path.join(O, "dash_mach.json"))); ea = {r["id"]: r for r in json.load(open(os.path.join(O, "engine_alt.json")))["rows"]}; v = json.load(open(os.path.join(O, "validate.json")))["V1_robust"]
p = lambda m: float((m <= 25.0).mean()); rows = []
def add(name, m, dash, note): rows.append(dict(name=name, P50=float(np.percentile(m, 50)), P25=p(m), dash=dash, joint=p(m)*dash, note=note))
add("1 P1000, 8 km, M1.1, relight at 2 km", mA, dm["k1.0"]["1.1_8000"]["P"], "review-corrected baseline")
add("2 P1000, 8 km, M1.1, dead-stick return", mB, dm["k1.0"]["1.1_8000"]["P"], "no relight hardware or procedure; no go-around power")
add("2r same, robustness (drag +6 %)", mB, v["8000_drag+6%"], "")
add("3 + dash at M1.05 (fuel -0.20 kg, mission model 8 km)", mB - 0.20, dm["k1.0"]["1.05_8000"]["P"], "rule reading: nominal indicated M >= 1.02 unverified")
add("4 + P1000 uprate (k 1.12), 6 km, M1.1 (climb fuel -0.18 kg)", mB - 0.18, dm["k1.12"]["1.1_6000"]["P"], "uprate: rpm +4 %, EGT +55 K (PR #92, unproven); 6 km is inside the 6,000 m relight envelope")
add("5 + uprate, 6 km, M1.05, dead-stick", mB - 0.18 - 0.15, dm["k1.12"]["1.05_6000"]["P"], "fuel -0.15 more at 6 km (3.28 -> 3.15)")
add("6 thrust-matched 888 N / 8.9 kg engine, 9 km (hypothetical), dead-stick", mB - SP*2.1 - 0.18*2.1/1.0*0 - 0.38, 0.80, "engine -2.1 kg, airframe scaling -0.38 kg (0.18 per 10 %), dash 80 % by construction")
add("7 2 x JetCat P550 (COTS), 9 km, dead-stick", np.load(os.path.join(O, "mtow_GB.npy")).astype(float) + SP*(ea["P550x2"]["engine_kg"]-11.0 + (ea["P550x2"]["engine_kg"]*0 + 0.0)) , ea["P550x2"]["P"]["9000"], "see engine_alt for installation and fuel")
for k, r in ((k, ea[k]) for k in ("P550x2", "TJ40x2", "NIKE")):
    pass
rows[-1]["P25"] = ea["P550x2"]["P25_B"]; rows[-1]["P50"] = ea["P550x2"]["mtow_P50_B"]; rows[-1]["joint"] = ea["P550x2"]["P25_B"]*ea["P550x2"]["P"]["9000"]
for cid, nm in (("TJ40x2", "8 TJ40"), ("NIKE", "AMT Nike")):
    r = ea[cid]; rows.append(dict(name=f"{'2 x PBS TJ40-G1' if cid=='TJ40x2' else 'AMT Nike'} , 9 km, dead-stick (OEM quote)", P50=r["mtow_P50_B"], P25=r["P25_B"], dash=r["P"]["9000"], joint=r["P25_B"]*r["P"]["9000"], note="cycle scaling +-15 %; availability by quote"))
json.dump(rows, open(os.path.join(O, "joint.json"), "w"), indent=1)
for r in rows: print(f"{r['name'][:78]:78s} P50 {r['P50']:5.2f}  P(<=25) {r['P25']*100:5.1f}%  P(dash) {r['dash']*100:5.1f}%  joint {r['joint']*100:5.1f}%")
