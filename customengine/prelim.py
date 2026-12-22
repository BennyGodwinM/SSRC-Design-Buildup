"""Preliminary design numbers for lead concept A (scaled from the calibrated P1000 deck) -> out/prelim.json"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in ("src", "propulsion", "propulsion/reheat", "customengine"): sys.path.insert(0, os.path.join(ROOT, p))
from p1000_deck import P1000, duct_revE, DS, CP_C, CP_H, GAM_H, LHV
from reheat_calc import wet
S = 0.62; e = P1000(duct=duct_revE); out = dict(s=S)
st0 = e._state(e.T4_static, 0, 0, 1.0)
out["static_rated"] = dict(F=S*DS["F"], mdot=S*DS["mdot"], PR=DS["PR"], T4_K=e.T4_static, Tt5_K=st0["Tt5"], sfc=DS["sfc"]*3600, eta_t=e.eta_t, eta_c=e.eta_c)
out["rpm_rated"] = 61500/math.sqrt(S); out["rpm_dash"] = out["rpm_rated"]*1.05; out["dia_m"] = 0.234*math.sqrt(S)
# centrifugal compressor sizing: work coefficient psi = dh/U2^2, slip sigma 0.88, psi ~ 0.70 (typical backswept ~0.65-0.75)
dh = CP_C*288.15*(DS["PR"]**0.2857-1)/e.eta_c
for nm, sc, rpm in (("P1000 (check)", 1.0, 61500.0), ("lead core", S, out["rpm_rated"]), ("dash rating", S, out["rpm_dash"])):
    pass
psi = 0.70; U2 = math.sqrt(dh/psi); w = out["rpm_rated"]*2*math.pi/60; D2 = 2*U2/w
U2_p = U2; D2_p = 2*U2_p/(61500*2*math.pi/60)
out["compressor"] = dict(dh_kJkg=dh/1e3, psi=psi, U2=U2, D2_mm=D2*1e3, D2_P1000_mm=D2_p*1e3, U2_dash=U2*1.05, stress_ratio_dash=1.05**2, G42_1200=dict(exducer_mm=91, rpm=118000, U2=math.pi*0.091*118000/60))
# turbine: single axial stage, loading psi_t = dh_t/Um^2
dht = CP_C*(st0["Tt3"]-st0["Tt2"])/0.99/(1+st0["f"]); Um = 0.5*(U2)+0.0; out["turbine"] = dict(dh_kJkg=dht/1e3, dT_K=dht/CP_H, Um_mid=U2*0.85, loading=dht/(U2*0.85)**2, blade_mean_dia_mm=2*U2*0.85/w*1e3)
# flight points (median engine, unscaled deck x S)
rows = []
for (M, h) in ((0.0, 0.0), (0.9, 4000.0), (1.02, 4000.0), (1.1, 3000.0), (1.1, 4000.0), (1.1, 5000.0), (1.2, 4000.0)):
    p = e.point(M, h); r = dict(M=M, h=h, F_dry=S*p["F"], mf_core=S*p["mf"], md=S*p["md"], egt_C=p["egt_C"], n=p["n"], PR=p["PR"])
    if M > 0:
        w2 = wet(e, M, h, 2000.0, 0.8); r.update(ratio=w2["ratio"], F_wet=S*w2["F_wet"], mf_ab=S*w2["mf_ab"], A8_dry_cm2=S*w2["A8_dry_m2"]*1e4, A8_wet_cm2=S*w2["A8_wet_m2"]*1e4, M_flameholder=w2["M1"], NPR=w2["NPR"], Tt5=w2["Tt5"])
    rows.append(r)
out["points"] = rows
out["reheat_geom"] = dict(duct_dia_mm=140*math.sqrt(S), length_mm=650*S**0.5, nozzle_area_ratio=1.59)
json.dump(out, open(os.path.join(HERE, "out", "prelim.json"), "w"), indent=1, default=float)
print(json.dumps({k: v for k, v in out.items() if k != "points"}, indent=0, default=float)[:1800])
for r in rows: print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})
