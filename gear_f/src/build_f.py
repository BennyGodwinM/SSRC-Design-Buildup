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
names = ["E.3 baseline", "A commercial class", "B custom 90 mm (rec.)", "C custom 70 mm"]
vals = [(1.12, 1.69, 2.51)] + [(m["concepts"][k]["lo"], m["concepts"][k]["nom"], m["concepts"][k]["hi"]) for k in "ABC"]
cols = [MU, CO, BL, TE]
for i, (n, v) in enumerate(zip(names, vals)):
    ax.barh(i, v[1]*1/LB*0+v[1]/LB, color=cols[i]); ax.errorbar(v[1]/LB, i, xerr=[[ (v[1]-v[0])/LB], [(v[2]-v[1])/LB]], color=TX, capsize=3, lw=1); ax.text(v[2]/LB+0.1, i, "%.2f lb (%.2f kg)" % (v[1]/LB, v[1]), va="center", fontsize=8, color=TX)
ax.set_yticks(range(4)); ax.set_yticklabels(names, fontsize=8); ax.invert_yaxis(); ax.set_xlabel("retractable gear mass, lb (bars nominal, whiskers lo-hi)"); ax.set_xlim(0, 8.5)
foot(ax, "SRC: gear_f/out/mass_f.json; E.3 values from ssrc.gear.loads (PR #22). Vendor items ASSUMED unless noted."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig2_mass.png")); plt.close()

# FIG 3.1 T/D
fig, ax = plt.subplots(figsize=(6.5, 3.4), dpi=150); hh = [3, 4, 5]
ax.plot(hh, [m["TD_nogear"][str(k*1000)] for k in hh], color=MU, lw=2, label="no gear drag"); 
for (n, v), c in zip(m["TD"].items(), (CO, BL, TE)): ax.plot(hh, [v[str(k*1000)] for k in hh], color=c, lw=2, marker="o", label=n)
ax.axhline(1.0, color=TX, lw=0.8, ls="--"); ax.set_xlabel("dash altitude, km (x 3,281 ft)"); ax.set_ylabel("T/D at M1.1"); ax.legend(fontsize=6.5, frameon=False)
foot(ax, "SRC: Rev E CFD drag + Sears-Haack bay model; pod/avionics drag not included."); fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(FIG, "fig3_td.png")); plt.close()

# workbook
wb = Workbook(); ws = wb.active; ws.title = "Mass"; ws.append(["Item", "lo kg", "nom kg", "hi kg", "nom lb", "Basis"])
for c in "ABC":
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
B = m["concepts"]["B"]; rows = "".join("<tr><td>%s</td><td>%.3f</td><td>%.3f</td><td>%.3f</td><td class=m>%.2f</td><td class=s>%s</td></tr>" % (i[0], i[1], i[2], i[3], i[2]/LB, i[4]) for i in B["items"])
def conc(c): v = m["concepts"][c]; return "%.2f / %.2f / %.2f kg" % (v["lo"], v["nom"], v["hi"])
td = m["TD"]["B 90 mm mains, 60 mm nose"]; ld = m["landing"]["a12_chute0"]; to = m["takeoff"]["30.0"]
html = f"""<!doctype html><html><head><meta charset=utf-8><title>SSRC-1 Rev F retractable gear</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel=stylesheet>
<style>:root{{--bg:#fff;--sf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0;--am:#A85F00}}body{{font:14px/1.45 'IBM Plex Sans',system-ui;color:var(--tx);background:var(--bg);max-width:820px;margin:40px auto;padding:0 20px}}
h1{{font:500 30px 'IBM Plex Serif',Georgia;margin:4px 0 12px}}h2{{font:500 22px 'IBM Plex Serif',Georgia;margin:34px 0 6px}}.tag{{font:11px 'IBM Plex Mono',ui-monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--bl)}}
.pill{{font:11px 'IBM Plex Mono';border:1px solid var(--bd);border-radius:99px;padding:1px 8px;color:var(--mu)}}table{{border-collapse:collapse;width:100%;font-size:12.5px;margin:8px 0}}td,th{{border-bottom:1px solid var(--bd);padding:4px 6px;text-align:left;vertical-align:top}}th{{font:600 11px 'IBM Plex Mono';color:var(--mu)}}td.m,td.s{{font-family:'IBM Plex Mono'}}td.s{{color:var(--mu);font-size:11px}}img{{width:100%;margin:6px 0}}.cap{{font:11px 'IBM Plex Mono';color:var(--mu)}}.key{{color:var(--am);font-weight:600}}.wm{{font:700 14px 'Instrument Sans';letter-spacing:-.025em}}</style></head><body>
<div class=tag>SSRC-1 REV F · GEAR AND LAUNCH</div><h1>Lightest compliant retractable gear</h1><span class=pill>DRAFT</span> <span class=pill>REV F.0</span>
<h2>1 Result</h2><p>Retractable tricycle gear (Benny's requirement). Recommended concept B: custom lightweight, 90 mm mains, 60 mm nose, forward-retracting nose leg. Mass <span class=key>{B['nom']/LB:.2f} lb ({B['nom']:.2f} kg)</span> nominal, lo/hi {B['lo']:.2f}/{B['hi']:.2f} kg, Monte Carlo P10-P90 {B['mc']['p10']:.2f}-{B['mc']['p90']:.2f} kg (P50 {B['mc']['p50']:.2f} kg). Plan on <b>{B['mc']['p50']:.2f} kg</b>, not the 1.12 kg low end. Retracted-bay drag {m['drag']['B 90 mm mains, 60 mm nose']['D3']/4.4482:.1f} lbf ({m['drag']['B 90 mm mains, 60 mm nose']['D3']:.0f} N) at M1.1, 9,800 ft; T/D {td['3000']:.2f}/{td['4000']:.2f}/{td['5000']:.2f} at 3/4/5 km before the avionics pod.</p>
<h2>2 Boom rules reading</h2><p>Rule 3.1 (boomsupersonic.com/prize, read 2026-12-22 via web fetch): MTOW 25 kg (55 lb) incl. fuel and landing gear; only fuel may be shed; nothing jettisoned, dropped or separated; takes off and stops "under its own control and power on the ground". Rule 3.6: "wheeled or belly" landing allowed. Retractable wheeled gear on the aircraft is compliant under every reading. No parachute text found. Quotes came through a summarizing fetch; verify against the raw page.</p>
<h2>3 Geometry</h2><div class=tag>FIG 1.1</div><img src="figs/fig1_layout.png"><div class=cap>Rev E.6 layout; gear stations from geom_f.py.</div>
<p>E.3 stations fail on the Rev E.6 CG (1.75-1.89 m): nose load {g['baseline']['nose_min']*100:.0f}-{g['baseline']['nose_max']*100:.0f} % (limit 6-20 %), and the nose bay (x {g['baseline']['bay_lo']:.2f}-{g['baseline']['bay_hi']:.2f} m) overlaps the avionics pod (x 0.40-0.92 m). Rev F: nose x {g['chosen']['xn']:.2f} m forward-retracting into x {g['chosen']['bay_lo']:.2f}-{g['chosen']['bay_hi']:.2f} m; mains x 2.08 m, half-track 0.24 m, centerline height 0.28 m. Nose load {g['chosen']['nose_min']*100:.0f}-{g['chosen']['nose_max']*100:.0f} %, tipback {g['chosen']['tipback']:.0f} deg, turnover {g['chosen']['turn']:.0f} deg. At H 0.28 m scrape is 16.8 deg (body) and 16.6 deg (down-fin tips), 14 deg required for the 12 deg alpha limiter. Mains sit forward of the delta leading edge at y 0.24 m, so they hang in external blisters and mount to the wing-root frames, not to a ring through the engine casing.</p>
<h2>4 Mass</h2><div class=tag>FIG 2.1</div><img src="figs/fig2_mass.png"><div class=cap>A: commercial-class units scaled to 25 kg. B: recommended. C: 70 mm wheels (tire at 15,000 rpm, unproven).</div>
<table><tr><th>Concept B item</th><th>lo kg</th><th>nom kg</th><th>hi kg</th><th>nom lb</th><th>Basis</th></tr>{rows}</table>
<p>Concepts: A {conc('A')}, B {conc('B')}, C {conc('C')} (lo/nom/hi). The brake heat sink is the largest line: no-chute stop dissipates {ld['E_brake_J']/1000:.0f} kJ, which needs {ld['E_brake_J']/(500*500)*1.2:.2f} kg of steel-class rotor at a 500 K rise (carbon-carbon would be roughly a third of that, at high cost). Anchors: Multiplex GP-14 FES 100 mm unit 490 g with brake and damper; JP Hobby 8 kg-class three-leg set 622 g. Everything else is ASSUMED pending weighed samples.</p>
<h2>5 Drag and performance</h2><div class=tag>FIG 3.1</div><img src="figs/fig3_td.png" style="width:70%">
<p>Fixed nose gear with retracting mains was rejected: {m['fixed_nose_only_N']:.0f} N of extra drag at M1.1, 3 km. Takeoff (gear sim, DUST low-speed lift): nose lifts at {to['V_nose_lift']*KT if False else to['V_nose_lift']/0.514444:.0f} kt, liftoff {to['V_lof']/0.514444:.0f} kt, ground roll {to['x_lof']*FT:.0f} ft. Landing at 12 deg, 15 % fuel, no chute: touchdown {ld['V_td']/0.514444:.0f} kt, roll {ld['roll']*FT:,.0f} ft, mean brake decel {ld['peak_decel_g']:.2f} g. These differ from the Rev E.6 mission-thread figures (110 kt floor, 1,035 ft) because this sim uses its own flare and brake model; use the E.6 values for the mission and these for gear sizing (conservative on brake energy).</p>
<h2>6 Open items</h2><ul><li>Weigh vendor wheels, brake rotors and retract units; every vendor line is an assumption.</li><li>CFD of nose blister in the inlet lip shock field (x 0.04-0.34 m), pod plus nose blister interference.</li><li>FEA of wing-root hardpoints (mass line 0.14 kg is an estimate).</li><li>Rotor thermal test; one-stop and two-stop (reflight) heat soak.</li><li>Reconcile ground-roll model with E.6 mission numbers.</li></ul>
<p class=cap style="margin-top:30px"><span class=wm>Benny</span> · {today} · REPORT 1/1</p></body></html>"""
open(os.path.join(HERE, "SSRC1_RevF_Gear_Report.html"), "w").write(html); print("ok")
