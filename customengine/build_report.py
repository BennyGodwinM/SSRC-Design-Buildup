"""Build REPORT.md, REPORT.html (benny-brand light), workbook.  python3 customengine/build_report.py"""
import json, os, base64, datetime
import markdown, openpyxl
HERE = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.path.join(HERE, "out", "results.json"))); V = json.load(open(os.path.join(HERE, "out", "validation.json"))); PR = json.load(open(os.path.join(HERE, "out", "prelim.json")))
LB = 2.20462; C = {c["name"].split()[0]: c for c in R["concepts"]}
def lbkg(k): return f"{k*LB:.1f} lb ({k:.2f} kg)"
def pc(x): return f"{x*100:.0f} %"
cost = R["cost"]; A = C["A"]; cA = cost["A custom core + reheat + rating"]
ID = {"0": "P1000 dry (F.2 baseline)", "1": "P1000 lite: stripped, case integrated", "2": "P1000 + dash uprate (rpm +4 %, EGT +55 K)", "3": "P1000 + reheat 1550 K (PR #82)", "4": "P1000 + water injection", "5": "P1000 + C-D / ejector nozzle",
      "6": "P1000 + 30 kW electric shaft assist", "7": "COTS P550 + 2000 K reheat", "8": "COTS P550 + ramjet bypass burner, 0.004 m2", "8b": "COTS P550 + ramjet bypass burner, 0.005 m2", "9": "COTS P550 + ramjet 0.004 m2 + 5 % rating",
      "10": "Custom 0.70-scale core + 1800 K reheat", "10b": "AMT Nike + 2000 K reheat + 5 % rating", "11": "Turbocharger-based 700 N core + reheat", "A": "**Custom 0.62-scale core + 2000 K reheat + 5 % dash rating**", "B": "Custom 0.62 core + 2000 K reheat + 3 % rating"}
CK = {"1": "1 P1000 lite", "2": "2 P1000 dash uprate", "3": "3 P1000 + reheat 1550", "4": "4 water injection", "5": "5 C-D nozzle", "6": "6 electric assist", "7": "7 P550 + reheat 2000 K", "8": "8 P550 + ramjet bypass", "8b": "8 P550 + ramjet bypass", "9": "9 P550 + ramjet + rating", "A": "A custom core + reheat + rating", "B": "A custom core + reheat + rating", "11": "11 turbocharger-based core + reheat"}
rows = []
for k in ("0", "1", "2", "3", "4", "5", "6", "7", "8", "8b", "9", "10", "10b", "11", "B", "A"):
    c = C[k]; cs = cost.get(CK.get(k, ""), None)
    rows.append(f"| {k} | {ID[k]} | {lbkg(c['mtow'])} | {c['engine_group']*LB:.1f} | {c['fuel']*LB:.1f} | {pc(c['p']['1.1_3000'])} / {pc(c['p']['1.1_4000'])} / {pc(c['p']['1.1_5000'])} | {pc(c['p']['1.02_4000'])} | {pc(c['p_mass25'])} | " + (f"${cs['usd'][1]/1e3:.0f}k / {cs['months'][1]:.0f} mo" if cs else "none / 0") + " |")
tab31 = "\n".join(rows)
tor = "\n".join(f"| {t['name']} | {t['mtow_lo']*LB:+.2f} / {t['mtow_hi']*LB:+.2f} | {t['p_lo']*100:+.0f} / {t['p_hi']*100:+.0f} |" for t in R["tornado"])
torr = "\n".join(f"| {t['name']} | {t['mtow_lo']*LB:+.2f} / {t['mtow_hi']*LB:+.2f} | {t['p_lo']*100:+.0f} / {t['p_hi']*100:+.0f} |" for t in R["tornado_ram"])
costrows = "\n".join(f"| {k} | {v['hours'][1]:,.0f} ({v['hours'][0]:,.0f}-{v['hours'][2]:,.0f}) | ${v['usd'][1]/1e3:,.0f}k (${v['usd'][0]/1e3:,.0f}-{v['usd'][2]/1e3:,.0f}k) | {v['months'][1]:.0f} ({v['months'][0]:.0f}-{v['months'][2]:.0f}) | {pc(v['p_by_2030'])} |" for k, v in cost.items())
pts = {(p["M"], p["h"]): p for p in PR["points"]}; p4 = pts[(1.1, 4000.0)]
v1 = V["V1"]; v2 = V["V2"]; v3 = V["V3"]; v4 = V["V4"]
MD = f"""---
status: DRAFT REV A
date: {datetime.date.today().isoformat()}
---
# SSRC-1 custom and modified propulsion study: can a new engine close 25 kg?

`SECTION 0  SUMMARY`

**Answer.** One concept closes both the Boom mass rule and the dash: a **new 0.62-scale turbojet core (about 153 lbf, 682 N static, 6.5 kg with accessories, 1.12 kg/s airflow) with a variable-nozzle dash reheat at 2000 K and a 5 % rpm dash rating** (concept A). Nominal MTOW is **{lbkg(A['mtow'])}** against the 55.1 lb (25 kg) cap, P50 {lbkg(A['mtow_p'][1])}, P80 {lbkg(A['mtow_p'][2])}; {pc(A['p_mass25'])} of mass draws are under 25 kg. Dash probability at Mach 1.1 is **{pc(A['p']['1.1_3000'])} / {pc(A['p']['1.1_4000'])} / {pc(A['p']['1.1_5000'])}** at 9,800 / 13,100 / 16,400 ft, and {pc(A['p']['1.02_4000'])} at Mach 1.02. Retractable gear, chute, FPV and the F.2 airframe are unchanged.

**What does not close.** (1) No catalogue engine, cluster or modification of the P1000 reaches 25 kg with a high dash probability (PR #74 survey, reproduced here to within 0.1 kg and 1 percentage point). (2) Concept A needs an engine that does not exist: a 682 N core at 105 N/kg including accessories is on the best hobby-turbine trend (P550 112 N/kg, KingTech K-260 116 N/kg) but at a size where today's engines are worse (P1000 100 N/kg, AMT Nike 82 N/kg). (3) The programme is large: **P50 ${cA['usd'][1]/1e3:,.0f}k, {cA['hours'][1]:,.0f} person-hours, {cA['months'][1]:.0f} months** for a team of 3 at 20 h/week each; only **{pc(cA['p_by_2030'])}** of draws finish by 31 Dec 2030 (the prize closing date, which Boom may extend). At 40 h/week each, P50 is {cA['months_p50_vs_hours']['40']:.0f} months and {pc(cA['p_by_2030_vs_hours']['40'])} finish by 2030. (4) The lower-risk COTS route (P550 core + ramjet bypass burner, concepts 8/8b) gives 25.4-26.4 kg and cannot reach both limits at once with the module masses I could justify.

**Recommendation.** Run two tracks: **(1) now:** the P1000 dash uprate plus lite-core integration (concepts 1+2): zero mass, dash probability {pc(C['2']['p']['1.1_4000'])} at 4 km (from {pc(C['0']['p']['1.1_4000'])}), about $37k and 8 months; it does not fix the mass (still 26.9-27.5 kg), but it is the cheapest way to make the dash real and it produces the rpm/EGT rating data that concept A depends on. **(2) decision for Benny:** commit to the custom core only with a staffing of about 40 h/week per person, or accept a late finish; in parallel buy a P550 and test the ramjet bypass module on the rig as the hedge. Details, uncertainty and rule flags below.

![map](figs/fig1_map.png)

`SECTION 1  METHOD AND VALIDATION`

## 1. Method

All concepts are scored on the same **400 engine-uncertainty draws** (propulsion/weight/engine_uncertainty.py, seed 11) used by PR #74 and PR #82, against the same CFD drag table (analysis/revE_perf.json, multiplied by N(1, 0.06)). Thrust for a core of size *s* (static thrust over 1,100 N) is *s* times the P1000 deck thrust times a small-engine lapse factor N(0.98, 0.03) times the installation factor (0.935 mean). Reheat uses the PR #82 Rayleigh model (`wet`) on each draw's own engine state, times a realisation factor triangular (0.85, 1.0, 1.12) on the thrust gain. A dash rating is a corrected-speed increase *n*; thrust gain is (1 + *n*)^k with k triangular (2.6, 3.0, 3.5). The ramjet bypass burner is a station-by-station model (inlet recovery, Rayleigh burner, nozzle). MTOW = F.2 bill 27.52 kg + 1.12 x (engine group change + fuel change); fuel = 1.25 reserve + 1.69 s idle + 2.26 (SFC ratio) cruise/dash + augmenter fuel, a split of the 5.2 kg tank taken from the mission thread (43 % idle). Mass items are triangular and sampled for P50/P80. The model reproduces PR #74: P1000 dry **{pc(C['0']['p']['1.1_4000'])}** dash at 4 km (survey 35 %), MTOW 27.52 kg, P1000 + reheat 30.64 kg (survey 30.54 kg).

**Rule reading** (docs/research/notes/boom_rules_and_prior_efforts.md, Boom prize page): air-breathing only, ramjets and combinations allowed, **no rockets, onboard oxidiser, stored high-pressure gas or steam injection**, nothing jettisoned, only fuel shed, take off and land under own control and power.

## 2. Verification and validation

`TBL 2.1  Checks run (details in out/validation.json, customengine/validate.py)`

| Check | Method | Result | Verdict |
|---|---|---|---|
| Reheat vs J85-GE-5 (static 3,850 / 2,680 lbf = {v1['J85_GE_5']['published']:.2f}) | Same Rayleigh + choked-nozzle maths on a generic core state, Tt5 950-1150 K, NPR 2.2-3.4, Tt7 1850-2050 K | {v1['J85_GE_5']['model_min']:.2f} to {v1['J85_GE_5']['model_max']:.2f} (median {v1['J85_GE_5']['model_mid']:.2f}) | Median 8 % low: conservative. Core state ranges are ASSUMED |
| Reheat vs M-DOT TJ-90 (95.2 -> 150 lbf, ratio {v1['TJ90']['published']}) | Tt5 1630 F, Tt7 2650 F, NPR 1.7-2.1 | {v1['TJ90']['model_min']:.2f} to {v1['TJ90']['model_max']:.2f} | Model 25 % low. Test also injected 4.5 lb/min water-methanol and ran the engine off-design; I do not claim agreement. Realisation factor (0.85-1.12) widened to cover |
| Ramjet vs closed form | Loss-free numeric (rec 1, no cold loss, eta 1) vs closed-form ideal with the same gas model, 5 cases | {min(r['diff_pct'] for r in v2):.2f} to {max(r['diff_pct'] for r in v2):.2f} % | Implementation verified (second method) |
| Ramjet real vs ideal | Real losses (rec 0.935, cold 6 %, eta_b 0.8, eta_n 0.97) | {min(r['real']/r['closed_form'] for r in v2):.2f}-{max(r['real']/r['closed_form'] for r in v2):.2f} of ideal | Plausible; **no published M1.1 small-ramjet thrust found to validate against** |
| Engine mass vs thrust | Power-law fit to 15 published engines | JetCat line m ~ F^{v3['jetcat_exp']:.2f} (R2 {v3['jetcat_r2']:.2f}); all engines F^{v3['all_exp']:.2f}; model uses 1.10 | Consistent; best published T/W {v3['best_TW']:.0f} N/kg |
| Rpm scaling of a core | Constant tip speed: rpm ~ 1/sqrt(s) | s = 0.5 gives 87,000 rpm vs P550 datasheet 83,000 | Within 5 % |
| Thrust vs rpm slope | JetCat P550 28 -> 550 N over 26,000 -> 83,000 rpm | F ~ n^{v4['slope_P550_idle_to_max']:.2f} idle to max; k = 2.6-3.5 used; the P1000 deck's own local slope (~5.5) would double the rating gain and is **not** used | Conservative |
| Water injection datum | J33-A-35: 4,600 -> 5,400 lbf (+17 %, Wikipedia Water injection) | k = 3 needs dTt2 = {v4['water_J33']['dTt2_needed_K']:.0f} K, typical for water-alcohol | Consistent, not independent |
| Reheat stoichiometry | Equivalence ratio at 1.1 / 4 km | phi = {V['V6_1550']['phi']:.2f} (1550 K), {V['V6_1800']['phi']:.2f} (1800 K), **{V['V6_2000']['phi']:.2f} (2000 K)**, {V['V6_2200']['phi']:.2f} (2200 K) | 2000 K is the practical ceiling; 2200 K is stoichiometric and not credible |
| Compressor tip speed | psi = 0.70, slip 0.88, PR 4.0, eta 0.74 | U2 = {PR['compressor']['U2']:.0f} m/s, D2 = {PR['compressor']['D2_mm']:.0f} mm at {PR['rpm_rated']:,.0f} rpm; Garrett G42-1200 wheel (91 mm, 118,000 rpm) runs {PR['compressor']['G42_1200']['U2']:.0f} m/s | In the range of production wheels |
| Creep at dash rating (Larson-Miller) | Blade metal 1200 K, 100 h life at rated; +70 K gas for the dash; C = 20 (ASSUMED) | Equivalent life at +70 K about 3.9 h, versus 1,200 s of dash in a 20-run campaign | Passes by a factor of about 12; needs alloy data |

![validation](figs/fig4_validation.png)

`SECTION 3  CONCEPTS AND RANKING`

## 3. Concepts evaluated

`TBL 3.1  Results (Mach 1.1 dash, 20 s; masses in lb with kg in parentheses; cost and time are the engine programme only)`

| Id | Concept | MTOW | Engine group, lb | Fuel, lb | P(dash) 3 / 4 / 5 km | P(dash) M1.02 4 km | P(MTOW <= 25 kg) | Cost / time (P50) |
|---|---|---|---:|---:|---|---|---|---|
{tab31}

Thrust numbers (installed, median, Mach 1.1, 13,100 ft) are in Table 4.2 for A; the rest are in out/results.json (`F` percentiles in `td`).

### 3.1 What each concept is and why it ranks where it does

**A. Custom 0.62-scale core + reheat + rating (rank 1).** A turbojet sized so that, with a 2000 K variable-nozzle reheat and a 5 % rpm dash rating, it makes a median {A['td']['1.1_4000'][1]*771*0.2248:.0f} lbf installed at Mach 1.1 and 13,100 ft (T/D P10 / P50 / P90 = {A['td']['1.1_4000'][0]:.2f} / {A['td']['1.1_4000'][1]:.2f} / {A['td']['1.1_4000'][2]:.2f}) against about 173 lbf (771 N) of drag. The core is sized for takeoff and climb; the dash is done by reheat (a 1.6x thrust gain at 20 s costs 0.046 kg/s of fuel, 0.9 kg per dash). Engine group falls from 12.34 to {A['engine_group']:.2f} kg; fuel rises from 5.2 to {A['fuel']:.2f} kg; spiral 1.12. Closes both limits (mass P50 {A['mtow_p'][1]:.2f} kg). Hazards: rotor burst (containment, overspeed proof test), reheat liner burn-through, fire on a failed start; vendor-free engine control.

**B. Same core, 3 % rating (rank 4).** Same mass, dash {pc(C['B']['p']['1.1_4000'])} at 4 km: shows the rating carries 17 points of the dash probability.

**2. P1000 dash uprate (rank 2 for near-term).** rpm +4 %, EGT limit +55 K for the dash. Thrust gain about 12 % through the rpm slope (k 2.6-3.5). Zero mass; dash {pc(C['2']['p']['1.1_4000'])}. Needs a replacement controller (JetCat's ECU is locked) and a burst-margin proof: stress rises 8 %. Does not fix mass.

**8, 8b, 9. COTS P550 + ramjet bypass burner (rank 3).** A parallel annular burner takes ram air through the same nose inlet (total capture 0.0077-0.0087 m2, 99-105 mm equivalent, versus 0.0073 m2 now), burns Jet A at 1900 K and exhausts through its own nozzle; the P550 provides takeoff and climb. At 0.005 m2 of bypass capture the dash is {pc(C['8b']['p']['1.1_4000'])} but MTOW is {lbkg(C['8b']['mtow'])}; at 0.004 m2 MTOW is {lbkg(C['8']['mtow'])} and the dash {pc(C['8']['p']['1.1_4000'])}. Ramjet specific fuel use is 0.59 kg/N/h (4.6x the turbojet), so the dash costs {C['8']['fuel_aug']*LB:.1f} lb of fuel. The result is dominated by the module mass (I estimate 4.1 kg at 0.0055 m2, triangular 0.7-1.4x): the tornado below shows +-1.5-1.9 kg from it alone. A shared liner with the reheat-style duct would save about 1 kg but is not modelled. **No published data exist to validate ramjet thrust at M1.1**; test needs a flow facility (the 90 kW air supply in the PR #82 rig plan covers one core, not this).

**7. COTS P550 + reheat.** Fails the dash (0 % at every altitude): half the core cannot be rescued by 2000 K reheat (maximum x1.6) - the P550 gives {pc(C['7']['p']['1.1_4000'])}. Mass looks excellent (22.4 kg), which is why a bigger core is needed.

**10, 10b, 11. Bigger or heavier cores.** A 0.70-scale core without rating reaches 25.8 kg and {pc(C['10']['p']['1.1_4000'])} dash: the gap between 0.70 and 0.62 is the rating. AMT Nike (published 8.77 kg bare, 784 N) at 28.9 kg is heavy because its T/W is 82 N/kg. A turbocharger-derived core (CHRA, G-series wheels; T/W 65 N/kg ASSUMED: iron-class housings; Garrett's G42-1200 page gives wheel sizes and 118,000 rpm but no weight) lands at 29.7 kg. Turbo parts are the amateur-friendly route, not a lightweight one.

**1. Lite core.** Removing what the aircraft does not need (own ground start, lighter mounts, case used as structure, no stock cone): -0.5 kg beyond the -0.61 kg PR #82 already took (range 0.2-0.9 kg). No dash effect. It must be done, but alone it is 26.96 kg.

**3. P1000 + reheat 1550 K (PR #82).** 100 % dash, 30.6 kg: the thrust problem is solved and the mass problem is made worse by 3.1 kg.

**4. Water injection.** At 30 K Tt2 drop: +{(C['4']['p']['1.1_4000']-C['0']['p']['1.1_4000'])*100:.0f} points dash, +1.4 kg (water 0.7 kg per 20 s, tank and pump 0.5 kg). **Likely prohibited**: the rules ban "steam injection"; whether water injection into a compressor is meant is unclear, and I did not contact Boom (standing rule). Ranked out unless Boom clarifies.

**5. C-D / ejector nozzle.** At nozzle pressure ratio 3.3 the convergent nozzle already gets within about 1-2 % of ideal expansion; the deck's pressure-thrust term plus a 0.98 nozzle efficiency gives -0.7 % to +0.4 %. Not worth 0.3 kg.

**6. Electric shaft assist.** 30 kW for 30 s is 0.25 kWh (1.25 kg of cells at 200 Wh/kg) plus a 1 kg-class motor/controller: +2.3 kg for about +8 % thrust. Allowed by the rules (batteries are not an oxidiser), but it is the worst thrust per kg of the concepts that work.

**Not modelled numerically.** Pulsejet or hybrid/solid rocket assist: rockets and solid propellant are barred by the rules; valveless pulsejets do not run in a 2.1 total-pressure-ratio ram stream (qualitative, no source read). Nitromethane in the reheat is allowed as a fuel but at Tt7 2000 K the limit is liner temperature and oxygen (phi 0.89), not fuel energy, so it adds hazard without thrust. Inlet precooling at M1.1 4 km: ram temperature 325 K, nothing to precool with and no water allowed. Sources of the lighter-core idea: engine-casing-as-structure is credit in concept 1.

![family](figs/fig2_family.png)

`SECTION 4  LEAD CONCEPT`

## 4. Preliminary design of concept A

### 4.1 Cycle and sizing (scaled from the calibrated P1000 deck; validation in section 2)

`TBL 4.1  Design point`

| Quantity | Value |
|---|---|
| Static thrust, rated | {PR['static_rated']['F']*0.2248:.0f} lbf ({PR['static_rated']['F']:.0f} N) at 100 % rpm; {PR['static_rated']['F']*1.05**3*0.2248:.0f} lbf ({PR['static_rated']['F']*1.05**3:.0f} N) at dash rating |
| Airflow, pressure ratio | {PR['static_rated']['mdot']:.2f} kg/s, 4.0 |
| Rated rpm / dash rpm | {PR['rpm_rated']:,.0f} / {PR['rpm_dash']:,.0f} (constant tip speed, 1/sqrt(s)) |
| Turbine inlet / exhaust total temp (static) | {PR['static_rated']['T4_K']:.0f} K / {PR['static_rated']['Tt5_K']:.0f} K (probe EGT limit 750 C rated, about 805 C at dash rating) |
| Static SFC | {PR['static_rated']['sfc']:.3f} kg/N/h (deck calibration; vendor 2024 table 0.127) |
| Core diameter x length | {PR['dia_m']*1000:.0f} mm x about 420 mm (P550 is 179 x 416 mm) |
| Compressor | centrifugal, D2 {PR['compressor']['D2_mm']:.0f} mm, U2 {PR['compressor']['U2']:.0f} m/s (dash {PR['compressor']['U2_dash']:.0f}), enthalpy rise {PR['compressor']['dh_kJkg']:.0f} kJ/kg at psi 0.70 |
| Turbine | single axial stage, mean diameter about {PR['turbine']['blade_mean_dia_mm']:.0f} mm, enthalpy drop {PR['turbine']['dh_kJkg']:.0f} kJ/kg (dT {PR['turbine']['dT_K']:.0f} K), loading {PR['turbine']['loading']:.2f} |
| Reheat | duct {PR['reheat_geom']['duct_dia_mm']:.0f} mm, flameholder Mach 0.35, Tt7 2000 K, nozzle throat area x1.59 (variable petals), 20 s per light |
| Mass | core 6.5 kg incl. accessories (m = 11 s^1.10), installation 1.06 kg, reheat module {A['items'].get('reheat module (net of dry shroud)', 0):.2f} kg net; engine group {A['engine_group']:.2f} kg |

`TBL 4.2  Performance, median engine, dry and with reheat (installation factor not applied here; installed = x0.935)`

| Mach | Altitude | Dry thrust, lbf (N) | With reheat, lbf (N) | Gain | Reheat fuel, lb/s | Core fuel, lb/s | EGT, C |
|---|---|---|---|---|---|---|---|
""" + "\n".join(f"| {p['M']} | {p['h']*3.28084:,.0f} ft | {p['F_dry']*0.2248:.0f} ({p['F_dry']:.0f}) | " + (f"{p['F_wet']*0.2248:.0f} ({p['F_wet']:.0f}) | x{p['ratio']:.2f} | {p['mf_ab']*2.2046:.3f} | " if 'F_wet' in p else "- | - | - | ") + f"{p['mf_core']*2.2046:.3f} | {p['egt_C']:.0f} |" for p in PR["points"]) + f"""

![layout](figs/fig8_layout.png)

### 4.2 Parts list (COTS first)

| Item | Source | Status |
|---|---|---|
| Compressor wheel, 127 mm Ti-6Al-4V or 7075 billet | Outsourced 5-axis machining (several US shops machine billet turbo wheels); design is ours | Custom, outsourced |
| Turbine wheel / blades | Investment-cast IN713C or MAR-M247 from a casting house, or machined from a COTS turbocharger turbine wheel (G-series wheels are IN713C-class) as a first iteration | Custom, outsourced |
| Bearings | COTS hybrid ceramic angular-contact pair | COTS |
| Shaft, housings, diffuser, annular combustor | 321/347 stainless sheet, 253MA vaporiser tubes, laser-cut and TIG welded | Amateur workshop with outsourced laser cutting |
| Fuel pump, valves, filter | COTS aviation turbine pump (JetCat-class pumps are sold separately by some dealers; ASSUMED) | COTS |
| Starter, igniter / glow plug | COTS brushless motor and plug | COTS |
| Controller (own FADEC: rpm, EGT, fuel schedule, overspeed trip, reheat sequencing) | Open microcontroller, thermocouple amplifiers; software ours | Custom |
| Reheat liner (IN625 0.3 mm), ceramic (zirconia felt 6 mm), flameholder, spray bar, 8-petal nozzle, linear actuator | Sheet and tube COTS (McMaster-type), Actuonix-class actuator, felt from Zircar-type suppliers | Mostly COTS stock, custom fabrication |

### 4.3 Test plan (gates in order; stop if a gate fails)

1. **Component rigs** (months 0-12): compressor spin rig on a 20 kW class drive with containment ring, to 105 % rated rpm; combustor rig on the 90 kW air supply (PR #82 rig plan). Gate: compressor PR 4.0 at 0.95 eta-equivalent flow within 5 %; combustor pattern factor < 0.35.
2. **First hot runs** (months 12-24): 80 % rpm, idle map, EGT survey. Gate: thrust within 10 % of 682 N at 100 %.
3. **Overspeed proof** (months 24-30): 120 % rpm spin test of each rotor, then 105 % hot run for 60 s. Gate: no growth, no rub.
4. **Reheat** (months 24-36): static first (expect only x1.15-1.2 at static pressure ratio 1.8; the x1.6 appears with ram pressure), then simulated flight on the plenum rig.
5. **Flight test** on the Rev F.2 airframe via the flight test plan (PR #89): subsonic with core only, then dash with reheat and rating.

Safety: rotor containment ring, remote operation from at least 100 ft behind a blast wall, fuel-fire suppression at the test cell, reheat light-offs only above 60 % rpm, EGT and overspeed trips independent of the main controller.

`SECTION 5  UNCERTAINTY, COST AND SCHEDULE`

## 5. Sensitivity and uncertainty

`TBL 5.1  Concept A, one factor at a time (change in MTOW in lb, change in dash probability at 4 km in points)`

| Factor (low / high) | MTOW, lb | P(dash 4 km), points |
|---|---|---|
{tor}

![tornado](figs/fig3_tornado.png)

**Reading.** Mass is controlled by core mass, dash duration, reheat module mass and the reserve; dash probability by the reheat thrust gain and the rating. If the reheat gains only 70 % of the modelled increase, dash falls {abs([t for t in R['tornado'] if t['name'].startswith('Reheat thrust')][0]['p_lo'])*100:.0f} points; this is the biggest threat and is the first thing the rig tests must measure. The dash duration is a design variable: 20 s assumes the 5 s Mach-1 requirement plus the transonic acceleration; a 40 s dash adds {1.09*LB:.1f} lb.

`TBL 5.2  Ramjet concept 8 (0.004 m2)`

| Factor | MTOW, lb | P(dash 4 km), points |
|---|---|---|
{torr}

![td](figs/fig6_td.png)

![ladder](figs/fig7_ladder.png)

## 6. Cost and time (team of 3, 20 h/week each, 75 % productive)

`TBL 6.1  Engine programme only, Monte-Carlo with 5,000 draws; hours and dollars P50 (P10-P90); months include 6-10 weeks of lead time`

| Programme | Person-hours | Cost | Months | P(done by 31 Dec 2030) |
|---|---|---|---|---|
{costrows}

Concept A at other staffing: P(done by 2030) = {pc(cA['p_by_2030_vs_hours']['20'])} at 20 h/week each, {pc(cA['p_by_2030_vs_hours']['30'])} at 30, {pc(cA['p_by_2030_vs_hours']['40'])} at 40, {pc(cA['p_by_2030_vs_hours']['60'])} at 60. These are my task estimates (ASSUMED triangular ranges), not vendor quotes; hardware prices are placeholders pending quotes, since no vendor was contacted. They exclude the airframe, flight test and range costs.

![cost](figs/fig5_cost.png)

## 7. Rule flags and open items

| Item | Dependence |
|---|---|
| Water injection (concept 4) | "steam injection" ban: ambiguous; needs Boom reading, not asked |
| Dash rating and own controller | Operates the engine outside the vendor envelope (JetCat states Mach 0.9, 33,000 ft); a custom core has no vendor, so only our own proof tests apply |
| Reheat | Not jettisoned, air-breathing, allowed; fuel is shed by burning |
| Ground-powered start | Engine start with ground air/starter is ordinary practice; rule says take off and land under own power, which is met after start; confirm if the on-board starter is removed (concept 1) |
| Ramjet | Explicitly listed as allowed |
| Rockets, solid or hybrid assist | Barred |

**Does not close, stated plainly.** (a) Concept A depends on a 6.5 kg 682 N core and on a 2000 K reheat that has never been demonstrated on an engine this size by me; the published small-engine reheat test (TJ-90) hit flameout and fell short of its target. (b) The dash model assumes the reheat realises 85-112 % of the cycle prediction; the rig must confirm. (c) Fuel volume: 5.8 kg of Jet A plus oil needs about 7.5 L; the F.1 annulus holds 4.2 L, so a shell bump or forward tank is needed (same open item as F.2). (d) T/D excludes about -0.03 for F.2 externals. (e) No 3-D CFD of the aft body with the larger nozzle area ratio. (f) Takeoff and climb with a 0.62-scale core were not re-run in the six-DOF sim; core T/W at takeoff is 0.28 N/N (682 N over 245 N) and the reheat can be lit for takeoff within the 20 s liner limit. (g) The 25 kg result is nominal: with the stated spread {pc(A['p_mass25'])} of draws are under the cap.

## 8. Sources

- Wikipedia, General Electric J85 (afterburning variants dry/AB thrust). Wikipedia, Water injection (engines) (J33-A-35 +17 %).
- M-DOT Inc. 1993 final report, DTIC ADA263727, as summarised in docs/research/notes/propulsion_and_inlets.md.
- JetCat PRO 2024 table, JetCat P1000 datasheet V1.2, PBS brochure 24-01, AMT Nike, KingTech, Swiwin, Frank Turbine (as listed in engine_survey/ENGINE_SURVEY.md).
- Garrett G42-1200 product page (wheel sizes, 118,000 rpm).
- Boom prize rules via docs/research/notes/boom_rules_and_prior_efforts.md and docs/boom_mass_cap/memo.html.
- Project models: PR #74 (engine_survey, closure study), PR #82 (propulsion/ deck, reheat, weight).
"""
open(os.path.join(HERE, "REPORT.md"), "w").write(MD)
CSS = """:root{--bg:#fff;--surf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0}body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:var(--tx);background:var(--bg);max-width:860px;margin:32px auto;padding:0 20px}
h1{font:500 30px/1.2 'IBM Plex Serif',Georgia,serif;margin:0 0 8px}h2{font:500 22px 'IBM Plex Serif',Georgia,serif;margin:30px 0 8px;border-top:1px solid var(--bd);padding-top:14px}h3{font-size:15px;font-weight:600;margin:20px 0 4px}
code{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:11px;letter-spacing:.06em;color:var(--bl)}p>code:only-child{display:inline-block;border:1px solid var(--bd);border-radius:999px;padding:1px 9px;text-transform:uppercase;margin-top:18px}
table{border-collapse:collapse;width:100%;font-size:12px;margin:8px 0}th,td{border-bottom:1px solid var(--bd);padding:4px 6px;text-align:left;vertical-align:top}th{color:var(--mu);font-weight:600}img{max-width:100%;border:1px solid var(--bd);border-radius:12px;margin:8px 0}
footer{margin-top:40px;border-top:1px solid var(--bd);padding-top:8px;color:var(--mu);font-size:12px}footer b{font:700 14px 'Instrument Sans',system-ui,sans-serif;letter-spacing:-.025em;color:var(--tx)}"""
body = markdown.markdown(MD.split("---\n", 2)[2], extensions=["tables"])
for f in os.listdir(os.path.join(HERE, "figs")):
    if f.endswith(".png"): body = body.replace(f'src="figs/{f}"', 'src="data:image/png;base64,' + base64.b64encode(open(os.path.join(HERE, "figs", f), "rb").read()).decode() + '"')
html = f"<!doctype html><html><head><meta charset='utf-8'><title>SSRC-1 custom propulsion study</title><link href='https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap' rel='stylesheet'><style>{CSS}</style></head><body>{body}<footer><b>Benny</b> &nbsp; <code>{datetime.date.today().isoformat()}</code> &nbsp; <code>DRAFT REV A</code></footer></body></html>"
open(os.path.join(HERE, "SSRC1_Custom_Propulsion_Study.html"), "w").write(html)
# workbook
wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Concepts"
ws.append(["id", "concept", "MTOW kg", "engine group kg", "fuel kg", "P50 kg", "P80 kg", "P(mass<=25)", "P dash 3km", "P dash 4km", "P dash 5km", "P dash M1.02 4km", "T/D P10 M1.1 4km", "T/D P50", "T/D P90"])
for c in R["concepts"]: ws.append([c["name"].split()[0], c["name"], c["mtow"], c["engine_group"], c["fuel"], c["mtow_p"][1], c["mtow_p"][2], c["p_mass25"], c["p"]["1.1_3000"], c["p"]["1.1_4000"], c["p"]["1.1_5000"], c["p"]["1.02_4000"], *c["td"]["1.1_4000"]])
w2 = wb.create_sheet("Tornado_A"); w2.append(["factor", "dMTOW kg low", "dMTOW kg high", "dP4 low", "dP4 high"]); [w2.append([t["name"], t["mtow_lo"], t["mtow_hi"], t["p_lo"], t["p_hi"]]) for t in R["tornado"]]
w3 = wb.create_sheet("Cost_Schedule"); w3.append(["programme", "hours P10", "P50", "P90", "USD P10", "P50", "P90", "months P10", "P50", "P90", "P(done by 2030)"]); [w3.append([k, *v["hours"], *v["usd"], *v["months"], v["p_by_2030"]]) for k, v in cost.items()]
w4 = wb.create_sheet("Family_s_vs_rating"); w4.append(["s", "rating", "MTOW kg", "P50 kg", "P dash 3km", "4km", "5km", "M1.02", "P(mass<=25)"]); [w4.append([f["s"], f["ob"], f["mtow"], f["p50"], f["P3"], f["P4"], f["P5"], f["P102"], f["pm25"]]) for f in R["family"]]
w5 = wb.create_sheet("Prelim_A"); w5.append(["M", "h m", "F_dry N", "F_wet N", "ratio", "mf_core kg/s", "mf_ab kg/s", "EGT C"]); [w5.append([p["M"], p["h"], p["F_dry"], p.get("F_wet"), p.get("ratio"), p["mf_core"], p.get("mf_ab"), p["egt_C"]]) for p in PR["points"]]
wb.save(os.path.join(HERE, "SSRC1_Custom_Propulsion_Workbook.xlsx")); print("report built", len(MD))
