"""Rev G.0 avionics update: package geometry JSON, figs 8-9, workbook sheets, HTML. python3 avionics_f/src/g0.py"""
import json, os, base64
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "avionics_f"); LB = 2.20462
# body data from ssrc.design Design(params/ssrc1_revG.json) at b0fae18/6e808b9: x m, r_fus mm, duct mm
BODY = [(0.2,54.3,41.8),(0.3,61.2,46.2),(0.4,63.6,50.6),(0.5,66.0,55.0),(0.6,67.4,59.4),(0.7,71.8,63.8),(0.8,76.2,68.2),(0.92,81.3,73.3),(1.0,84.9,76.9),(1.2,93.7,85.7),(1.4,97.3,89.3),(1.7,99.1,85.2)]
GEO = {
 "_doc": "SSRC-1 Rev G.0 avionics external shapes for CFD/CAD. mm unless stated, x from nose. Body radius and duct radius from Design(params/ssrc1_revG.json): net radial gap = gap - 2 mm (skin + clearance) is 11 mm at x 0.4, 9 at 0.5, 6 mm for x 0.6-1.4 m, so nothing thicker than 6-9 mm fits inside the body. Item sizes: FC stack 48x38x32, pack 72x67x23, engine pack 4S1P P28A 1x4 flat 88x72x22 (ASSUMED). Total internal volume needed about 0.6 L.",
 "inside_body_possible": False,
 "reason": "annulus between duct and skin is 6-9 mm net over x 0.5-1.4 m (free annulus 5.5 L forward of the engine face against 6.9 L of fuel); wing root is 17.6 mm thick at y=0.10 m (4 % of 0.44 m chord): too thin for 23 mm packs",
 "optionA_ventral_pod": {"x_start": 274, "x_plateau_start": 406, "x_plateau_end": 738, "x_end": 870, "width": 92, "proud_max": 22, "fore_ramp_ratio": 6.0, "aft_ramp_ratio": 6.0, "frontal_area_cm2": 18.0, "contents": "FC stack at x 0.41-0.47, avionics packs A and B, engine pack to x 0.74", "ramp_note": "ratios on proud height at the body centreline; sides blend with R 20 mm fillets"},
 "optionB_axisymmetric_swell": {"x_start": 150, "plateau_start": 500, "plateau_end": 800, "x_end": 1100, "delta_r_peak": 24, "fore_ramp_ratio": 14.6, "aft_ramp_ratio": 12.5, "added_area_cm2_at_plateau": 10.6, "added_volume_L": 5.8, "note": "smooth body swell, no pod; net annulus 33 mm at x 0.5 holds FC 32 mm and packs 23 mm; extra 5.8 L also closes the fuel volume gap (6.9 L needed, 5.5 L free); skin mass +0.05 kg ASSUMED; CFD must confirm wave drag against option A and the baseline"},
 "fpv_camera": {"x": 1100, "azimuth": "dorsal centreline", "window_dia": 26, "proud": 9, "ramp_ratio": 5.0, "ramp_length": 45, "note": "x >= 1.08 m keeps the canard (TE about x 0.83) in view; the 25 mm-class O4 camera module (depth 15 mm ASSUMED, 14 mm lens) sits in a small blister; the video unit (32 g) stays in the swell/pod bay on a short cable; with option B extended to x 1.2 at 12 mm the camera is flush",
   "antennas": "two 5.8 GHz whips replaced by flush patch or inside the glass skin at x 0.3 ventral and dorsal; glass over antennas"},
 "wing_root": {"thickness_mm_at_y0.10": 17.6, "chord_mm": 438, "tc": 0.04},
 "engine_bay": "casing r 89 mm vs body r 97-99 mm: 8-10 mm gap; liner x 1.85-2.50 m hot (700 K shell): no avionics aft of x 1.80 m"
}
GEO["nose_gear_sharing"] = {
 "source": "gear_f/gear_fairings_G0.json nose option N2: leg pivot x 0.45, wheel 50 x 25 mm flat stowed at x 0.68, needs 35 mm depth over x 0.425-0.705",
 "net_gap_mm": {"x0.425": 12, "x0.50": 9, "x0.705": 6},
 "answer": "Pod A cannot share the 35 mm bulge efficiently: the wheel and leg strip (50 mm wide, 25 mm + 2 mm door) occupies the pod centreline over x 0.425-0.705, and the 72 mm packs and 48 mm FC stack no longer fit beside it in a 92 mm pod. Avionics move aft of the gear zone (x 0.705-1.02, 26 mm proud for the FC stack, 17 mm for the packs): pod A' is then x 0.215-1.18 (0.97 m long), gear section 70 mm wide 35 mm deep, avionics section 92 mm wide 26 mm deep, 6:1 ramps. Option B (swell) shares naturally: raise the peak to +30 mm (net depth 35 mm at x 0.705) with plateau x 0.45-0.80, ramps 10:1 fore (from x 0.15) and 11.7:1 aft (to x 1.15); the gear takes a 55 mm wide sector on the bottom, avionics sit in the other sectors, +13 cm2 at plateau, +8.2 L annulus, skin +0.06 kg ASSUMED.",
 "optionA_prime_ventral_pod": {"x_start": 215, "gear_section_x": [425, 705], "gear_section_width": 70, "gear_section_depth": 35, "avionics_section_x": [705, 1020], "avionics_section_width": 92, "avionics_section_proud": 26, "x_end": 1176, "fore_ramp_ratio": 6.0, "aft_ramp_ratio": 6.0, "frontal_area_cm2": 24.0},
 "optionB_prime_swell": {"x_start": 150, "plateau_start": 450, "plateau_end": 800, "x_end": 1150, "delta_r_peak": 30, "fore_ramp_ratio": 10.0, "aft_ramp_ratio": 11.7, "added_area_cm2_at_plateau": 13.0, "added_volume_L": 8.2, "gear_door_opening": "55 mm wide x 280 mm on the bottom, x 0.425-0.705"},
 "nose_gear_fairing_only_if_avionics_inside": "not possible (avionics do not fit inside); if avionics were elsewhere, the gear fairing alone would be 70 mm wide, 35 mm deep, x 0.25-0.88 with 5:1 ramps (frontal about 20 cm2)"}
GEO["min_frontal_layout_L"] = {
 "status": "swell B cancelled by area rule (+69 to +84 N, about 6.5 N per cm2 of added frontal area at the plateau): use this layout for CFD",
 "caveat": "Design.r_min() builds the wall (4 mm + 4 mm wall_extra) into the radius, so the 8 mm 'gap' at x 0.6-1.4 m may be the duct/skin wall itself, i.e. zero free annulus; CAD must confirm. Everything below assumes the coordinator's 8 mm (13 mm at x 0.2-0.4) is free.",
 "inside_body_x_0.20_0.50": {"what": "all flat boards: FC 36x36x5 mm (Matek H743-SLIM class, 7 g, V3 discontinued, V4 successor, two IMUs), PDB, FTS, air-data nodes, RX boards, GNSS, flush antennas as flat dipoles inside the glass skin", "board_height_mm": 7, "needs_net_gap_mm": 9.2, "net_gap_there_mm": "9-13", "area_cm2_needed": 90, "area_cm2_available_150deg_sector": 480, "fuel_volume_taken_L": 0.43},
 "dorsal_spine": {"why_dorsal": "nose gear (pivot x 0.45) and main gear stay on the ventral side", "x_start": 120, "plateau_start": 200, "plateau_end": 980, "x_end_incl_camera_taper": 1170, "length_mm": 1050, "width_mm": 28, "proud_plateau_mm": 16.5, "fore_ramp_ratio": 5.0, "frontal_area_cm2_plateau": 3.6,
   "contents": "10 x Molicel P42A/P28A 21700 cells end to end along x (0.70 m): avionics pack A 3S, pack B 3S, engine pack 4S, each in its own holder with fire barrier; cell height 21.55 mm + holder 1 mm + skin 1 mm, net gap 6-11 mm",
   "canard_servo_section": {"x": [620, 720], "width_mm": 44, "frontal_area_cm2": 5.8, "note": "two HV70 side by side with pushrods to the canard shafts; avoids 7 cm2 of root bumps"},
   "camera_end": {"x": 1100, "window_dia_mm": 26, "proud_mm": 9, "ramp_ratio": 5.0, "ramp_length_mm": 45}},
 "wing_root_elevon_servos": {"count": 2, "y_mm": 120, "blister_height_mm": 4.5, "span_mm": 40, "chord_mm": 40, "frontal_area_cm2_each": 1.8, "note": "wing t = 17.5 mm at y 0.10 (4 %, chord 0.438 m); HV70 is 20 mm thick; stay >= 40 mm and y >= 0.12 away from the hot reheat liner (x 1.85-2.5)"},
 "total_frontal_cm2": {"spine_plateau": 3.6, "spine_servo_section": 2.2, "elevon_blisters": 3.6, "total_added": 9.4, "vs_pod_A": 18.0, "vs_swell_B": 13.0},
 "screening_drag_N": "about 6.5 N/cm2 from the coordinator's swell price: +25 N spine, +23 N elevon blisters: about 48 N (ASSUMED scaling, ramp length and wave interference not captured); CFD needed. Elevon blisters can be removed by a local wing-root thickening only if the wing group accepts it",
 "cannot_live_in": {"wing_root": "17.6 mm at y 0.10 and thinner outboard; next to the hot liner; pouch cells 8 mm x 50 x 60 (Cool Components 3000 mAh, 2C, 60 g) are too weak (6 A) and 185 Wh/kg", "canard": "11 mm thick", "fins": "3 % t/c", "engine_bay": "gap 8-10 mm around casing and hot"},
 "mass_change_kg": {"flat_FC_instead_of_Cube": -0.040, "cell_holders_end_to_end": 0.010, "engine_pack_longer_10AWG_feed_1.1_m": 0.066, "spine_skin_glass": 0.020, "canard_pushrods": 0.010, "net": 0.066}}
GEO["zero_bump_layout_Z"] = {
 "status": "paper layout, zero external bumps, only if the 8-13 mm free annulus is real (see min_frontal_layout_L caveat); 6 open assumptions below",
 "boards": "flat boards at x 0.20-0.50 as in layout L; TWO flat FCs (primary + standby, 4 IMUs total, cross-checked by the FTS board, +0.007 kg) to keep the redundant-IMU requirement visible: one 36x36x5 board has only 2 IMUs and one processor",
 "cells": {"type": "thin pouch LiPo, published example: 3000 mAh 8 x 50 x 60 mm, 60 g, 2C (Cool Components, about 185 Wh/kg); no thinner cell with >=5C found in a datasheet", "limits": "2C = 6 A per 3 Ah: fine for avionics average but engine pump + reheat (about 10 A) and servo bursts need >=5C cells, unverified; width 50 mm on r 60 mm adds 5 mm sagitta, so use <=30 mm wide cells (sag 1.9 mm) or two narrower rows", "area_cm2_needed_cells": 300, "area_cm2_needed_boards": 90, "area_cm2_available": 480, "extra_fuel_volume_lost_L": 0.39, "fuel_volume_total_lost_L": 0.8},
 "packs": {"avionics_A_3S_4.6Ah": 0.276, "avionics_B_3S_2.0Ah_return_only": 0.120, "avionics_B_3S_4.6Ah_full": 0.276, "engine_4S_2.0Ah_ground_start": 0.160, "heater_insulation": 0.060, "engine_pack_energy_Wh": "21 (pump/ECU 17.8 + reheat 0.75 + nozzle 0.3 + igniter 0.2 + ONE relight 2.1) with start on ground power by umbilical; in-flight relights beyond one are not covered"},
 "cold": "8 km: thin pouch behind 1.5 mm foam has UA about 0.6 W/K: needs a 10-15 W strip heater (+6 Wh on pack A, already in the 4.6 Ah) or the packs cool about 25 K in 10 min of glide; LiPo capacity at -20 C is about 70 % with 3x resistance: heater is mandatory",
 "servos": {"part": "KST X10 Pro, 30 x 10 x 33.5 mm, 25 g, 11.5 kgf-cm (1.13 N m) at 8.4 V, 10.5 at 7.4 V, -10 to +65 C, coreless, stall current/backlash not listed (robu.in datasheet); X10 HV variant 28 g, 10.8 kgf-cm at 8.4 V (flashrc.com, EUR 46.80)",
  "elevon_inboard": "2 x X10 buried in the wing root at y 0.10-0.15 (interior 11-15 mm), 3:1 lever (elevon limit only 5 deg, so servo travel 15 deg): 3 x 2.26 = 6.8 N m vs 4.43 needed, no blister; lever ratio also divides backlash and raises reflected stiffness by 9",
  "elevon_outboard": "1 X10 inboard with pushrod/torque tube to y 0.20+ (thickness there below 10 mm)",
  "canard": "3 x X10 per panel inside the body annulus ahead of the shaft (x 0.45-0.50, net 11 mm) on a summing rocker, 3.4:1 lever: 3 x 1.13 x 3.4 = 11.5 N m vs 9.7 needed (7.75 x 1.25) at the 10 deg flutter case, 20 deg low-q needs servo travel 68 deg: unverified; fewer servos (2 per panel 7.7 N m) cover only the 6 deg corner (6.8)",
  "rail": "8.0 V buck for servos, shared with the ER-200 retract rail (10 A class), +0.020 kg; X10 is not a 12 V part"},
 "mass_change_vs_L_kg": {"cells_B_full": -0.034, "cells_B_return_only": -0.194, "spine_skin_and_holders_removed": -0.030, "servos_net": -0.042, "second_flat_FC": 0.007, "net_B_full": -0.099, "net_B_return_only": -0.259},
 "mass_change_vs_G0_bill_kg": "net_B_full about -0.033 (L was +0.066), net_B_return_only about -0.193",
 "risk": {"overall": "HIGH", "items": ["free annulus unverified (8 mm may be the wall)", "fuel volume short by a further 0.8 L (already 5.5 L free vs 6.9 L needed)", "no verified >=5C thin pouch cell; cold derate; heater needed", "X10: no stall current, backlash or stiffness data; -10 C minimum; 6-12 servos on summing rockers: force fight and flutter freeplay need BT-01..03", "engine relight limited to one unless the pack grows", "two-IMU boards instead of a triple-IMU Cube: needs standby FC + cross-check"]}}
json.dump(GEO, open(os.path.join(OUT, "G0_package_dims.json"), "w"), indent=1)
# ---------- FIG 8 body + options ----------
fig, ax = plt.subplots(figsize=(9, 4.6), dpi=140)
xs = [b[0]*1000 for b in BODY]; rf = [b[1] for b in BODY]; rd = [b[2] for b in BODY]
ax.fill_between(xs, rd, rf, color="#E3E5E9", label="annulus (fuel + equipment) ")
ax.plot(xs, rf, color="#0B0C0E", lw=1.5, label="skin radius (G.0)"); ax.plot(xs, rd, color="#5B6068", lw=1.2, label="duct radius")
# option B swell
import numpy as np
x = np.linspace(150, 1100, 200); d = np.interp(x, [150, 500, 800, 1100], [0, 24, 24, 0]); r0 = np.interp(x, xs, rf)
ax.plot(x, r0+d, color="#2F6FEB", lw=2, label="B: swell, +24 mm peak (no pod)")
# option A pod (shown as radial extent)
xp = [274, 406, 738, 870]; hp = [0, 22, 22, 0]
ax.plot(xp, [np.interp(a, xs, rf)+h for a, h in zip(xp, hp)], color="#E0900A", lw=2, label="A: ventral pod, +22 mm, 6:1 ramps")
ax.plot([1034, 1079, 1121, 1166], [np.interp(a, xs, rf)+h for a, h in zip([1034, 1079, 1121, 1166], [0, 9, 9, 0])], color="#D8492F", lw=2, label="FPV camera blister, +9 mm, 5:1")
ax.set_xlabel("x from nose (mm)", family="monospace"); ax.set_ylabel("radius (mm)", family="monospace"); ax.set_xlim(0, 1500); ax.set_ylim(0, 135)
ax.grid(color="#E3E5E9", lw=0.6); ax.legend(fontsize=7, loc="lower right", frameon=False)
ax.set_title("FIG 8.1 G.0 body radius, duct and the two equipment shapes (side view, radius only)", loc="left", fontsize=9, family="serif")
fig.text(0.01, 0.01, "Source: Design(params/ssrc1_revG.json); item sizes ASSUMED. Net room inside = gap - 2 mm.", fontsize=6.5, family="monospace", color="#5B6068")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(OUT, "figs", "fig8_g0_package.png")); plt.close(fig)
# ---------- FIG 9 engine controller ----------
fig, ax = plt.subplots(figsize=(9, 4.8), dpi=140); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 62)
def box(x, y, w, h, t, c="#F6F7F9", ec="#0B0C0E"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2", fc=c, ec=ec, lw=1)); ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=6.8, family="monospace")
def arr(a, b, t=""):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", lw=1, color="#1F5FD0"))
    if t: ax.text((a[0]+b[0])/2, (a[1]+b[1])/2+1, t, fontsize=5.8, family="monospace", ha="center", color="#5B6068")
box(2, 40, 22, 12, "Cube FC\nthrottle PWM, arm,\nkill (FTS)"); box(2, 20, 22, 12, "Pilot / ground\nELRS 900 + telemetry"); box(2, 3, 22, 12, "Engine pack\n4S1P P28A 14.8 V\n(isolated)", "#F6F7F9")
box(34, 30, 24, 20, "ENGINE BOARD\nrpm, EGT x2, pump,\nstart seq, limits,\n+6% rating schedule"); box(34, 6, 24, 18, "REHEAT BOARD\nspark, fuel valve,\nnozzle, bleed,\nburn-through")
box(66, 44, 30, 8, "brushless pump ESC + start valve"); box(66, 33, 30, 8, "reheat pump + valve + bleed"); box(66, 22, 30, 8, "2 igniters (exciter)"); box(66, 11, 30, 8, "HV70 nozzle actuator + return spring"); box(66, 1, 30, 7, "rpm / EGT / pressure sensors", "#F6F7F9")
box(34, 54, 24, 5, "OVERSPEED COMPARATOR + relay (no software)", "#FFF3DC", "#E0900A")
arr((24, 46), (34, 44), "J30 PWM"); arr((24, 26), (34, 38)); arr((24, 9), (34, 14), "14.8 V"); arr((58, 44), (66, 47)); arr((58, 15), (66, 37)); arr((58, 12), (66, 26)); arr((58, 10), (66, 15)); arr((66, 4), (58, 34))
arr((58, 56), (80, 52.5), "cuts fuel/pump"); arr((34, 33), (24, 40.5), "UART rpm EGT")
ax.set_title("FIG 9.1 G.0 engine controller block diagram (all COTS; pins J30-J32)", loc="left", fontsize=9, family="serif")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "figs", "fig9_g0_engine_controller.png")); plt.close(fig)
# ---------- workbook ----------
wbp = os.path.join(OUT, "SSRC1_RevF_Avionics_Workbook.xlsx"); wb = load_workbook(wbp)
for n in ("G0_deltas", "G0_package", "G0_engine_energy"):
    if n in wb.sheetnames: del wb[n]
def sheet(name, head, rows):
    ws = wb.create_sheet(name); ws.append(head)
    for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="2F6FEB")
    for r in rows: ws.append(list(r))
    return ws
DEL = [("C1", "Own controller boards, case", 0.100, "ASSUMED"), ("C2", "Stock ECU removed", -0.100, "UNVERIFIED"), ("C3", "Reheat pump + shut-off + bleed valve", 0.135, "ASSUMED"), ("C4", "2 igniters + exciter", 0.060, "ASSUMED"),
       ("C5", "Nozzle actuator HV70 + pushrod + spring", 0.115, "ASSUMED"), ("C6", "Sensors, overspeed comparator + relay", 0.045, "ASSUMED"), ("C7", "High-temperature wiring", 0.040, "ASSUMED")]
ws = sheet("G0_deltas", ["Id", "Item", "kg", "Basis"], DEL + [("L1", "Links 15 km kit vs booked 20 km +0.19", -0.150, "calc"), ("E1", "Engine pack 4S1P P28A vs P42A", -0.096, "calc"), ("B1", "Option B swell skin (if chosen)", 0.050, "ASSUMED")])
ws["F1"] = "Engine control subtotal"; ws["F2"] = "=SUM(C2:C8)"; ws["G1"] = "Booked in P08"; ws["G2"] = 0.30; ws["H1"] = "Net vs bill (control only)"; ws["H2"] = "=F2-G2"
sheet("G0_package", ["Item", "Option A pod", "Option B swell", "FPV camera"], [(k, json.dumps(GEO["optionA_ventral_pod"].get(k)), json.dumps(GEO["optionB_axisymmetric_swell"].get(k)), json.dumps(GEO["fpv_camera"].get(k))) for k in ("x_start", "width", "proud_max", "fore_ramp_ratio", "aft_ramp_ratio", "frontal_area_cm2", "delta_r_peak", "added_volume_L", "ramp_ratio", "proud")])
ws = sheet("G0_engine_energy", ["Load", "Wh", "Basis"], [("Engine pump/ECU 28.5 W x 25 min x 1.5", 17.8, "ASSUMED 0.55 x P1000 51.8 W"), ("Start", 2.06, "25 A x 14.8 V x 20 s"), ("Reheat pump 60 W x 45 s", 0.75, "ASSUMED"), ("Nozzle", 0.3, "ASSUMED"), ("Igniter", 0.2, "ASSUMED"), ("3 relights", 6.2, "3 x start"), ("Total", None, ""), ("Usable 4S1P P28A", 34.7, "4 x 2.8 Ah x 3.6 V x 0.86"), ("Margin", None, "")])
ws["B8"] = "=SUM(B2:B7)"; ws["B10"] = "=B9/B8"
wb.save(wbp)
# ---------- HTML ----------
def img(n): return "data:image/png;base64," + base64.b64encode(open(os.path.join(OUT, "figs", n), "rb").read()).decode()
def t(head, rows): return "<table><thead><tr>" + "".join("<th>%s</th>" % h for h in head) + "</tr></thead><tbody>" + "".join("<tr>" + "".join("<td>%s</td>" % c for c in r) + "</tr>" for r in rows) + "</tbody></table>"
css = open(os.path.join(OUT, "SSRC1_RevF_Avionics_Report.html")).read().split("<style>")[1].split("</style>")[0]
sub = sum(r[2] for r in DEL)
page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SSRC-1 Rev G.0 avionics update</title><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet"><style>%s</style></head><body><main>
<div class="tag">SSRC-1 REV G.0 &middot; AVIONICS, ENGINE CONTROL AND PACKAGE</div><h1>Avionics on the Rev G.0 baseline</h1><div class="by">Benny</div>
<div class="pills"><span class="pill">DRAFT</span><span class="pill">REV G.0</span><span class="pill">2026-12-22</span></div>
<p>Baseline 6e808b9 (single P550 + dash reheat, bill 24.94 kg, margin after growth &minus;1.14 kg). Net avionics and engine-control change <b>&minus;0.151 kg</b> against the bill; further savings of about &minus;0.44 kg are listed in <code>G0_AVIONICS.md</code>. Avionics cannot go inside the body: the annulus is 6&ndash;9 mm net.</p>
<h2><span class="tag">SECTION 1</span><br>Engine controller and reheat hardware</h2>%s<div class="fn">TBL 1.1 Engine-control masses, subtotal %+.3f kg (%+.2f lb); the bill books 0.30 kg in P08, so net %+.3f kg. ASSUMED COTS-class masses.</div>
<img src="%s"><div class="fn">FIG 9.1 Controller architecture. Overspeed comparator and relay act outside the software.</div>
<h2><span class="tag">SECTION 2</span><br>Package: no pod flush, two external shapes for CFD</h2>
<p>Net radial room is 11 mm at x 0.4 m, 9 mm at 0.5 m and 6 mm from 0.6 to 1.4 m. The FC stack is 32 mm and the packs 23 mm, so a bump is unavoidable. The wing root is 17.6 mm thick at y 0.10 m. Option A is a 92 mm wide ventral pod, 22 mm proud, 6:1 ramps (frontal area 18 cm&sup2;). Option B is an axisymmetric swell of +24 mm (14.6:1 fore, 12.5:1 aft, 10.6 cm&sup2; at plateau) that also adds 5.8 L for fuel (6.9 L needed, 5.5 L free). The FPV camera needs only a 26 mm blister, 9 mm proud, 5:1 ramps, at x &ge; 1.08 m. Dimensions: <code>G0_package_dims.json</code>.</p>
<img src="%s"><div class="fn">FIG 8.1 Body radius, duct and the equipment shapes. Item sizes ASSUMED; CFD must rank A, B and baseline.</div>
<h2><span class="tag">SECTION 3</span><br>Power, links, cold</h2>
<p>Engine pack 4S1P P28A: 27.3 Wh needed (28.5 W ASSUMED pump/ECU, three relights 6.2 Wh, reheat 0.75 Wh) against 34.7 Wh usable (margin 1.27). Avionics packs unchanged at 37.3 Wh against 38.9 Wh (1.04). Racetrack within 15 km: ELRS 900 MHz 1 W has +32 dB; DJI O4 needs the tracker with a 14 dBi patch (about +5 dB after derate); the 1.3 GHz fallback is dropped. Skin recovery temperature at M1.05, 9 km is about +8 &deg;C; descent soaks cold, so packs get 10 mm foam, no heater.</p>
<footer><span class="wm">Benny</span> &middot; 2026-12-22 &middot; REV G.0 &middot; avionics_f/</footer></main></body></html>"""
page = page % (css, t(["Id", "Item", "kg", "Basis"], [(a, b, "%+.3f" % c, d) for a, b, c, d in DEL]), sub, sub*LB, sub-0.30, img("fig9_g0_engine_controller.png"), img("fig8_g0_package.png"))
open(os.path.join(OUT, "SSRC1_RevG0_Avionics_Update.html"), "w").write(page)
print("ok", round(sub, 3))
