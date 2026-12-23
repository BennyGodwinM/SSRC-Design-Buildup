"""Rev F avionics, servo and power model for SSRC-1 (SI inside; US customary added in reports).
All datasheet values carry a source key in SRC. ASSUMED items are flagged. Paths are relative to the repo root."""
import json, math, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "avionics_f", "out")
SRC = {
 "DA26": "Volz DA 26 datasheet https://www.unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-26-Datasheet.pdf",
 "DA15N": "Volz DA 15-N datasheet https://www.unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-15-N-Datasheet.pdf",
 "DA22": "servodatabase.com Volz DA 22-30-4128 https://servodatabase.com/servo/volz/da-22-30-4128 ; DA 22-12-2615 https://servodatabase.com/servo/volz/da-22-12-2615",
 "HV70": "HobbyKing 9imod BLS-HV70KG-180 listing https://hobbyking.com/9imod-bls-hv70kg-180-hv-10-15v-waterproof-180-mg-metal-cased-digital-brushless-car-truck-robotic-servo-70kg-0-09sec-83g.html",
 "P42A": "Molicel INR21700-P42A https://www.18650batterystore.com/products/molicel-p42a (70 g max, 4.0 Ah min, 45 A, 21.55 x 70.15 mm)",
 "35E": "Samsung INR18650-35E https://www.18650batterystore.com/products/samsung-35e-18650-3500mah-8a-battery (50 g max, 8 A)",
 "O4": "DJI O4 Air Unit specs https://www.dji.com/o4-air-unit/specs (Pro: 32 g with camera, 155 deg, 15 ms, 15 km FCC, 7.4-26.4 V, -10 to 40 C)",
 "ARDU_OSD": "ArduPilot OSD panels https://ardupilot.org/plane/docs/common-osd-overview.html; DisplayPort setup https://ardupilot.org/plane/docs/common-displayport.html; O4 report https://discuss.ardupilot.org/t/support-for-the-dji-04-air-unit-pro-and-goggles-3-with-ardupilot-fpv/131559",
 "M10Q": "Matek SAM-M10Q-5883 listing https://www.racedayquads.com/products/matek-sam-m10q-5883-gnss-gps-module (7.5 g); u-blox SAM-M10Q datasheet UBX-22013293 (500 m/s, 80 km limits)",
 "CUBE": "ArduPilot Cube Orange+ overview https://ardupilot.org/plane/docs/common-thecubeorange-overview.html (triple IMU, 14 PWM, 2 CAN)",
 "NEPP": "NASA NEPP M22759/32 finished diameters https://nepp.nasa.gov/npsl/wire/22759/22759_32.htm (mass computed from geometry here)",
 "CANARD": "canard/REPORT.md 3.6 (PR #35): servo 0.270, shaft/bearings/panels/housings in S25 0.27",
 "DLM": "aeroelastics/dlm/REPORT_DLM.md sec 5 (lead 35.4 g per panel at arm 0.10 for the old single panel)",
 "PANELS": "avionics/src/panels.py, wingstruct PR #43: 7.3 N m per side at 5 deg, 52.2 kPa, share inboard 0.845 / outboard 0.155",
}
# ---------------- servo catalogue (datasheet) ----------------
SERVOS = {
 "DA26":   dict(name="Volz DA 26-30-5024", kg=0.270, peak=5.0, rated=2.7, Vmin=12, Vmax=32, backlash_deg=0.5, I_idle=0.04, I_stall=1.3, thick_mm=26.0, src="DA26", verified="datasheet"),
 "DA22H":  dict(name="Volz DA 22-30-4128", kg=0.132, peak=424.8*0.00706155, rated=None, Vmin=20, Vmax=30, backlash_deg=0.5, I_idle=None, I_stall=None, thick_mm=22.1, src="DA22", verified="aggregator (servodatabase), confirm Volz sheet"),
 "DA15N":  dict(name="Volz DA 15-N-12-BLDC-250", kg=0.030, peak=0.60, rated=0.25, Vmin=10, Vmax=16, backlash_deg=0.5, I_idle=0.05, I_stall=0.85, thick_mm=14.6, src="DA15N", verified="datasheet"),
 "HV70":   dict(name="9imod BLS-HV70KG-180", kg=0.083, peak=65*0.0980665, rated=None, Vmin=10, Vmax=15, backlash_deg=None, I_idle=0.40, I_stall=5.5, thick_mm=20.0, src="HV70", verified="retailer listing only; bench test required"),
}
SERVOS["HV70"]["peak14"] = 70*0.0980665
# ---------------- torque requirements, Rev E.6 ----------------
SF = 1.25
CAN_T = {"mission": 1.03, "limit6deg": 2.0, "M1.3_10deg": 2.9}      # N m, canard/REPORT (CP +/-0.07 MAC, CFD x1.3)
PER_DEG_WORST = 7.3/5*50.0/52.2                                       # N m/deg per side at 50 kPa
SH_IN, SH_OUT = 0.8455, 0.1545
DEFL = 3.0
ELEV_IN_T = PER_DEG_WORST*SH_IN*DEFL; ELEV_OUT_T = PER_DEG_WORST*SH_OUT*DEFL
REQ = {"canard": SF*CAN_T["limit6deg"], "elevon_in": SF*ELEV_IN_T, "elevon_out": SF*ELEV_OUT_T}
def servo_ok(key, role, V=12.0):
    s = SERVOS[key]; pk = s["peak"] if key != "HV70" else (65 if V < 13 else 70)*0.0980665
    return pk >= REQ[role], pk
# ---------------- baseline bill (bom.py Y rows, Rev E.6) ----------------
BASE = dict(servo_canard=0.27, servo_in=0.54, servo_out=0.06, hardware=0.10, fc=0.080, gnss=0.116, adn=0.024, probes=0.050, rx=0.013, ant=0.024, fts=0.025,
            dcdc=0.040, pdb=0.035, packs=0.702, angle=0.005, gyros=0.006, lead=0.088)
BASE_TOTAL = sum(BASE.values())
# ---------------- power model ----------------
def power(servo_set, V=11.0):
    """servo_set: list of (key, avg torque N m). Returns W avg, W peak. HV70 brushless idle is spec 0.40 A @10 V; linear current with torque to stall."""
    W = 0.0; Wp = 0.0
    for key, T in servo_set:
        s = SERVOS[key]; pk = s["peak"]
        if key == "DA26": Iv, I = 28.0, 0.04 + (0.8-0.04)*min(T, 2.7)/2.7 + (1.3-0.8)*max(T-2.7, 0)/2.3; Ip = 1.3; Vs = 28.0
        else:
            I = s["I_idle"] + (s["I_stall"]-s["I_idle"])*T/pk; Ip = s["I_stall"]*0.6; Vs = V
        W += I*Vs; Wp += Ip*Vs
    return W, Wp
LOGIC_AVG = [("Cube Orange+ + carrier", 3.0, 5.0), ("GNSS x2 (SAM-M10Q, 10 mA at 3 V each)", 0.1, 0.2), ("Air-data nodes x2", 1.2, 1.2), ("ELRS RX x3", 1.5, 2.4), ("Telemetry downlink", 1.5, 2.5), ("FTS board", 0.3, 3.0), ("Valve/chute release (hold)", 0.5, 4.0), ("CAN gyros x2", 0.1, 0.1), ("FPV: DJI O4 Air Unit Pro + camera (ASSUMED, no published power)", 9.0, 12.0)]
