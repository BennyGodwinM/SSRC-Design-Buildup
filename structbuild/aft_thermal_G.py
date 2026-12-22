"""Rev G.0 afterburner-module aft skin: steady 1-D network liner -> radiation gap -> blanket -> Ti skin -> external convection + radiation.
Inputs: liner wall 1100 K (customengine REPORT_P550_PRELIM 4.3, 0.8 mm IN625 with film, 2000 K reheat), dry liner ~1050 K (ASSUMED, Tt5 1131 K core gas).
Blanket k ASSUMED 0.05 W/mK mean (aerogel-class), emissivities liner 0.7, blanket 0.9, Ti skin 0.5 (oxidised). python3 -m structbuild.aft_thermal_G -> structbuild/out/aft_thermal_G.json"""
import json, numpy as np
from scipy.optimize import brentq
SIG = 5.67e-8; R = 0.065
cases = {"flight M1.05 9 km": dict(h=254.0, Tinf=275.0, Tamb=229.7, Tl=1100.0), "flight dry M1.1 4 km": dict(h=330.0, Tinf=300.0, Tamb=262.0, Tl=1050.0), "ground fan 25 m/s": dict(h=55.0, Tinf=300.0, Tamb=300.0, Tl=1050.0), "ground still air": dict(h=9.0, Tinf=300.0, Tamb=300.0, Tl=1050.0)}
res = {}
for name, c in cases.items():
    rows = {}
    for tb in (0.0, 2e-3, 4e-3, 6e-3):
        def f(Ts):
            if tb == 0: q_in = SIG*(c["Tl"]**4-Ts**4)/(1/0.7+1/0.5-1)
            else:
                # blanket inner face Tb from radiation balance with conduction through blanket
                def g(Tb): return SIG*(c["Tl"]**4-Tb**4)/(1/0.7+1/0.9-1)-0.05*(Tb-Ts)/tb
                Tb = brentq(g, Ts+1, c["Tl"]-1); q_in = 0.05*(Tb-Ts)/tb
            return q_in-c["h"]*(Ts-c["Tinf"])-0.5*SIG*(Ts**4-c["Tamb"]**4)
        Ts = brentq(f, c["Tinf"]-5, c["Tl"]-1); rows[f"{tb*1e3:.0f} mm blanket"] = dict(Ts_K=Ts, Ts_C=Ts-273.15, Ts_F=(Ts-273.15)*1.8+32)
    res[name] = rows
area = 2*np.pi*(R+0.01)*0.65
res["blanket_mass_kg"] = {f"{t} mm": area*t*1e-3*150 for t in (2, 4, 6)}
res["Ti_0.3mm_skin_kg"] = 2*np.pi*R*0.65*0.3e-3*4430
json.dump(res, open("structbuild/out/aft_thermal_G.json", "w"), indent=1)
for k, v in res.items():
    if isinstance(v, dict) and "0 mm blanket" in v: print(k, {a: round(b["Ts_C"]) for a, b in v.items()})
print(res["blanket_mass_kg"], res["Ti_0.3mm_skin_kg"])
