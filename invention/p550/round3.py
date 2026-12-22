"""Round 3 joint: G.0 + analysed levers + analytic fuel levers - gear/chute growth - body swell, then + conditional module/servo/fin-skin levers.  Run: SSRC_REV=F2 PROP82=/tmp/p82 python3 invention/p550/round3.py"""
import os, sys, json
src = open("/home/user/ssrc/invention/p550/closeout.py").read().split("LEV = {")[0]
exec(src)
base_kd = 0.915
cases = {"swell 0 %": base_kd*0.979*0.9895, "swell +0.8 % (15 mm radius)": base_kd*0.979*0.9895*1.0076, "swell +1.7 % (30 mm radius)": base_kd*0.979*0.9895*1.0172}
R = {k: {h: dash(h, kdrag=v) for h in (7000, 8000)} for k, v in cases.items()}; print(R)
fuel_booked = 0.10 + 0.06 + 0.12 + 0.30 + 0.30      # ground ops, dash 8 s, reserve 30 s, energy-height climb (derated from 0.42), 8 km instead of 9 km
S = {"G.0 as frozen": 0.0,
     "+ analysed levers (down fins, hatches) + analytic fuel levers - gear/chute +0.5 - swell skin 0.1": 0.27 + fuel_booked - 0.5 - 0.1,
     "+ conditional: lighter reheat module -1.34, servos -0.2, fin skin -0.05": 0.27 + fuel_booked - 0.5 - 0.1 + 1.34 + 0.25,
     "+ conditional + idle-flow credit 0.15": 0.27 + fuel_booked - 0.5 - 0.1 + 1.34 + 0.25 + 0.15,
     "same, but module stays 3.7 kg (burner efficiency fails)": 0.27 + fuel_booked - 0.5 - 0.1 + 0.25 + 0.15}
dash_g0 = 0.77; dash_new = R["swell +0.8 % (15 mm radius)"][8000]; dash_new17 = R["swell +1.7 % (30 mm radius)"][8000]
out = dict(dash=R, rows=[])
for k, s in S.items():
    Pm = P_mass(s); d = dash_g0 if k.startswith("G.0") else dash_new
    out["rows"].append(dict(case=k, shift=s, P50=25.77-s, Pmass=Pm, dash=d, joint=Pm*d, joint_swell30=Pm*(dash_g0 if k.startswith("G.0") else dash_new17)))
    print(f"{k[:90]:90s} P50 {25.77-s:.2f} Pm {Pm:.2f} dash {d:.2f} joint {Pm*d:.2f} (30 mm swell {Pm*(dash_new17):.2f})")
json.dump(out, open(os.path.join(OUT, "round3.json"), "w"), indent=1)
