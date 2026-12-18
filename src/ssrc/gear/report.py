"""Build docs/gear/gear_report.html (benny-brand, light) and gear/chapter.json for the deliverables pipeline."""
import json, os, shutil, datetime
import numpy as np
from . import common as C
from .common import GP, lb, ft, inch, kt, lbf
S = json.load(open(os.path.join(C.OUT, "summary.json"))); R = C.ROOT
OUT = os.path.join(R, "docs", "gear"); FIG = os.path.join(OUT, "figs"); os.makedirs(FIG, exist_ok=True)
for f in os.listdir(os.path.join(R, "figures", "gear")): shutil.copy(os.path.join(R, "figures", "gear", f), FIG)
AM = S["aero_model_compare"]; g = S["geometry"]; T = S["takeoff"]; L = S["landing"]; M = S["mass"]; TR = S["trade"]; FE = S["fea"]; LO = S["loads"]; b = T["base"]; mt = M["totals"]
def f1(x): return f"{x:,.1f}"
def us(v_si, kind):
    return {"ft": f"{ft(v_si):,.0f} ft ({v_si:,.0f} m)", "kt": f"{kt(v_si):.0f} kt ({v_si:.1f} m/s)", "lb": f"{lb(v_si):.2f} lb ({v_si:.2f} kg)", "N": f"{lbf(v_si):,.0f} lbf ({v_si:,.0f} N)", "in": f"{inch(v_si):.1f} in ({v_si*1000:.0f} mm)"}[kind]
opt = {o["name"][:2]: o for o in TR["options"]}
chute_gain = L["conds"][1]["roll"]/L["conds"][0]["roll"]
res = [
 ("Tail scrape angle (limit)", f"{g['theta_tailstrike_deg']:.1f} deg", "", "gear/geometry.py"),
 ("Tip-back angle, landing CG", f"{g['worst']['tipback']:.1f} deg (req. >= 15)", "", "geometry.json"),
 ("Turnover angle, worst CG", f"{g['worst']['turn']:.1f} deg (req. <= 63)", "", "geometry.json"),
 ("Static nose load", f"{g['worst']['nose_min']*100:.0f} to {g['worst']['nose_max']*100:.0f} % of weight", "", "geometry.json"),
 ("Nose-lift speed (canard +/-30 deg)", us(b["V_nose_lift"], "kt"), "", "runway.py"),
 ("Liftoff speed", us(b["V_lof"], "kt"), "", "runway.py"),
 ("Takeoff ground roll", us(b["x_lof"], "ft"), "", "runway.py"),
 ("Takeoff distance to 50 ft", us(b["dist50"], "ft"), "", "runway.py"),
 ("Touchdown speed at 12 deg", us(L["alpha"][0]["V_td"], "kt"), "", "runway.py"),
 ("Landing roll, brakes only", us(L["conds"][1]["roll"], "ft"), "", "runway.py"),
 ("Landing roll, brakes + drag chute", us(L["conds"][0]["roll"], "ft"), "", "runway.py"),
 ("Gear mass, bottom-up nominal", us(mt["nom"], "lb"), "", "loads.mass_buildup"),
 ("Retracted-gear drag at M1.1, 10,000 ft", us(TR["blister_D3km_N"], "N"), "", "trade.py"),
]
def tbl(head, rows, cls=""):
    h = "".join(f"<th>{x}</th>" for x in head); r = "".join("<tr>"+"".join(f"<td>{c}</td>" for c in row)+"</tr>" for row in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table>"
trade_rows = [[o["name"], f"{lb(o['mass']['nom']):.2f} ({lb(o['mass']['lo']):.2f} to {lb(o['mass']['hi']):.2f})", f"{lbf(o['D_N']['4000']):,.0f}", f"{o['TD']['3000']:.2f} / {o['TD']['4000']:.2f} / {o['TD']['5000']:.2f}", "FAIL (T/D < 1)" if o["gate_fail"] else f"{o['score']:.2f}"] for o in TR["options"]]
case_rows = [[k, f"{lbf(v['Fz']*1.5):,.0f}", f"{lbf(v['Fx']*1.5):,.0f}", f"{lbf(v['Fy']*1.5):,.0f}"] for k, v in LO["cases"].items() if not k.startswith("nose")]
land_rows = [[c["name"], f"{kt(c['V_td']):.0f}", f"{ft(c['roll']):,.0f}", f"{c['E_brake_J']/1000:.1f}"] for c in L["conds"]]
site_rows = [[f"{ft(s['h']):,.0f} ft, +{s['dT']} K, mu {s['mu']}, wind {s['wind']:+.0f} m/s", f"{kt(s['V_lof']):.0f}", f"{ft(s['x_lof']):,.0f}", f"{ft(s['dist50']):,.0f}"] for s in T["site"]]
auth_rows = [[f"{a['xm']/0.3048:.2f}", f"{a['dmax']}", f"{kt(a['V_nose']):.0f}", f"{kt(a['V_lof']):.0f}", f"{ft(a['x_lof']):,.0f}"] for a in T["authority"]]
mass_rows = [[r["item"], f"{lb(r['lo']):.2f}", f"{lb(r['nom']):.2f}", f"{lb(r['hi']):.2f}", r["note"]] for r in M["rows"]]+[["<b>Total</b>", f"{lb(mt['lo']):.2f}", f"{lb(mt['nom']):.2f}", f"{lb(mt['hi']):.2f}", f"allowance {lb(0.65):.2f} lb (skid 0.35 kg + margin 0.30 kg)"]]
mc = T["mc"]
leg = FE["leg"]; ring = FE["ring"]
css = """:root{--bg:#fff;--s:#F6F7F9;--bd:#E3E5E9;--t:#0B0C0E;--m:#5B6068;--bl:#1F5FD0;--am:#A85F00}body{margin:0;background:var(--bg);color:var(--t);font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:40px 24px}h1{font:500 30px 'IBM Plex Serif',Georgia,serif;margin:4px 0 8px}h2{font:600 20px 'IBM Plex Sans';margin:36px 0 6px;border-top:1px solid var(--bd);padding-top:18px}
.tag{font:11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--bl)}.pill{border:1px solid var(--bd);border-radius:99px;padding:1px 8px;font:11px 'IBM Plex Mono',monospace;color:var(--m)}
table{border-collapse:collapse;width:100%;font-size:13px;margin:8px 0}th{font:600 11px 'IBM Plex Mono',monospace;text-align:left;color:var(--m);border-bottom:1px solid var(--bd);padding:4px 6px}td{padding:4px 6px;border-bottom:1px solid var(--bd)}
figure{margin:14px 0}figure img{width:100%}figcaption,.fn{font:12px 'IBM Plex Mono',monospace;color:var(--m)}.k{color:var(--am);font-weight:600}footer{margin-top:40px;border-top:1px solid var(--bd);padding-top:10px;font:12px 'IBM Plex Mono',monospace;color:var(--m)}.w{font:700 13px 'Instrument Sans',system-ui;letter-spacing:-.025em;color:var(--t)}"""
today = datetime.date.today().isoformat()
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>SSRC-1 Rev E landing gear and takeoff</title><meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet"><style>{css}</style></head><body><main>
<div class="tag">SSRC-1 Rev E &middot; Workstream: gear &amp; runway</div><h1>Landing gear, takeoff and landing</h1><span class="pill">DRAFT</span> <span class="pill">REV E</span>
<p>Runway gear for the Rev E canard-delta (24.9 kg cap, one JetCat P1000-class engine). Result: a retractable tricycle in three streamlined external bays is the only wheeled concept that keeps T/D above 1.0 at M1.1; it costs <span class="k">{lbf(TR['blister_D3km_N']):.0f} lbf ({TR['blister_D3km_N']:.0f} N)</span> of drag and {lb(mt['nom']):.2f} lb ({mt['nom']:.2f} kg) of mass, which is <span class="k">{lb(mt['nom']-0.65):.2f} lb ({mt['nom']-0.65:.2f} kg) over</span> the {lb(0.65):.2f} lb allowance. The aircraft leaves the ground in about {ft(b['x_lof']):.0f} ft but at {kt(b['V_lof']):.0f} kt, and lands at {kt(L['alpha'][0]['V_td']):.0f} kt when constrained to 12 deg.</p>
<h2>1. Summary of results</h2><div class="tag">TBL 1.1</div>{tbl(['Quantity','Value'], [[a, b_] for a, b_, _, _ in res])}
<p class="fn">Sources: analysis/gear/summary.json. Takeoff/landing numbers are 2-D simulations using the low-speed lift from DUST (PR #20, potential flow, no vortex lift, so conservative: 7-19 % below the VLM). With a vortex-lift (Polhamus) model liftoff is {kt(AM['polhamus']['V_lof']):.0f} kt, touchdown {kt(AM['polhamus']['V_td']):.0f} kt and the no-chute roll {ft(AM['polhamus']['roll_nochute']):,.0f} ft; the truth is between the two until separated-flow CFD exists.</p>
<h2>2. Why the gear cannot be inside the airframe</h2>
<p>The Rev E shell is 8 mm thick over the engine casing (radius {inch(ring['r_in']):.2f} in at the main station; shell {inch(ring['r_out']):.2f} in). The inlet duct fills the body forward of the engine and the engine fills it aft of 6.4 ft. There is no free volume for a wheel bay, and the wing is 4 % thick: {inch(0.04*0.7187):.2f} in at the root, less than a {inch(0.03):.1f} in wheel width. Every retract concept therefore needs external bays.</p>
<h2>3. Geometry</h2><div class="tag">FIG 1.1</div><figure><img src="figs/fig1_side_view.png" alt="side view"><figcaption>FIG 1.1 Side view, deployed gear and CG range.</figcaption></figure>
<p>Worked checks (full fuel, landing CG 2.01 m = 6.59 ft; centerline height H = {inch(GP['geometry']['H_cl']):.1f} in):</p>
<p><b>Tail scrape</b> tan&theta; = (H &minus; r<sub>tail</sub>)/(L &minus; x<sub>m</sub>) = (0.300 &minus; 0.062)/(2.800 &minus; 2.120) = 0.350, &theta; = <span class="k">{g['theta_tailstrike_deg']:.1f} deg</span>. This is the real scrape angle published in <code>params/gear.json</code> (the tailpipe fairing is the lowest aft point).<br>
<b>Tip-back</b> &theta;<sub>tb</sub> = atan[(x<sub>m</sub> &minus; x<sub>cg</sub>)/h<sub>cg</sub>] = atan[(2.120 &minus; 2.009)/0.307] = {g['worst']['tipback']:.1f} deg.<br>
<b>Turnover</b> &ell; = (x<sub>cg</sub> &minus; x<sub>n</sub>)y<sub>m</sub>/&radic;[(x<sub>m</sub> &minus; x<sub>n</sub>)<sup>2</sup> + y<sub>m</sub><sup>2</sup>], &psi; = atan(h<sub>cg</sub>/&ell;) = {g['worst']['turn']:.1f} deg (limit 63 deg, Raymer ch. 11).<br>
<b>Nose load</b> (x<sub>m</sub> &minus; x<sub>cg</sub>)/(x<sub>m</sub> &minus; x<sub>n</sub>) = {g['worst']['nose_min']*100:.1f} % (landing) to {g['worst']['nose_max']*100:.1f} % (full fuel).</p>
<div class="tag">FIG 2.1</div><figure><img src="figs/fig2_station_scan.png"><figcaption>FIG 2.1 Main station is boxed in: forward costs tip-back, aft costs rotation speed.</figcaption></figure>
<h2>4. Takeoff and rotation</h2>
<p>The ground model takes moments about the main contact point (weight, thrust at centerline height, drag, d'Alembert force, lift, canard pitching moment from the Rev E VLM, C<sub>m&delta;</sub> = 0.78 per rad). The high thrust line sits above the mains but cancels against the inertial relief, so the nose lifts only when the canard moment beats the weight moment about the mains. <b>Rotation speed is set by canard authority, not by lift.</b></p>
<div class="tag">FIG 3.1</div><figure><img src="figs/fig3_takeoff.png"><figcaption>FIG 3.1 Base case, 24.9 kg, full fuel, sea level, dry hard runway.</figcaption></figure>
<div class="tag">FIG 3.2</div><figure><img src="figs/fig3b_rotation_authority.png"><figcaption>FIG 3.2 Rotation authority (full fuel, worst CG).</figcaption></figure>
<div class="tag">TBL 4.1</div>{tbl(['Main station, ft','Canard travel, deg','Nose-lift, kt','Liftoff, kt','Roll, ft'], auth_rows)}
<div class="tag">TBL 4.2</div>{tbl(['Condition','Liftoff, kt','Ground roll, ft','To 50 ft, ft'], site_rows)}
<p>Monte-Carlo (N={S['takeoff']['mc_n']}; C<sub>L</sub> &plusmn;10 %, C<sub>m&delta;</sub> &plusmn;15 %, thrust &minus;3 &plusmn; 4 %, &mu;<sub>r</sub> 0.02-0.05): liftoff {kt(mc['V_lof']['p5']):.0f}-{kt(mc['V_lof']['p95']):.0f} kt (5-95 %), ground roll {ft(mc['x_lof']['p5']):.0f}-{ft(mc['x_lof']['p95']):.0f} ft, 50 ft at {ft(mc['dist50']['p5']):.0f}-{ft(mc['dist50']['p95']):.0f} ft. Nose-lift speed {kt(mc['V_nose']['p5']):.0f}-{kt(mc['V_nose']['p95']):.0f} kt.</p>
<h2>5. Landing</h2>
<p>Touchdown at 1.12 V<sub>s</sub> from a flare at the stated attitude, 1.5 s to brake application, chute (C<sub>d</sub>A 0.4 m<sup>2</sup>, {GP['chute']['mass_kg']} kg ASSUMED) 1 s after touchdown, brake friction 0.40 dry / 0.25 wet. Landing mass 22.3 kg (15 % fuel).</p>
<div class="tag">FIG 4.1</div><figure><img src="figs/fig4_landing.png"><figcaption>FIG 4.1 A higher scrape angle pays directly: 12 to 20 deg cuts touchdown speed by about a third and the no-chute roll by about 45 %.</figcaption></figure>
<div class="tag">TBL 5.1</div>{tbl(['Case (12 deg touchdown)','V<sub>td</sub>, kt','Roll, ft','Brake energy, kJ'], land_rows)}
<p>The chute cuts the roll by {chute_gain:.1f}x and the brake energy to about a quarter. With the chute a stop puts {L['wheels_brakes']['E_brake_J']/1000:.1f} kJ into the brakes (two 0.11 lb steel discs rise about {L['wheels_brakes']['disc_dT_K']:.0f} K); a no-chute stop is {S['landing']['E_nochute_J']/1000:.0f} kJ and about {S['landing']['E_nochute_J']/2/25:.0f} K on the same discs, which needs larger discs or a longer runway. Tire speed at touchdown is {L['wheels_brakes']['rpm_td']:,.0f} rpm for a 3.9 in wheel. Hot day 4,900 ft: touchdown {kt(L['conds'][5]['V_td']):.0f} kt.</p>
<h2>6. Concept trade</h2>
<div class="tag">TBL 6.1</div>{tbl(['Concept','Mass lb (low-high)','Drag at 13,100 ft, lbf','T/D at M1.1 (9.8 / 13.1 / 16.4 kft)','Score'], trade_rows)}
<div class="tag">FIG 5.1</div><figure><img src="figs/fig5_trade_TD.png"><figcaption>FIG 5.1 Fixed gear removes 0.5 to 0.7 of T/D even when fully faired.</figcaption></figure>
<p>Fixed gear: wheels and 0.7 in tube legs have C<sub>d</sub>A = {TR['CdA_bare']*1550:.0f} in<sup>2</sup> bare ({TR['CdA_faired']*1550:.0f} in<sup>2</sup> faired) against q = {lbf(TR['q']['3000'])/10.7639:.0f} psf at M1.1, 9.8 kft, so it cannot fly the dash. Retract bays: Sears-Haack equivalent body, D<sub>w</sub> = q(9&pi;/2)(V/l<sup>2</sup>)<sup>2</sup> x 1.5 interference, plus flat-plate friction; main bay {lbf(TR['blister_rows'][0]['each']):.1f} lbf each, nose {lbf(TR['blister_rows'][1]['each']):.1f} lbf (&plusmn;50 %, CFD of the bays is the next step). Scores weight perf 0.30, mass 0.20, rule risk 0.20, reuse 0.15, ops 0.15. The belly-skid concepts need Boom to accept a ground-left dolly or cradle; Benny decided not to ask, so they stay a fallback, not the baseline.</p>
<h2>7. Loads, struts, wheels, brakes, steering</h2>
<p>Limit sink {2.14} m/s ({2.14/0.3048:.1f} ft/s, FAR 23.725 minimum drop 9.2 in), reserve energy 10 ft/s (3.05 m/s). Stroke S = V<sup>2</sup>/[2g&eta;(n<sub>g</sub> &minus; L/W)] &minus; tire share: n<sub>g</sub> = 5 gives <span class="k">{inch(LO['stroke_m']['n5']):.1f} in ({LO['stroke_m']['n5']*1000:.0f} mm)</span> (&eta; 0.70). Ultimate = 1.5 x limit. Leg: carbon tube {inch(LO['tube']['OD']):.2f} in OD x {LO['tube']['t']*1000:.1f} mm wall ({LO['tube']['OD']*1000:.0f} mm), cantilever, governed by <b>{LO['governing']}</b>.</p>
<div class="tag">TBL 7.1</div>{tbl(['Case (per main, ultimate)','Vertical, lbf','Drag, lbf','Side, lbf'], case_rows)}
<p>Nose wheel steering needs {S['landing']['steering']['servo_kgcm']:.0f} kg&middot;cm at standstill ({S['landing']['steering']['N']:.0f} N on the wheel); a 20 kg&middot;cm servo has 3x margin. Main brake torque {S['landing']['wheels_brakes']['brake_torque_Nm']:.1f} N&middot;m per wheel at &mu; 0.40.</p>
<h2>8. FEA</h2>
<p>CalculiX: leg as 10 B32R pipe elements, root fixed, ultimate case. Tip deflection FE {inch(leg['tip_u_mag_m']):.2f} in vs hand calculation {inch(leg['analytic_tip_perp_m']):.2f} in (1 % agreement); peak Mises {leg['mises_max_Pa']/6.895e6:.0f} ksi against {leg['sigma_allow_Pa']/6.895e6:.0f} ksi allowable (hand calculation at the root: {leg['analytic_root_sigma_Pa']/6.895e6:.0f} ksi, so margin of safety is about 0.1; the allowable is an ASSUMED laminate value). Mount ring: S4 shell, {ring['t']*1000:.0f} mm, E = 50 GPa, outer edge fixed, peak {ring['mises_max_Pa']/6.895e6:.0f} ksi vs 58 ksi, so 2 mm is enough for strength; thickness is set by bearing and buckling of the lug, not by this check. Edge fixity is optimistic.</p>
<h2>9. Mass</h2><div class="tag">TBL 9.1</div>{tbl(['Item','Low, lb','Nominal, lb','High, lb','Basis'], mass_rows)}
<div class="tag">FIG 6.1</div><figure><img src="figs/fig6_mass.png"></figure>
<p><b>Flag for the Rev E integration thread:</b> Rev E carries the 0.35 kg skid with 0.30 kg margin. A wheeled gear at {mt['nom']:.2f} kg ({mt['lo']:.2f}-{mt['hi']:.2f}) leaves the airplane {mt['nom']-0.65:.2f} kg over the 24.9 kg cap in the nominal case; even the low case is {mt['lo']-0.65:.2f} kg over. Candidates: smaller 2.7 in wheels, no brakes plus chute-only stops, forward-only nose gear without steering (tow/rudder), less fuel, 5 g instead of 4 g sizing.</p>
<h2>10. Open items</h2>
<ul><li>Low-speed C<sub>L</sub>(&alpha;) is DUST potential flow (PR #20), which omits vortex lift; separated-flow CFD should bound the real value. Touchdown at 18-20 deg needs canard authority and SAS at SM &minus;10 % (landing CG); not yet checked.</li><li>CFD of the three bays at M1.1; bay shape trade against drag.</li><li>Retract kinematics (fold aft along the belly) drawn only as envelopes; no mechanism sizing.</li><li>Tire and brake vendor data; drag-chute deployment at 100 kt and chute-to-fuselage load path.</li><li>Rev E mass state is read live; rerun <code>python3 -m ssrc.gear.analyze</code> after the integration thread changes CG.</li></ul>
<h2>Sources</h2><p class="fn">Raymer, <i>Aircraft Design: A Conceptual Approach</i> (gear geometry, friction coefficients); FAR 14 CFR 23.471-23.499, 23.725; Low-speed aero: DUST 0.7.2 results from PR #20 (lowspeed/); Polhamus, NASA TN D-3767 (1966, comparison only); Hoerner, <i>Fluid-Dynamic Drag</i>; Sears-Haack wave drag (Ashley &amp; Landahl); Knacke, <i>Parachute Recovery Systems Design Manual</i>; Rev E data: params/ssrc1_revE.json, analysis/revE_perf.json.</p>
<footer><span class="w">Benny</span> &middot; {today} &middot; gear/1</footer></main></body></html>"""
open(os.path.join(OUT, "gear_report.html"), "w").write(html)
# chapter.json
chap = dict(id="gear", title="Landing gear, takeoff and landing", owner="Design landing gear and takeoff", status="draft",
    abstract=(f"A retractable tricycle in three streamlined external bays is the only wheeled concept that holds T/D above 1.0 at M1.1; fixed gear fails (T/D 0.4-0.7). Retracted-gear drag is {lbf(TR['blister_D3km_N']):.0f} lbf ({TR['blister_D3km_N']:.0f} N) at 9,800 ft; gear mass {lb(mt['nom']):.2f} lb ({mt['nom']:.2f} kg) is {lb(mt['nom']-0.65):.2f} lb over the allowance. "
              f"Tail scrape angle {g['theta_tailstrike_deg']:.1f} deg, nose lifts at {kt(b['V_nose_lift']):.0f} kt, liftoff {kt(b['V_lof']):.0f} kt after {ft(b['x_lof']):.0f} ft; landing at 12 deg is {kt(L['alpha'][0]['V_td']):.0f} kt with {ft(L['conds'][1]['roll']):,.0f} ft on brakes or {ft(L['conds'][0]['roll']):,.0f} ft with a drag chute."),
    results=[dict(name=a, us=b_, si="", source=s) for a, b_, _, s in res],
    tables=[dict(caption="Gear concept trade", head=["Concept", "Mass lb (low-high)", "Drag lbf at 13,100 ft", "T/D at M1.1, 9.8/13.1/16.4 kft", "Score"], rows=trade_rows),
            dict(caption="Landing cases", head=["Case", "V_td kt", "Roll ft", "Brake energy kJ"], rows=land_rows), dict(caption="Gear mass build-up", head=["Item", "Low lb", "Nom lb", "High lb", "Basis"], rows=mass_rows)],
    figures=[dict(path=f"figs/{n}", caption=c, source="src/ssrc/gear/figs.py") for n, c in (("fig1_side_view.png", "FIG 1.1 Gear geometry and CG range"), ("fig2_station_scan.png", "FIG 2.1 Main gear station scan"), ("fig3_takeoff.png", "FIG 3.1 Takeoff roll"), ("fig3b_rotation_authority.png", "FIG 3.2 Rotation authority"), ("fig4_landing.png", "FIG 4.1 Landing roll vs touchdown attitude"), ("fig5_trade_TD.png", "FIG 5.1 T/D by gear concept"), ("fig6_mass.png", "FIG 6.1 Gear mass build-up"))],
    animations=[], body_md=open(os.path.join(OUT, "gear_report.html")).read() and "See docs/gear/gear_report.html for the full chapter with worked steps. Geometry checks, takeoff/landing simulation, trade, loads, FEA and mass are in src/ssrc/gear/ and analysis/gear/summary.json.",
    sources=[dict(key="Raymer", cite="Raymer, Aircraft Design: A Conceptual Approach, AIAA", url=""), dict(key="FAR23", cite="14 CFR Part 23, 23.471-23.499, 23.725", url="https://www.ecfr.gov/current/title-14/part-23"), dict(key="Polhamus", cite="Polhamus, NASA TN D-3767, 1966", url="https://ntrs.nasa.gov"), dict(key="Hoerner", cite="Hoerner, Fluid-Dynamic Drag, 1965", url="")],
    open_items=["Gear mass is over the allowance; integration thread to find offsets", "Bound low-speed CL with separated-flow CFD (DUST omits vortex lift)", "CFD of retract bays at M1.1", "Landing trim at 18-20 deg with SM -10 %"])
os.makedirs(os.path.join(R, "gear"), exist_ok=True); json.dump(chap, open(os.path.join(R, "gear", "chapter.json"), "w"), indent=1)
for f in os.listdir(FIG): shutil.copy(os.path.join(FIG, f), os.path.join(R, "gear", "figs", f)) if os.path.isdir(os.path.join(R, "gear", "figs")) else (os.makedirs(os.path.join(R, "gear", "figs"), exist_ok=True), shutil.copy(os.path.join(FIG, f), os.path.join(R, "gear", "figs", f)))
print("ok")
