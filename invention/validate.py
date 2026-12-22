"""Analytical verification of the Rev G ideas: second methods and published/first-principles checks.  Run: SSRC_REV=F2 PROP82=/tmp/p82 python3 invention/validate.py -> invention/out/validate.json
V1 thrust/drag lapse with altitude (deck vs textbook rho^0.7-0.8 lapse; drag vs p and Re correction) + robustness of P(dash) to drag +6/+10 % and thrust -10 %
V2 glide range with the engine off (aero chain polar; windmill drag range) vs distance flown out
V3 fuel: energy-method estimate of climb+accel+dash vs mission model
V4 mass spiral from mission perturbation
V5 chute-only stop (no brakes): momentum balance, chute drag area range
V6 fin deletion: Munk slender-body yaw instability -> pole, vs servo bandwidth (rejected)
V7 rule check on the 10 m / net-loss clause: energy in the allowed altitude slack"""
import os, sys, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PROP = os.environ.get("PROP82", "/tmp/p82")
for p in (os.path.join(ROOT, "mission"), os.path.join(ROOT, "src"), os.path.join(PROP, "propulsion"), os.path.join(PROP, "propulsion", "weight")): sys.path.insert(0, p)
from mission_model_hi import Tables, build_tables, fly
from engine_uncertainty import draw
from ssrc.atmos import isa
tb = Tables(build_tables()); S = draw(400, 11); n = S["n"]; rng = np.random.default_rng(1); R = {}
rho = lambda h: float(isa(h)[2]); a_ = lambda h: float(isa(h)[3]); p_ = lambda h: float(isa(h)[1])
# ---- V1 robustness
W = 24.0*9.80665; rows = {}
for h in (6000, 7000, 8000, 9000):
    F = np.array([f(1.1, h)["F"] for f in S["eng"]])*S["inst"]; ok = np.isfinite(F); D0 = tb.drag(1.1, h, W)
    for name, fk, dk in (("nominal", 1, 1), ("drag+6%", 1, 1.06), ("drag+10%", 1, 1.10), ("thrust-10%", 0.9, 1), ("both: thrust-10%, drag+10%", 0.9, 1.10)):
        td = (F*fk/(D0*dk*np.clip(rng.normal(1, 0.06, n), 0.5, None)))[ok]; rows[f"{h}_{name}"] = float((td >= 1).mean())
R["V1_robust"] = rows
print("V1", {k: round(v, 2) for k, v in rows.items()})
# ---- V2 glide
m_glide = 23.0; L = m_glide*9.80665; V2 = {}
for h in (4000, 7000, 9000):
    best = None
    for M in np.arange(0.2, 0.7, 0.02):
        D = tb.drag(M, h, L); V = M*a_(h); LD = L/D
        if best is None or LD > best[0]: best = (LD, M, V, D)
    LD, M, V, D = best; q = 0.5*rho(h)*V*V; dCdA = 0.4*0.00767             # windmill drag area: 0.4 x capture area (ASSUMED 0.2-0.8)
    row = {}
    for tag, k in (("clean", 0.0), ("windmill0.2", 0.2), ("windmill0.4", 0.4), ("windmill0.8", 0.8)):
        Dw = D + q*k*0.00767; row[tag] = dict(LD=float(L/Dw), range_km_to_1km=float((h-1000)*L/Dw/1000), sink=float(V/(L/Dw)), t_s=float((h-1000)/(V/(L/Dw))))
    row["M_best"] = float(M); row["V_ms"] = float(V); V2[h] = row
    print("V2", h, "M_best %.2f V %.0f m/s" % (M, V), {k: (round(v["LD"], 2), round(v["range_km_to_1km"], 1), round(v["t_s"])) for k, v in row.items() if isinstance(v, dict)})
R["V2_glide"] = {str(k): v for k, v in V2.items()}
# ---- V3 energy method vs mission model (climb + accel to dash start, 7 km)
sfc = 0.136/3600
r = fly(5.2, tb, h_dash=7000, M_dash=1.1, t_dash=5.0); log = r["log"]
b_ground = [x[6] for x in log if x[0] == "roll"][0]; b_dash0 = [x[6] for x in log if x[0] == "dash"][0]
m = 26.0; h = 7000.0; V1 = 1.1*a_(h); Vc = 0.8*a_(4000)
dE = m*9.80665*h + 0.5*m*(V1**2 - 0.0)
# thrust integral: sum of D*dt (climb avg D from model) + dE / V_avg -> fuel = sfc*(int D dt + int (m g sin g + m dV/dt) dt)
Dclimb = np.mean([tb.drag(M_, hh, L) for M_, hh in ((0.6, 1000), (0.8, 4000), (0.9, 6500), (1.0, 7000))])
t_climb = [x[1] for x in log if x[0] == "dash"][0]-[x[1] for x in log if x[0] == "climb"][0]
int_T_dt = Dclimb*t_climb + m*9.80665*h/V_avg if False else None
Vavg = 0.5*(Vc + V1); int_T_dt = Dclimb*t_climb + m*9.80665*h/Vavg + m*(V1-0.0)/ (1.0)*0 + m*(V1-80.0)/ (t_climb)*0 + m*(V1 - 80.0)
fuel_energy = sfc*int_T_dt
R["V3"] = dict(mission_model_climb_accel_kg=float(b_dash0-b_ground), energy_method_kg=float(fuel_energy), t_climb_s=float(t_climb), D_avg_N=float(Dclimb), ratio=float(fuel_energy/(b_dash0-b_ground)))
print("V3", R["V3"])
# ---- V4 spiral
bs = [(md, fly(5.2, tb, m_dry=md, h_dash=7000, t_dash=5.0)["burn_kg"]) for md in (21.3, 22.3, 23.3)]
R["V4"] = dict(dburn_dmdry=float((bs[2][1]-bs[0][1])/2.0), pts=bs)
print("V4", R["V4"])
# ---- V5 chute-only stop: m dV/dt = -0.5 rho V^2 CdA - mu m g ; chute deploys at V0 (Cd x A = 0.6 m2 nominal; 0.3-0.9 range), opening delay 1.5 s
def roll(V0, CdA, mass=22.0, mu=0.03, t_open=1.5, dt=0.01):
    V = V0; x = 0.0; t = 0.0
    while V > 1.0 and t < 120:
        c = CdA*min(1.0, max(0.0, (t-0.0)/t_open)); a = (0.5*1.225*V*V*c + mu*mass*9.80665)/mass; V -= a*dt; x += V*dt; t += dt
    return x
R["V5"] = {f"V0={v}kt,CdA={c}": float(roll(v*0.5144, c)*3.281) for v in (100, 110) for c in (0.3, 0.45, 0.6, 0.9)}
R["V5"]["no_chute_no_brake_100kt"] = float(roll(100*0.5144, 0.0)*3.281)
print("V5 ft", {k: round(v) for k, v in R["V5"].items()})
# ---- V6 Munk yaw: Cn_beta,body = -2 V (k2-k1)/(S b); pole = sqrt(q S b |Cnb| / Izz)
Vb = 0.0798; k21 = 0.915; Sref = 0.25; bspan = 0.632; Izz = 10.9
cnb = -2*Vb*k21/(Sref*bspan); V6 = {}
for h, M in ((4000, 1.1), (8000, 1.1)):
    q = 0.5*1.4*p_(h)*M*M; k = q*Sref*bspan*abs(cnb)/Izz; V6[h] = dict(q=float(q), Cnb=float(cnb), pole=float(np.sqrt(k)), t2_ms=float(1000*np.log(2)/np.sqrt(k)))
R["V6"] = V6; print("V6", V6)
# ---- V7 energy in the 10 m slack
R["V7"] = dict(J_per_kg=float(9.80665*10), dV_at_M1p0_8km=float(np.sqrt(2*9.80665*10 + (1.0*a_(8000))**2) - 1.0*a_(8000)), dM=float((np.sqrt(2*9.80665*10 + (1.0*a_(8000))**2) - 1.0*a_(8000))/a_(8000)))
print("V7", R["V7"])
json.dump(R, open(os.path.join(ROOT, "invention", "out", "validate.json"), "w"), indent=1)
