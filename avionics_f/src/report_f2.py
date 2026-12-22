"""Rev F.2 update report (HTML, Benny brand light) + PARTS_F2.md + RANGE_TESTS.md + workbook sheets. python3 avionics_f/src/report_f2.py (after f2.py, figs_f2.py)"""
import base64, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import f2 as F
from model import *
import data as D
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill
LB = 2.20462
def img(n): return "data:image/png;base64," + base64.b64encode(open(os.path.join(ROOT, "avionics_f", "figs", n), "rb").read()).decode()
# ---------------- parts with prices ----------------
P = [ # ref, item, part number, qty, unit USD, price basis, source
 ("SV-1", "Canard, inboard elevon actuators", "9imod BLS-HV70KG-180", 4, 57.99, "HobbyKing listing, in stock", "https://hobbyking.com/9imod-bls-hv70kg-180-hv-10-15v-waterproof-180-mg-metal-cased-digital-brushless-car-truck-robotic-servo-70kg-0-09sec-83g.html"),
 ("SV-2", "Outboard elevon and chute-door actuators", "Volz DA 15-N-12-BLDC-250", 3, 600.0, "ASSUMED, quote required", "https://www.unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-15-N-Datasheet.pdf"),
 ("SV-F", "Fallback actuator (not bought unless BT-01..03 fail)", "Volz DA 26-30-5024", 0, 1800.0, "ASSUMED, quote required", "https://www.unmannedsystemstechnology.com/wp-content/uploads/2016/01/DA-26-Datasheet.pdf"),
 ("BAT", "Li-ion cells, avionics 2 x 3S + engine 4S (option D)", "Molicel INR21700-P42A", 10, 6.99, "18650 Battery Store, listing sold out", "https://www.18650batterystore.com/products/molicel-p42a"),
 ("FC", "Flight controller set", "CubePilot Cube Orange+ Mini Set", 1, 430.0, "RobotShop CA$599.40 converted at 0.72 (ASSUMED rate)", "https://ca.robotshop.com/products/cube-orange-mini-set"),
 ("GNSS", "GNSS receivers", "Matek SAM-M10Q-5883", 2, 40.99, "RaceDayQuads listing (sold out)", "https://www.racedayquads.com/products/matek-sam-m10q-5883-gnss-gps-module"),
 ("FPV", "FPV air unit with camera", "DJI O4 Air Unit Pro", 1, 229.0, "DJI store, out of stock", "https://store.dji.com/product/dji-o4-air-unit-pro"),
 ("FPV-G", "Goggles", "DJI Goggles N3", 1, 0.0, "price not fetched", "https://www.dji.com/o4-air-unit/specs"),
 ("BEC", "5.3 V logic buck", "Pololu D24V22F5 (item 2858)", 2, 26.95, "Pololu page", "https://www.pololu.com/product/2858"),
 ("RET", "Retract (gear thread owns, listed for the electrical interface)", "JP Hobby ER-200 15 mm alloy retract (JPH-ER-200-15mmL(O)85)", 3, 179.99, "FanJets USA page, 234 g each, 5-8.4 V", "https://fanjetsusa.com/product/jp-hobby-er-200-15mm-alloy-electric-retract-85/"),
 ("RET-C", "Retract controller and brake module", "JP Hobby ER-200 V1-D controller (SKU ER-150JP)", 1, 54.95, "Gator RC, 50 g, 7.4-8.4 V input", "https://www.gator-rc.com/products/jp-hobby-er-200-v1d-tricycle-retract-controller-brake-module"),
 ("RET-B", "8 V buck for the retract controller, 10 A class", "COTS adjustable buck, select and verify (not chosen)", 1, 30.0, "ASSUMED", "to select; controller range 7.4-8.4 V"),
 ("RX9", "ELRS 900 MHz receivers", "Happymodel ES900RX", 2, 25.0, "ASSUMED", "https://www.expresslrs.org/"),
 ("RX24", "ELRS 2.4 GHz receiver", "Happymodel EP1", 1, 15.0, "ASSUMED", "https://www.expresslrs.org/"),
 ("ADN", "Air-data sensing, 2 nodes (4 sensors + 2 MCU boards)", "TE MS5803-14BA breakouts + STM32 DroneCAN board", 2, 80.0, "ASSUMED", "TE MS5803-14BA datasheet"),
 ("FTS", "Flight-termination board", "Arduino Pro Mini 5 V ATmega328P + MOSFETs on perfboard", 1, 30.0, "ASSUMED", "arduino.cc Pro Mini"),
 ("PDB", "Power board", "LTC4359 ideal diodes, shunts, fuses on perfboard/PCB", 1, 60.0, "ASSUMED", "ADI LTC4359 datasheet"),
 ("ENC", "Canard shaft encoders", "ams AS5600 boards + magnets", 2, 8.0, "ASSUMED", "ams AS5600 datasheet"),
 ("HARN", "Wire, connectors, sleeve", "M22759/32 ETFE wire, JST GH, Micro-Fit 3.0, XT30, micro-D 15", 1, 150.0, "ASSUMED", "NEPP M22759/32; vendor catalogs"),
 ("GA", "Ground antenna set 5.8 GHz patch + helical", "COTS 5.8 GHz RHCP patch 14 dBi + helical", 1, 60.0, "ASSUMED", "vendor at order"),
]
tot = sum(q*u for _, _, _, q, u, _, _ in P)
pr = [(a, b, c, q, "%.2f" % u, "%.0f" % (q*u), bs, src) for a, b, c, q, u, bs, src in P]
sourced = sum(q*u for _, _, _, q, u, bs, _ in P if "ASSUMED" not in bs and "not fetched" not in bs)
md = "# Parts list with sources and prices (Rev F.2 avionics)\n\nPrices in USD. Basis column says whether the price was read from a page (sourced) or is an ASSUMED estimate needing a quote.\n\n| Ref | Item | Part number | Qty | Unit $ | Total $ | Price basis | Source |\n|---|---|---|---|---|---|---|---|\n" + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in pr) + "\n\n**Total about $%.0f**, of which $%.0f is sourced from a retail page and the rest ASSUMED. Part-number status for connectors and sensors: see PARTS.md.\n" % (tot, sourced)
open(os.path.join(ROOT, "avionics_f", "PARTS_F2.md"), "w").write(md)
RANGE = [
 ("RT-01 Video range walk", "Ground station on a 2 m mast with the 14 dBi patch; aircraft on a pole 1.5 m up with the dorsal fairing, engine off, all radios on. Walk to 500 m steps out to 2 km in open ground; record video LQ, goggles bitrate, ELRS LQ and RSSI, GNSS C/N0 each step.", "Pass: no video drop to 2 km; margin trend extrapolates to >= 4.7 km."),
 ("RT-02 Interference", "Repeat RT-01 at 500 m with each combination of ELRS 900, ELRS 2.4, DJI video and GNSS on and off; log GNSS C/N0 and ELRS LQ.", "Pass: GNSS C/N0 drop <= 3 dB-Hz, ELRS LQ drop <= 5 points, video unaffected."),
 ("RT-03 Flight range (subsonic)", "Chase or orbit flight on the test airframe (or a surrogate on the same radios) at 1, 2, 3, 5, 8 km slant; log link quality and compare with the TBL 9.2 predictions.", "Pass: measured margin within 6 dB of prediction; video usable to 5 km."),
 ("RT-04 Doppler and attitude", "Fast surrogate pass (>= 150 kt) at 1-2 km: record video packet loss during roll and pitch manoeuvres with dorsal antennas.", "Pass: video continuous; note antenna shadowing in roll 90 deg."),
 ("RT-05 Instruments view check", "Fly the ground program against flight-computer MAVLink during a taxi and a flight: compare each displayed value with the log.", "Pass: all values within instrument tolerance; alpha limiter and fault banners fire on injected faults (HIL)."),
 ("RT-06 Engine battery start sag", "Bench: start the JetCat P1000-PRO from the candidate pack (3S1P shared vs 4S1P dedicated) at full state of charge and at 30 %; scope the ECU supply during starter spin-up and idle.", "Pass: ECU supply stays >= 10.5 V through start (JetCat floor 10 V). 3S shared must pass at 30 % charge to keep option E2."),
]
open(os.path.join(ROOT, "avionics_f", "RANGE_TESTS.md"), "w").write("# Range and system tests (Rev F.2 avionics)\n\nBench tests BT-01 to BT-10 are in BENCH_TESTS.md.\n\n" + "\n\n".join("## %s\n**Procedure.** %s\n\n**Criterion.** %s" % r for r in RANGE) + "\n")
# ---------------- workbook ----------------
wbp = os.path.join(ROOT, "avionics_f", "SSRC1_RevF_Avionics_Workbook.xlsx"); wb = load_workbook(wbp)
for n in ("Parts_F2", "F2_canard", "F2_engine_pack", "F2_mass_rows", "F2_savings", "Range_tests"):
    if n in wb.sheetnames: del wb[n]
def sheet(name, head, rows):
    ws = wb.create_sheet(name); ws.append(head)
    for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="2F6FEB")
    for r in rows: ws.append(list(r))
    return ws
ws = sheet("Parts_F2", ["Ref", "Item", "Part number", "Qty", "Unit USD", "Total USD", "Price basis", "Source"], [(a, b, c, q, u, None, bs, s) for a, b, c, q, u, bs, s in P])
for i in range(2, ws.max_row+1): ws["F%d" % i] = "=D%d*E%d" % (i, i)
sheet("F2_canard", ["Option", "kg", "Peak N m", "Hold deg at 50 kPa", "Covers 6 deg", "Covers 10 deg", "Low-q 20 deg ok"], [(o["option"], o["kg"], round(o["peak_Nm"], 1), round(o["hold_deg_50kPa"], 1), o["covers_6deg"], o["covers_10deg"], o["low_q_ok"]) for o in F.options])
sheet("F2_engine_pack", ["Id", "Option", "Mass kg", "Energy need Wh", "Usable Wh", "Risk"], [(e["id"], e["name"], round(e["mass"], 3), round(e["need_Wh"], 1), round(e["usable_Wh"], 1), e["risk"]) for e in F.eng_opts])
ws = sheet("F2_mass_rows", ["Bill row", "F.2 bill kg", "Recommended kg", "Delta kg", "Note"], [(a, b, c, None, n) for a, b, c, n in F.ROWS])
for i in range(2, ws.max_row+1): ws["D%d" % i] = "=C%d-B%d" % (i, i)
sheet("F2_savings", ["Id", "Saving", "kg", "Risk", "Owner"], F.SAV)
sheet("Range_tests", ["Test", "Procedure", "Criterion"], RANGE)
wb.save(wbp)
# ---------------- HTML ----------------
def t(head, rows): return "<table><thead><tr>" + "".join("<th>%s</th>" % h for h in head) + "</tr></thead><tbody>" + "".join("<tr>" + "".join("<td>%s</td>" % c for c in r) + "</tr>" for r in rows) + "</tbody></table>"
css = open(os.path.join(ROOT, "avionics_f", "SSRC1_RevF_Avionics_Report.html")).read().split("<style>")[1].split("</style>")[0]
oc = t(["Canard servo option", "kg", "Peak N&middot;m", "Holds deg at 50 kPa", "6&deg; corner", "10&deg; case", "20&deg; low q"], [(o["option"], "%.3f" % o["kg"], "%.1f" % o["peak_Nm"], "%.1f" % o["hold_deg_50kPa"], "yes" if o["covers_6deg"] else "no", "yes" if o["covers_10deg"] else "no", "yes" if o["low_q_ok"] else "no") for o in F.options])
et = t(["Id", "Engine supply option", "Mass kg (lb)", "Need Wh", "Usable Wh", "Risk"], [(e["id"], e["name"], "%.3f (%.2f)" % (e["mass"], e["mass"]*LB), "%.1f" % e["need_Wh"], "%.1f" % e["usable_Wh"], e["risk"]) for e in F.eng_opts])
mt = t(["Bill row", "F.2 bill kg", "This thread kg", "Delta kg", "Note"], [(a, "%.3f" % b, "%.3f" % c, "%+.3f" % (c-b), n) for a, b, c, n in F.ROWS] + [("<b>Total of listed rows</b>", "%.3f" % F.bill, "%.3f" % F.mine, "%+.3f" % (F.mine-F.bill), "option D engine pack included; with E2 the delta is %+.3f" % (F.mine-F.bill-0.12))])
st = t(["Id", "Saving", "kg (lb)", "Risk", "Owner"], [(a, b, "%+.3f (%+.2f)" % (c, c*LB), r, o) for a, b, c, r, o in F.SAV])
sv_safe = sum(c for a, b, c, r, o in F.SAV if r in ("L", "M") and a not in ("A7", "A8")); sv_all = sum(c for a, b, c, r, o in F.SAV if a not in ("A7", "A8"))
pt = t(["Ref", "Item", "Part number", "Qty", "Unit $", "Total $", "Price basis", "Source"], [(a, b, c, q, u, tt, bs, '<a href="%s">link</a>' % s if s.startswith("http") else s) for a, b, c, q, u, tt, bs, s in pr])
rt = t(["Test", "Procedure", "Criterion"], RANGE)
pagetxt = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SSRC-1 Rev F.2 avionics update</title><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet"><style>%s</style></head><body><main>
<div class="tag">SSRC-1 REV F.2 &middot; AVIONICS UPDATE</div><h1>Avionics, servos and power on the Rev F.2 baseline</h1><div class="wm">Benny</div><div class="rule"></div><span class="pill">DRAFT</span><span class="pill">REV F.2</span><span class="pill">2026-12-22</span>
<p>Baseline: branch claude/project-thread-ayqwgu b0fae18 (fuselage 2.5 m, bill 27.52 kg, 3.29 kg over after growth). Earlier Rev F.0 report: <code>SSRC1_RevF_Avionics_Report.html</code>. <b>Findings that change the bill:</b> the F.2 avionics rows are optimistic by <b>%+.2f kg</b> (E2 engine battery sharing kept) to <b>%+.2f kg</b> (dedicated engine pack): FPV (+0.060), chute-door servo (+0.030), BECs (bill 0.004, real 0.024) and the harness are not all in the rows. The shared engine battery (E2) is high risk: JetCat P1000-PRO needs 10&ndash;35 V and a 3S pack sags below that under starter load.</p>
<h2><span class="tag">SECTION 1</span><br>Canard 0.068 m&sup2; servo</h2>
<p>Hinge torque from structlight/CANARD_F2.md (both panels, CFD &times;1.3, CP &plusmn;0.07 MAC): mission 2.78, 6&deg; corner 5.47, 10&deg; flutter case 7.75 N&middot;m (%.2f N&middot;m per degree). With SF 1.25 a <b>single DA 26 (5.0 N&middot;m)</b> holds %.1f&deg; above 50 kPa (the F.2 4.4&deg; cap) and covers neither the 6&deg; corner nor the 10&deg; case. <b>Two HV70 (one per panel, %.3f kg)</b> give %.1f N&middot;m total, hold %.1f&deg;, cover the 6&deg; and 10&deg; cases and the 20&deg; low-q torque (3.4 N&middot;m), and weigh %.3f kg less than one DA 26. They also remove the single shaft that has to cross the 82 mm inlet duct (see Rev F.0 report, sec. 5). Recommendation: <b>two HV70, one per panel</b>, with the bench gates BT-01 to BT-03.</p>%s<div class="fn">TBL 1.1 Canard servo options. HV70 peak 65 kg&middot;cm at 12 V (listing). Sources: CANARD_F2.md, datasheets.</div>
<h2><span class="tag">SECTION 2</span><br>Power, energy and the engine battery</h2>
<p>Flight load %.1f W average (servo idle is 4 &times; 0.4 A: about 19 W), %.1f Wh for 25 min, %.1f Wh at 1.5&times; reserve against %.1f Wh usable per 3S1P P42A pack: margin <b>%.2f</b>. Retract cycle %.1f Wh (ER-200 current unpublished, ASSUMED 4 A at 8 V), chute door negligible. ER-200 needs 5&ndash;8.4 V and its controller 7.4&ndash;8.4 V, so the gear sits on an <b>8 V buck</b> off the 12 V bus. JetCat ECU and starter: 10&ndash;35 V (data sheet V1.2); ECU and pump current are <b>not published</b> (ASSUMED 3.5 A at 14.8 V = %.0f W, %.1f Wh per flight, starter %.1f Wh).</p>%s<div class="fn">TBL 2.1 Engine supply options. Option D adds 0.120 kg to the F.2 bill rows but removes P02 (0.45 kg): net against the original Rev E bill it saves 0.130 kg. BT-11 / RT-06 decides whether E2 survives.</div>
<img src="%s"><div class="fn">FIG 4.1 Power tree.</div>
<h2><span class="tag">SECTION 3</span><br>Wiring diagrams</h2><img src="%s"><div class="fn">FIG 5.1 Signal wiring. Pin by pin in WIRING.md.</div><img src="%s"><div class="fn">FIG 6.1 Equipment placement, nose gear bay x 0.04&ndash;0.34 m next to the pod at x 0.40&ndash;0.92 m. Nothing of the avionics sits inside the gear bay.</div><img src="%s"><div class="fn">FIG 7.1 Harness routing. Avionics harness at 2.5 m: %.3f kg (bill Y92 0.340). Gear and chute wiring (retract 3.2 m, chute 1.9 m, about %.3f kg) belongs to bill row G11 (0.074).</div>
<h2><span class="tag">SECTION 4</span><br>Mass rows against the F.2 bill</h2>%s<div class="fn">TBL 4.1 Avionics rows. Negative delta saves.</div>
<h2><span class="tag">SECTION 5</span><br>Every further saving found</h2>%s<div class="fn">TBL 5.1 Savings. Low and medium risk (excluding A8 and A7): %+.3f kg; including high-risk A4 and A5: %+.3f kg. The avionics block is only 2.0 kg, so it cannot close the 3.3 kg gap alone: the rest has to come from structure, engine and gear.</div>
<h2><span class="tag">SECTION 6</span><br>Parts, sources and prices</h2>%s<div class="fn">TBL 6.1 Parts list. Total about $%.0f, of which $%.0f is read from a page (others ASSUMED, need quotes). Full file: PARTS_F2.md.</div>
<h2><span class="tag">SECTION 7</span><br>Bench and range tests</h2><p>Bench: BT-01 backlash, BT-02 stiffness, BT-03 bandwidth, BT-04 rate, BT-05 current and thermal, BT-06 pack energy, BT-07 failover, BT-08 latency, BT-09 FPV power/thermal, BT-10 FPV range (BENCH_TESTS.md). Range and system tests:</p>%s<div class="fn">TBL 7.1 Range tests (RANGE_TESTS.md).</div>
<footer><span class="wm">Benny</span> &middot; 2026-12-22 &middot; REV F.2 &middot; avionics_f/</footer></main></body></html>"""
d_e2 = F.mine-F.bill-0.12
pagetxt = pagetxt % (css, d_e2, F.mine-F.bill, F.PER_DEG, F.options[0]["hold_deg_50kPa"], 0.166, F.options[2]["peak_Nm"], F.options[2]["hold_deg_50kPa"], 0.270-0.166, oc, F.P_avg, F.E_av, F.E_need_av, F.packs["3S1P P42A"]["Wh_use"], F.packs["3S1P P42A"]["Wh_use"]/F.E_need_av, F.E_gear, F.P_eng, F.E_eng_flight, F.E_start, et, img("fig4_power_tree.png"), img("fig5_signal_wiring.png"), img("fig6_layout_side.png"), img("fig7_harness_routing.png"), F.H_total, F.gear_chute_kg, mt, st, sv_safe, sv_all, pt, tot, sourced, rt)
open(os.path.join(ROOT, "avionics_f", "SSRC1_RevF2_Avionics_Update.html"), "w").write(pagetxt)
print("ok total $%.0f sourced $%.0f safe %.3f all %.3f" % (tot, sourced, sv_safe, sv_all))
