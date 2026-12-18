"""Builds fuel_thermal/SSRC1_RevE_Fuel_Thermal.html (benny-brand light) and fuel_thermal/chapter.json from analysis/*.json. US customary with SI in parentheses."""
import json, datetime, base64, os
import numpy as np
fu = json.load(open("analysis/fuel.json")); th = json.load(open("analysis/thermal.json")); cad = json.load(open("analysis/cad.json"))
L_ = 3.78541; IN = 39.3701; LB = 2.20462; F = lambda c: c*1.8+32
today = datetime.date.today().isoformat()
def gal(l): return "%.2f gal (%.1f L)" % (l/L_, l)
opt = fu["options"]; V_req = fu["volume"]["required_bag_L"]
th28 = [s for s in fu["scan"] if s["theta"] == 2.8 and s["x_start"] == 0.3][0]; base = [s for s in fu["scan"] if s["theta"] is None and s["x_start"] == 0.3][0]
dpt = (th28["pt_ratio"]/base["pt_ratio"]-1)*100
sens = {s["structure_allowance_mm"]: s["V_L"] for s in fu["sensitivity"]}
cg = {c["x_fuel"]: c for c in fu["cg"]}
sk = th["skin_fuel"]; hot = sk["hot day, white, x=1.2 m (tank)"]
def row(*c): return "<tr>"+"".join("<td>%s</td>" % x for x in c)+"</tr>"
def tbl(cap, head, rows, n): return '<div class="tag">TBL %s</div><table><caption>%s</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (n, cap, "".join("<th>%s</th>" % h for h in head), "".join(row(*r) for r in rows))
def fig(path, cap, n): return '<figure><img src="%s"><figcaption><span class="tag">FIG %s</span> %s</figcaption></figure>' % (path, n, cap)

T1 = [[k.split(" (")[0] if k.startswith("O1") else k, "%.1f" % (v["V_L"]/L_*1000/1000), "%.1f" % v["V_L"], "%.0f" % (v["x_centroid"]*IN), "%+.1f" % ((v.get("pt_ratio", fu["duct_baseline"]["pt_ratio"])/fu["duct_baseline"]["pt_ratio"]-1)*100), "%.1f" % (v.get("dD_wave_N", 0)+v.get("dD_fric_N", 0))] for k, v in opt.items()]
T1 = [[r[0], "%.2f" % (float(r[2])/L_), r[2], r[3], r[4], r[5]] for r in T1]
T2 = [["%.1f in (%.1f mm)" % (k/25.4, k)]+["%.1f" % v[kk] for kk in ("None", "2.8", "3.0")] for k, v in sens.items()]
T3 = [[n, "%.2f lb (%.3f kg)" % (m*LB, m)] for n, m in fu["mass"]["items"]]+[["Total", "%.2f lb (%.2f kg)" % (fu["mass"]["total_kg"]*LB, fu["mass"]["total_kg"])], ["Mass-model budget (params fuel_system_kg)", "%.2f lb (%.2f kg)" % (fu["mass"]["budget_kg"]*LB, fu["mass"]["budget_kg"])], ["Over budget", "%.2f lb (%.2f kg)" % (fu["mass"]["over_kg"]*LB, fu["mass"]["over_kg"])]]
T4 = [["%.0f (%.2f)" % (c["x_fuel"]*IN, c["x_fuel"]), "%.1f (%.0f)" % (c["travel_cg_m"]*IN, c["travel_cg_m"]*1000), "%.0f" % (c["dSM_M03_full_to_15"]*100), "%.0f" % (c["dSM_M11_full_to_15"]*100)] for c in fu["cg"]]
bay = {(b["case"], b["Tcasing_C"], b["config"]): b for b in th["bay"]}
T5 = []
for case in ("Rail, full power, still air, hot day", "Dash M1.1, 3 km, hot day"):
    for cfg in ("no shield", "foil shield", "shield + purge 5 g/s", "shield + purge 15 g/s"):
        T5.append([case.split(",")[0], cfg]+["%.0f (%.0f)" % (F(bay[(case, T, cfg)]["Tskin_C"]), bay[(case, T, cfg)]["Tskin_C"]) for T in (200, 300, 400)])
sp = th["soak_prof"]
T6 = [[n.split("|")[0].replace(" (fuselage thread, 870 K peak)", " (fuselage thread)"), n.split("|")[1], n.split("|")[2]+" s", "%.0f (%.0f)" % (F(v["Tc0_C"]), v["Tc0_C"]), "%.0f (%.0f)" % (F(v["peak_skin_C"]), v["peak_skin_C"])] for n, v in sp.items()]
af = th["avionics_flight"]
T7 = [[k, "%.0f (%.0f)" % (F(v["start_flight_C"]), v["start_flight_C"]), "%.0f (%.0f)" % (F(v["peak_flight_C"]), v["peak_flight_C"])] for k, v in af.items()]
aft = th["aft_shell"]
T8 = [[o["name"], "%.2f lb (%.2f kg)" % (o["mass_kg"]*LB, o["mass_kg"])] for o in aft["options"]]+[["Baseline CFRP aft of engine face (0.65 kg/m2 x %.1f ft2)" % (aft["area_m2"]*10.764), "%.2f lb (%.2f kg)" % (aft["baseline_cfrp_kg"]*LB, aft["baseline_cfrp_kg"])]]
fd = fu["feed"]; sl = fd["slosh"]
taw = [r for r in th["taw"] if r["dT"] == 25.0 and r["h_m"] == 3000.0][0]
body = f"""
<h2>1. Summary</h2>
<ul>
<li><b>Fuel did not fit.</b> Rev E carries 3.7 kg (8.2 lb, {gal(fu['volume']['fuel_L'])}) and needs a {gal(V_req)} bag (unusable 4 %, ullage 3 %, +40 K expansion). The annulus between the inlet duct and the skin gives {gal(base['V_L'])} at the baseline duct. Shell structure of 3-5 mm cuts that further to 2-3 L, matching the mass thread (3.6 L).</li>
<li><b>Fix:</b> a duct diffuser half-angle of 2.8 deg (baseline 2.4 deg, 1.6 m long) with the outer mold line unchanged: {gal(th28['V_L'])} net, {th28['V_L']/V_req:.2f}x the requirement. Inlet total-pressure recovery changes {dpt:+.1f} % (screening). Parameter <code>inlet.diffuser_half_angle_deg</code> added to design.py (default off).</li>
<li><b>CG:</b> with no transfer pump, CG travel across the burn is set by the fuel centroid. Centroid at 40 in (1.02 m) gives {cg[1.0]['travel_cg_m']*IN:.1f} in of CG travel; at 71 in (1.8 m) it is {cg[1.8]['travel_cg_m']*IN:.1f} in. The volume sits at 41 in (1.04 m) because the annulus is largest where the duct is small; moving it aft costs static margin at full fuel (TBL 2.1).</li>
<li><b>Feed:</b> positive-expulsion bag, 0.25 L collector at the aft low point, no transfer pump. Dissolved-air release on the climb is the main feed risk (void fraction up to {max(b['void_fraction_if_all_in_feed'] for b in fd['bubbles'])*100:.0f} % if all air left solution in 12 s).</li>
<li><b>Mass:</b> bottom-up fuel system {fu['mass']['total_kg']*LB:.2f} lb ({fu['mass']['total_kg']:.2f} kg) vs {fu['mass']['budget_kg']*LB:.2f} lb ({fu['mass']['budget_kg']:.2f} kg) in the mass model: +{fu['mass']['over_kg']*LB:.2f} lb ({fu['mass']['over_kg']:.2f} kg). Rev E margin is 0.30 kg.</li>
<li><b>Aero heating:</b> adiabatic wall {F(taw['Taw_C@M1.10']):.0f} F ({taw['Taw_C@M1.10']:.0f} C) at M1.1, 9,840 ft on a hot day (ISA+45 F); skin peaks {F(hot['peak_skin_C']):.0f} F ({hot['peak_skin_C']:.0f} C). Fuel bulk stays {F(hot['peak_fuel_C']):.0f} F ({hot['peak_fuel_C']:.0f} C). Use a 248 F (120 C) cure epoxy or better on all skins.</li>
<li><b>Engine bay:</b> bare composite 0.14 in (3.5 mm) from the casing exceeds the resin limit. A 0.002 in (0.05 mm) Ti foil shield, a 0.08 in<sup>2</sup> (0.5 cm<sup>2</sup>) duct-to-nozzle purge slot and a starter cool-down run keep the skin below 95 C (203 F) without aerogel or Inconel over the casing; ground full power needs blowing for the aft 10 in.</li>
</ul>
<h2>2. Fuel system</h2>
<h3>2.1 Volume budget and the duct trade</h3>
<p>The bag fills the annulus between duct wall and skin: net gap = (OML - duct) - 1.0 mm skin - 0.6 mm duct wall - 2 x 0.5 mm clearance, times a 0.88 packing factor for bulkheads and fittings. Over x = 12 to 71 in (0.30 to 1.80 m) the baseline gives {gal(base['V_L'])}.</p>
{fig('figs/fig1_1_packaging.png','Packaging section. Blue: bag with the 2.8 deg diffuser. Orange: baseline duct.','1.1')}
{tbl('Options for closing the volume gap (required %s). Drag changes are area-rule deltas (truncated series, use as deltas only) plus friction.' % gal(V_req), ['Option','Volume [gal]','Volume [L]','Centroid [in]','Duct recovery [%]','Drag change at M1.1 [lbf]'], [r[:5]+["%.1f" % (float(r[5])*0.22481)] for r in T1], '1.1')}
{fig('figs/fig1_2_volume_vs_angle.png','Volume against diffuser half-angle, with duct recovery change.','1.2')}
<p>Volume is very sensitive to the duct profile: the annulus is only 0.3 in (8 mm) thick overall, so a small duct change moves a large fraction of it. The recommendation is the 2.8 deg duct with the OML untouched. If the inlet thread rejects it, adding 0.12 in (3 mm) of radius over the tank length gives {gal(opt['O3 OML +2 mm radius over tank']['V_L']*1.0)} at +2 mm and costs about {(opt['O3 OML +4 mm radius over tank']['dD_wave_N']+opt['O3 OML +4 mm radius over tank']['dD_fric_N'])*0.22481:.1f} lbf at +4 mm.</p>
{tbl('Bag volume [L] against structural allowance (skin + duct wall + clearances), by duct design. Required %.1f L.' % V_req, ['Allowance','Baseline duct','2.8 deg','3.0 deg'], T2, '1.2')}
<p>The 2.8 deg duct stays above the requirement up to a 4.5 mm allowance; at 5.5 mm it falls short, so the wall structure (skin 1.0 mm, duct 0.6 mm, bag clearance) must be held to the values above, or the half-angle raised to 3.0 deg.</p>
<h3>2.2 CG with no transfer pump</h3>
<p>With one feed group the fuel centroid x<sub>f</sub> is fixed and CG moves as x<sub>cg</sub> = x<sub>cg,empty</sub> - (m<sub>f</sub>/M)(x<sub>cg,empty</sub> - x<sub>f</sub>). Two tanks drawn in a fixed ratio through orifices behave as one tank at the weighted centroid, so a pump buys nothing unless it moves the ratio during the burn. Travel from full to 15 % fuel is {cg[1.0]['rows'][0]['x_cg']*IN:.1f} to {cg[1.0]['rows'][2]['x_cg']*IN:.1f} in for the Rev E tank position.</p>
{fig('figs/fig2_1_cg_sm.png','CG and M1.1 static margin against fuel remaining, for fuel centroids from 39 to 79 in.','2.1')}
{tbl('CG travel and static-margin change from full to 15 % fuel, wing position fixed at the Rev E value. Negative static margin as in Rev E (SAS required).', ['Fuel centroid [in (m)]','CG travel [in (mm)]','dSM M0.3 [pts]','dSM M1.1 [pts]'], T4, '2.1')}
<p>The achievable centroid is about 41 in, because the annulus volume is where the duct is small. A centroid at 55 in would halve the travel, but holding it needs the bag in the rear 0.5 m, where the annulus is only 5.5 mm thick: {gal([s for s in fu['scan'] if s['theta']==3.5 and s['x_start']==0.9][0]['V_L'])} between 35 and 71 in with a 3.5 deg diffuser, at {(([s for s in fu['scan'] if s['theta']==3.5][0]['pt_ratio'])/fu['duct_baseline']['pt_ratio']-1)*100:+.1f} % duct recovery. That trade belongs to the Rev E integration thread, which also owns wing placement (moving the wing aft by the travel difference recovers the margin).</p>
<h3>2.3 Feed, collector, slosh, venting</h3>
<ul>
<li><b>Expulsion:</b> a bag with no gravity dependence. The engine pump draws through a 6 mm line: {fd['line']['Q_L_min']:.1f} L/min at full power, {fd['line']['v_ms']:.1f} m/s, line plus filter loss {fd['line']['dp_kPa']:.1f} kPa at -4 F (cold fuel, 8 cSt).</li>
<li><b>NPSH:</b> margin against vapour pressure and a 3 kPa pump requirement is positive in every case: {min(n['margin_kPa'] for n in fd['npsh']):.0f} kPa minimum (16,400 ft, 140 F fuel, unpressurized bag). A 0.7 psi (5 kPa) ram bleed adds margin but is not required.</li>
<li><b>Launch load:</b> 2.7 g rail launch gives {fd['accel']['dp_whole_tank_kPa']:.0f} kPa across an undivided tank and {fd['accel']['dp_per_compartment_kPa']:.1f} kPa across each of four {fd['accel']['compartment_len_m']*IN:.0f} in compartments. Compartments (3 mm bulkheads) keep bag loads low and put the pickup at the aft end of each.</li>
<li><b>Collector:</b> {fd['hopper']['volume_L']:.2f} L, a 90 deg sector at the aft low point of compartment 4: 3 s ride-through at full flow ({fd['hopper']['flow_L_s']*60:.1f} L/min x 3 s = {fd['hopper']['flow_L_s']*3:.2f} L with margin), a vane to separate bubbles, and a vent line back to the bag. CAD volume {cad['hopper_L']:.2f} L.</li>
<li><b>Dissolved air:</b> Jet A holds about 24 % air by volume at sea level (ASSUMED order of magnitude). A climb to 9,840 ft releases up to {fd['bubbles'][0]['air_L']:.2f} L of air per {fu['volume']['fuel_L']:.1f} L of fuel; to 16,400 ft {fd['bubbles'][2]['air_L']:.2f} L. If it left solution in 12 s the feed line would see a {fd['bubbles'][0]['void_fraction_if_all_in_feed']*100:.0f} % void fraction. Real release is slower, but this is the top feed risk: deaerate on fill, fill from cold, hold 5 kPa bag pressure, and test on a thrust rig with an altitude chamber or a vacuum pot.</li>
<li><b>Slosh:</b> first axial mode {sl['f1_Hz']:.2f} Hz in a {sl['compartment_len_m']*IN:.0f} in compartment (Abramson deep-tank estimate, screening). Gap of {sl['gap_mm']:.1f} mm gives Bond number {sl['Bond_1g']:.1f} at 1 g ({sl['Bond_0p1g']:.1f} at 0.1 g) and viscous damping ratio {sl['zeta']:.2f}; capillary rise {sl['capillary_rise_mm']:.0f} mm. Slosh mass is a small fraction of aircraft pitch inertia and sits at 1 Hz, far below the 8 Hz short-period/SAS band, so no coupling is expected.</li>
<li><b>Venting:</b> the bag is collapsible; the shell side vents to ambient. Climb at {fd['vent']['dpdt_Pa_s']/1000:.1f} kPa/s on {fd['vent']['V_air_L']:.1f} L of shell air needs {fd['vent']['vent_dia_mm']:.1f} mm; use a 3 mm flush port on a low-pressure location (icing, debris) plus a 5 kPa relief.</li>
</ul>
<h3>2.4 Mass</h3>
{tbl('Bottom-up fuel system mass.', ['Item','Mass'], T3, '2.2')}
{fig('figs/fig1_3_cad.png','CAD of the bag, collector, duct, engine and shield (STEP in cad/, driven by the same Design object as geom/ssrc_master.json).','1.3')}
<p>CAD bag volume is {cad['tank_volume_L']:.2f} L gross (6.7 L net with the packing factor), matching the analysis to 0.2 %.</p>
<h2>3. Thermal management</h2>
<h3>3.1 Aero heating</h3>
<p>Recovery temperature T<sub>aw</sub> = T<sub>e</sub> (1 + r (&gamma;-1)/2 M<sup>2</sup>) with r = 0.89 (turbulent). At M1.1, 9,840 ft, hot day (T<sub>e</sub> = 294 K): T<sub>aw</sub> = 294 x (1 + 0.89 x 0.2 x 1.21) = 357 K = {F(taw['Taw_C@M1.10']):.0f} F. Skin transient: Eckert reference-temperature film coefficient, 1.0 mm CFRP lumped, heat to the fuel through a 5 mm gap.</p>
{fig('figs/fig3_1_skin_temp.png','Skin, adiabatic wall and fuel temperature through one flight.','3.1')}
<p>The thin skin follows the adiabatic wall within about 5 s, so the peak is set by the day: {F(sk['standard day (ISA)']['peak_skin_C']):.0f} F ({sk['standard day (ISA)']['peak_skin_C']:.0f} C) on a standard day, {F(hot['peak_skin_C']):.0f} F ({hot['peak_skin_C']:.0f} C) hot. The fuel changes by under 20 F. Sun-soaked dark skin on the rail starts the flight at 167 F (75 C) and still peaks at {F(sk['hot day, dark (T0 75 C)']['peak_skin_C']):.0f} F, because the climb cools it first.</p>
<h3>3.2 Engine bay</h3>
<p>The casing temperature profile is the main unknown: no vendor data. Compressor exit temperature T<sub>t3</sub> = {th['Tt3_static_C']:.0f} C is computed from the cycle model; combustor casing runs near it; the turbine casing is taken at {th['casing_profiles_C']['nominal'][-2]} C nominal ({th['casing_profiles_C']['high (fuselage thread, 870 K peak)'][-2]} C in the fuselage thread's profile), against a 720 C EGT limit. Clearance: casing radius 4.61 in; the foil sits 0.14 in (3.5 mm) off the casing and 0.14 in from the skin inner face.</p>
{fig('figs/fig3_2b_profile.png','Skin temperature along the engine for four protection options. Dotted line: 95 C epoxy limit (cure Tg 120 C less 25 K).','3.2')}
{tbl('Peak skin temperature over the engine, F (C), by casing temperature, uniform casing.', ['Case','Protection','Casing 392 F (200 C)','Casing 572 F (300 C)','Casing 752 F (400 C)'], T5, '3.1')}
<p>Purge flow in flight: a {th['purge']['M1.1 3 km']['mdot_kg_s']*1000:.1f} g/s flow ({th['purge']['M1.1 3 km']['dp_Pa']/1000:.0f} kPa across a 0.08 in<sup>2</sup> slot, duct pressure at the engine face against nozzle-annulus base pressure) is 0.6 % of engine airflow. On the ground the available pressure difference is only about 0.6 kPa (jet-entrainment suction, ASSUMED) and a 0.5 cm<sup>2</sup> slot passes {th['purge']['ground']['mdot_kg_s']*1000:.1f} g/s, so ground cooling comes from the starter cool-down and a ground blower, not the slot. Ground full power is only 6 s on the rail; the steady-state numbers are therefore conservative (skin time constant about 77 s).</p>
{tbl('Post-shutdown soak, peak skin temperature, F (C). Casing 3 kg lumped starting at the turbine-section temperature after a starter cool-down of the stated length.', ['Casing profile','Shield','Cool-down','Casing start F (C)','Peak skin F (C)'], T6, '3.2')}
<p>A 60 s starter cool-down (starter cool-down after shutdown, common turbine practice; confirm the JetCat ECU routine) removes the need for aerogel: foil-shielded skin peaks at {F(sp['nominal|foil|60']['peak_skin_C']):.0f} F ({sp['nominal|foil|60']['peak_skin_C']:.0f} C) from a 149 F (65 C) sun-warm start. Without it the peak is {F(sp['nominal|foil|0']['peak_skin_C']):.0f} F ({sp['nominal|foil|0']['peak_skin_C']:.0f} C) nominal and {F(sp['high (fuselage thread, 870 K peak)|foil|0']['peak_skin_C']):.0f} F ({sp['high (fuselage thread, 870 K peak)|foil|0']['peak_skin_C']:.0f} C) with the fuselage thread's profile.</p>
<h3>3.3 Aft shell and tailpipe</h3>
{tbl('Shell options aft of the engine face. Tailpipe wall at M1.1 with gas at 630 C: %.0f-%.0f F (%.0f-%.0f C) for inside film coefficients of 80-250 W/m2/K.' % (F(aft['tailpipe_wall_C']['80']), F(aft['tailpipe_wall_C']['250']), aft['tailpipe_wall_C']['80'], aft['tailpipe_wall_C']['250']), ['Option','Mass'], T8, '3.3')}
{tbl('Thin Ti tailpipe wall in flight (M1.1, 9,840 ft, hot day), F (C). Gas side Dittus-Boelter with the engine at 2.2 kg/s; "sleeve" = a 0.4 in (10 mm) ceramic-paper sleeve that halves the gas-side film coefficient.', ['EGT [C]','x [in (m)]','Gas speed [ft/s]','Bare wall','With sleeve'], [["%.0f" % t['EGT_C'], "%.0f (%.2f)" % (t['x_m']*IN, t['x_m']), "%.0f" % (t['V_ms']*3.2808), "%.0f (%.0f)" % (F(t['Tw_bare_C']), t['Tw_bare_C']), "%.0f (%.0f)" % (F(t['Tw_sleeve_C']), t['Tw_sleeve_C'])] for t in th['aft_tube']], '3.5')}
<p><b>The Ti aft tube does not stay below 600 F with a bare wall.</b> At 630 C EGT the wall is 696 F (369 C) at x = 98 in (2.5 m) rising to 842 F (450 C) at the nozzle; at the 750 C EGT limit it reaches 999 F (537 C). A 0.4 in ceramic sleeve brings it to 530-679 F (277-359 C). Titanium 6Al-4V keeps useful strength to about 600-700 F, so use Inconel 625 (option C, +0.9 lb) for the last 4-6 in, or accept Ti with the sleeve and a thrust-rig thermocouple check. Soak is bounded by the flight value: when the gas stops the thin wall cools with a time constant near 25 s; the only soak risk is conduction from the hot turbine flange, which the bay shield study (TBL 3.2) covers.</p>
<p>Option A (high-Tg CFRP with foil) costs {(aft['options'][0]['mass_kg']-aft['baseline_cfrp_kg'])*LB:.2f} lb ({aft['options'][0]['mass_kg']-aft['baseline_cfrp_kg']:.2f} kg) more than baseline; a titanium aft shell costs {(aft['options'][1]['mass_kg']-aft['baseline_cfrp_kg'])*LB:.2f} lb ({aft['options'][1]['mass_kg']-aft['baseline_cfrp_kg']:.2f} kg). Aft of the nozzle plane the tailpipe is metal in all options.</p>
<h3>3.4 Avionics</h3>
<p>Fifteen watts (flight controller, GNSS, radio, telemetry, air-data conditioning, servo drivers; ASSUMED) in a ring module at x = 12 to 30 in against the fuel bag. Thirty minutes on a 104 F rail in 900 W/m<sup>2</sup> sun, then the flight:</p>
{fig('figs/fig3_3_avionics.png','Avionics temperature while waiting on the rail.','3.3')}
{tbl('Avionics temperature at launch and peak in flight, F (C).', ['Case','At launch','Peak in flight'], T7, '3.4')}
<p>All cases stay below 158 F (70 C). The nose must be light-coloured; a 2 W/K graphite strap to the fuel bag lowers the peak 3-4 F and makes the module insensitive to paint. Fuel bulk (8.2 lb x 0.48 Btu/lb/F) absorbs 15 W for 5 min with a 0.6 F rise. <b>Volume:</b> 1.1 kg of avionics needs roughly 2.4 L; the 0.3 in annulus ahead of the bag holds well under 1 L even with flex boards. Avionics, parachute and battery have no home in the current volume budget: open item for the systems thread.</p>
<h2>4. Interfaces and open items</h2>
<ul>
<li>design.py: optional <code>inlet.diffuser_half_angle_deg</code> (default none; OML always from the baseline duct). Value to adopt: 2.8. Inlet thread: CFD of the 2.8 deg duct (recovery, separation), and shifts of the duct throat Mach in the steeper section.</li>
<li>Mass: fuel system {fu['mass']['over_kg']:.2f} kg over the 0.35 kg allocation; engine-bay shell option A +0.12 kg; both exceed the 0.30 kg Rev E margin together with the 0.49 kg risk growth from the mass thread.</li>
<li>CG: Rev E integration thread to choose fuel centroid and re-place the wing (TBL 2.1).</li>
<li>Engine: vendor casing temperature map and tail-cone drawing; casing 3 kg lump (ASSUMED); cool-down time constant 25 s (ASSUMED).</li>
<li>Test: air-release test of fuel at altitude; bag expulsion at 2.7 g and negative g; engine-bay thermocouple survey on the thrust rig (docs/thrust_rig_test_plan.md).</li>
<li>Avionics ring and parachute volume.</li>
</ul>
<h2>5. Sources and assumptions</h2>
<ul>
<li>JetCat PRO engines 2024 table (P1000-PRO: 2,900 ml/min, EGT 480-720 C, 234 mm diameter): <a href="https://www.jetcat.de/jetcat/2024/2025/JetCat%20PROEngines%202024.pdf">jetcat.de</a>, via docs/research/notes/propulsion_and_inlets.md.</li>
<li>Recovery factor r about 0.88-0.89, stagnation temperature relation: NASA NTRS 19930090549; docs/research/notes/structures_thermal_tools.md.</li>
<li>Eckert reference temperature method; Reynolds analogy; concentric-cylinder radiation and conduction; Dh/Nusselt for annular flow: Incropera et al., <i>Fundamentals of Heat and Mass Transfer</i>; Anderson, <i>Hypersonic and High-Temperature Gas Dynamics</i> (textbook values, not re-fetched).</li>
<li>Jet A-1 properties (density 775-840 kg/m3, viscosity max 8 cSt at -20 C, flash point 38 C min): ASTM D1655; CRC Report 530, <i>Handbook of Aviation Fuel Properties</i> (search result listing only; values are typical, not read from the document here).</li>
<li>Abramson, <i>The Dynamic Behavior of Liquids in Moving Containers</i>, NASA SP-106 (slosh frequency formula, from memory, screening use).</li>
<li>Diffuser loss coefficients K(2&theta;): typical conical-diffuser values (Idelchik, <i>Handbook of Hydraulic Resistance</i>), ASSUMED table; needs inlet CFD.</li>
<li>ASSUMED: all values flagged in <code>ftcommon.py</code>; casing temperature profile; air solubility; collector sizing; avionics dissipation; jet-entrainment ground purge pressure.</li>
</ul>
"""
css = """:root{--bg:#fff;--s:#F6F7F9;--b:#E3E5E9;--t:#0B0C0E;--m:#5B6068;--bl:#1F5FD0;--am:#A85F00}
body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:var(--t);background:var(--bg);max-width:860px;margin:40px auto;padding:0 20px}
h1{font:500 30px/1.2 'IBM Plex Serif',Georgia,serif;margin:6px 0 4px}h2{font:500 22px 'IBM Plex Serif',Georgia,serif;margin:36px 0 8px;border-top:1px solid var(--b);padding-top:14px}h3{font-size:15px;font-weight:600;margin:20px 0 6px}
.tag{display:inline-block;font:500 11px 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.06em;text-transform:uppercase;color:var(--bl);border:1px solid var(--b);border-radius:99px;padding:1px 8px}
table{border-collapse:collapse;width:100%;font-size:12.5px;margin:6px 0 16px}caption{text-align:left;color:var(--m);font-size:12px;margin:4px 0}th,td{border-bottom:1px solid var(--b);padding:4px 6px;text-align:left}th{font:500 11px 'IBM Plex Mono',monospace;color:var(--m);text-transform:uppercase}
figure{margin:14px 0}img{max-width:100%}figcaption{font-size:12px;color:var(--m)}code{font:12px 'IBM Plex Mono',monospace;background:var(--s);padding:0 4px;border-radius:4px}a{color:var(--bl)}
footer{margin-top:40px;border-top:1px solid var(--b);padding-top:10px;font:12px 'IBM Plex Mono',monospace;color:var(--m)}.name{font:700 14px 'Instrument Sans',system-ui,sans-serif;letter-spacing:-.025em;color:var(--t)}.hl{color:var(--am)}"""
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>SSRC-1 Rev E: Fuel system and thermal management</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet"><style>{css}</style></head><body>
<span class="tag">REV E · FUEL AND THERMAL</span> <span class="tag">DRAFT</span><h1>Fuel system and thermal management</h1>
<div style="color:var(--m)">SSRC-1 supersonic RC aircraft, Rev E canard-delta, design point M1.1 at 9,840 ft (3 km), 24.9 kg cap. US customary units, SI in parentheses.</div>
{body}<footer><span class="name">Benny</span> · {today} · fuel_thermal/ · generated by ft_report.py</footer></body></html>"""
open("SSRC1_RevE_Fuel_Thermal.html", "w").write(html)

# ---------------- chapter.json for the deliverables pipeline
res = [dict(name="Fuel required (3.7 kg)", us=gal(fu["volume"]["fuel_L"]), si="", source="analysis/fuel.json"),
       dict(name="Bag volume required (incl. unusable, ullage, expansion)", us=gal(V_req), si="", source="ft_fuel.py"),
       dict(name="Bag volume, baseline duct", us=gal(base["V_L"]), si="", source="ft_fuel.py annulus_volume"),
       dict(name="Bag volume, 2.8 deg diffuser (OML unchanged)", us=gal(th28["V_L"]), si="", source="ft_fuel.py"),
       dict(name="Duct recovery change, 2.8 deg", us="%+.1f %%" % dpt, si="", source="ft_fuel.py duct_loss (screening)"),
       dict(name="CG travel full to 15 % fuel (fuel at 40 in)", us="%.1f in" % (cg[1.0]["travel_cg_m"]*IN), si="%.0f mm" % (cg[1.0]["travel_cg_m"]*1000), source="reve.RevE"),
       dict(name="Fuel system mass bottom-up", us="%.2f lb" % (fu["mass"]["total_kg"]*LB), si="%.2f kg" % fu["mass"]["total_kg"], source="ft_fuel.py mass_budget"),
       dict(name="Adiabatic wall M1.1 3 km hot day", us="%.0f F" % F(taw["Taw_C@M1.10"]), si="%.0f C" % taw["Taw_C@M1.10"], source="ft_thermal.py"),
       dict(name="Peak skin, hot day", us="%.0f F" % F(hot["peak_skin_C"]), si="%.0f C" % hot["peak_skin_C"], source="ft_thermal.py skin_fuel"),
       dict(name="Engine-bay skin, nominal casing, ground, foil + 10 g/s purge (hottest station)", us="%.0f F" % F(max(a[2] for a in th["profile"]["nominal|ground|foil + purge 10 g/s"])), si="%.0f C" % max(a[2] for a in th["profile"]["nominal|ground|foil + purge 10 g/s"]), source="ft_thermal.py bay_profile")]
ch = dict(id="fuel_thermal", title="Fuel system and thermal management", owner="Design fuel system and thermal management", status="draft",
          abstract="Rev E fuel did not fit around the inlet duct (%s available against %s required). A 2.8 deg duct diffuser with the outer mold line unchanged gives %s at %+.1f %% duct recovery. A single-feed-group bag with a collector, 4 compartments and no transfer pump is sized; CG travel follows the fuel centroid. Hot-day aero heating peaks at %.0f F (%.0f C) on the skin; the engine bay needs a foil shield, a duct-fed purge slot and a starter cool-down instead of aerogel and Inconel; avionics stay below 158 F (70 C)." % (gal(base["V_L"]), gal(V_req), gal(th28["V_L"]), dpt, F(hot["peak_skin_C"]), hot["peak_skin_C"]),
          results=res,
          tables=[dict(caption="Options for closing the fuel volume gap", head=["Option", "Volume [gal]", "Volume [L]", "Centroid [in]", "Duct recovery [%]", "Drag change [N]"], rows=T1),
                  dict(caption="CG travel and static-margin change from full to 15 % fuel", head=["Fuel centroid [in (m)]", "CG travel [in (mm)]", "dSM M0.3 [pts]", "dSM M1.1 [pts]"], rows=T4),
                  dict(caption="Bottom-up fuel system mass", head=["Item", "Mass"], rows=T3),
                  dict(caption="Peak skin over the engine, F (C)", head=["Case", "Protection", "Casing 392 F", "Casing 572 F", "Casing 752 F"], rows=T5),
                  dict(caption="Post-shutdown soak, peak skin F (C)", head=["Casing profile", "Shield", "Cool-down", "Casing start", "Peak skin"], rows=T6)],
          figures=[dict(path="figs/%s" % f_, caption=c, source="fuel_thermal/ft_figs.py") for f_, c in (("fig1_1_packaging.png", "Fuel bag packaging around the duct"), ("fig1_2_volume_vs_angle.png", "Bag volume vs diffuser half-angle and duct recovery"), ("fig1_3_cad.png", "CAD of bag, collector, duct and engine bay"), ("fig2_1_cg_sm.png", "CG and static margin vs fuel remaining and centroid"), ("fig3_1_skin_temp.png", "Skin and fuel temperature through a flight"), ("fig3_2b_profile.png", "Engine-bay skin temperature profile"), ("fig3_3_avionics.png", "Avionics temperature on the rail"))],
          animations=[], body_md=body.split("<h2>2. Fuel system</h2>")[0].replace("<ul>", "").replace("</ul>", "").replace("<li>", "- ").replace("</li>", "").replace("<b>", "**").replace("</b>", "**").replace("<code>", "`").replace("</code>", "`").replace("<sup>", "^").replace("</sup>", "").replace("<h2>1. Summary</h2>", "Summary").strip(),
          sources=[dict(key="JetCat", cite="JetCat PRO Engines 2024 table (P1000-PRO fuel use 2900 ml/min, EGT 480-720 C)", url="https://www.jetcat.de/jetcat/2024/2025/JetCat%20PROEngines%202024.pdf"),
                   dict(key="NTRS 19930090549", cite="Recovery factor data, NASA NTRS", url="https://ntrs.nasa.gov/api/citations/19930090549/downloads/19930090549.pdf"),
                   dict(key="Incropera", cite="Incropera et al., Fundamentals of Heat and Mass Transfer (radiation, conduction, annular convection)", url=""),
                   dict(key="Eckert 1955", cite="Eckert, E.R.G., Engineering relations for friction and heat transfer to surfaces in high velocity flow, J. Aero. Sci. 22(8)", url=""),
                   dict(key="CRC 530", cite="Handbook of Aviation Fuel Properties, CRC Report 530 (typical Jet A-1 properties)", url=""),
                   dict(key="Abramson 1966", cite="Abramson, H.N., The Dynamic Behavior of Liquids in Moving Containers, NASA SP-106", url="")],
          open_items=["Inlet thread: CFD of the 2.8 deg diffuser duct (recovery, separation).", "Rev E integration thread: choose fuel centroid, re-place wing, adopt inlet.diffuser_half_angle_deg.", "Vendor casing temperature map and tail-cone drawing.", "Air-release (dissolved air) test of fuel at altitude; bag expulsion at 2.7 g and negative g.", "Fuel system is 0.40 kg over its 0.35 kg allocation; engine-bay option A adds 0.12 kg.", "Avionics ring, battery and parachute volume has no home in the current volume budget."])
json.dump(ch, open("chapter.json", "w"), indent=1)
print("ok", len(html))
