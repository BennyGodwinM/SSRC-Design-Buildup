"""Rev F lever evaluation: python3 avionics_f/src/levers.py -> avionics_f/out/levers.json"""
import json, math, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from model import *
# ---------------- harness bottom-up ----------------
AWG = {16: (1.31, 0.068), 18: (0.823, 0.060), 20: (0.518, 0.050), 22: (0.326, 0.043), 24: (0.205, 0.037), 26: (0.129, 0.032), 28: (0.081, 0.027)}   # mm2 copper (ASTM B258), finished OD in (NEPP)
def g_per_m(awg):
    A, od_in = AWG[awg]; od = od_in*25.4; Ai = math.pi/4*(od**2) - A
    return A*8.96 + Ai*1.70*0.5       # copper 8.96 g/cm3; ETFE 1.70 g/cm3 x 0.5 for the thin-wall lightweight wall allowance (ASSUMED); mm2 x g/cm3 = mg/mm -> g/m
for a in AWG: pass
# (id, from, to, length m, [(AWG, n conductors)], note)
RUNS = [
 ("H01", "Pack A/B", "PDB (2 runs)", 0.50, [(16, 4)], "ideal-diode OR, 2 x (+,-)"),
 ("H02", "PDB", "Servo trunk L (bay to wing root L)", 1.95, [(18, 2)], "12 V rail, ~12 A peak"),
 ("H03", "PDB", "Servo trunk R (bay to wing root R)", 1.95, [(18, 2)], "12 V rail"),
 ("H04", "Wing root L", "Inboard elevon L servo", 0.35, [(20, 2), (24, 1)], "power + PWM"),
 ("H05", "Wing root R", "Inboard elevon R servo", 0.35, [(20, 2), (24, 1)], ""),
 ("H06", "Wing root L", "Outboard elevon L servo", 0.45, [(22, 2), (24, 2)], "power + PWM + position feedback"),
 ("H07", "Wing root R", "Outboard elevon R servo", 0.45, [(22, 2), (24, 2)], ""),
 ("H08", "FC PWM out", "Wing root L/R (signals)", 2.05, [(24, 4)], "4 PWM, 2 ground returns shared"),
 ("H09", "PDB", "Canard servo", 0.55, [(20, 2), (24, 1)], ""),
 ("H10", "FC", "Canard shaft angle sensor", 0.55, [(26, 4)], "I2C/SPI or analog + 5 V"),
 ("H11", "FC CAN1", "Air-data nodes x2 + CAN gyros x2", 0.60, [(24, 4)], "twisted pair + 5 V + GND"),
 ("H12", "FC", "GNSS A and B (UART)", 0.35, [(26, 8)], "2 x (TX,RX,5V,GND)"),
 ("H13", "FC", "ELRS RX x3 (CRSF/SBUS)", 0.40, [(26, 9)], ""),
 ("H14", "FC TELEM", "Telemetry radio", 0.30, [(26, 4)], ""),
 ("H15", "FC", "Engine ECU serial/PWM + kill (aft to engine)", 1.70, [(24, 4)], "throttle, kill, RS-232 telemetry"),
 ("H16", "PDB", "FTS board (bay)", 0.20, [(22, 2), (26, 2)], ""),
 ("H17", "FTS", "Fuel valve (fuel bay)", 0.90, [(22, 2)], ""),
 ("H18", "FTS", "Parachute release / pyro (aft, x = 2.63 m)", 2.20, [(20, 4)], "2 x (fire,return), redundant"),
 ("H19", "FC 5 V rail", "Backup receiver / buzzer / status LED", 0.40, [(26, 4)], ""),
 ("H20", "PDB", "Two 12 V to 5.3 V BECs", 0.25, [(22, 4)], ""),
 ("H22", "PDB", "Dorsal FPV air unit: 12 V power", 1.20, [(22, 2)], "DJI O4 Pro 7.4-26.4 V input"),
 ("H23", "FC SERIAL", "Dorsal FPV air unit: MSP DisplayPort UART", 1.20, [(26, 3)], "TX, RX, GND"),
 ("H21", "Ground umbilical", "PDB external power + CAN ground link", 0.50, [(18, 2), (24, 2)], "keeps pre-flight power off the packs"),
]
COAX = [("RX 900 MHz to antenna x2 (RG-178, ~1.4 g/m ASSUMED)", 2.1*2, 1.4), ("2.4 GHz RX to antenna", 0.6, 1.4)]
CONN = [  # item, qty, g each, ASSUMED unless noted
 ("JST GH 4/6/8-pin pairs (FC, GNSS, RX, CAN)", 14, 0.55), ("Molex Micro-Fit 3.0 2-pin power pairs (servos, PDB, BEC)", 12, 1.3),
 ("XT30 pack connectors pairs x2", 2, 3.0), ("Wing-root separable connector pair, 15 pos micro-D class, per side", 2, 6.0), ("Aft pyro / ECU in-line connectors", 4, 1.2)]
def harness():
    rows = []; tot = 0.0
    for i, a, b, L, cs, note in RUNS:
        m = L*sum(n*g_per_m(awg) for awg, n in cs)*1.20/1000      # +20 % for splices, solder cups, twist, sleeve
        rows.append(dict(id=i, frm=a, to=b, length_m=L, cond=cs, kg=m, note=note)); tot += m
    c = sum(L*g for _, L, g in COAX)/1000; cn = sum(q*g for _, q, g in CONN)/1000
    sleeve = 0.020   # braided sleeve, heat-shrink, lacing, tie bases ASSUMED
    return rows, tot, c, cn, sleeve
HR, H_W, H_COAX, H_CONN, H_SLEEVE = harness()
HARNESS_KG = H_W + H_COAX + H_CONN + H_SLEEVE
# ---------------- power architecture F ----------------
def pack_kg(S, P=1): return S*P*0.070*1.10 + 0.012
def energy():
    # avg torques (ASSUMED 20 % of worst design torque), servo at 11 V bus
    avg_set = [("HV70", 0.2*CAN_T["limit6deg"]/2), ("HV70", 0.2*CAN_T["limit6deg"]/2), ("HV70", 0.2*ELEV_IN_T), ("HV70", 0.2*ELEV_IN_T)]
    Ws, Wsp = power(avg_set, 11.0)
    out_I = SERVOS["DA15N"]["I_idle"]+(SERVOS["DA15N"]["I_stall"]-SERVOS["DA15N"]["I_idle"])*0.2*ELEV_OUT_T/0.6
    Wo = 2*out_I*11.0
    logic = sum(l[1] for l in LOGIC_AVG)/0.88          # BEC efficiency ASSUMED 0.88
    P_avg = Ws + Wo + logic
    P_pk = sum(l[2] for l in LOGIC_AVG)/0.88 + 3*SERVOS["HV70"]["I_stall"]*0.45*11.0 + 2*0.85*11.0   # not all stall together: 45 % of stall each
    return dict(servo_hv70_W=Ws, servo_da15_W=Wo, logic_W=logic, P_avg=P_avg, P_pk=P_pk)
EN = energy()
T_FLIGHT = 25/60      # h: 5 min taxi/launch + 20 min flight; pre-flight checks on ground umbilical (ASSUMED)
E_flight = EN["P_avg"]*T_FLIGHT
RES = 1.5
E_need = E_flight*RES
CUT_V = 3.4; usable_frac = 0.90          # P42A to 3.4 V/cell at <=1C ~90 % of 4.0 Ah min (curve in datasheet, ASSUMED)
def pack(S, P): return dict(S=S, P=P, kg=pack_kg(S, P), Wh_nom=S*P*15.1, Wh_use=S*P*4.0*usable_frac*3.6*(1.0))
PK = {k: pack(*k) for k in ((3, 1), (3, 2), (4, 1), (7, 1))}
# peak sag: 3S1P Rdc ASSUMED 0.025 ohm/cell
def sag(S, P, I): return S*0.025/P*I
# ---------------- levers ----------------
L = []
def lever(i, name, d, risk, conf, ev, needs):
    L.append(dict(id=i, name=name, dkg=d, risk=risk, confidence=conf, evidence=ev, needs=needs))
dkg_servo = (SERVOS["HV70"]["kg"]*4) - (0.27+0.54)   # canard split into two independent panel servos (packaging: shaft cannot cross the duct)
lever("L1", "Canard (now one servo per panel, 2 x 0.083) + two inboard elevon servos: Volz DA 26 (3 x 0.270) to 9imod BLS-HV70KG (4 x 0.083 kg), 12 V bus", dkg_servo, "HIGH (hobby part, backlash/stiffness/life unknown)", "medium",
      "Peak torque 6.4 N m at 12 V vs need %.1f (canard, 6 deg limit x1.25) and %.1f N m (inboard, 3 deg, 50 kPa, x1.25); DA 26 has 5.0 N m" % (REQ["canard"], REQ["elevon_in"]), "Bench backlash <=0.5 deg and stiffness >=35 N m/rad per panel; envelope 40x20x40.5 mm vs 18 mm wing; idle current 0.4 A each")
lever("L1b", "Fallback: canard only on Volz DA 22-30-4128 (0.132 kg, 3.0 N m, 20-30 V), elevons stay DA 26", 0.132-0.270, "LOW (Volz family, same 0.5 deg backlash)", "medium", "3.0 N m vs 2.5 N m needed at 6 deg limit; fails at the 10 deg M1.3 case (2.9 x1.25=3.6)", "Needs 28 V bus (cancels L2); Volz datasheet to confirm")
dp = 0.702 - 2*PK[(3, 1)]["kg"]
lever("L2", "Avionics packs: 2 x 7S1P P28A (0.702 kg) to 2 x 3S1P Molicel INR21700-P42A (70 g, 4.0 Ah min, 45 A) on a 12 V servo bus (no 28 V, no 12 V converter)", -dp, "MEDIUM (usable %.0f Wh vs need %.0f Wh at 1.5x; 3S sag under servo stall)" % (PK[(3, 1)]["Wh_use"], E_need), "medium",
      "Flight load %.0f W avg, %.1f Wh for 25 min, x1.5 = %.1f Wh; 3S1P P42A usable %.1f Wh each (alone)" % (EN["P_avg"], E_flight, E_need, PK[(3, 1)]["Wh_use"]), "Bench current of HV70 (idle spec 0.4 A); ground umbilical for pre-flight; cell-level cutoff at 3.4 V/cell")
lever("L2b", "Two 28 V to 5.3 V DC-DC (0.040 kg) replaced by two 12 V to 5.3 V BECs (0.024 kg ASSUMED)", -0.016, "LOW", "low", "ASSUMED masses", "Select BEC part, weigh")
lever("L3", "GNSS: 2 x Holybro F9P Helical (0.116 kg) to 2 x Matek SAM-M10Q-5883 (0.015 kg), keep two receivers", 0.015-0.116, "MEDIUM (5 Hz, no RTK; Boom verification source unknown)", "high",
      "7.5 g each (retailer); SAM-M10Q limit 500 m/s, 80 km (u-blox datasheet) covers M1.2 at 5 km (about 360 m/s)", "Boom M&V: confirm they use their own tracking; flight test for lock at supersonic speed")
lever("L3b", "Drop second GNSS entirely (only if L3 is rejected)", -0.058, "MEDIUM-HIGH", "high", "Holybro 58 g each", "Not recommended on top of L3 (saves only another 0.008 kg)")
lever("L4", "Y05 hardware line 0.100 to 0.040 kg: elevon hinges/horns are in S30 (0.126 kg) and canard shaft, bearings, housings and horn are in S25 / canard PR #35 (0.060 housings)", -0.060, "LOW (double-count removal)", "medium",
      "bom.py: S30 'Elevon pivot bearings, hinges, pins, horns and linkage', S25 'Canard incl. shaft'; canard/REPORT.md 3.6 lists bearings 0.010 and housings/horn 0.060 inside the 0.416 kg", "Mass thread to confirm S25 value 0.27 includes the 0.060 housing allowance")
lever("L5", "Elevon lead: remove 2 x 0.044 kg by shifting the hinge aft ~13 mm per panel (unbalance 0.00034 kg m / 0.027 kg panel) or trimming lead to the 71 g per pair the DLM needs", -0.088, "MEDIUM (flutter F4 requires zero static unbalance)", "low",
      "DLM REPORT sec 5: as-built unbalance 0.00034 kg m per panel, 35.4 g lead per panel (old arm 0.10 geometry); E.3 rework hinge at 75 %% chord needs re-run", "Wing thread + DLM rerun on E.6 geometry; GVT F4. Partial credit 0 to -0.088 kg")
lever("L6b", "Second canard angle sensor (one per panel)", 0.003, "LOW", "low", "AS5600-class, ASSUMED 3 g", "")
lever("L6", "Flight computer: Cube Orange+ standard carrier (0.080 kg ASSUMED) to Cube Orange+ Mini carrier", -0.020, "LOW", "low", "Cube module keeps triple IMU (ArduPilot overview); weights unpublished", "Weigh both carriers")
lever("L8", "FPV system (new requirement): DJI O4 Air Unit Pro + camera 0.032, 2 antennas 0.004, dorsal GFRP fairing 0.012, mounts 0.012 ASSUMED; cabling is in the harness", 0.060, "MEDIUM (temperature limit 40 C, power ASSUMED 9 W)", "medium", "O4 datasheet 32 g with camera; fairing and mounts ASSUMED", "Bench BT-09, thermal soak, drag CFD")
lever("L7", "Harness: bottom-up wire, coax, connectors and sleeving, NOT in the bom (S32 is fasteners/paint/potting)", HARNESS_KG, "HIGH if left out (+0.2 kg is real)", "medium",
      "21 wire runs x NEPP finished diameters (+20 %% splices) plus coax and connectors", "Mass thread must add a harness line; trim by moving receivers aft with their antennas")
GROSS = sum(l["dkg"] for l in L if l["id"] in ("L1", "L2", "L2b", "L3", "L4", "L5", "L6", "L6b", "L8"))
NET = GROSS + HARNESS_KG
RES_JSON = dict(base=BASE, base_total=BASE_TOTAL, req=REQ, energy=EN, E_flight=E_flight, E_need=E_need, T_flight_h=T_FLIGHT, packs={str(k): v for k, v in PK.items()},
                harness=dict(rows=HR, wire_kg=H_W, coax_kg=H_COAX, conn_kg=H_CONN, sleeve_kg=H_SLEEVE, total_kg=HARNESS_KG, conn=CONN, coax=COAX, g_per_m={a: g_per_m(a) for a in AWG}),
                levers=L, gross=GROSS, net_with_harness=NET, sag_V=sag(3, 1, 12.0))
os.makedirs(OUT, exist_ok=True); json.dump(RES_JSON, open(os.path.join(OUT, "levers.json"), "w"), indent=1, default=str)
if __name__ == "__main__":
    print("req", {k: round(v, 2) for k, v in REQ.items()}); print("energy", {k: round(v, 1) for k, v in EN.items()}, "E_flight %.1f need %.1f" % (E_flight, E_need))
    print("packs", {k: (round(v["kg"], 3), round(v["Wh_use"], 1)) for k, v in PK.items()}, "sag12A %.2f V" % sag(3, 1, 12.0))
    print("harness wire %.3f coax %.3f conn %.3f sleeve %.3f total %.3f" % (H_W, H_COAX, H_CONN, H_SLEEVE, HARNESS_KG), {a: round(g_per_m(a), 2) for a in AWG})
    for l in L: print(l["id"], round(l["dkg"], 3), l["risk"][:30])
    print("gross", round(GROSS, 3), "net incl harness", round(NET, 3), "base total", BASE_TOTAL)
