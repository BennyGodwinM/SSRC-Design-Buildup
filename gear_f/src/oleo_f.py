"""90 mm stroke main oleo: mass, bay/drag change, net gear+chute mass (ER-200 units). SSRC_REV=F PYTHONPATH=src python3 gear_f/src/oleo_f.py"""
import json, os, sys, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src")); sys.path.insert(0, os.path.dirname(__file__))
from ssrc.gear import loads
from ssrc.atmos import G0
import mass_f
OUT = os.path.join(os.path.dirname(__file__), "..", "out")
M = 22.9; V = 2.13
res = {}
# energy: stroke vs load factor, with tire deflection contribution (loads.energy_stroke) 
res["stroke_m"] = {f"n{n}": loads.energy_stroke(M, V, n) for n in (3, 4, 5, 6, 7.6)}
S_req = loads.energy_stroke(M, V, 4.0); res["stroke_req_4g_m"] = S_req
res["stroke_design_m"] = 0.090
# gas spring: polytropic, extended pressure from static load; limit load at full stroke
Wl = M*G0; Fs_main = 0.5*Wl*0.88          # static per main
d_pist = 0.012; A = math.pi/4*d_pist**2   # 12 mm piston rod/bore equivalent area
P_ext = Fs_main/A                         # extended pressure carries the static load (~127 psi)
res["gas"] = dict(piston_d_mm=12, area_mm2=A*1e6, static_N=Fs_main, P_extended_MPa=P_ext/1e6)
# peak pressure at full stroke with extended gas length 0.14 m (ASSUMED), polytropic n=1.3
L0 = 0.14; Lc = L0-0.090; Pmax = P_ext*(L0/Lc)**1.3; res["gas"]["P_full_stroke_MPa"] = Pmax/1e6; res["gas"]["F_full_stroke_N"] = Pmax*A
# energy absorbed by gas spring over stroke (polytropic)
E = P_ext*A*L0/(1.3-1)*(1-(L0/Lc)**(1.3-1))*-1*-1
E = P_ext*A*L0/(0.3)*((L0/Lc)**0.3-1)
res["gas"]["E_gas_J"] = E; res["gas"]["E_required_J"] = 0.5*(M/2)*V**2
# mass bottom-up per strut (aluminum 7075, rod 12 mm x 1.5, outer 15 mm x 1.2)
rho = 2810.0; L_ext = 0.24
outer = math.pi/4*(15e-3**2-12.6e-3**2)*0.17*rho; rod = math.pi/4*(12e-3**2-9e-3**2)*0.17*rho
parts = [("Outer tube 15 x 1.2 mm 7075, 170 mm", outer), ("Piston rod 12 x 1.5 mm 7075, 170 mm", rod), ("Gland, piston, seals, gas valve", 0.030), ("Torque link + axle fork", 0.025), ("Top fitting for ER-200 15 mm socket", 0.015)]
res["strut_parts"] = parts; per = sum(p[1] for p in parts); res["strut_each_kg"] = per; res["strut_pair_kg"] = 2*per
old = 0.063+0.10          # leg (15 mm OD x 2 mm CFRP, + damping) in concept H
res["old_leg_damping_kg"] = old; res["delta_kg"] = 2*per-old
# bay / drag: leg extended 0.24 m is stowed in bay length 0.37-0.38 (wheel 82.5 mm lies beside); compare unchanged vs +0.02 m
b0 = [dict(name="main", l=0.37, w=0.090, hh=0.040, n=2), dict(name="nose", l=0.22, w=0.06, hh=0.032, n=1)]
b1 = [dict(name="main", l=0.39, w=0.092, hh=0.042, n=2), dict(name="nose", l=0.22, w=0.06, hh=0.032, n=1)]
d0 = mass_f.blister_drag(b0)[0]; d1 = mass_f.blister_drag(b1)[0]
res["drag_N"] = dict(before=d0, after=d1, delta=d1-d0)
q3 = 0.5*1.4*70121*1.1**2; res["CdA_delta_m2"] = (d1-d0)/q3
ch = json.load(open(os.path.join(OUT, "chute_f.json")))
base = ch["net_er200"]["nom"]; res["net_er200_nom_new"] = base+res["delta_kg"]; res["net_er200_p50_new"] = ch["net_er200"]["p50"]+res["delta_kg"]
# alternative: stay on 40 mm stroke, design at 7.6 g -> legs/retract loads x1.9
res["alt_40mm_7p6g_leg_kg"] = 0.063*1.9+0.06
json.dump(res, open(os.path.join(OUT, "oleo_f.json"), "w"), indent=1, default=float)
print(json.dumps({k: res[k] for k in res if k != "strut_parts"}, indent=1, default=float)); print(res["strut_parts"])
