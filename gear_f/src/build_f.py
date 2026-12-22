"""Figures, workbook, branded HTML for the Rev F gear study. Run after geom_f.py and mass_f.py."""
import json, os, sys, datetime
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
HERE = os.path.join(os.path.dirname(__file__), ".."); OUT = os.path.join(HERE, "out"); FIG = os.path.join(HERE, "figs"); os.makedirs(FIG, exist_ok=True)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
g = json.load(open(os.path.join(OUT, "geom_f.json"))); m = json.load(open(os.path.join(OUT, "mass_f.json")))
LB = 0.45359237; FT = 3.28084; KT = 1/0.514444
BL, AM, TE, CO, VI, TX, MU, GR = "#2F6FEB", "#E0900A", "#139C84", "#D8492F", "#7A63DB", "#0B0C0E", "#5B6068", "#E3E5E9"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": MU, "axes.labelcolor": TX, "xtick.color": MU, "ytick.color": MU, "axes.grid": True, "grid.color": GR, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})
today = "2026-12-22"
def foot(ax, t): ax.figure.text(0.01, 0.005, t, fontsize=6.5, color=MU, family="monospace")

# FIG 1.1 side-view layout
from ssrc.gear import common as C
a = C.aircraft(1.0); d = a["design"]; xs = np.linspace(0, d.L if hasattr(d, "L") else 2.8, 300); rr = np.interp(xs, d.x, d.r)
ch = g["chosen"]; H = 0.28
fig, ax = plt.subplots(figsize=(9, 3.2), dpi=150)
ax.fill_between(xs*FT*12, rr*FT*12, -rr*FT*12, color="#F6F7F9", ec=MU, lw=0.8); 
ax.axhline(-H*FT*12, color=TX, lw=1.2); ax.text(1, -H*FT*12-1.2, "ground", fontsize=7, color=MU)
for x, lab, col in ((ch["xm"], "main x %.2f m (%.1f ft)" % (ch["xm"], ch["xm"]*FT), BL), (ch["xn"], "nose x %.2f m (%.1f ft)" % (ch["xn"], ch["xn"]*FT), TE)):
    ax.plot([x*FT*12]*2, [0, -H*FT*12+1.8], color=col, lw=2); ax.add_patch(plt.Circle((x*FT*12, -H*FT*12+1.8), 1.8, color=col)); ax.text(x*FT*12, -H*FT*12-4.5, lab, fontsize=7, color=col, ha="center")
ax.add_patch(plt.Rectangle((ch["bay_lo"]*FT*12, -rr[10]*FT*12-0.9), (ch["bay_hi"]-ch["bay_lo"])*FT*12, 1.8, color=TE, alpha=0.35)); 
ax.add_patch(plt.Rectangle((0.40*FT*12, -rr[40]*FT*12-0.9), 0.52*FT*12, 1.0, color=AM, alpha=0.6)); ax.text(0.66*FT*12, -7.6, "avionics pod", fontsize=7, color=AM, ha="center")
fx, fz = g["fin_tip"]; ax.plot([fx*FT*12], [fz*FT*12], "s", color=CO); ax.text(fx*FT*12, fz*FT*12-2.2, "down-fin tip", fontsize=7, color=CO, ha="center")
ax.axvline(a["x_cg"]*FT*12, color=VI, lw=1, ls="--"); ax.text(a["x_cg"]*FT*12, 7, "CG full fuel", fontsize=7, color=VI, ha="center")
ax.set_xlabel("x from nose, in"); ax.set_ylabel("z from centerline, in"); ax.set_aspect("equal"); ax.set_ylim(-14, 9)
foot(ax, "SRC: gear_f/src/geom_f.py; Rev E.6 params; pod from avionics_f (PR #78)."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig1_layout.png")); plt.close()

# FIG 2.1 mass by concept
fig, ax = plt.subplots(figsize=(9, 3.6), dpi=150)
names = ["E.3 baseline", "A COTS full set (JP ER-200)", "H COTS-first hybrid (rec.)", "B all-custom floor", "C custom 70 mm"]
vals = [(1.12, 1.69, 2.51)] + [(m["concepts"][k]["lo"], m["concepts"][k]["nom"], m["concepts"][k]["hi"]) for k in "AHBC"]
cols = [MU, CO, BL, VI, TE]
for i, (n, v) in enumerate(zip(names, vals)):
    ax.barh(i, v[1]*1/LB*0+v[1]/LB, color=cols[i]); ax.errorbar(v[1]/LB, i, xerr=[[ (v[1]-v[0])/LB], [(v[2]-v[1])/LB]], color=TX, capsize=3, lw=1); ax.text(v[2]/LB+0.1, i, "%.2f lb (%.2f kg)" % (v[1]/LB, v[1]), va="center", fontsize=8, color=TX)
ax.set_yticks(range(5)); ax.set_yticklabels(names, fontsize=8); ax.invert_yaxis(); ax.set_xlabel("retractable gear mass, lb (bars nominal, whiskers lo-hi)"); ax.set_xlim(0, 8.5)
foot(ax, "SRC: gear_f/out/mass_f.json; E.3 values from ssrc.gear.loads (PR #22). Vendor items ASSUMED unless noted."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig2_mass.png")); plt.close()

# FIG 3.1 T/D
fig, ax = plt.subplots(figsize=(6.5, 3.4), dpi=150); hh = [3, 4, 5]
ax.plot(hh, [m["TD_nogear"][str(k*1000)] for k in hh], color=MU, lw=2, label="no gear drag"); 
for (n, v), c in zip(m["TD"].items(), (CO, BL, TE, VI, MU)): ax.plot(hh, [v[str(k*1000)] for k in hh], color=c, lw=2, marker="o", label=n)
ax.axhline(1.0, color=TX, lw=0.8, ls="--"); ax.set_xlabel("dash altitude, km (x 3,281 ft)"); ax.set_ylabel("T/D at M1.1"); ax.legend(fontsize=6.5, frameon=False)
foot(ax, "SRC: Rev E CFD drag + Sears-Haack bay model; pod/avionics drag not included."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig3_td.png")); plt.close()

# workbook
wb = Workbook(); ws = wb.active; ws.title = "Mass"; ws.append(["Item", "lo kg", "nom kg", "hi kg", "nom lb", "Basis"])
for c in "AHBC":
    ws.append([f"Concept {c}"]); r0 = ws.max_row+1
    for it in m["concepts"][c]["items"]: ws.append([it[0], float(it[1]), float(it[2]), float(it[3]), None, it[4]]); ws.cell(ws.max_row, 5).value = f"=C{ws.max_row}/0.45359237"
    r1 = ws.max_row; ws.append([f"Total concept {c}", f"=SUM(B{r0}:B{r1})", f"=SUM(C{r0}:C{r1})", f"=SUM(D{r0}:D{r1})", f"=C{r1+1}/0.45359237", "sum of item lo/nom/hi (MC P10-P90 in mass_f.json)"])
    for cell in ws[ws.max_row]: cell.font = Font(bold=True)
w2 = wb.create_sheet("Drag_TD"); w2.append(["Bay set", "D 3 km N", "D 4 km N", "D 5 km N", "T/D 3 km", "T/D 4 km", "T/D 5 km"])
for n, v in m["drag"].items(): w2.append([n, v["D3"], v["D4"], v["D5"]]+[m["TD"][n][k] for k in ("3000", "4000", "5000")])
w3 = wb.create_sheet("Geometry"); w3.append(["Param", "E.3 baseline", "Rev F"])
for k in ("xm", "xn", "H", "tipback", "turn", "nose_min", "nose_max", "ts_body", "ts_fin", "pod_clear"): w3.append([k, g["baseline"][k], g["chosen"][k]])
wb.save(os.path.join(HERE, "SSRC1_RevF_Gear_Workbook.xlsx"))

# HTML
pf = json.load(open(os.path.join(OUT, "param_f.json"))); mt = json.load(open(os.path.join(OUT, "mount_f.json")))
B = m["concepts"]["H"]; Bc = m["concepts"]["B"]; rows = "".join("<tr><td>%s</td><td>%.3f</td><td>%.3f</td><td>%.3f</td><td class=m>%.2f</td><td class=s>%s</td></tr>" % (i[0], i[1], i[2], i[3], i[2]/LB, i[4]) for i in B["items"])
def conc(c): v = m["concepts"][c]; return "%.2f / %.2f / %.2f kg" % (v["lo"], v["nom"], v["hi"])
td = m["TD"]["B 90 mm mains, 60 mm nose"]; ld = m["landing"]["a12_chute0"]; to = m["takeoff"]["30.0"]
html = f"""<!doctype html><html><head><meta charset=utf-8><title>SSRC-1 Rev F retractable gear</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel=stylesheet>
<style>:root{{--bg:#fff;--sf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0;--am:#A85F00}}body{{font:14px/1.45 'IBM Plex Sans',system-ui;color:var(--tx);background:var(--bg);max-width:820px;margin:40px auto;padding:0 20px}}
h1{{font:500 30px 'IBM Plex Serif',Georgia;margin:4px 0 12px}}h2{{font:500 22px 'IBM Plex Serif',Georgia;margin:34px 0 6px}}.tag{{font:11px 'IBM Plex Mono',ui-monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--bl)}}
.pill{{font:11px 'IBM Plex Mono';border:1px solid var(--bd);border-radius:99px;padding:1px 8px;color:var(--mu)}}table{{border-collapse:collapse;width:100%;font-size:12.5px;margin:8px 0}}td,th{{border-bottom:1px solid var(--bd);padding:4px 6px;text-align:left;vertical-align:top}}th{{font:600 11px 'IBM Plex Mono';color:var(--mu)}}td.m,td.s{{font-family:'IBM Plex Mono'}}td.s{{color:var(--mu);font-size:11px}}img{{width:100%;margin:6px 0}}.cap{{font:11px 'IBM Plex Mono';color:var(--mu)}}.key{{color:var(--am);font-weight:600}}.wm{{font:700 14px 'Instrument Sans';letter-spacing:-.025em}}</style></head><body>
<div class=tag>SSRC-1 REV F · GEAR AND LAUNCH</div><h1>Lightest compliant retractable gear</h1><span class=pill>DRAFT</span> <span class=pill>REV F.0</span>
<h2>1 Result</h2><p>Standing rules applied: retractable gear (Benny), COTS first, buildable in an amateur workshop. Recommended <b>concept H, COTS-first hybrid</b>: three JP Hobby ER-150 retract units, JP controller and brake module, COTS brake wheels; custom only for the CFRP legs, mount brackets, doors and a steel rotor heat sink. Mass <span class=key>{B['nom']/LB:.2f} lb ({B['nom']:.2f} kg)</span> nominal, lo/hi {B['lo']:.2f}/{B['hi']:.2f} kg, Monte Carlo P50 <b>{B['mc']['p50']:.2f} kg</b> (P10-P90 {B['mc']['p10']:.2f}-{B['mc']['p90']:.2f}). The all-COTS JP ER-200 set (2,445 g datasheet, rated 30 kg) lands at {m['concepts']['A']['nom']:.2f} kg with doors and mount: it costs {m['concepts']['A']['nom']-B['nom']:.1f} kg more than H and cannot fit the cap. The all-custom floor (B) is {Bc['nom']:.2f} kg nominal, only {B['nom']-Bc['nom']:.2f} kg lighter than H, so custom retract mechanisms are not justified. Bay drag for H {m['drag']['H COTS hybrid (82.5 mm / 50 mm wheels)']['D3']:.0f} N at M1.1, 3 km; T/D {m['TD']['H COTS hybrid (82.5 mm / 50 mm wheels)']['3000']:.2f}/{m['TD']['H COTS hybrid (82.5 mm / 50 mm wheels)']['4000']:.2f}/{m['TD']['H COTS hybrid (82.5 mm / 50 mm wheels)']['5000']:.2f} at 3/4/5 km before the pod.</p>
<h2>2 Boom rules reading</h2><p>Rule 3.1 (boomsupersonic.com/prize, read 2026-12-22 via web fetch): MTOW 25 kg (55 lb) incl. fuel and landing gear; only fuel may be shed; nothing jettisoned, dropped or separated; takes off and stops "under its own control and power on the ground". Rule 3.6: "wheeled or belly" landing allowed. Retractable wheeled gear on the aircraft is compliant under every reading. No parachute text found. Quotes came through a summarizing fetch; verify against the raw page.</p>
<h2>3 Geometry</h2><div class=tag>FIG 1.1</div><img src="figs/fig1_layout.png"><div class=cap>Rev E.6 layout; gear stations from geom_f.py.</div>
<p>E.3 stations fail on the Rev E.6 CG (1.75-1.89 m): nose load {g['baseline']['nose_min']*100:.0f}-{g['baseline']['nose_max']*100:.0f} % (limit 6-20 %), and the nose bay (x {g['baseline']['bay_lo']:.2f}-{g['baseline']['bay_hi']:.2f} m) overlaps the avionics pod (x 0.40-0.92 m). Rev F: nose x {g['chosen']['xn']:.2f} m forward-retracting into x {g['chosen']['bay_lo']:.2f}-{g['chosen']['bay_hi']:.2f} m; mains x 2.08 m, half-track 0.24 m, centerline height 0.28 m. Nose load {g['chosen']['nose_min']*100:.0f}-{g['chosen']['nose_max']*100:.0f} %, tipback {g['chosen']['tipback']:.0f} deg, turnover {g['chosen']['turn']:.0f} deg. At H 0.28 m scrape is 16.8 deg (body) and 16.6 deg (down-fin tips), 14 deg required for the 12 deg alpha limiter. Mains sit forward of the delta leading edge at y 0.24 m, so they hang in external blisters and mount to the wing-root frames, not to a ring through the engine casing.</p>
<h2>4 COTS comparison and mass</h2><div class=tag>FIG 2.1</div><img src="figs/fig2_mass.png"><div class=cap>H recommended. A all-COTS set. B all-custom reference. C 70 mm wheels (tire at 15,000 rpm, unproven).</div>
<table><tr><th>COTS part</th><th>Part no.</th><th>Mass</th><th>Rating</th><th>Verdict</th></tr>
<tr><td>JP Hobby ER-200 full set, 115/75 mm wheels, magnetic brakes</td><td class=m>JPH-EROLEB-200-SKY-PC21-2.28</td><td class=m>2,445 g</td><td>30 kg</td><td>Meets load; +1.4 kg vs H. Fallback if ER-150 fails rating.</td></tr>
<tr><td>JP Hobby ER-150 retract unit, 15 mm strut, 85 deg</td><td class=m>JPH-ER-150-15mmL(O)85</td><td class=m>144 g each</td><td>20 kg</td><td>Used x3. Landing mass 22.9 kg is above rating: confirm with JP.</td></tr>
<tr><td>JP Hobby ER-150 F-16 1/7 set, 82.5/50 mm wheels with brakes</td><td class=m>JPH-EROLEB-150-FT-F-16-1/7</td><td class=m>1,090 g</td><td>12 kg</td><td>Source of wheel/brake class; set too light for 25 kg legs.</td></tr>
<tr><td>JP controller + brake module</td><td class=m>ER-150JP (ER-200 V1-D)</td><td class=m>50 g</td><td>3 retracts + brakes</td><td>Used. Sequences doors.</td></tr>
<tr><td>SebArt ER-120 set</td><td class=m>Lgear1.9m</td><td class=m>768 g</td><td>6-12 kg</td><td>Too small.</td></tr>
<tr><td>Multiplex GP-14 FES 100 mm unit</td><td class=m>P7422</td><td class=m>490 g</td><td>n/a</td><td>Foam-jet class, no rating.</td></tr>
<tr><td>Turnigy servoless retract w/ oleo and brakes</td><td class=m>107000062</td><td class=m>313 g</td><td>7.5 kg</td><td>Too small; listed not available.</td></tr></table>
<p class=cap>Sources: fanjetsusa.com (ER-200), turbines-rc.com (ER-150 unit and F-16 set), gator-rc.com (controller), gator-rc.com (SebArt), shop.multiplex-rc.de, hobbyking.com. Fetched 2026-12-22 through a summarizing tool; confirm masses on receipt.</p>
<table><tr><th>Concept H item</th><th>lo kg</th><th>nom kg</th><th>hi kg</th><th>nom lb</th><th>Basis</th></tr>{rows}</table>
<p>Concepts (lo/nom/hi): A {conc('A')}, H {conc('H')}, B {conc('B')}, C {conc('C')}. The largest custom line is the brake heat sink: the COTS magnetic brakes publish no energy rating and the no-chute stop dissipates about 24-32 kJ, so H carries a steel rotor at a 500 K rise (carbon-carbon would be about a third of that, at high cost). Custom parts, and the shop tool for each: CFRP leg tubes (cut to length, bonded fittings), mount brackets (hobby mill or 3D printed PA-CF), bay fairings and doors (hand layup), rotor disc (lathe).</p>
<h2>5 Drag and performance</h2><div class=tag>FIG 3.1</div><img src="figs/fig3_td.png" style="width:70%">
<p>Fixed nose gear with retracting mains was rejected: {m['fixed_nose_only_N']:.0f} N extra drag at M1.1, 3 km.</p>
<div class=tag>TBL 5.1 · LANDING ROLL RECONCILIATION (22.9 kg, no chute)</div><table><tr><th>Case</th><th>Roll ft</th><th>Brake energy kJ</th></tr>{"".join("<tr><td>%s</td><td class=m>%s</td><td class=m>%.1f</td></tr>" % (r["name"], format(round(r["roll_ft"]), ","), r["E_brake_J"]/1000) for r in pf["landing"])}</table>
<p>The Rev E.6 figure (110 kt, 1,035 ft) needs a mean deceleration of {pf['required_decel_g_for_1035ft']:.2f} g, but brakes at mu 0.35 give at most 0.35 g and lift unloads the wheels. Under the E.6 inputs themselves the roll is {pf['landing'][0]['roll_ft']:,.0f} ft, so the E.6 value is about 5 % low and was scaled from V<sup>2</sup> instead of integrated. With a realistic 0.5 s brake delay it is {pf['landing'][1]['roll_ft']:,.0f} ft. For the compact Rev F airframe at 137 kt touchdown it is about {pf['landing'][5]['roll_ft']:,.0f} ft ({pf['landing'][5]['E_brake_J']/1000:.0f} kJ), so the strip length and rotor mass both grow. The earlier gear-sim 1,482 ft came from 122 kt touchdown plus a 1.5 s delay; neither is a design requirement.</p>
<p>Takeoff (gear sim, DUST lift): nose lifts at {to['V_nose_lift']/0.514444:.0f} kt, liftoff {to['V_lof']/0.514444:.0f} kt, ground roll {to['x_lof']*FT:.0f} ft; the E.6 floor of 110 kt rotation governs.</p>
<h2>6 Wing-root and frame mount check</h2><p>Mains hang ahead of the wing leading edge at y 0.24 m, so each leg pivots on two bearings 60 mm apart in a bracket bolted to the wing-root frame and fuselage side frame (no ring through the engine casing). Ultimate load cases from loads.size_main (1.5 x limit, 4 g, 22.9-25 kg). Moment at the pivot, governing one-wheel case: {mt['cases']['one_wheel']['M_Nm']:.0f} N m, giving {mt['cases']['one_wheel']['F_bearing_N']:,.0f} N per bearing. Two M4 A2-70 bolts per bearing: shear margin +{mt['cases']['one_wheel']['MS_bolt_shear']:.1f}. Bearing on a 1.5 mm CFRP frame doubler at an ASSUMED 400 MPa: margin +{mt['MS_min']:.1f}. Not yet checked: frame panel pull-through and the superposed wing-root flight loads; FEA of the root frame is still open, so the 0.14 kg mount mass is an estimate.</p>
<h2>7 Parametric sizing</h2><p>gear_f/src/param_f.py gear_mass(m_to, x_cg, V_td, ...) rescales legs by ultimate load, rotor by brake energy, wheels and retracts by weight. Concept B scaling, 125 kt touchdown: 23 kg MTOW {[r for r in pf['mass_sweep'] if r['m_to']==23.0 and r['V']==125.0][0]['total_kg']:.2f} kg, 25 kg {[r for r in pf['mass_sweep'] if r['m_to']==25.0 and r['V']==125.0][0]['total_kg']:.2f} kg, 27 kg {[r for r in pf['mass_sweep'] if r['m_to']==27.0 and r['V']==125.0][0]['total_kg']:.2f} kg; touchdown 110 to 137 kt adds about 0.05 kg (rotor). Gear mass is nearly flat in airframe mass, so the airframe resize does not pay back through the gear. Nose-load fraction stays at 18 % for CG 1.75 m; re-check when the CG moves.</p>
<h2>8 Gear weight-reduction list</h2><table><tr><th>Lever</th><th>Saves kg</th><th>Status</th></tr>
<tr><td>Carbon-carbon or Ti rotor instead of steel</td><td class=m>0.07-0.10</td><td>Cost; no hobby source found</td></tr>
<tr><td>70 mm mains (concept C)</td><td class=m>0.10</td><td>Tire at 15,000 rpm unproven; also -18 N drag</td></tr>
<tr><td>Chute or reverse-style drag instead of brake energy</td><td class=m>0.08</td><td>Boom rule 3.1 wording risk; Benny set no-chute</td></tr>
<tr><td>Drop nose steering servo, differential braking</td><td class=m>0.03</td><td>Needs taxi test</td></tr>
<tr><td>Mount into wing-root frames only (no extra bulkhead)</td><td class=m>0.08</td><td>In H already; FEA to confirm</td></tr>
<tr><td>Landing at lower speed (SAS alpha limit above 12 deg)</td><td class=m>0.03-0.05</td><td>Pitch-up above 9 deg limits it</td></tr>
<tr><td>Weigh vendor parts, trim fittings and doors after first article</td><td class=m>0.05-0.10</td><td>Build phase</td></tr></table>
<h2>9 Rotation speed and chute check (6-DOF follow-up)</h2><p>Gear sim canard authority calibrated to the 6-DOF result (nose lifts at about 165 kt with mains at x 2.08 m). Rotation speed scales as V<sup>2</sup> = 81,600 (a + 0.004) with a the CG-to-main arm at full fuel (kt-equivalent in m/s squared); thrust level and gear height do not change it (thrust nose-down moment is cancelled by the inertial nose-up moment while accelerating). The arm is bounded below by tipback at light-fuel CG (1.885 m): xm >= 1.96 m for 15 deg. Best feasible: <b>xm 1.96 m, H 0.30 m, rotation about 133 kt, liftoff about 160 kt</b>, tipback 15.7 deg, nose load 5-13 %, scrape 15.2 deg, turnover 56 deg. Rotation at 110-115 kt needs an arm near 0.15 m (xm about 1.91 m): tipback at light fuel only 5 deg. With a tail bumper allowing about 11 deg, xm 1.93 m gives roughly 124 kt. So the gear station alone cannot reach 110-115 kt; canard authority must rise by about 1.4x (area, deflection or LE device) or the speed target moves.</p>
<table><tr><th>xm m</th><th>H m</th><th>V rot kt</th><th>V lof kt</th><th>Tipback deg</th><th>Nose load</th><th>Scrape deg</th></tr>
<tr><td class=m>2.08 (old)</td><td class=m>0.28</td><td class=m>165</td><td class=m>188</td><td class=m>35</td><td class=m>11-19 %</td><td class=m>16.6</td></tr>
<tr><td class=m>1.99</td><td class=m>0.30</td><td class=m>142</td><td class=m>167</td><td class=m>21</td><td class=m>7-14 %</td><td class=m>16.0</td></tr>
<tr><td class=m>1.97</td><td class=m>0.30</td><td class=m>136</td><td class=m>163</td><td class=m>17</td><td class=m>6-13 %</td><td class=m>15.5</td></tr>
<tr><td class=m>1.96</td><td class=m>0.30</td><td class=m>133</td><td class=m>160</td><td class=m>16</td><td class=m>5-13 %</td><td class=m>15.2</td></tr></table>
<p>Landing, 22.9 kg, 15 % fuel (1-D model): no chute from 125 kt touchdown rolls 1,450-1,870 ft (dry/wet, 0.5-1.5 s brake delay), from 137 kt 1,730-2,200 ft, so the 6-DOF 2,400 ft is the wet-runway, delayed-brake end. A 0.4 m<sup>2</sup> chute (CdA, deployed 1 s after touchdown) cuts the roll to 630-730 ft and brake energy from 30-36 kJ to 6-13 kJ. The chute stays if the strip is shorter than about 2,500 ft (unknown venue). Mass: chute +0.35 kg, rotor -0.09 kg, net about +0.26 kg. Rule 3.1 bars anything "jettisoned, dropped, or separated", so the chute must stay attached to the airframe after deployment.</p>
<h2>10 Open items</h2><ul><li>JP Hobby confirmation that ER-150 units are acceptable at 22.9 kg and 4 g (else ER-200 units, about +0.15 kg).</li><li>Brake energy rating of the JP magnetic brake; dyno or ground-run test.</li><li>CFD of nose blister in the inlet lip shock zone, and pod interference.</li><li>FEA of wing-root frame hardpoints and pull-through.</li><li>Replace the E.6 landing-roll number in the mission thread (1,035 ft is about 5 % low and ignores brake delay).</li></ul>
<p class=cap style="margin-top:30px"><span class=wm>Benny</span> · {today} · REPORT 1/1</p></body></html>"""
open(os.path.join(HERE, "SSRC1_RevF_Gear_Report.html"), "w").write(html); print("ok")
