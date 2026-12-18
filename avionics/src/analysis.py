"""Avionics, servo and power analysis for SSRC-1 Rev E. Run: python3 avionics/src/analysis.py  ->  avionics/out/avionics.json
All inputs from params/ssrc1_revE.json, analysis/revE_*.json and the cited datasheets (see SOURCES in build_report.py). ASSUMED items are flagged."""
import sys, json, numpy as np
sys.path.insert(0, "/home/user/repo/avionics/src")
from hinge import *
from scipy.optimize import brentq
G = 1.4; OUT = "/home/user/repo/avionics/out/avionics.json"

# ---------------- A. air data -----------------
def pt_over_ps(M):
    return (1+0.2*M*M)**3.5 if M <= 1 else ((G+1)*M*M/2)**(G/(G-1)) * ((2*G*M*M-(G-1))/(G+1))**(-1/(G-1))   # isentropic / Rayleigh pitot (NACA TR 1135 eq. 100)
def air_data(h, Ms=np.arange(0.3, 1.31, 0.05), dp_abs=200.0, static_frac=0.01):
    T, ps, rho, a, mu = isa(h); rows = []
    for M in Ms:
        pt = pt_over_ps(M)*ps; dr = (pt_over_ps(M+1e-4)-pt_over_ps(M-1e-4))/2e-4     # d(pt/ps)/dM
        # M from r = pt/ps : sigma_M^2 = ((1/ps) dpt)^2 + (pt/ps^2 dps)^2) / dr^2
        s_r = np.hypot(dp_abs/ps, pt/ps/ps*static_frac*ps)
        rows.append(dict(M=float(M), pt_kPa=float(pt/1e3), ratio=float(pt/ps), sigM=float(s_r/dr), sigM_pct=float(100*s_r/dr/M)))
    return rows
AIR = {h: air_data(h) for h in (0.0, 4000.0, 5000.0)}
pt_max = max(r["pt_kPa"] for r in air_data(0.0, np.array([1.2])))
for r in AIR[4000.0]:
    if abs(r["M"]-1.0) < 1e-6 or abs(r["M"]-1.05) < 1e-6: pass

# ---------------- B. actuators -----------------
SERVOS = [  # name, peak Nm, rated Nm, mass kg, V range, no-load deg/s, rated deg/s, I_rated A, I_peak A, I_stby A, source key
 dict(key="DA15N", name="Volz DA 15-N-12", peak=0.60, rated=0.25, kg=0.030, Vmin=10, Vmax=16, vnl=330, vr=240, Ir=0.35, Ipk=0.85, Is=0.05, src="Volz DA 15-N datasheet"),
 dict(key="SM20HD", name="ControMax ServoMax20HD", peak=24*0.0980665, rated=12*0.0980665, kg=0.156, Vmin=18, Vmax=32, vnl=372, vr=242, Ir=0.4, Ipk=0.8, Is=0.05, src="ControMax ServoMax20HD page"),
 dict(key="SM25AD", name="ControMax ServoMax25AD", peak=43*0.0980665, rated=30*0.0980665, kg=0.260, Vmin=18, Vmax=32, vnl=190, vr=170, Ir=0.6, Ipk=1.0, Is=0.05, src="ControMax ServoMax25AD page"),
 dict(key="BLS70", name="2 x 9imod BLS-HV70KG (fin thread, 3:1 horn)", peak=41.4, rated=20.7, kg=0.166, Vmin=10, Vmax=15, vnl=222, vr=200, Ir=0.9, Ipk=3.4, Is=0.1, src="PR #28 fin/structure.py; HobbyKing listing (unverified by avionics)"),
 dict(key="DA26", name="Volz DA 26-30-5024", peak=5.0, rated=2.7, kg=0.270, Vmin=12, Vmax=32, vnl=290, vr=200, Ir=0.8, Ipk=1.3, Is=0.04, src="Volz DA 26 datasheet"),
]
SF = 1.25    # peak-torque factor over predicted worst hinge moment (cp uncertainty already in T_hi)
Q_NOM = ("Dash M1.1 4 km", 1.10, 4000.0)
def pick(Treq):
    ok = [s for s in SERVOS if s["peak"] >= SF*Treq and s["Vmin"] >= 12 and s["key"] != "DA15N"]      # DA 15-N is a 12 V part: not on the 28 V bus
    return min(ok, key=lambda s: s["kg"]) if ok else None

# canard: choose pivot minimising worst torque over mission cases (excluding the q-limit case, handled by scheduling)
mission = [c for c in CASES if c[0] != "Stretch M1.2 SL (q limit)" and c[0] != "Low dash M1.1 SL"]
pivs = np.linspace(0.25, 0.50, 26)
worst = [max(canard_torque(M, h, DEFL_CAN[n], p)["T_hi"] for n, M, h in mission) for p in pivs]
piv_opt = float(pivs[int(np.argmin(worst))])
can_rows = [dict(case=n, M=M, h=h, q=q_of(M, h), defl=DEFL_CAN[n], **{k: float(v) for k, v in canard_torque(M, h, DEFL_CAN[n], piv_opt).items() if k in ("cna", "T_nom", "T_hi")}) for n, M, h in CASES]
T_can = max(r["T_hi"] for r in can_rows if r["case"] in [c[0] for c in mission])
# elevon and rudder: design deflection at nominal dash q, plain flap (arm 0.5 c) and balanced (arm 0.30 c)
DES = dict(elevon=1.5, rudder=0.8)
surf = {}
for kind in ("elevon", "rudder"):
    for arm in (0.5, 0.3):
        t = flap_torque(kind, Q_NOM[1], Q_NOM[2], DES[kind], arm)["T"]
        surf[f"{kind}_{arm}"] = dict(kind=kind, arm=arm, defl=DES[kind], T=float(t), servo=(pick(t) or {}).get("key"))
can_servo = pick(T_can)
# authority vs q: deflection a given servo can hold (peak/SF)
def authority(servo, kind, arm):
    out = []
    for n, M, h in CASES:
        if kind == "canard":
            per = canard_torque(M, h, 1.0, piv_opt)["T_hi"]
        else:
            per = flap_torque(kind, M, h, 1.0, arm)["T"]
        out.append(dict(case=n, q=q_of(M, h), per_deg=float(per), dmax=float(servo["peak"]/SF/per)))
    return out
SV = {s["key"]: s for s in SERVOS}
roll_need = 0.45     # deg for 180 deg/s at M1.1 3 km (analysis/revE_results.json roll)
import panels as PNL
def panel_auth(servo, share):
    return [dict(case=n, q=q_of(M, h), per_deg=float(PNL.per_deg["worst"]*share*q_of(M, h)/PNL.Q), dmax=float(servo["peak"]/SF/(PNL.per_deg["worst"]*share*q_of(M, h)/PNL.Q))) for n, M, h in CASES]
SV["DA15N"]["kg"] = 0.030
ACT = [   # actuator list adopted (Rev E.5: rudder dropped; 4 elevon panels, one servo each)
 dict(surface="Canard (all-moving, 1 piece)", servo=can_servo["key"], n=1, T=T_can, defl=3.0, auth=authority(can_servo, "canard", None)),
 dict(surface="Elevon inboard L", servo="DA26", n=1, T=PNL.per_deg["worst"]*PNL.sh_in*3.0, defl=3.0, auth=panel_auth(SV["DA26"], PNL.sh_in)),
 dict(surface="Elevon inboard R", servo="DA26", n=1, T=PNL.per_deg["worst"]*PNL.sh_in*3.0, defl=3.0, auth=panel_auth(SV["DA26"], PNL.sh_in)),
 dict(surface="Elevon outboard L", servo="DA15N", n=1, T=PNL.per_deg["worst"]*PNL.sh_out*3.0, defl=3.0, auth=panel_auth(SV["DA15N"], PNL.sh_out)),
 dict(surface="Elevon outboard R", servo="DA15N", n=1, T=PNL.per_deg["worst"]*PNL.sh_out*3.0, defl=3.0, auth=panel_auth(SV["DA15N"], PNL.sh_out)),
]
act_kg = sum(SV[a["servo"]]["kg"] for a in ACT)
# CNa sensitivity of canard torque and frequency/rate requirement at 24 Hz
rate_need = {amp: float(2*np.pi*24*amp) for amp in (0.5, 1.0, 2.0)}
rate_ok = {k: {amp: float(s["vr"]/(2*np.pi*24)) for amp in (1,)}[1] for k, s in SV.items()}   # max sine amplitude (deg) at 24 Hz at rated speed

# ---------------- C. latency -----------------
LAT = [("Gyro anti-alias + notch filter group delay", 2.0, "ASSUMED, 1-2 ms IMU low-pass at 250 Hz cutoff"), ("Main loop sample-to-output (400 Hz loop, worst case 1 cycle)", 2.5, "ArduPlane 400 Hz loop rate, ASSUMED"),
       ("PWM output frame (333 Hz max servo rate)", 3.0, "digital-servo PWM frame; CAN/RS-485 command would cut this to <1 ms"), ("Wire/driver", 0.2, "ASSUMED")]
lat_total = sum(x[1] for x in LAT)

# ---------------- D. power -----------------
# electrical load model: servo current = I_stby + (I_rated - I_stby)*T/T_rated (linear DC-motor approx, T<= rated), at 28 V nominal bus
def servo_I(s, T): 
    T = min(T, s["peak"]); return s["Is"] + (s["Ir"]-s["Is"])*min(T, s["rated"])/s["rated"] + (s["Ipk"]-s["Ir"])*max(T-s["rated"], 0)/(s["peak"]-s["rated"])
V_BUS = 7*3.6
LOADS = [  # name, W avg flight, W peak, note
 ("Cube Orange+ + carrier", 3.0, 5.0, "PX4 doc: 5 V up to 2.5 A rated input; ~3 W typical ASSUMED"),
 ("GNSS x2 (F9P helical)", 2*0.25*5, 2*0.25*5, "Holybro: 250 mA at 5 V each"),
 ("Air-data nodes x2", 2*0.6, 2*0.6, "ASSUMED 0.6 W each"),
 ("ELRS 900 MHz RX x2 + 2.4 GHz RX", 3*0.5, 3*0.8, "ASSUMED receivers; 500 mW TX is on the ground"),
 ("Telemetry downlink (ELRS backpack / MAVLink)", 1.5, 2.5, "ASSUMED"),
 ("FTS board + valve driver", 0.3, 3.0, "ASSUMED; valve pulse"),
 ("Fuel-valve / chute release servo (holding)", 0.5, 4.0, "ASSUMED"),
]
servo_avg_frac = 0.20     # average torque as fraction of design worst-case during flight (trim + SAS), ASSUMED
srv = []
for a in ACT:
    s = SV[a["servo"]]; Iavg = servo_I(s, servo_avg_frac*a["T"]); Ipk = servo_I(s, a["T"]*SF)
    srv.append(dict(name=a["surface"], servo=s["name"], Iavg=Iavg, Ipk=Ipk, Wavg=Iavg*(12 if s['key']=='DA15N' else 28), Wpk=Ipk*(12 if s['key']=='DA15N' else 28)))
P_avg = sum(l[1] for l in LOADS) + sum(x["Wavg"] for x in srv)/0.9*0.0 + sum(x["Wavg"] for x in srv)
P_pk = sum(l[2] for l in LOADS) + sum(x["Wpk"] for x in srv)
eff = 0.90                                                    # 5 V DC-DC efficiency applied to logic loads
P_logic = sum(l[1] for l in LOADS)/eff; P_srv = sum(x["Wavg"] for x in srv)
P_tot_avg = P_logic + P_srv; P_tot_pk = sum(l[2] for l in LOADS)/eff + sum(x["Wpk"] for x in srv)
T_ground = 30.0/60; T_flight = 20.0/60                       # h: pre-flight checks + engine start + taxi/launch (30 min), flight 20 min (ASSUMED)
P_ground = P_logic + sum(servo_I(SV[a["servo"]], 0.0)*(12 if a['servo']=='DA15N' else 28) for a in ACT)      # servos at standby
E_need = P_ground*T_ground + P_tot_avg*T_flight
RES = 2.0
CELLS = dict(P28A=dict(Wh=10.3, kg=0.046, Imax=35.0, Rdc=0.020, price=7.99), P42A=dict(Wh=15.5, kg=0.070, Imax=45.0, Rdc=0.016, price=None))
pack = dict(S=7, P=1, cell="P28A"); c = CELLS["P28A"]
pack_Wh = pack["S"]*pack["P"]*c["Wh"]; pack_kg_cells = pack["S"]*pack["P"]*c["kg"]; pack_kg = pack_kg_cells*1.10 + 0.012      # +10 % tabs/wrap/BMS lead ASSUMED
sag = pack["S"]*c["Rdc"]*(P_tot_pk/V_BUS)
# mode: each pack alone must carry the full mission (A/B diode-OR via ideal diodes)
E_use_pct = 100*E_need/pack_Wh
# smaller option: no 7S choice because DA 26 / ServoMax need >=18 V (Vmin) so 6S min = 3.0*6=18 V OK only above cutoff 3.0 V/cell
# ---------------- E. link -----------------
def fspl(d_km, f_MHz): return 32.44+20*np.log10(d_km)+20*np.log10(f_MHz)
REF = dict(d_km=50.1, f=915.0, P_mW=500, rate=25)           # ExpressLRS leaderboard, 900 MHz, 25 Hz packet rate, 500 mW (wing, no failsafe at max range)
dopp = {f: float(357.0/299792458*f*1e6) for f in (915.0, 2400.0)}
links = []
for lab, d in (("Boom track + turn (3 km slant)", 3.0), ("Overhead at 5 km AGL, 10 km ground range", np.hypot(10, 5)), ("Climb-out / return at 20 km slant", 20.0), ("Worst case 30 km slant", 30.0)):
    links.append(dict(case=lab, d_km=float(d), fspl_dB=float(fspl(d, 915)), margin_vs_record_dB=float(fspl(REF["d_km"], 915)-fspl(d, 915))))
# horizon: radio horizon with aircraft at 5 km, ground antenna 2 m
horizon_km = 3.57*(np.sqrt(5000)+np.sqrt(2.0))
# ---------------- F. mass/cost -----------------
BOM = [ # id, system, item, qty, kg each, price each USD, mass basis, price basis, source
 ("FC", "Flight computer", "CubePilot Cube Orange+ with standard carrier", 1, 0.080, 450, "ASSUMED (module not listed)", "ASSUMED", "PX4 Cube Orange+ doc"),
 ("GNSS", "Navigation", "Holybro DroneCAN H-RTK F9P Helical (u-blox ZED-F9P)", 2, 0.058, 357, "Holybro spec: Helical 58 g", "ReadyMadeRC $356.72 (21.4 g net listed for UART variant)", "Holybro docs; ReadyMadeRC"),
 ("ADN", "Air data", "Air-data node: STM32 + 2x TE MS5803-14BA, DroneCAN", 2, 0.012, 120, "ASSUMED", "ASSUMED (custom board)", "TE MS5803-14BA"),
 ("IMUX", "Air data", "Independent MEMS gyro/accel on each air-data node (CAN rate feed for the gyro monitor; not the primary IMU)", 2, 0.003, 25, "ASSUMED", "ASSUMED", "SAS thread E.4"),
 ("PROBE", "Air data", "Pitot-static probe, machined stainless, 2 off (own CFD calibration)", 2, 0.025, 150, "ASSUMED", "ASSUMED", "NACA TR 1135; ArduPilot pitot guidance"),
 ("RX9", "RC link", "ExpressLRS 900 MHz receiver (diversity pair)", 2, 0.005, 40, "ASSUMED", "ASSUMED", "ExpressLRS long-range page"),
 ("RX24", "RC link", "ExpressLRS 2.4 GHz receiver (backup link)", 1, 0.003, 25, "ASSUMED", "ASSUMED", "ExpressLRS long-range page"),
 ("ANT", "RC link", "Antennas (2x 900 MHz dipole, 1x 2.4 GHz) in dielectric fin cap / belly", 3, 0.008, 15, "ASSUMED", "ASSUMED", ""),
 ("FTS", "Safety", "Independent flight-termination board (watchdog, valve driver, chute fire)", 1, 0.025, 200, "ASSUMED", "ASSUMED", "ArduPilot AFS doc; AMA 520-A"),
 ("DCDC", "Power", "28 V to 5.3 V DC-DC converter (A and B side)", 2, 0.020, 60, "ASSUMED", "ASSUMED", "PX4 Cube Orange+ doc"),
 ("PDB", "Power", "Power distribution board: ideal-diode A/B OR, fuses, V/I sensors", 1, 0.035, 150, "ASSUMED", "ASSUMED", ""),
 ("BATT", "Power", "Pack A/B: 7S1P Molicel INR18650-P28A (322 g cells + wrap/BMS)", 2, round(pack_kg, 3), round(7*7.99*1.5+60, 0), "46 g/cell (Molicel datasheet) x7 x1.10", "$7.99/cell (18650BatteryStore) x1.5 + BMS ASSUMED", "Molicel P28A datasheet; 18650BatteryStore"),
 ("SRV-C", "Actuation", SV[ACT[0]["servo"]]["name"]+" (canard)", 1, SV[ACT[0]["servo"]]["kg"], 1800, "datasheet", "ASSUMED (quote)", SV[ACT[0]["servo"]]["src"]),
 ("SRV-EI", "Actuation", "Volz DA 26-30-5024 (inboard elevon panels)", 2, 0.270, 1800, "datasheet", "ASSUMED (quote)", "Volz DA 26 datasheet"),
 ("SRV-EO", "Actuation", "Volz DA 15-N-12 (outboard elevon panels, 12 V)", 2, 0.030, 600, "datasheet 30 g +/-10 %", "ASSUMED (quote)", "Volz DA 15-N datasheet"),
 ("BAL", "Actuation", "Lead mass balance for aero-balanced elevons (44 g per panel, aeroelastic thread PR #24 section 3.6)", 2, 0.044, 10, "PR #24 REPORT.md 3.6", "ASSUMED", "PR #24"),
 ("DC12", "Power", "28 V to 12 V DC-DC for the two outboard DA 15-N-12 servos (rail 10-16 V, about 2 A burst)", 1, 0.015, 30, "ASSUMED", "ASSUMED", "Volz DA 15-N datasheet"),
 ("ANG", "Actuation", "Canard shaft angle sensor (non-contact magnetic encoder) for surface-angle feedback", 1, 0.005, 40, "ASSUMED", "ASSUMED", "SAS thread suggestion"),
 ("LNK", "Actuation", "Horns, pushrods, hinges, canard shaft bearings (elevon hardware already 0.15 kg)", 1, 0.100, 120, "ASSUMED", "ASSUMED", ""),
 ("WIRE", "Power", "Avionics harness: DroneCAN, PWM/RS-485, 18 AWG power (inside 'fasteners, paint, wiring')", 1, 0.0, 0, "carried in 0.35 kg wiring line", "", ""),
]
mass_av = sum(q*kg for (i, s, it, q, kg, *_r) in BOM if s in ("Flight computer", "Navigation", "Air data", "RC link", "Safety", "Power"))
mass_act = sum(q*kg for (i, s, it, q, kg, *_r) in BOM if s == "Actuation")
cost = sum(q*pr for (i, s, it, q, kg, pr, *_r) in BOM)
ALLOC = dict(avionics=1.10, servos=0.40, elevon_hw=0.15, canard_servo=0.46-0.035*P["mass_model"]["htail_kg_m2_planform"], margin=0.30194)
alloc_total = ALLOC["avionics"]+ALLOC["servos"]+ALLOC["elevon_hw"]+ALLOC["canard_servo"]
delta = mass_av+mass_act-alloc_total
res = dict(canard=dict(mac=float(CAN["mac"]), pivot_opt=piv_opt, T_worst_mission=float(T_can), rows=can_rows, servo=can_servo["key"], pivot_scan=[dict(p=float(p), T=float(w)) for p, w in zip(pivs, worst)]),
           flap={k: v for k, v in surf.items()}, flap_geom=dict(elevon={k: float(v) for k, v in flap_geom("elevon").items() if k != "name"}, rudder={k: float(v) for k, v in flap_geom("rudder").items() if k != "name"}),
           actuators=ACT, actuator_kg=float(act_kg), rate_need=rate_need, rate_ok_amp24=rate_ok, roll_need_deg=roll_need, SF=SF,
           air=AIR, pt_max_kPa=float(pt_max), latency=LAT, latency_total=lat_total,
           power=dict(servo=srv, loads=LOADS, P_avg=float(P_tot_avg), P_pk=float(P_tot_pk), P_ground=float(P_ground), E_need=float(E_need), pack_Wh=float(pack_Wh), pack_kg=float(pack_kg), pack_cells_kg=float(pack_kg_cells),
                      E_pct=float(E_use_pct), sag_V=float(sag), V_bus=V_BUS, T_ground_h=T_ground, T_flight_h=T_flight, reserve=RES, I_pk_A=float(P_tot_pk/V_BUS)),
           link=dict(ref=REF, rows=links, doppler=dopp, horizon_km=float(horizon_km)), bom=BOM, mass=dict(avionics=float(mass_av), actuation=float(mass_act), alloc=ALLOC, alloc_total=float(alloc_total), delta=float(delta)), cost_usd=float(cost))
json.dump(res, open(OUT, "w"), indent=1, default=float)
if __name__ == "__main__":
    print("pivot", piv_opt, "T_can", T_can, "servo", can_servo["key"])
    print(json.dumps(surf, indent=0)); print("act kg", act_kg, [a["servo"] for a in ACT])
    print("P avg %.1f pk %.1f ground %.1f E_need %.1f Wh pack %.1f Wh (%.0f%%) sag %.2f V Ipk %.1f A" % (P_tot_avg, P_tot_pk, P_ground, E_need, pack_Wh, E_use_pct, sag, P_tot_pk/V_BUS))
    print("mass av %.3f act %.3f alloc %.3f delta %.3f  cost %.0f" % (mass_av, mass_act, alloc_total, delta, cost), "lat", lat_total)
    for r in AIR[4000.0]:
        if r["M"] in (0.3,) or abs(r["M"]-1.0)<1e-6 or abs(r["M"]-1.05)<1e-6 or abs(r["M"]-1.1)<1e-6 or abs(r["M"]-1.2)<1e-6: print(r)
    print("pt max kPa", pt_max, "dopp", dopp, "horizon", horizon_km); print([ (l["case"], round(l["margin_vs_record_dB"],1)) for l in links])
    for a in ACT: print(a["surface"], a["servo"], round(a["T"],2), [round(x["dmax"],1) for x in a["auth"]])
