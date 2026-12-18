"""Build propulsion report (HTML), rig test plan (docs/thrust_rig_test_plan.md) and SOURCES.md.  python3 propulsion/build_docs.py  (after run_all.py)"""
import json, os, sys, base64, datetime
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from p1000_deck import P1000, DS, ROOT, rig_point, duct_revE, duct_short
from ssrc.atmos import isa
S = json.load(open(os.path.join(HERE, "deck", "p1000_summary.json"))); C = S["calib"]; INST = C["inst"]
N2L = 0.2248089; FT = 3.28084; KG2LB = 2.2046226
e = P1000(duct=duct_revE); Dm = {(r["h"], r["M"]): r["D_cfd"] for r in json.load(open(os.path.join(ROOT, "analysis", "revE_perf.json")))["rows"]}
T = {(r["h"], r["M"]): r for r in S["table"]}
def lbf(x): return "%.0f lbf (%.0f N)" % (x*N2L, x)
def F(x, d=0): return ("%." + str(d) + "f") % x
def fF(c): return "%.0f F (%.0f C)" % (c*1.8+32, c)
# ---- flight-equivalent rig conditions
def flight_state(M, h):
    T0, p0, _, a0, _ = isa(h); T0, p0 = float(T0), float(p0); eta = 1-0.075*(M-1)**1.35 if M > 1 else 1.0
    # face pressure incl. Rev E duct loss; /0.985 undoes rig_point's bellmouth factor
    return p0*(1+0.2*M*M)**3.5*eta*duct_revE(h)/0.985/1e5, T0*(1+0.2*M*M), p0
rows_rig = []
for lab, M, h in (("B2", 0.9, 4000), ("B3", 1.02, 5000), ("B4", 1.1, 5000), ("B5", 1.1, 4000), ("B6", 1.2, 4000), ("B7", 1.2, 3000)):
    pt, Tt, p0 = flight_state(M, h); r = rig_point(e, pt, Tt); V0 = M*float(isa(h)[3]); fl = e.point(M, h)
    rows_rig.append(dict(lab=lab, M=M, h=h, pt=pt, Tt=Tt, F=r["F"], md=r["md"], mf=r["mf"], egt=r["egt_C"], ram=r["md"]*V0, Fnet_flight=fl["F"], egt_fl=fl["egt_C"], air_kW=max(0.0, r["md"]*1005*288.15*(((pt/1.01325))**.2857-1)/0.75/1000)))
# unlimited vs limited thrust
lim = {}
for h in (3000, 4000, 5000, 6000):
    for M in (1.02, 1.1, 1.2):
        a = e.point(M, h); b = e.point(M, h, cap=False); lim[(h, M)] = (a["F"], b["F"], b["egt_C"], a["n"])
# ---- SOURCES
src = [
 ("S1", "JetCat P1000-PRO Datasheet V1.2 (07/2025): thrust 45-1,100 N, SFC 0.136 kg/N/h, EGT 480-750 C, mass flow 1.8 kg/s, fuel 550-3,200 mL/min, ~11,000 g, 234 mm, 10-35 V DC, integrated ECU/pumps/starter-generator; variants incl. P1000-PRO-GH-I3 (internal/ducted install).", "https://hepf.com/mediafiles/downloads/JetCat/DataSheet-P1000-PRO-Versions_V1.2.pdf"),
 ("S2", "JetCat P1000-PRO Basic Technical Information (2023-01-02): operating envelope (start 0-6,000 m and 0-150 m/s; operation 0-10,000 m, 0-0.9 M; +20 g axial, +/-8 g lateral), EGT limits (900 C 3 s start, 750 C normal), start energy 400 mAh / 25 A / 220 W for 30 s, running 24-85 W, generator 500 W (1,600 W GH), bleed 2.7 bar, 0.4 bar tank relief, oil pump 30 mL/h, spool 5 s idle-max, 50 h inspection.", "https://hepf.com/mediafiles/downloads/JetCat/P1000-BasicTechn-Information-2023-01-02.pdf"),
 ("S3", "JetCat PRO Engines 2024 table (P1000-PRO: 1,100 N, 11,350 g, 444 mm, 61,500 rpm, EGT 480-720 C, PR 4.0, 1.8 kg/s, 2,900 mL/min; GH 505 mm, 11,570 g).", "https://www.jetcat.de/jetcat/2024/2025/JetCat%20PROEngines%202024.pdf"),
 ("S4", "Liljewall, AIAA paper on JetCat P140-RX: measured static thrust 136-139 N vs 142 N rated (rated values can read a few percent high).", "https://www.slideshare.net/DavidLiljewall/aiaa-paper-52609657"),
 ("S5", "AMT Netherlands engines, Processes 13(10) 3200 (MDPI): sea-level ISA data; authors warn against extrapolating to altitude.", "https://www.mdpi.com/2227-9717/13/10/3200"),
 ("S6", "MIL-E-5008B inlet recovery fit eta = 1 - 0.075 (M-1)^1.35 (M>1): UNVERIFIED primary; from project research notes.", "docs/research/notes/propulsion_and_inlets.md"),
 ("S7", "NASA NTRS 20110014468 (supersonic inlet recovery benchmarks) and NTRS 19680007559 (transonic inlet additive drag vs recovery).", "https://ntrs.nasa.gov/citations/20110014468 ; https://ntrs.nasa.gov/citations/19680007559"),
 ("S8", "Repo: params/ssrc1_revE.json (install_loss 0.935), analysis/revE_perf.json (Rev E CFD-corrected drag), src/ssrc/engine.py (original cycle model), docs/HANDOFF.md.", "this repository"),
 ("S9", "General textbook practice (Mattingly, Elements of Propulsion; Walsh and Fletcher, Gas Turbine Performance) for theta/delta correction, thrust-stand momentum balancing, installation-loss categories: NOT fetched here, UNVERIFIED.", "textbooks"),
]
with open(os.path.join(HERE, "SOURCES.md"), "w") as f:
    f.write("# Propulsion workstream sources\n\nAll [S#] tags in propulsion/ and docs/thrust_rig_test_plan.md refer to this list. UNVERIFIED = not read from a primary source in this workstream.\n\n")
    for k, t, u in src: f.write("- **%s** %s  \n  %s\n" % (k, t, u))
# ---- installation budget (ASSUMED allocation)
inst_items = [("Inlet total-pressure recovery (normal shock fit + duct loss)", "inside cycle model: shock fit x Rev E duct (0.954 at 3 km, 0.951 at 5 km)", "duct loss 3.3 % (short throat) to 4.6-5.2 % (Rev E); original model 1.5 %", "S6, S7; inlet_nozzle PR #27"),
 ("Jet-pipe friction and nozzle contraction (engine tail-cone envelope)", "2.5 %", "1.5-4 %", "ASSUMED"),
 ("Aft-body / boat-tail pressure on nozzle exit and base", "1.0 %", "0-3 %", "ASSUMED (CFD axisymmetric includes jet; see Rev D)"),
 ("Inlet distortion and unsteadiness at compressor face", "1.5 %", "0.5-4 %", "ASSUMED, rig Phase C"),
 ("Bay cooling/leakage flow and bleed (tank pressurisation, 2.7 bar port)", "0.5 %", "0.2-1 %", "S2 bleed; rest ASSUMED"),
 ("Accessory power (ECU 85 W max, generator is part of the engine)", "0.1 %", "<0.2 %", "S2"),
 ("Unallocated margin", "1.0 %", "-", "ASSUMED"),
 ("TOTAL (product of the above external items)", "6.5 % -> factor 0.935", "factor 0.90-0.97", "matches params install_loss")]
# ---- HTML
def img(p): return "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "figures", p), "rb").read()).decode()
def tbl(head, rows, cls=""):
    return "<table%s><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (cls, "".join("<th>%s</th>" % h for h in head), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows))
td_rows = []
for h in (3000, 4000, 5000, 6000):
    for M in (1.02, 1.1, 1.2):
        r = T[(h, M)]; a, b, eg, n = lim[(h, M)]
        td_rows.append(["%d ft (%d m)" % (round(h*FT, -2), h), "%.2f" % M, lbf(r["F_base"]), lbf(r["F_min"]) + " to " + lbf(r["F_max"]).split(" ")[0] + " lbf", fF(r["egt_base"]), "%.0f %%" % (100*n), lbf(r["D"]), "%.3f" % r["TD_base"], "%.2f to %.2f" % (r["TD_lo"], r["TD_hi"])])
grid = {}
import csv
for row in csv.DictReader(open(os.path.join(HERE, "deck", "p1000_deck_baseline.csv"))): grid[(float(row["alt_m"]), float(row["Mach"]))] = row
fuel_rows = []
for M, h in ((0, 0), (0.9, 0), (0.9, 3000), (1.02, 4000), (1.1, 4000), (1.1, 5000), (1.2, 5000)):
    g = grid[(float(h), float(M))]; fuel_rows.append(["M%.2f @ %d ft" % (M, round(h*FT, -2)), "%.0f lbf" % (float(g["installed_thrust_N"])*N2L), "%.3f lb/s (%.4f kg/s)" % (float(g["fuel_kg_s"])*KG2LB, float(g["fuel_kg_s"])), "%.0f mL/min (%.1f US gal/h)" % (float(g["fuel_ml_min"]), float(g["fuel_ml_min"])*60/3785.4), "%.0f F" % (float(g["EGT_probe_C"])*1.8+32), "%.0f" % float(g["rpm"])])
rig_rows = [[r["lab"], "M%.2f @ %d ft" % (r["M"], round(r["h"]*FT, -2)), "%.2f bar (%.1f psia)" % (r["pt"], r["pt"]*14.5038), "%.0f K (%.0f F)" % (r["Tt"], (r["Tt"]-273.15)*1.8+32), "%.2f kg/s (%.1f lb/s)" % (r["md"], r["md"]*KG2LB), lbf(r["F"]), "%.0f lbf (%.0f N)" % (r["ram"]*N2L, r["ram"]), "%.0f F" % (r["egt"]*1.8+32), "%.0f" % r["air_kW"]] for r in rows_rig]
ens = S["ensemble_cases"]; Tt41 = T[(4000, 1.1)]; Tt51 = T[(5000, 1.1)]
css = """
:root{--bg:#fff;--s:#F6F7F9;--b:#E3E5E9;--t:#0B0C0E;--m:#5B6068;--bl:#1F5FD0;--bf:#2F6FEB;--am:#A85F00}
body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:var(--t);background:var(--bg);margin:0}
main{max-width:980px;margin:0 auto;padding:40px 24px 80px}
h1,h2{font-family:'IBM Plex Serif',Georgia,serif;font-weight:500}h1{font-size:30px;margin:6px 0 4px}h2{font-size:22px;margin:42px 0 6px;border-top:1px solid var(--b);padding-top:18px}
h3{font-size:15px;font-weight:600;margin:20px 0 4px}
.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;color:var(--bl);text-transform:uppercase}
.name{font:700 18px 'Instrument Sans',system-ui;letter-spacing:-.025em}.rule{width:48px;height:1.5px;background:var(--bf);margin:6px 0 14px}
table{border-collapse:collapse;width:100%;font-size:12px;margin:8px 0 4px}th{text-align:left;font:600 11px 'IBM Plex Mono',monospace;color:var(--m);border-bottom:1px solid var(--t);padding:4px 6px}td{border-bottom:1px solid var(--b);padding:4px 6px;vertical-align:top}
.cap{font:11px 'IBM Plex Mono',monospace;color:var(--m);margin:2px 0 14px}.key{color:var(--am);font-weight:600}
img{width:100%;border:1px solid var(--b);border-radius:12px}code{font-family:'IBM Plex Mono',monospace;font-size:12px}
.pill{display:inline-block;border:1px solid var(--b);border-radius:99px;padding:1px 9px;font:11px 'IBM Plex Mono',monospace;color:var(--m);margin-right:6px}
ul{padding-left:18px}li{margin:3px 0}
"""
today = datetime.date.today().isoformat()
html = """<!doctype html><html><head><meta charset=utf-8><title>SSRC-1 P1000 propulsion deck</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel=stylesheet><style>%s</style></head><body><main>
<div class=name>Benny</div><div class=rule></div>
<div class=tag>SSRC-1 Rev E &middot; Propulsion workstream</div><h1>JetCat P1000 cycle deck, installation, ECU and thrust-rig plan</h1>
<span class=pill>DRAFT</span><span class=pill>REV E</span><span class=pill>US customary, SI in parentheses</span><span class=pill>%s</span>
<h2><span class=tag>Summary</span><br>What changed and what it means</h2>
<ul>
<li><b>The 842 C versus 750 C EGT problem is mostly a definition problem, not a verdict.</b> The datasheet 750 C is a thermocouple (probe) reading [S1,S2]. The old model printed turbine-exit <i>total</i> temperature, which was 842 C. Calibrating thrust and SFC to the datasheet puts total temperature at <span class=key>%.0f C</span> and leaves a probe-to-total offset of about <span class=key>%.0f K</span>, a plausible size for probe error, wall radiation and cooling-air mixing but <b>unmeasured</b>. The thrust rig must measure it (Sec. 8).</li>
<li><b>EGT is already pinned at the limit at full rpm.</b> The calibrated engine sits at 750 C static and stays within 735-750 C across M1.0-1.2 at 4-6 km. There is no margin: if the real offset is smaller, the ECU will trim fuel and thrust drops (Sec. 4).</li>
<li><b>Thrust at the design point barely moves versus Rev E:</b> installed %s at M1.1, 4 km (T/D %.2f) and %s at 5 km (T/D %.2f), using Rev E CFD-corrected drag. With the original 1.5 %% duct loss the same engine would give %.2f and %.2f; the Rev E duct loss (4.6 %% at 9,840 ft, 5.2 %% at 16,400 ft, inlet workstream PR #27) costs about 50 N and 0.05 T/D, and the shorter 2.0 in throat recovers about 20 N (T/D %.2f and %.2f).</li>
<li><b>New, larger risk: compressor-map uncertainty.</b> Varying the corrected-flow exponent (1.15-1.6) and compressor efficiency (0.70-0.78) moves uninstalled thrust at M1.1, 5 km by %.0f%% to %.0f%% of baseline, i.e. T/D %.2f to %.2f. A flow exponent near 1.0 has no consistent solution (EGT runs away), so the real engine lies between about 1.1 and 1.6.</li>
<li><b>The manufacturer envelope stops at Mach 0.9</b> for operation and 6,000 m / 150 m/s for start [S2]. M1.1 is outside what JetCat states. Written vendor confirmation (ram pressure, compressor-face temperature to about %.0f C, bearing and fuel-pump limits) is a go/no-go item.</li>
<li>Rig plan rewritten with design numbers, predicted results per run, and a corrected acceptance logic: a pressurised-plenum rig measures <i>gross</i> thrust, and ram drag must be subtracted (Sec. 8).</li></ul>
<h2><span class=tag>Section 1</span><br>Sourced engine data</h2>
%s<div class=cap>TBL 1.1 &nbsp; Datasheet values used. Sources: [S1] V1.2 07/2025, [S2] 2023-01-02, [S3]. The datasheets disagree in places (SFC 0.127 vs 0.136; max fuel 2,900 vs 3,200 mL/min; EGT range top 720 vs 750 C; max EGT t4 800 vs 750 C continuous). The newest sheet [S1] is used; 0.136 SFC at 1,100 N gives 3,120 mL/min, which agrees with its 3,200 mL/min.</div>
<h2><span class=tag>Section 2</span><br>Cycle deck method</h2>
<p>Stand-alone single-spool model <code>propulsion/p1000_deck.py</code>. The existing <code>src/ssrc/engine.py</code> is untouched. Differences: (1) turbine efficiency and T4 are calibrated to thrust and SFC at the datasheet static point for a chosen compressor efficiency (0.74 baseline; residuals below 1e-7); (2) the fixed-area choked exhaust nozzle is enforced at every flight condition so T4 and EGT result from matching instead of being held at the static value; (3) the ECU reduces rpm if probe EGT would exceed 750 C. Static calibration result: eta_c %.2f (assumed), eta_t %.3f, T4 %.0f C (%.0f F), Tt5 %.0f C. Inlet recovery follows the MIL-E-5008B fit [S6, unverified] times a duct recovery: 0.985 at the static calibration point, and in flight the Rev E duct value from the inlet workstream (loss 4.6 %% at 3 km rising to 5.2 %% at 5 km; ASSUMED screening model, PR #27); the compressor map is a one-parameter corrected-speed/flow law (exponent 1.2 baseline).</p>
<p class=cap>Not modelled: compressor surge line, bearing temperature, fuel-system vapour at altitude, Reynolds-number effects, and part-throttle behaviour except as below. Idle: 45 N at 19,000 rpm; above idle thrust and fuel follow datasheet-anchored power laws F ~ n^%.2f and fuel ~ n^%.2f (idle and max points only; spool dynamics 5 s idle to max [S2]).</p>
<h2><span class=tag>Section 3</span><br>Deck results</h2>
<img src="%s"><div class=cap>FIG 1 &nbsp; Installed thrust and fuel flow versus Mach and altitude. Full table: <code>propulsion/deck/p1000_deck_baseline.csv</code> and workbook <code>p1000_deck.xlsx</code> (120 rows, 0-1.3 M, 0-26,200 ft).</div>
%s<div class=cap>TBL 3.1 &nbsp; Operating points at 100%% rpm (uninstalled thrust, fuel as Jet A at 0.8 kg/L).</div>
<h2><span class=tag>Section 4</span><br>EGT, thrust uncertainty and T/D</h2>
<img src="%s"><div class=cap>FIG 2 &nbsp; Probe EGT and T/D with compressor-map uncertainty. Drag: <code>analysis/revE_perf.json</code> (CFD-corrected, mid mass). Installation factor %.3f.</div>
%s<div class=cap>TBL 4.1 &nbsp; Thrust ranges are uninstalled, from an 18-case ensemble (flow exponent 1.15, 1.2, 1.3, 1.4, 1.5, 1.6 x eta_c 0.70, 0.74, 0.78). T/D includes installation %.3f. The rpm column is the ECU-limited fraction (100 %% = EGT cap not active).</div>
<p><b>Reading it.</b> Baseline T/D clears 1.0 at M1.1 from 3 km (%.2f), but the low end of the map-uncertainty range falls below 1.0 until about %s. The model cannot narrow this; a measurement can (Sec. 8). Where the ECU EGT cap is active (the rpm column below 100 %%), thrust is lost compared with the unconstrained model: at M1.1, 4 km the cap costs %.0f N.</p>
<h2><span class=tag>Section 5</span><br>Installation losses</h2>
%s<div class=cap>TBL 5.1 &nbsp; Allocation of the 0.935 installed/uninstalled thrust factor in Rev E. Only the inlet row is computed; every other row is an engineering assumption and the allocation is a budget for the rig and CFD to test, not a result.</div>
%s<div class=cap>TBL 5.1b &nbsp; Duct-recovery scenarios (installation factor 0.935, Rev E CFD-corrected drag). Loss values from inlet_nozzle/REPORT.md; the 4.6 and 5.2 %% losses are the inlet workstream's screening estimates and the engine-face recovery is not yet measured (rig Phase B/C).</div>
%s<div class=cap>TBL 5.2 &nbsp; T/D at M1.1 versus installation factor (Rev E drag). Each 1 %% of installation loss is worth about %.3f T/D.</div>
<h2><span class=tag>Section 6</span><br>ECU, start, electrical and fuel requirements</h2>
%s<div class=cap>TBL 6.1 &nbsp; From [S1, S2]. Flagged items are decisions for the airframe design.</div>
<h2><span class=tag>Section 7</span><br>Mass and fit notes for the Rev E thread</h2>
<ul><li>Datasheet mass is about 11.0 kg with ECU, two pumps, solenoids, starter-generator and filter integrated [S1,S2]; the model carries 11.35 kg (table) plus a 1.2 kg accessories allowance (12.55 kg). The 1.2 kg should cover only the battery (4S 5,000 mAh), tank plumbing, filter, oil reservoir and wiring; check that nothing integrated is counted twice.</li><li>Internal installation: order the <b>P1000-PRO-GH-I3</b> (71157-0085, ducted install, 1,600 W generator) or confirm clamp mounting; GH is 505 mm and 11,570 g versus 444 mm and 11,350 g for the standard unit [S1,S3]. Length changes the aft tail-cone envelope and the CG.</li><li>The vendor tail-cone/nozzle drawing is still the open input for the aft-body shell (Rev D finding).</li></ul>
<h2><span class=tag>Section 8</span><br>Thrust rig: summary</h2>
<p>Full plan: <code>docs/thrust_rig_test_plan.md</code>. Predicted flight-equivalent plenum runs (bare engine, exhaust to sea-level ambient, no ram drag):</p>
%s<div class=cap>TBL 8.1 &nbsp; Predicted rig results. Flight net thrust = gross thrust minus ram drag (md x V0), then installation factor. Last column: ideal-compression power of a plenum air supply, shaft efficiency 0.75; this is the real cost driver of Phase B.</div>
<h2><span class=tag>Section 9</span><br>Open items</h2>
<ol><li>Vendor written statement on ram conditions above Mach 0.9, compressor-face temperature and pressure, and EGT limits for the P1000-PRO.</li><li>Measure the probe-to-total EGT offset and the compressor map point (rig Phase B).</li><li>Vendor tail-cone/nozzle drawing and thrust-vector sensitivity to a tail-pipe.</li><li>Replace the one-parameter map with measured corrected flow vs speed and pressure ratio.</li><li>Inlet-distortion effect on surge margin (rig Phase C or CFD).</li></ol>
<h2><span class=tag>Sources</span></h2><ul>%s</ul>
<div class=cap>Benny &middot; %s &middot; propulsion/ &middot; generated by build_docs.py</div></main></body></html>"""
ds_rows = [["Thrust max / idle", "1,100 N (247 lbf) / 45 N (10 lbf)", "S1,S2"], ["Rpm", "19,000-61,500", "S1"], ["Mass flow, PR", "1.8 kg/s (4.0 lb/s), 4.0", "S1,S3"], ["SFC", "0.136 kg/N/h (1.33 lb/lbf/h); older sheet 0.127", "S1,S2"], ["Fuel flow idle / max", "550 / 3,200 mL/min (older: 2,900)", "S1,S2"], ["EGT", "480-750 C normal; 900 C max 3 s at start; 'EGT t4 max 800 C' in 2023 sheet", "S1,S2"], ["Weight, size", "~11,000 g with accessories; 234 mm dia; 444 mm (GH 505 mm)", "S1,S3"], ["Operating envelope", "start 0-6,000 m, <=150 m/s; operation 0-10,000 m, 0-0.9 M, -50 to +50 C ambient", "S2"], ["Spool times", "5 s idle to max, 5 s max to idle", "S2"], ["Overhaul", "inspection every 50 h", "S2"]]
ecu_rows = [["Supply", "10-35 V DC; 3-4S LiPo 5,000 mAh ideal; start needs >400 mAh, 25 A peak at 12 V, 220 W for up to 30 s; running 24 W idle, 85 W max", "Battery 4S 5 Ah (~0.45 kg, ASSUMED mass); independent of avionics bus; generator (500 W; GH 1,600 W) can run the aircraft"], ["Start", "Direct kerosene start, typical 35 s, restart after failed start 5 s, after running 25 s, air restart capability, automatic cool-down after shutdown", "Ground start on rail with cradle access; relight envelope above 150 m/s and 6,000 m NOT covered: no in-flight restart planned"], ["Fuel", "Jet A-1 or diesel + 3-5 % turbine oil, or external oil pump (<=30 mL/h, reservoir 300 mL lasts 10 h); inlet fuel pressure 0-0.5 bar, 50 um filter external; integrated fuel prime", "Tank pressurisation from the 2.7 bar bleed port with 0.4 bar relief valve for operation above 5,000 m [S2]. 3,200 mL/min max = 0.64 gal/min; tank outlet must supply that at 8 g lateral"], ["Control I/O", "Analog throttle/start/stop or serial/CAN; ECU telemetry of rpm, EGT, fuel flow, remaining fuel; independent fuel-kill path to pump and safety solenoids", "Wire a hardware kill (fail-safe) and read ECU telemetry on the flight logger; EGT and rpm alarms"], ["Loads", "+20 g axial, +/-8 g perpendicular", "Rail launch and 6-8 g pull must stay within; verify with the rig and rail-dynamics thread"], ["Altitude", "Operation to 10,000 m", "Barometric sensor auto-tunes; test altitude 3-6 km inside envelope but Mach is outside (see Summary)"]]
inst_html = tbl(["Item", "Budget", "Range", "Basis"], inst_items)
sw = {}
for r in S["inst_sweep"]: sw.setdefault(r["inst"], {})[r["h"]] = r["TD"]
dscen = tbl(["Altitude", "Mach", "T/D, 1.5 % duct loss (old model)", "T/D, Rev E duct (primary)", "T/D, short 2.0 in throat"], [["%d ft" % round(h*FT, -2), "%.2f" % M, "%.3f" % T[(h, M)]["TD_old"], "%.3f" % T[(h, M)]["TD_base"], "%.3f" % T[(h, M)]["TD_short"]] for h in (3000, 4000, 5000, 6000) for M in (1.02, 1.1, 1.2)])
inst_sw = tbl(["Install factor", "T/D at M1.1, 4 km", "T/D at M1.1, 5 km"], [["%.3f" % k, "%.3f" % v[4000], "%.3f" % v[5000]] for k, v in sorted(sw.items())])
slope = (sw[0.97][5000]-sw[0.9][5000])/7.0
a41 = lim[(4000, 1.1)]
alt_lo = "6 km" if T[(6000, 1.1)]["TD_lo"] >= 1 else "above 6 km"
out = html % (css, today, C["Tt5_static_C"], C["d_egt_K"], lbf(Tt41["F_base"]*INST), Tt41["TD_base"], lbf(Tt51["F_base"]*INST), Tt51["TD_base"], Tt41["TD_old"], Tt51["TD_old"], Tt41["TD_short"], Tt51["TD_short"],
              100*(Tt51["F_min"]/Tt51["F_base"]-1), 100*(Tt51["F_max"]/Tt51["F_base"]-1), Tt51["TD_lo"], Tt51["TD_hi"], (rows_rig[2]["Tt"]-273.15)*1.0,
              tbl(["Quantity", "Value", "Source"], ds_rows), C["eta_c"], C["eta_t"], C["T4_static_C"], C["T4_static_C"]*1.8+32, C["Tt5_static_C"], S["part_throttle"]["bF"], S["part_throttle"]["bM"],
              img("fig1_thrust_fuel.png"), tbl(["Condition", "Installed thrust", "Fuel flow", "Fuel volume", "EGT", "rpm"], fuel_rows),
              img("fig2_egt_td.png"), INST, tbl(["Altitude", "Mach", "Net thrust (uninstalled)", "Map range", "EGT", "rpm", "Rev E drag", "T/D", "T/D range"], td_rows), INST,
              T[(3000, 1.1)]["TD_base"], alt_lo, a41[1]-a41[0],
              inst_html, dscen, inst_sw, abs(slope)/1.0*0.01*7/7*1.0 if False else (sw[0.97][5000]-sw[0.9][5000])/7.0,
              tbl(["Area", "Engine data", "Airframe requirement / note"], ecu_rows),
              tbl(["Run", "Flight equivalent", "Plenum pt", "Plenum Tt", "Air flow", "Predicted gross thrust", "Ram drag to subtract", "Predicted EGT", "Air supply kW"], rig_rows),
              "".join("<li><b>%s</b> %s &nbsp; <code>%s</code></li>" % x for x in src), today)
open(os.path.join(HERE, "P1000_Propulsion_Report.html"), "w").write(out)
json.dump(dict(rig=rows_rig, lim={"%d_%.2f" % k: v for k, v in lim.items()}), open(os.path.join(HERE, "deck", "rig_predictions.json"), "w"), indent=1, default=float)
print("report ok", len(out)); print(rig_rows)
