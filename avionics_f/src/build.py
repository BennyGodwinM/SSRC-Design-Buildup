"""Build Rev F avionics outputs: python3 avionics_f/src/build.py  (after levers.py). Writes xlsx, figures, html, md under avionics_f/."""
import json, os, sys, math, datetime
sys.path.insert(0, os.path.dirname(__file__))
import levers as LV
import fpv as FP
from model import *
import data as D
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
R = LV.RES_JSON; FIG = os.path.join(ROOT, "avionics_f", "figs"); os.makedirs(FIG, exist_ok=True)
LB = 2.20462; IN = 1/25.4
def us(kg): return "%.3f kg (%.2f lb)" % (kg, kg*LB)
# ---------- packaging numbers ----------
vol = {i[0]: i[2]*i[3]*i[4]*i[5]/1000.0 for i in D.ITEMS}            # cm3
V_items = sum(vol.values()); V_install = V_items*1.5                   # packing/clearance factor 1.5 ASSUMED
fuel_kg = V_install/1000*0.8
thin = [i for i in D.ITEMS if i[5] > D.NET_RADIAL_MM]
pod = dict(x0=0.40, x1=0.92, width_mm=70.0, h_fc_mm=D.ITEMS[0][5]-D.NET_RADIAL_MM+2.0, h_pack_mm=D.ITEMS[1][5]-D.NET_RADIAL_MM+2.0)
r_oml_x = lambda x: 0.0764+(0.0893-0.0764)*(x-0.4)/0.3 if x < 0.7 else 0.0893+(x-0.7)*0.0437/1.0   # coarse
dA_fc = pod["width_mm"]*pod["h_fc_mm"]; dA_pk = pod["width_mm"]*pod["h_pack_mm"]
q = 52e3; dD = (q*dA_fc*1e-6*0.12, q*dA_fc*1e-6*0.25)
# wing thickness at servo
semi, cr, ct = 0.3162, 0.7187, 0.0719; tanL = (cr-ct)/semi
def tmax(y): return 0.04*(cr-tanL*y)*1000
tw = {y: tmax(y) for y in (0.12, 0.15, 0.20, 0.25)}
# ---------- figures (brand light) ----------
BL, AM, TE, CO, VI = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#E3E5E9", "axes.linewidth": 0.8, "axes.grid": True, "grid.color": "#E3E5E9", "grid.linewidth": 0.6, "axes.axisbelow": True})
L = [l for l in R["levers"] if l["id"] not in ("L1b", "L3b")]
fig, ax = plt.subplots(figsize=(8.2, 3.9)); SH={"L1":"Servos to HV70 (canard split)","L2":"Packs 7S to 3S P42A (21700)", "L8":"FPV O4 Pro + fairing (new)","L2b":"BECs 12 V","L3":"GNSS to SAM-M10Q x2","L4":"Hardware line double count","L5":"Elevon lead (pending DLM)","L6b":"2nd canard encoder","L6":"Cube mini carrier","L7":"Harness (new, missing)"}; names = [l["id"] + "  " + SH[l["id"]] for l in L]; vals = [l["dkg"] for l in L]
ax.barh(names[::-1], vals[::-1], color=[BL if v < 0 else CO for v in vals[::-1]]); ax.axvline(0, color="#0B0C0E", lw=0.8)
ax.set_xlabel("mass change vs Rev E.6 bill (kg), negative saves", family="monospace", fontsize=8); ax.tick_params(labelsize=7)
fig.text(0.01, 0.01, "Source: avionics_f/out/levers.json; harness is an addition missing from the bill.", fontsize=6.5, family="monospace", color="#5B6068"); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig1_levers.png"), dpi=170); plt.close(fig)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for k, c, off in (("DA26", CO, 0), ("DA22H", VI, 0), ("DA15N", TE, 0), ("HV70", BL, 0)):
    s = SERVOS[k]; pk = s["peak"]; ax.scatter(s["kg"]*1000, pk, s=90, color=c, zorder=3); ax.annotate(s["name"].replace("9imod ", "").replace("Volz ", ""), (s["kg"]*1000, pk), textcoords="offset points", xytext=(6, 4), fontsize=7)
for lab, v, c in (("canard panel x1.25", REQ["canard"]/2 if False else REQ["canard"], AM), ("inboard elevon x1.25", REQ["elevon_in"], CO), ("outboard x1.25", REQ["elevon_out"], TE)):
    ax.axhline(v, color=c, ls="--", lw=0.9); ax.text(285, v+0.08, lab+" %.1f N m" % v, fontsize=7, color=c, ha="right")
ax.set_xlabel("mass (g)", family="monospace", fontsize=8); ax.set_ylabel("peak torque (N m)", family="monospace", fontsize=8); ax.set_xlim(0, 290); ax.tick_params(labelsize=7)
fig.text(0.01, 0.01, "Source: manufacturer datasheets / listings (see parts table). HV70 at 12 V.", fontsize=6.5, family="monospace", color="#5B6068"); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig2_servos.png"), dpi=170); plt.close(fig)
# ---------- workbook ----------
wb = Workbook(); hdr = Font(bold=True, color="FFFFFF"); fill = PatternFill("solid", fgColor="2F6FEB")
def sheet(name, head, rows, widths=None):
    ws = wb.create_sheet(name); ws.append(head)
    for c in ws[1]: c.font = hdr; c.fill = fill; c.alignment = Alignment(wrap_text=True)
    for r in rows: ws.append(list(r))
    for i, w in enumerate(widths or [], 1): ws.column_dimensions[chr(64+i)].width = w
    return ws
wb.remove(wb.active)
ws = sheet("Levers", ["ID", "Lever", "dkg (neg = saves)", "dlb", "Risk", "Confidence", "Evidence", "Needs"], [(l["id"], l["name"], round(l["dkg"], 4), None, l["risk"], l["confidence"], l["evidence"], l["needs"]) for l in R["levers"]], [6, 70, 14, 8, 40, 12, 80, 60])
for i in range(2, ws.max_row+1): ws["D%d" % i] = "=C%d*2.20462" % i
n = ws.max_row+2; ws["B%d" % n] = "Selected set L1,L2,L2b,L3,L4,L5,L6,L6b (gross)"; ws["C%d" % n] = "=SUMPRODUCT((A2:A%d<>\"L1b\")*(A2:A%d<>\"L3b\")*(A2:A%d<>\"L7\")*C2:C%d)" % (ws.max_row, ws.max_row, ws.max_row, ws.max_row)
ws["B%d" % (n+1)] = "Plus harness (L7)"; ws["C%d" % (n+1)] = "=C%d+SUMIF(A2:A%d,\"L7\",C2:C%d)" % (n, ws.max_row, ws.max_row)
sheet("Servos", ["Key", "Servo", "kg", "Peak N m", "Vmin", "Vmax", "Backlash deg", "Idle A", "Stall A", "Thickness mm", "Verified", "Source"],
      [(k, s["name"], s["kg"], round(s["peak"], 2), s["Vmin"], s["Vmax"], s["backlash_deg"], s["I_idle"], s["I_stall"], s["thick_mm"], s["verified"], SRC[s["src"]]) for k, s in SERVOS.items()], [8, 28, 8, 10, 6, 6, 10, 8, 8, 12, 40, 90])
sheet("Torque_need", ["Role", "Worst torque N m", "x1.25 SF", "Basis"], [("canard (total, 6 deg limit)", CAN_T["limit6deg"], REQ["canard"], "canard/REPORT: CP +/-0.07 MAC, CFD x1.3; two panels share, each servo needs half"), ("canard 10 deg M1.3", CAN_T["M1.3_10deg"], SF*CAN_T["M1.3_10deg"], "outside the M1.1 envelope"), ("inboard elevon", ELEV_IN_T, REQ["elevon_in"], SRC["PANELS"]), ("outboard elevon", ELEV_OUT_T, REQ["elevon_out"], "DA 15-N peak 0.6 holds only %.1f deg at 50 kPa worst case" % (0.6/SF/(PER_DEG_WORST*SH_OUT)))], [34, 16, 12, 100])
en = R["energy"]
sheet("Power", ["Item", "Value", "Unit", "Note"], [("Servo HV70 x4 avg", round(en["servo_hv70_W"], 1), "W", "idle spec 0.40 A + 0.93 A per N m, avg torque 20 % of worst (ASSUMED)"), ("Servo DA 15-N x2 avg", round(en["servo_da15_W"], 1), "W", ""), ("Logic avg (incl. 88 % BEC)", round(en["logic_W"], 1), "W", ""), ("Total average", round(en["P_avg"], 1), "W", ""), ("Peak (45 % stall)", round(en["P_pk"], 1), "W", ""), ("Flight time (taxi + flight)", round(R["T_flight_h"]*60), "min", "pre-flight on ground umbilical"), ("Energy flight", round(R["E_flight"], 1), "Wh", ""), ("Reserve factor", LV.RES, "-", ""), ("Energy need per pack (alone)", round(R["E_need"], 1), "Wh", ""), ("Pack 3S1P P28A usable (3.4 V/cell, 90 %)", round(R["packs"]["(3, 1)"]["Wh_use"], 1), "Wh", "margin = usable/need"), ("Margin", round(R["packs"]["(3, 1)"]["Wh_use"]/R["E_need"], 2), "-", "ZERO margin: see report"), ("Sag at 12 A", round(R["sag_V"], 2), "V", "25 mohm per cell ASSUMED")], [44, 10, 8, 80])
sheet("Logic_loads", ["Load", "Avg W", "Peak W"], LOGIC_AVG if False else [(a, b, c) for a, b, c in LOGIC_AVG], [50, 10, 10])
H = R["harness"]
sheet("Harness", ["ID", "From", "To", "Length m", "Conductors (AWG x n)", "kg (incl 20 % allowance)", "Note"], [(r["id"], r["frm"], r["to"], r["length_m"], str(r["cond"]), round(r["kg"], 4), r["note"]) for r in H["rows"]], [6, 22, 40, 10, 24, 14, 50])
sheet("Pins", ["Connector", "Pin", "Signal", "AWG", "To", "Note"], D.PINS, [34, 8, 50, 8, 34, 60])
sheet("Sensors", ["Sensor", "Hardware", "Use", "Failure management"], D.SENSORS, [24, 46, 40, 110])
sheet("FMEA", ["Item", "Mode", "Effect", "Detection", "Mitigation", "Severity"], D.FMEA, [32, 28, 50, 24, 70, 12])
sheet("Bench", ["Test", "Procedure", "Pass/fail"], D.BENCH, [26, 110, 70])
ws = sheet("Parts", ["Ref", "Item", "Part number", "Qty", "kg each", "kg total", "Datasheet / source", "Status"], [(p[0], p[1], p[2], p[3], p[4], None, p[5], p[6]) for p in D.PARTS], [10, 36, 50, 6, 9, 9, 80, 60])
for i in range(2, ws.max_row+1): ws["F%d" % i] = "=D%d*E%d" % (i, i)
sheet("FPV_link", ["Case", "Slant km", "FSPL dB", "Margin dB (DJI 15 km claim, 10 dB derate)"], [(r["case"], round(r["d_km"], 1), round(r["fspl_dB"], 1), round(r["margin_dB"], 1)) for r in FP.rows], [44, 10, 10, 40])
sheet("FPV_camera", ["x_cam m", "height m", "mode", "tilt deg", "canard down deg", "canard side deg", "half V deg", "half H deg", "canard in view"], [(c["x_c"], c["dz"], c["mode"], c["tilt"], round(c["canard_down_deg"], 1), round(c["canard_side_deg"], 1), round(c["half_v"], 1), round(c["half_h"], 1), c["canard_in_view"]) for c in FP.cam], [9, 9, 30, 9, 14, 14, 10, 10, 14])
sheet("COTS", ["Item", "Pick", "Class", "Note / action"], D.COTS, [34, 52, 34, 100])
sheet("Packaging", ["ID", "Item", "Qty", "L mm", "W mm", "H mm", "kg each", "Vol cm3 (each x qty)", "Source"], [(i[0], i[1], i[2], i[3], i[4], i[5], i[6], round(i[2]*i[3]*i[4]*i[5]/1000, 1), i[7]) for i in D.ITEMS] + [("", "Servos:", "", "", "", "", "", "", "")] + [(s[0], s[1], 1, s[2], s[3], s[4], 0, round(s[2]*s[3]*s[4]/1000, 1), s[5]) for s in D.SERVO_ENV], [8, 60, 5, 8, 8, 8, 9, 14, 90])
wb.save(os.path.join(ROOT, "avionics_f", "SSRC1_RevF_Avionics_Workbook.xlsx"))
# ---------- markdown ----------
def tbl(head, rows): return "| " + " | ".join(head) + " |\n|" + "---|"*len(head) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows)
open(os.path.join(ROOT, "avionics_f", "BENCH_TESTS.md"), "w").write("# Bench-test procedures (Rev F avionics)\n\n" + "\n\n".join("## %s\n**Procedure.** %s\n\n**Criterion.** %s" % b for b in D.BENCH) + "\n")
open(os.path.join(ROOT, "avionics_f", "WIRING.md"), "w").write("# Wiring, harness and pin list (Rev F)\n\n## Harness runs\n" + tbl(["ID", "From", "To", "m", "Conductors", "g", "Note"], [(r["id"], r["frm"], r["to"], r["length_m"], r["cond"], round(r["kg"]*1000, 1), r["note"]) for r in H["rows"]]) + "\n\nWire g/m: %s. Totals: wire %.3f kg, coax %.3f, connectors %.3f, sleeve %.3f, total **%.3f kg**.\n\n## Connector and pin list\n" % ({a: round(g, 2) for a, g in H["g_per_m"].items()}, H["wire_kg"], H["coax_kg"], H["conn_kg"], H["sleeve_kg"], H["total_kg"]) + tbl(["Connector", "Pin", "Signal", "AWG", "To", "Note"], D.PINS) + "\n")
open(os.path.join(ROOT, "avionics_f", "PARTS.md"), "w").write("# Parts list with part numbers (Rev F avionics)\n\nStatus column says what was verified. 'listing' means retailer page only; 'catalog PN' means a real series part number to be confirmed against the vendor drawing at order.\n\n" + tbl(["Ref", "Item", "Part number", "Qty", "kg each", "Source", "Status"], D.PARTS) + "\n")
sel = [l for l in R["levers"] if l["id"] not in ("L1b", "L3b")]
pk = R["packs"]["(3, 1)"]
json.dump(dict(items_cm3=vol, V_items=V_items, V_install=V_install, fuel_kg_equiv=fuel_kg, pod=pod, wing_tmax_mm=tw, drag_N=dD), open(os.path.join(OUT, "packaging.json"), "w"), indent=1)
print("V_items %.0f cm3 install %.0f cm3 = %.3f kg fuel; pod fc %.0f mm pack %.0f mm; dD %s; wing t %s" % (V_items, V_install, fuel_kg, pod["h_fc_mm"], pod["h_pack_mm"], [round(x, 1) for x in dD], {k: round(v, 1) for k, v in tw.items()}))
