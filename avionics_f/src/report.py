"""HTML report (Benny brand, light) + PACKAGING.md. Run after build.py."""
import base64, os, sys, json, datetime
sys.path.insert(0, os.path.dirname(__file__))
import build as B
from build import *
def img(n): return "data:image/png;base64," + base64.b64encode(open(os.path.join(FIG, n), "rb").read()).decode()
def t(head, rows, cls=""):
    return "<table><thead><tr>" + "".join("<th>%s</th>" % h for h in head) + "</tr></thead><tbody>" + "".join("<tr>" + "".join("<td>%s</td>" % c for c in r) + "</tr>" for r in rows) + "</tbody></table>"
today = "2026-12-22"
sel = ["L1", "L2", "L2b", "L3", "L4", "L5", "L6", "L6b"]
lev_rows = [(l["id"], l["name"], "%+.3f (%+.2f lb)" % (l["dkg"], l["dkg"]*LB), l["risk"], l["evidence"], l["needs"]) for l in R["levers"]]
gross = R["gross"]; net = R["net_with_harness"]
pk = R["packs"]["(3, 1)"]
margin = pk["Wh_use"]/R["E_need"]
pkg_rows = [(i[0], i[1], i[2], "%.0f x %.0f x %.0f" % (i[3], i[4], i[5]), "%.1f x %.1f x %.1f" % (i[3]*IN, i[4]*IN, i[5]*IN), "%.0f" % (i[2]*i[3]*i[4]*i[5]/1000)) for i in D.ITEMS]
srv_rows = [(s[0], s[1], "%.1f x %.1f x %.1f" % (s[2], s[3], s[4]), s[5]) for s in D.SERVO_ENV]
css = """:root{--bg:#fff;--s:#F6F7F9;--b:#E3E5E9;--t:#0B0C0E;--m:#5B6068;--bl:#1F5FD0;--blf:#2F6FEB;--am:#A85F00}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t);font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif}main{max-width:980px;margin:0 auto;padding:40px 28px 80px}
h1{font:500 30px/1.2 'IBM Plex Serif',Georgia,serif;margin:6px 0 10px}h2{font:500 22px 'IBM Plex Serif',Georgia,serif;margin:44px 0 6px;border-top:1px solid var(--b);padding-top:18px}h3{font:600 15px 'IBM Plex Sans';margin:20px 0 4px}
.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--bl)}.pill{display:inline-block;border:1px solid var(--b);border-radius:99px;padding:1px 9px;font:11px 'IBM Plex Mono',monospace;color:var(--bl);margin-right:6px}
table{border-collapse:collapse;width:100%;margin:10px 0;font-size:12.5px}th{font:600 11px 'IBM Plex Mono',monospace;text-transform:uppercase;letter-spacing:.05em;color:var(--m);text-align:left;border-bottom:1px solid var(--t);padding:5px 6px}td{border-bottom:1px solid var(--b);padding:5px 6px;vertical-align:top}
.fn{font:11px 'IBM Plex Mono',monospace;color:var(--m)}img{max-width:100%}.k{font:600 26px 'IBM Plex Mono',monospace;color:var(--am)}.row{display:flex;gap:32px;flex-wrap:wrap;margin:14px 0}.row div{min-width:150px}footer{margin-top:50px;border-top:1px solid var(--b);padding-top:10px;color:var(--m);font:12px 'IBM Plex Mono',monospace}
.wm{font:700 14px 'Instrument Sans',system-ui,sans-serif;letter-spacing:-.025em;color:var(--t)}.rule{width:48px;height:1.5px;background:var(--blf);margin:8px 0 18px}.fade{animation:r .6s both}@keyframes r{from{opacity:0;transform:translateY(8px)}}@media(prefers-reduced-motion:reduce){.fade{animation:none}}"""
html = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SSRC-1 Rev F avionics, servos and power</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet"><style>%s</style></head><body><main>
<div class="tag">SSRC-1 REV F &middot; AVIONICS, SERVOS, POWER</div><h1>Lighter avionics, servos and power, build-ready</h1><div class="wm">Benny</div><div class="rule"></div>
<span class="pill">DRAFT</span><span class="pill">REV F.0</span><span class="pill">%s</span>
<div class="row"><div><div class="k">%+.2f lb</div><div class="fn">gross levers (%+.3f kg)</div></div><div><div class="k">+%.2f lb</div><div class="fn">harness missing from bill (+%.3f kg)</div></div><div><div class="k">%+.2f lb</div><div class="fn">net (%+.3f kg) vs 2.178 kg Y-row bill</div></div></div>
<p>Baseline is the Rev E.6 bill of mass avionics, servo and power rows (Y-rows, 2.178 kg / 4.80 lb). Every lever below is traced to a datasheet or a repo result. Two findings change the plan: <b>(1)</b> the bill has no wiring harness; bottom-up it is %s. <b>(2)</b> The avionics do not fit the fuselage as drawn: the skin-to-duct gap is 12 mm (0.47 in) and nothing in the set is thinner than 14.6 mm except small boards. Section 5 gives a packaging that fits.</p>
<h2 class="fade"><span class="tag">SECTION 1</span><br>Mass levers</h2>
<img src="%s" alt="lever chart"><div class="fn">FIG 1.1 Mass change by lever. Blue saves, coral adds. Source: avionics_f/out/levers.json.</div>
%s<div class="fn">TBL 1.1 Levers. Negative saves mass. L1b and L3b are fallbacks and are not in the gross sum.</div>
<h2><span class="tag">SECTION 2</span><br>Servo selection and torque</h2>
<p>Torque need uses the Rev E.6 numbers: canard 2.0 N&middot;m total at the 6 deg limit (two panels), inboard elevon %.2f N&middot;m at 3 deg and 50 kPa, outboard %.2f N&middot;m, all &times;1.25. DA 15-N holds only %.1f deg outboard at 50 kPa worst case, so the SAS q-schedule must cap the outboard panels at that value.</p>
<img src="%s" alt="servo chart" style="max-width:520px"><div class="fn">FIG 2.1 Peak torque vs mass; dashed lines are required peak torque with SF 1.25 (canard line is the total, each panel servo needs half). Sources: datasheets, listings.</div>
%s<div class="fn">TBL 2.1 Servo catalogue. Only Volz parts publish backlash. HV70 data is a retailer listing.</div>
<p><b>Recommendation.</b> Canard split into two independent panel servos (HV70, 0.166 kg total), inboard elevons HV70, outboard DA 15-N. The split removes the shaft that otherwise crosses the 82 mm duct (no route exists in the 12 mm annulus) and adds actuator redundancy. If bench tests BT-01 to BT-03 fail, fallback is Volz DA 26 at +0.478 kg or DA 22-30-4128 on the canard (needs 28 V).</p>
<h2><span class="tag">SECTION 3</span><br>Power and battery</h2>
%s<div class="fn">TBL 3.1 Power budget (SI). Servo draw is ASSUMED at 20%% of design torque on average. HV70 idle current is the listing value (0.4 A).</div>
<p>Each pack alone supplies %.1f Wh usable against %.1f Wh needed (25 min, 1.5&times;): margin <b>%.2f</b>. That is thin; the 35E cell is 8 A continuous against about 11 A peaks, so BT-06 must prove sag and heating. Options in order: use a ground umbilical for all pre-flight time (already assumed), measure real HV70 current (BT-05), or go to 4S1P (+0.05 kg per pack) with a 12 V buck; or Molicel P28A 3S2P (+0.16 kg per pack). Cutoff is 3.4 V/cell. The 12 V bus runs both servo types directly (HV70 10&ndash;15 V, DA 15-N 10&ndash;16 V).</p>
<h2><span class="tag">SECTION 4</span><br>Harness, pins and wiring</h2>
<p>%s. Full run table and %d-line connector and pin list: <code>WIRING.md</code> and the workbook (sheets Harness, Pins).</p>
%s<div class="fn">TBL 4.1 Harness runs (grams). Wire mass computed from NEPP M22759/32 finished diameters plus copper; +20%% for splices and lacing.</div>
<h2><span class="tag">SECTION 5</span><br>Packaging that fits</h2>
<p>Fuselage skin-to-duct gap: 12.0 mm at x 0.40&ndash;1.4 m, 6&ndash;8 mm aft (cadasm master). Net radial room after 1 mm skin and 1 mm clearance: 10 mm. Equipment installed volume with 1.5&times; packing: <b>%.0f cm&sup3; (%.1f in&sup3;)</b>, equal to %.2f kg of fuel at 0.8 kg/L if taken from the fuel annulus.</p>
%s<div class="fn">TBL 5.1 Equipment envelopes (mm and in) for the CAD thread. Items taller than 10 mm do not fit the annulus.</div>
<h3>Layout V (recommended): ventral equipment pod, x 0.40 to 0.92 m</h3>
<p>Pod 70 mm (2.8 in) wide centred on the belly. Forward half (x 0.40&ndash;0.62): flight computer stack, 24 mm (0.94 in) above the OML. Aft half (x 0.62&ndash;0.92): packs A and B side by side, 12 mm (0.47 in) above the OML. Smooth 8:1 fairing ramps front and rear. Added frontal area at the tallest section: %.0f mm&sup2; (%.2f in&sup2;). Wave and pressure drag estimate 10&ndash;22 N at M1.1, 4 km (1&ndash;2%% of drag, T/D &minus;0.01 to &minus;0.03). ASSUMED coefficients 0.12&ndash;0.25: <b>needs CFD</b>. Fuel is not displaced. The packs sit in the pod's cooler aft half; skin temperature is 52 C (125 F) at M1.1, 4 km (canard report), so an NTC and 3 mm insulation are required.</p>
<h3>Servo placement</h3>
%s<div class="fn">TBL 5.2 Servo envelopes. Wing max thickness (4%% t/c): %s mm. The HV70 (20 mm) needs a lower-surface blister of 3.5 mm at y = 0.15 m. DA 15-N (14.6 mm) fits flush up to y = 0.17 m; outboard of that the wing is thinner than the servo and needs a 2&ndash;4 mm blister.</div>
<p>Canard servos: one per panel in a 45 mm (1.8 in) long side pod at x 0.70&ndash;0.82, fairing 10 mm (0.4 in) proud of the OML at the canard root, stub shaft through the skin. This avoids the shaft crossing the duct. <b>Open for the canard thread:</b> the single-shaft design (PR #35, shaft at y = &plusmn;58 mm) cannot pass the 82 mm duct.</p>
<h3>If Layout V is rejected</h3>
<p><b>Volume request:</b> %.0f cm&sup3; of installed volume, with at least 35 mm (1.4 in) of radial depth over a 48 &times; 38 mm (1.9 &times; 1.5 in) footprint for the flight computer, and 22 mm (0.9 in) depth over 2 &times; (66 &times; 58 mm) for the packs. Alternative N (custom 8 mm flat pouch packs and a flat flight computer inside the annulus) costs %.2f kg of fuel and needs custom electronics; not recommended.</p>
<h2><span class="tag">SECTION 6</span><br>Sensors and failure management</h2>%s<div class="fn">TBL 6.1 Sensor list and failure management. Thresholds ASSUMED, to be proven in HIL fault injection.</div>%s<div class="fn">TBL 6.2 FMEA summary.</div>
<h2><span class="tag">SECTION 7</span><br>Bench-test procedures</h2>%s<div class="fn">TBL 7.1 Bench tests. Full text in BENCH_TESTS.md.</div>
<h2><span class="tag">SECTION 8</span><br>Parts list</h2>%s<div class="fn">TBL 8.1 Parts. Status says what was verified: DATASHEET, listing, catalog PN (confirm vs vendor drawing at order).</div>
<h2><span class="tag">SECTION 9</span><br>Open items</h2><ul><li>HV70 backlash, stiffness, idle current, life: all unknown until BT-01 to BT-05.</li><li>Pack margin is 1.0&times; at 1.5&times; reserve. Real servo current decides.</li><li>Lead L5 needs a DLM rerun on E.6 geometry; wing thread owns the hinge shift.</li><li>Pod and blister drag need CFD. Pod pack temperature needs a thermal run.</li><li>Cube mini-carrier mass, BEC masses and pack wrap mass are ASSUMED; weigh.</li><li>Boom M&amp;V source for speed: if it needs onboard 10+ Hz GNSS, keep one F9P (+0.050 kg).</li></ul>
<footer><span class="wm">Benny</span> &middot; %s &middot; REV F.0 &middot; avionics_f/</footer></main></body></html>"""
servo_tbl = t(["Servo", "kg", "Peak N&middot;m", "V", "Backlash deg", "Idle A", "Thick mm", "Status"], [(s["name"], "%.3f" % s["kg"], "%.1f" % s["peak"], "%d&ndash;%d" % (s["Vmin"], s["Vmax"]), s["backlash_deg"] or "unknown", s["I_idle"] or "-", s["thick_mm"], s["verified"]) for s in SERVOS.values()])
pow_tbl = t(["Item", "Value", "Unit"], [("Servo HV70 x4 average", "%.1f" % en["servo_hv70_W"], "W"), ("Servo DA 15-N x2 average", "%.1f" % en["servo_da15_W"], "W"), ("Logic average", "%.1f" % en["logic_W"], "W"), ("Total average", "%.1f" % en["P_avg"], "W"), ("Peak", "%.0f" % en["P_pk"], "W"), ("Energy, 25 min", "%.1f" % R["E_flight"], "Wh"), ("Need at 1.5x", "%.1f" % R["E_need"], "Wh"), ("Pack 3S1P usable", "%.1f" % pk["Wh_use"], "Wh"), ("Pack mass each", "%.3f (%.2f lb)" % (pk["kg"], pk["kg"]*LB), "kg"), ("Sag at 12 A", "%.2f" % R["sag_V"], "V")])
harn_tbl = t(["ID", "Run", "m", "g"], [(r["id"], r["frm"] + " to " + r["to"], r["length_m"], "%.1f" % (r["kg"]*1000)) for r in H["rows"]])
fm = t(["Item", "Mode", "Effect", "Detect", "Mitigation", "Sev"], D.FMEA)
sn = t(["Sensor", "Hardware", "Use", "Failure management"], D.SENSORS)
bt = t(["Test", "Procedure", "Criterion"], D.BENCH)
pt = t(["Ref", "Item", "Part number", "Qty", "kg each", "Source", "Status"], [(p[0], p[1], p[2], p[3], p[4], p[5][:80], p[6]) for p in D.PARTS])
wing_t = ", ".join("%.1f at y=%.2f" % (v, k) for k, v in B.tw.items())
page = html % (css, today, gross*LB, gross, H["total_kg"]*LB, H["total_kg"], net*LB, net, "%.3f kg (%.2f lb)" % (H["total_kg"], H["total_kg"]*LB), img("fig1_levers.png"), t(["ID", "Lever", "kg (lb)", "Risk", "Evidence", "Needs"], lev_rows), ELEV_IN_T, ELEV_OUT_T, 0.6/SF/(PER_DEG_WORST*SH_OUT), img("fig2_servos.png"), servo_tbl, pow_tbl, pk["Wh_use"], R["E_need"], margin,
                 "Harness %.3f kg: wire %.3f, coax %.3f, connectors %.3f, sleeving %.3f" % (H["total_kg"], H["wire_kg"], H["coax_kg"], H["conn_kg"], H["sleeve_kg"]), len(D.PINS), harn_tbl, B.V_install, B.V_install/16.387, B.fuel_kg,
                 t(["ID", "Item", "Qty", "L x W x H mm", "L x W x H in", "cm&sup3;"], pkg_rows), B.dA_fc, B.dA_fc/645.16, t(["ID", "Servo", "L x W x H mm", "Notes"], srv_rows), wing_t, B.V_install, B.fuel_kg, sn, fm, bt, pt, today)
open(os.path.join(ROOT, "avionics_f", "SSRC1_RevF_Avionics_Report.html"), "w").write(page)
open(os.path.join(ROOT, "avionics_f", "PACKAGING.md"), "w").write("# Packaging (Rev F avionics)\n\nGap skin-to-duct 12 mm (cadasm master) -> 10 mm net. Installed volume %.0f cm3 (1.5x). Recommended: ventral pod x 0.40-0.92 m, 70 mm wide, FC stack 24 mm proud (x 0.40-0.62), packs 12 mm proud (x 0.62-0.92). Canard: one HV70 per panel in side pods x 0.70-0.82 (shaft cannot cross the 82 mm duct). Elevon HV70: lower-surface blister 3.5 mm at y 0.15 m. Outboard DA 15-N flush to y 0.17 m. Envelope table in the report TBL 5.1/5.2 and workbook sheet Packaging. Drag of pod 10-22 N (ASSUMED coefficients, CFD needed).\n" % B.V_install)
print("ok", len(page))
