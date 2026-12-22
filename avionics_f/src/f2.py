"""Rev F.2 re-check: canard torque, power/energy, harness, mass rows, savings list. python3 avionics_f/src/f2.py -> out/f2.json
Rev F.2 baseline: branch claude/project-thread-ayqwgu b0fae18, params/ssrc1_revF2.json, fuselage 2.5 m, bill 27.52 kg (3.29 kg over after growth)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from model import *
import levers as LV
R = LV.RES_JSON
# ---------------- canard 0.068 m2 (structlight/CANARD_F2.md scaling, CFD x1.3, CP +/-0.07 MAC) ----------------
CAN = {"mission": 2.78, "limit6": 5.47, "flutter10": 7.75}                  # N m, both panels
PER_DEG = 5.47/6.0                                                          # N m per deg at the M1.1 structural corner (0.91)
low_q = 3.4                                                                   # N m total at 20 deg, 2.3 kPa (CANARD_F2.md)
def hold_deg(peak_total): return peak_total/SF/PER_DEG
options = []
for name, kg, pk in (("1 x Volz DA 26 (shaft, as F.2 text)", 0.270, 5.0), ("1 x HV70 at 12 V (shaft)", 0.083, 65*0.0980665), ("2 x HV70 at 12 V, one per panel", 0.166, 2*65*0.0980665), ("2 x HV70 at 14 V (3S full, no bus drop)", 0.166, 2*70*0.0980665), ("2 x Volz DA 26, one per panel", 0.540, 10.0)):
    options.append(dict(option=name, kg=kg, peak_Nm=pk, hold_deg_50kPa=hold_deg(pk), covers_6deg=pk >= SF*CAN["limit6"], covers_10deg=pk >= SF*CAN["flutter10"], low_q_ok=pk >= SF*low_q))
# ---------------- energy budget F.2 ----------------
# average torques: canard 20 % of mission-limit torque split over two panel servos; inboard elevons as before
avg = [("HV70", 0.2*CAN["mission"]/2), ("HV70", 0.2*CAN["mission"]/2), ("HV70", 0.2*LV.ELEV_IN_T), ("HV70", 0.2*LV.ELEV_IN_T)]
Ws, Wsp = power(avg, 11.0)
W_out = LV.EN["servo_da15_W"]; W_logic = LV.EN["logic_W"]
W_chute = 0.2     # DA 15-N standby, door actuates once (3 s, 0.85 A) ASSUMED
P_avg = Ws+W_out+W_logic+W_chute
T_h = 25/60; E_av = P_avg*T_h; E_need_av = E_av*LV.RES
# retract + brake loads: at 8 V rail via buck; 3 units, 6 s each way, ER-200 current NOT published (ASSUMED 4 A each at 8 V)
E_gear = 3*4.0*8.0*6/3600*2      # Wh per cycle pair (up and down)
# engine ECU + pump: JetCat P1000-PRO supply 10-35 V (data sheet V1.2); current NOT published; ASSUMED 3.5 A at 14.8 V avg + starter 25 A x 20 s (ASSUMED)
P_eng = 3.5*14.8; E_eng_flight = P_eng*T_h; E_start = 25*14.8*20/3600
packs = {"3S1P P42A": dict(kg=3*0.070*1.1+0.012, Wh_use=3*4.0*0.9*3.6, Vmin_load=10.2), "4S1P P42A": dict(kg=4*0.070*1.1+0.012, Wh_use=4*4.0*0.9*3.6, Vmin_load=13.6), "3S1P P28A": dict(kg=3*0.046*1.1+0.012, Wh_use=3*2.8*0.9*3.6, Vmin_load=10.2)}
eng_opts = [
 dict(id="E2", name="Shared bus (F.2 bill): engine ECU and starter on the two avionics 3S1P packs", mass=2*packs["3S1P P42A"]["kg"]+0.200, bill_rows="Y06 0.504 + Y90 0.200 = 0.704 (P02 deleted)", need_Wh=E_need_av+1.5*E_eng_flight+E_start+E_gear, usable_Wh=packs["3S1P P42A"]["Wh_use"], risk="HIGH: 3S sags below the 10 V JetCat floor under starter load; ECU current unpublished; single pack must carry engine plus avionics"),
 dict(id="D", name="Dedicated engine pack 4S1P P42A (replaces P02 4S LiPo 0.45 kg); avionics keep 2 x 3S1P", mass=2*packs["3S1P P42A"]["kg"]+packs["4S1P P42A"]["kg"], bill_rows="Y06 0.486 + engine pack 0.320 = 0.806", need_Wh=E_need_av, usable_Wh=packs["3S1P P42A"]["Wh_use"], risk="LOW: engine on 14.8 V, 45 A cells, starter margin; +0.102 kg over the F.2 bill rows, -0.130 vs P02"),
 dict(id="D2", name="D with backup pack B shrunk to 3S1P P28A (flight-critical return only)", mass=packs["3S1P P42A"]["kg"]+packs["3S1P P28A"]["kg"]+packs["4S1P P42A"]["kg"], bill_rows="0.243 + 0.164 + 0.320 = 0.727", need_Wh=E_need_av, usable_Wh=packs["3S1P P42A"]["Wh_use"], risk="MEDIUM: pack B alone carries servos, FC, air data, RX, FTS for 15 min (about 17 Wh at 1.5x) with FPV and telemetry shed"),
]
# ---------------- harness F.2 (2.5 m fuselage: along-fuselage runs scale 2.5/2.8) ----------------
s = 2.5/2.8
H_rows = []; tot = 0.0
for r in LV.HR:
    L = r["length_m"]*(s if r["length_m"] >= 1.0 else 1.0)
    m = r["kg"]*(L/r["length_m"])
    H_rows.append(dict(id=r["id"], frm=r["frm"], to=r["to"], length_m=L, kg=m)); tot += m
# new F.2 runs (gear and chute wiring is carried in bill row G11 0.074; shown for completeness)
NEW = [("H30", "Retract controller 8 V buck", "ER-200 controller box", 0.20, [(18, 2)]), ("H31", "Controller", "3 x ER-200 motors + 3 limit leads (nose 0.30 m, mains 1.72 m)", 3.2, [(22, 2), (26, 2)]), ("H32", "FC AUX", "Controller 3-ch + brake PWM", 0.60, [(26, 4)]), ("H33", "PDB", "Chute door servo (DA 15-N, tail x 2.3 m)", 1.90, [(22, 2), (26, 1)])]
gear_chute_kg = 0.0
for i, a, b, L, cs in NEW:
    m = L*sum(n*LV.g_per_m(awg) for awg, n in cs)*1.2/1000; gear_chute_kg += m
H_total = tot+LV.H_COAX*s+LV.H_CONN+LV.H_SLEEVE
# ---------------- mass rows: F.2 bill vs this thread ----------------
ROWS = [  # row, F.2 bill kg, recommended kg, note
 ("Y01a/Y02a/Y04 servos (3 rows)", 0.333, 0.332, "4 x HV70 (canard split) = 0.332; single DA 26 canard would be +0.27-0.083*2 more"),
 ("Y01b/Y02b outboard DA 15-N", 0.060, 0.060, "unchanged"),
 ("Chute door servo (new in F.2)", 0.0, 0.030, "DA 15-N-12; check overlap with Y21 hardware 0.094 (if Y21 includes a servo, net 0)"),
 ("Y05 hardware", 0.040, 0.040, "ok"),
 ("Y10 flight computer", 0.080, 0.060, "Cube Orange+ on Mini carrier (unverified, weigh)"),
 ("Y12 GNSS pair", 0.015, 0.015, "2 x SAM-M10Q"),
 ("Y13..Y17 air data, probes, RX, antennas, FTS", 0.136, 0.136, "unchanged"),
 ("Y18 BECs", 0.004, 0.024, "2 x Pololu D24V22F5 about 0.012 each (weigh); bill value 0.004 is too low"),
 ("Y19 PDB", 0.035, 0.045, "ideal diodes, fuses, sense, 2 BECs mounts"),
 ("Y06 avionics packs", 0.504, 0.486, "2 x 3S1P P42A 0.243 each (bill 0.504)"),
 ("Y90 engine ECU pack upsizing", 0.200, 0.320, "option D: dedicated 4S1P P42A 0.320 (replaces Y90 0.200); option E2 keeps 0.200 at HIGH risk"),
 ("Y23 canard encoder(s)", 0.005, 0.008, "one AS5600 board per panel"),
 ("Y24 CAN gyros", 0.006, 0.006, ""),
 ("Y07 elevon lead", 0.088, 0.088, "pending DLM rerun, up to -0.088"),
 ("Y92 harness", 0.340, round(H_total-0.02, 3), "bottom-up %.3f kg for avionics (gear and chute wiring in G11)" % H_total),
 ("FPV (not in F.2 bill)", 0.0, 0.060, "DJI O4 Air Unit Pro + antennas + dorsal fairing + mounts"),
 ("Y94 pod rim", 0.120, 0.120, "structure thread"),
]
bill = sum(r[1] for r in ROWS); mine = sum(r[2] for r in ROWS)
SAV = [  # id, description, kg, risk, status
 ("A1", "Elevon lead removed by shifting the hinge about 13 mm aft (needs DLM rerun on F.2 geometry, GVT F4)", -0.088, "M", "wing + aeroelastics threads"),
 ("A2", "Backup pack B shrunk to 3S1P Molicel P28A (flight-critical return only, 15 min)", -(packs["3S1P P42A"]["kg"]-packs["3S1P P28A"]["kg"]), "M", "avionics, BT-06/BT-07"),
 ("A3", "Servo trunk 18 AWG to 20 AWG per side (peak 5 A per HV70 for 1 s)", -0.012, "L", "avionics"),
 ("A4", "Delete the two outboard elevon servos and horns: inboard-only elevon with 4.4 deg authority (needs roll check)", -0.060-0.020, "H", "wing + SAS threads"),
 ("A5", "Flight computer Matek H743-WING class (about 0.03 kg) instead of Cube (triple IMU lost; SAS redundancy argument fails)", -0.050, "H", "SAS thread"),
 ("A6", "Single ELRS 900 receiver + 2.4 GHz (drop one 900 MHz diversity RX)", -0.0045, "M", "avionics"),
 ("A7", "Engine battery: option D instead of E2 costs +0.102; if the BT-11 start-sag test passes keep E2", 0.0, "-", "propulsion + avionics"),
 ("A8", "Delete FPV entirely (video only needed for Boom track view): saves 0.060 kg and 3.6 Wh; packs could return to 18650 35E (-0.132 kg more)", -0.060-0.132, "M", "Benny decision (FPV is a requirement)"),
 ("A9", "Pod fairing and dorsal fairing as one moulding with hatch lid: shared fasteners", -0.010, "L", "structure"),
]
json.dump(dict(canard=CAN, options=options, E_av=E_av, E_need_av=E_need_av, P_avg=P_avg, E_gear=E_gear, P_eng=P_eng, E_eng_flight=E_eng_flight, E_start=E_start, packs=packs, eng_opts=eng_opts, harness_total=H_total, gear_chute_wiring_kg=gear_chute_kg,
                H_rows=H_rows, ROWS=ROWS, bill=bill, mine=mine, SAV=SAV), open(os.path.join(OUT, "f2.json"), "w"), indent=1)
if __name__ == "__main__":
    for o in options: print(o["option"], round(o["peak_Nm"], 1), round(o["hold_deg_50kPa"], 1), o["covers_6deg"], o["covers_10deg"], o["low_q_ok"])
    print("P_avg %.1f E_av %.1f need %.1f ; gear %.1f Wh ; eng %.1f W / %.1f Wh flight, start %.1f Wh" % (P_avg, E_av, E_need_av, E_gear, P_eng, E_eng_flight, E_start))
    for e in eng_opts: print(e["id"], round(e["mass"], 3), round(e["need_Wh"], 1), round(e["usable_Wh"], 1))
    print("harness F2 %.3f, gear/chute wiring %.3f" % (H_total, gear_chute_kg)); print("bill rows %.3f mine %.3f delta %.3f" % (bill, mine, mine-bill))
    for x in SAV: print(x[0], round(x[2], 3), x[3])
