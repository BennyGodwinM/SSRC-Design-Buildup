"""Rev G.2 firm avionics set: servo torque at the 28 kPa cap, harness on the 2.57 m body, pack sizing, savings ledger. python3 avionics_f/src/g2set.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import levers as LV
LV.AWG[12] = (3.31, 0.085); LV.AWG[16] = LV.AWG[16]
g = LV.g_per_m
# ---- 1. hinge moments scaled to the 28 kPa cap (E.6/F.2 numbers are at about 50 kPa) ----
S = 28.0/50.0; SF = 1.25
ELEV_IN = 3.55*SF*S*(0.20/0.25); ELEV_OUT = 0.65*SF*S*(0.20/0.25)
CAN = {"mission": 2.78*S*SF, "6deg": 5.47*S*SF, "10deg_flutter": 7.75*S*SF, "20deg_lowq": 3.4*SF}   # total shaft torque incl. SF, both panels
X10 = 1.13   # N m at 8.4 V (10.5 kgf cm at 7.4 V = 1.03), KST X10 Pro datasheet
LEVER = {"elev_in": 3.0, "elev_out": 1.5, "canard": 2.8}
cap = {"elev_in_per_servo": X10*LEVER["elev_in"], "elev_out_per_servo": X10*LEVER["elev_out"], "canard_per_panel": X10*LEVER["canard"]}
need = {"elev_in": ELEV_IN, "elev_out": ELEV_OUT, "canard_per_panel_10deg": CAN["10deg_flutter"]/2, "canard_per_panel_lowq20": CAN["20deg_lowq"]/2}
# ---- 2. harness on the G.2 layout (boards x 0.35, cells x 0.20-1.0, elevon servos x 2.15 y 0.14, engine controller x 1.55, chute pack x 1.15, FPV x 1.10) ----
R = [
 ("H01", "Pack A/B to PDB", 0.30, [(16, 4)]), ("H02", "Servo trunk L, 8 V", 1.95, [(20, 2)]), ("H03", "Servo trunk R, 8 V", 1.95, [(20, 2)]),
 ("H04", "Inboard elevon L X10", 0.30, [(22, 2), (26, 1)]), ("H05", "Inboard elevon R X10", 0.30, [(22, 2), (26, 1)]),
 ("H06", "Outboard elevon L X10", 0.30, [(22, 2), (26, 2)]), ("H07", "Outboard elevon R X10", 0.30, [(22, 2), (26, 2)]),
 ("H08", "FC PWM to wing roots", 2.05, [(26, 4)]), ("H09", "Canard X10 x2 (power+PWM)", 0.45, [(22, 4), (26, 2)]), ("H10", "Canard angle sensors", 0.45, [(26, 4)]),
 ("H11", "CAN air-data nodes + gyros", 0.60, [(24, 4)]), ("H12", "GNSS A and B", 0.35, [(26, 8)]), ("H13", "ELRS RX x3", 0.40, [(26, 9)]), ("H14", "Telemetry radio", 0.30, [(26, 4)]),
 ("H15", "FC to engine controller (throttle, arm, kill, serial)", 1.25, [(24, 4)]), ("H16", "PDB to FTS", 0.20, [(22, 2), (26, 2)]), ("H17", "FTS to fuel shut-off valve", 0.90, [(22, 2)]),
 ("H18", "FTS to chute release (dorsal x 1.15)", 0.85, [(20, 4)]), ("H19", "Buzzer/LED/backup RX", 0.40, [(26, 4)]), ("H20", "BECs", 0.25, [(22, 4)]),
 ("H22", "FPV power", 0.75, [(22, 2)]), ("H23", "FPV UART", 0.75, [(26, 3)]), ("H21", "Ground umbilical (avionics + engine-start power)", 0.60, [(18, 2), (14 if False else 16, 2), (24, 2)]),
 ("H30", "Engine pack to controller (12 AWG: one starter relight)", 0.70, [(12, 2)]),
]
def kg(L, cs): return L*sum(n*g(a) for a, n in cs)*1.20/1000
Hw = sum(kg(L, cs) for _, _, L, cs in R)
H_conn_etc = LV.H_COAX + LV.H_CONN + LV.H_SLEEVE
H_total = Hw + H_conn_etc
H_lower = H_total - (kg(0.70, [(12, 2)]) - kg(0.70, [(16, 2)]))        # 16 AWG feed if the relight needs no starter current
# ---- 3. power with X10 (idle ASSUMED 0.03 A at 8 V; avg servo 3 W incl. activity) ----
P_hv70_servo = 19.2; P_x10 = 3.0; buck_loss = 0.10
P_avg_f2 = 59.6; P_avg = P_avg_f2 - P_hv70_servo + P_x10*(1+buck_loss)
E_need = P_avg*25/60*1.5 + 0.3
P28_Wh = 3*2.8*3.6*0.86; P42_Wh = 3*4.0*3.6*0.86
ENG_WH = 17.8 + 0.75 + 0.3 + 0.2 + 2.06            # ground-power start, one relight
ENG4 = 4*2.8*3.6*0.86; ENG3 = 3*2.8*3.6*0.86
# ---- 4. ledger (kg, negative saves) against the G.0 recommended set (HV70 x4 + DA 15-N x3, 2 x P42A packs, Cube, P28A 4S engine pack, controller as G0_AVIONICS.md) ----
L = [
 ("S1", "Elevon (2 in, 2 out) and chute-door servos to KST X10 with 3:1 / 1.5:1 levers (7 -> 5 X10 here: 2 in + 2 out + 1 door)", 2*0.083+3*0.030, 5*0.025+5*0.005, "BT-01 backlash, BT-02 stiffness, BT-05 stall current, cold -10 C", "BOOK"),
 ("S2", "Canard: 2 X10 (one per panel, 2.8:1) instead of 2 HV70", 0.166, 0.050+2*0.005, "BT-01 (<=0.5 deg at surface), BT-03 bandwidth >=10 Hz, flutter freeplay check", "CREDIBLE"),
 ("S3", "Pack B (return-only, FPV/telemetry shed) 3S P28A instead of P42A; pack A stays P42A (27.6 Wh need vs 37.2 usable, margin 1.35; all-P28A would give 0.94, not enough)", 2*0.243, 0.243+0.164, "BT-05 measured load, BT-06 pack B alone carries return loads 15 min", "CREDIBLE"),
 ("S4", "Engine pack 3S P28A (26 Wh) for ground start + one relight (21 Wh)", 0.224, 0.174, "P550 ECU/pump minimum voltage 11.1 V; starter peak", "CREDIBLE"),
 ("S5", "Flat FC (36x36x5, Matek class) + standby flat FC instead of Cube Orange+", 0.060, 0.007+0.007, "independent IMU/processor review; ArduPilot param/sensor bring-up", "CREDIBLE"),
 ("S6", "Harness on G.2 layout (shorter runs to chute, FPV, canard, controller; 20 AWG 8 V trunks)", 0.356, H_total, "weigh the built harness", "BOOK"),
 ("C", "Engine controller G.2: 8 % rating, staged reheat valves (+2 valves 0.050, vibration accel 0.010) on the G.0 control set", 0.395, 0.395+0.060, "bench spin-up on the sacrificial engine", "BOOK"),
]
RC6 = [  # additions forced by rc6 (kg, + heavier)
 ("R1", "Rudder servos: 2 x KST X10 + levers in the 235 mm fins + 0.5 m wiring each (rudder hinge moment ASSUMED 2.8 N m with SF at 28 kPa; 3:1 lever gives 3.39)", 0.080),
 ("R2", "Separate 8 V rails: flight servos 2 bucks (one per pack, diode-OR) + gear 1 buck, instead of one shared buck (gear motors must not brown out the landing SAS)", 0.055),
]
R_OPT = [("R3", "Dual X10 per canard panel for fail-operational pitch at landing (CG 0.03 m aft of NP)", 0.060)]
rc6_add = sum(x[2] for x in RC6)
tot_book = sum(a-b for k, _, a, b, _, s in L if s == "BOOK" and k != "C")
tot_cred = sum(a-b for k, _, a, b, _, s in L if s == "CREDIBLE")
ctrl = L[-1][3]-L[-1][2]
res = dict(rc6=RC6, rc6_opt=R_OPT, rc6_add=rc6_add, net_book=tot_book-ctrl-rc6_add, net_credible=tot_book+tot_cred-ctrl-rc6_add-0.020+0.020, S=S, need=need, cap=cap, CAN=CAN, lever=LEVER, H_total=H_total, H_lower=H_lower, H_wire=Hw, P_avg=P_avg, E_need=E_need, P28_Wh=P28_Wh, P42_Wh=P42_Wh, ENG_WH=ENG_WH, ENG4=ENG4, ENG3=ENG3,
  ledger=[(k, d, a, b, round(a-b, 3), gate, st) for k, d, a, b, gate, st in L], book_savings=tot_book, credible_extra=tot_cred, controller_added=ctrl)
json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "out", "g2set.json"), "w"), indent=1)
if __name__ == "__main__":
    print({k: round(v, 2) for k, v in need.items()}, {k: round(v, 2) for k, v in cap.items()})
    print("harness %.3f (lower %.3f) wire %.3f; P_avg %.1f E_need %.1f vs P28 %.1f P42 %.1f; eng %.1f vs 4S %.1f 3S %.1f" % (H_total, H_lower, Hw, P_avg, E_need, P28_Wh, P42_Wh, ENG_WH, ENG4, ENG3))
    for r in res["ledger"]: print(r[0], r[4], r[6])
    print("rc6 add %.3f net book %.3f net credible(all gates but S4,S5 dropped) %.3f" % (rc6_add, tot_book-ctrl-rc6_add, tot_book+(tot_cred-0.050-0.046)-ctrl-rc6_add))
    print("book %.3f credible extra %.3f controller +%.3f" % (tot_book, tot_cred, ctrl))
