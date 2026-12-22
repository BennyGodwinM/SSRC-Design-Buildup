---
status: DRAFT REV A
date: 2026-12-22
---
# SSRC-1 custom and modified propulsion study: can a new engine close 25 kg?

`SECTION 0  SUMMARY`

**Answer.** One concept closes both the Boom mass rule and the dash: a **new 0.62-scale turbojet core (about 153 lbf, 682 N static, 6.5 kg with accessories, 1.12 kg/s airflow) with a variable-nozzle dash reheat at 2000 K and a 5 % rpm dash rating** (concept A). Nominal MTOW is **54.4 lb (24.68 kg)** against the 55.1 lb (25 kg) cap, P50 54.8 lb (24.85 kg), P80 55.5 lb (25.19 kg); 64 % of mass draws are under 25 kg. Dash probability at Mach 1.1 is **79 % / 93 % / 99 %** at 9,800 / 13,100 / 16,400 ft, and 99 % at Mach 1.02. Retractable gear, chute, FPV and the F.2 airframe are unchanged.

**What does not close.** (1) No catalogue engine, cluster or modification of the P1000 reaches 25 kg with a high dash probability (PR #74 survey, reproduced here to within 0.1 kg and 1 percentage point). (2) Concept A needs an engine that does not exist: a 682 N core at 105 N/kg including accessories is on the best hobby-turbine trend (P550 112 N/kg, KingTech K-260 116 N/kg) but at a size where today's engines are worse (P1000 100 N/kg, AMT Nike 82 N/kg). (3) The programme is large: **P50 $231k, 10,107 person-hours, 54 months** for a team of 3 at 20 h/week each; only **34 %** of draws finish by 31 Dec 2030 (the prize closing date, which Boom may extend). At 40 h/week each, P50 is 28 months and 97 % finish by 2030. (4) The lower-risk COTS route (P550 core + ramjet bypass burner, concepts 8/8b) gives 25.4-26.4 kg and cannot reach both limits at once with the module masses I could justify.

**Recommendation.** Run two tracks: **(1) now:** the P1000 dash uprate plus lite-core integration (concepts 1+2): zero mass, dash probability 78 % at 4 km (from 34 %), about $37k and 8 months; it does not fix the mass (still 26.9-27.5 kg), but it is the cheapest way to make the dash real and it produces the rpm/EGT rating data that concept A depends on. **(2) decision for Benny:** commit to the custom core only with a staffing of about 40 h/week per person, or accept a late finish; in parallel buy a P550 and test the ramjet bypass module on the rig as the hedge. Details, uncertainty and rule flags below.

![map](figs/fig1_map.png)

`SECTION 1  METHOD AND VALIDATION`

## 1. Method

All concepts are scored on the same **400 engine-uncertainty draws** (propulsion/weight/engine_uncertainty.py, seed 11) used by PR #74 and PR #82, against the same CFD drag table (analysis/revE_perf.json, multiplied by N(1, 0.06)). Thrust for a core of size *s* (static thrust over 1,100 N) is *s* times the P1000 deck thrust times a small-engine lapse factor N(0.98, 0.03) times the installation factor (0.935 mean). Reheat uses the PR #82 Rayleigh model (`wet`) on each draw's own engine state, times a realisation factor triangular (0.85, 1.0, 1.12) on the thrust gain. A dash rating is a corrected-speed increase *n*; thrust gain is (1 + *n*)^k with k triangular (2.6, 3.0, 3.5). The ramjet bypass burner is a station-by-station model (inlet recovery, Rayleigh burner, nozzle). MTOW = F.2 bill 27.52 kg + 1.12 x (engine group change + fuel change); fuel = 1.25 reserve + 1.69 s idle + 2.26 (SFC ratio) cruise/dash + augmenter fuel, a split of the 5.2 kg tank taken from the mission thread (43 % idle). Mass items are triangular and sampled for P50/P80. The model reproduces PR #74: P1000 dry **34 %** dash at 4 km (survey 35 %), MTOW 27.52 kg, P1000 + reheat 30.64 kg (survey 30.54 kg).

**Rule reading** (docs/research/notes/boom_rules_and_prior_efforts.md, Boom prize page): air-breathing only, ramjets and combinations allowed, **no rockets, onboard oxidiser, stored high-pressure gas or steam injection**, nothing jettisoned, only fuel shed, take off and land under own control and power.

## 2. Verification and validation

`TBL 2.1  Checks run (details in out/validation.json, customengine/validate.py)`

| Check | Method | Result | Verdict |
|---|---|---|---|
| Reheat vs J85-GE-5 (static 3,850 / 2,680 lbf = 1.44) | Same Rayleigh + choked-nozzle maths on a generic core state, Tt5 950-1150 K, NPR 2.2-3.4, Tt7 1850-2050 K | 1.22 to 1.45 (median 1.32) | Median 8 % low: conservative. Core state ranges are ASSUMED |
| Reheat vs M-DOT TJ-90 (95.2 -> 150 lbf, ratio 1.57) | Tt5 1630 F, Tt7 2650 F, NPR 1.7-2.1 | 1.13 to 1.18 | Model 25 % low. Test also injected 4.5 lb/min water-methanol and ran the engine off-design; I do not claim agreement. Realisation factor (0.85-1.12) widened to cover |
| Ramjet vs closed form | Loss-free numeric (rec 1, no cold loss, eta 1) vs closed-form ideal with the same gas model, 5 cases | -1.39 to -0.94 % | Implementation verified (second method) |
| Ramjet real vs ideal | Real losses (rec 0.935, cold 6 %, eta_b 0.8, eta_n 0.97) | 0.66-0.74 of ideal | Plausible; **no published M1.1 small-ramjet thrust found to validate against** |
| Engine mass vs thrust | Power-law fit to 15 published engines | JetCat line m ~ F^1.09 (R2 0.98); all engines F^1.16; model uses 1.10 | Consistent; best published T/W 132 N/kg |
| Rpm scaling of a core | Constant tip speed: rpm ~ 1/sqrt(s) | s = 0.5 gives 87,000 rpm vs P550 datasheet 83,000 | Within 5 % |
| Thrust vs rpm slope | JetCat P550 28 -> 550 N over 26,000 -> 83,000 rpm | F ~ n^2.57 idle to max; k = 2.6-3.5 used; the P1000 deck's own local slope (~5.5) would double the rating gain and is **not** used | Conservative |
| Water injection datum | J33-A-35: 4,600 -> 5,400 lbf (+17 %, Wikipedia Water injection) | k = 3 needs dTt2 = 32 K, typical for water-alcohol | Consistent, not independent |
| Reheat stoichiometry | Equivalence ratio at 1.1 / 4 km | phi = 0.62 (1550 K), 0.77 (1800 K), **0.89 (2000 K)**, 1.01 (2200 K) | 2000 K is the practical ceiling; 2200 K is stoichiometric and not credible |
| Compressor tip speed | psi = 0.70, slip 0.88, PR 4.0, eta 0.74 | U2 = 521 m/s, D2 = 127 mm at 78,105 rpm; Garrett G42-1200 wheel (91 mm, 118,000 rpm) runs 562 m/s | In the range of production wheels |
| Creep at dash rating (Larson-Miller) | Blade metal 1200 K, 100 h life at rated; +70 K gas for the dash; C = 20 (ASSUMED) | Equivalent life at +70 K about 3.9 h, versus 1,200 s of dash in a 20-run campaign | Passes by a factor of about 12; needs alloy data |

![validation](figs/fig4_validation.png)

`SECTION 3  CONCEPTS AND RANKING`

## 3. Concepts evaluated

`TBL 3.1  Results (Mach 1.1 dash, 20 s; masses in lb with kg in parentheses; cost and time are the engine programme only)`

| Id | Concept | MTOW | Engine group, lb | Fuel, lb | P(dash) 3 / 4 / 5 km | P(dash) M1.02 4 km | P(MTOW <= 25 kg) | Cost / time (P50) |
|---|---|---|---:|---:|---|---|---|---|
| 0 | P1000 dry (F.2 baseline) | 60.7 lb (27.52 kg) | 27.2 | 11.5 | 15 % / 34 % / 59 % | 74 % | 0 % | none / 0 |
| 1 | P1000 lite: stripped, case integrated | 59.4 lb (26.96 kg) | 26.1 | 11.5 | 15 % / 34 % / 59 % | 74 % | 0 % | $18k / 3 mo |
| 2 | P1000 + dash uprate (rpm +4 %, EGT +55 K) | 60.7 lb (27.52 kg) | 27.2 | 11.5 | 54 % / 78 % / 97 % | 99 % | 0 % | $37k / 8 mo |
| 3 | P1000 + reheat 1550 K (PR #82) | 67.6 lb (30.64 kg) | 31.4 | 13.4 | 100 % / 100 % / 100 % | 100 % | 0 % | $40k / 7 mo |
| 4 | P1000 + water injection | 63.8 lb (28.95 kg) | 28.3 | 13.2 | 61 % / 84 % / 98 % | 100 % | 0 % | $16k / 3 mo |
| 5 | P1000 + C-D / ejector nozzle | 61.4 lb (27.86 kg) | 27.9 | 11.5 | 16 % / 35 % / 61 % | 75 % | 0 % | $16k / 3 mo |
| 6 | P1000 + 30 kW electric shaft assist | 66.4 lb (30.10 kg) | 32.3 | 11.5 | 41 % / 65 % / 89 % | 95 % | 0 % | $40k / 10 mo |
| 7 | COTS P550 + 2000 K reheat | 49.3 lb (22.37 kg) | 16.5 | 12.0 | 0 % / 0 % / 0 % | 1 % | 100 % | $40k / 6 mo |
| 8 | COTS P550 + ramjet bypass burner, 0.004 m2 | 56.0 lb (25.42 kg) | 20.9 | 13.7 | 36 % / 51 % / 67 % | 40 % | 15 % | $87k / 12 mo |
| 8b | COTS P550 + ramjet bypass burner, 0.005 m2 | 58.2 lb (26.40 kg) | 21.9 | 14.5 | 92 % / 96 % / 99 % | 92 % | 0 % | $87k / 12 mo |
| 9 | COTS P550 + ramjet 0.004 m2 + 5 % rating | 56.0 lb (25.42 kg) | 20.9 | 13.7 | 70 % / 85 % / 92 % | 82 % | 15 % | $111k / 18 mo |
| 10 | Custom 0.70-scale core + 1800 K reheat | 56.8 lb (25.77 kg) | 22.5 | 12.7 | 34 % / 53 % / 78 % | 81 % | 0 % | none / 0 |
| 10b | AMT Nike + 2000 K reheat + 5 % rating | 63.6 lb (28.87 kg) | 27.7 | 13.6 | 100 % / 100 % / 100 % | 100 % | 0 % | none / 0 |
| 11 | Turbocharger-based 700 N core + reheat | 65.4 lb (29.66 kg) | 30.0 | 12.8 | 68 % / 86 % / 96 % | 97 % | 0 % | $97k / 31 mo |
| B | Custom 0.62 core + 2000 K reheat + 3 % rating | 54.4 lb (24.68 kg) | 20.4 | 12.7 | 52 % / 76 % / 91 % | 93 % | 64 % | $231k / 54 mo |
| A | **Custom 0.62-scale core + 2000 K reheat + 5 % dash rating** | 54.4 lb (24.68 kg) | 20.4 | 12.7 | 79 % / 93 % / 99 % | 99 % | 64 % | $231k / 54 mo |

Thrust numbers (installed, median, Mach 1.1, 13,100 ft) are in Table 4.2 for A; the rest are in out/results.json (`F` percentiles in `td`).

### 3.1 What each concept is and why it ranks where it does

**A. Custom 0.62-scale core + reheat + rating (rank 1).** A turbojet sized so that, with a 2000 K variable-nozzle reheat and a 5 % rpm dash rating, it makes a median 193 lbf installed at Mach 1.1 and 13,100 ft (T/D P10 / P50 / P90 = 1.01 / 1.12 / 1.26) against about 173 lbf (771 N) of drag. The core is sized for takeoff and climb; the dash is done by reheat (a 1.6x thrust gain at 20 s costs 0.046 kg/s of fuel, 0.9 kg per dash). Engine group falls from 12.34 to 9.23 kg; fuel rises from 5.2 to 5.77 kg; spiral 1.12. Closes both limits (mass P50 24.85 kg). Hazards: rotor burst (containment, overspeed proof test), reheat liner burn-through, fire on a failed start; vendor-free engine control.

**B. Same core, 3 % rating (rank 4).** Same mass, dash 76 % at 4 km: shows the rating carries 17 points of the dash probability.

**2. P1000 dash uprate (rank 2 for near-term).** rpm +4 %, EGT limit +55 K for the dash. Thrust gain about 12 % through the rpm slope (k 2.6-3.5). Zero mass; dash 78 %. Needs a replacement controller (JetCat's ECU is locked) and a burst-margin proof: stress rises 8 %. Does not fix mass.

**8, 8b, 9. COTS P550 + ramjet bypass burner (rank 3).** A parallel annular burner takes ram air through the same nose inlet (total capture 0.0077-0.0087 m2, 99-105 mm equivalent, versus 0.0073 m2 now), burns Jet A at 1900 K and exhausts through its own nozzle; the P550 provides takeoff and climb. At 0.005 m2 of bypass capture the dash is 96 % but MTOW is 58.2 lb (26.40 kg); at 0.004 m2 MTOW is 56.0 lb (25.42 kg) and the dash 51 %. Ramjet specific fuel use is 0.59 kg/N/h (4.6x the turbojet), so the dash costs 3.4 lb of fuel. The result is dominated by the module mass (I estimate 4.1 kg at 0.0055 m2, triangular 0.7-1.4x): the tornado below shows +-1.5-1.9 kg from it alone. A shared liner with the reheat-style duct would save about 1 kg but is not modelled. **No published data exist to validate ramjet thrust at M1.1**; test needs a flow facility (the 90 kW air supply in the PR #82 rig plan covers one core, not this).

**7. COTS P550 + reheat.** Fails the dash (0 % at every altitude): half the core cannot be rescued by 2000 K reheat (maximum x1.6) - the P550 gives 0 %. Mass looks excellent (22.4 kg), which is why a bigger core is needed.

**10, 10b, 11. Bigger or heavier cores.** A 0.70-scale core without rating reaches 25.8 kg and 53 % dash: the gap between 0.70 and 0.62 is the rating. AMT Nike (published 8.77 kg bare, 784 N) at 28.9 kg is heavy because its T/W is 82 N/kg. A turbocharger-derived core (CHRA, G-series wheels; T/W 65 N/kg ASSUMED: iron-class housings; Garrett's G42-1200 page gives wheel sizes and 118,000 rpm but no weight) lands at 29.7 kg. Turbo parts are the amateur-friendly route, not a lightweight one.

**1. Lite core.** Removing what the aircraft does not need (own ground start, lighter mounts, case used as structure, no stock cone): -0.5 kg beyond the -0.61 kg PR #82 already took (range 0.2-0.9 kg). No dash effect. It must be done, but alone it is 26.96 kg.

**3. P1000 + reheat 1550 K (PR #82).** 100 % dash, 30.6 kg: the thrust problem is solved and the mass problem is made worse by 3.1 kg.

**4. Water injection.** At 30 K Tt2 drop: +50 points dash, +1.4 kg (water 0.7 kg per 20 s, tank and pump 0.5 kg). **Likely prohibited**: the rules ban "steam injection"; whether water injection into a compressor is meant is unclear, and I did not contact Boom (standing rule). Ranked out unless Boom clarifies.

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
| Static thrust, rated | 153 lbf (682 N) at 100 % rpm; 177 lbf (790 N) at dash rating |
| Airflow, pressure ratio | 1.12 kg/s, 4.0 |
| Rated rpm / dash rpm | 78,105 / 82,010 (constant tip speed, 1/sqrt(s)) |
| Turbine inlet / exhaust total temp (static) | 1299 K / 1135 K (probe EGT limit 750 C rated, about 805 C at dash rating) |
| Static SFC | 0.136 kg/N/h (deck calibration; vendor 2024 table 0.127) |
| Core diameter x length | 184 mm x about 420 mm (P550 is 179 x 416 mm) |
| Compressor | centrifugal, D2 127 mm, U2 521 m/s (dash 547), enthalpy rise 190 kJ/kg at psi 0.70 |
| Turbine | single axial stage, mean diameter about 108 mm, enthalpy drop 188 kJ/kg (dT 164 K), loading 0.96 |
| Reheat | duct 110 mm, flameholder Mach 0.35, Tt7 2000 K, nozzle throat area x1.59 (variable petals), 20 s per light |
| Mass | core 6.5 kg incl. accessories (m = 11 s^1.10), installation 1.06 kg, reheat module 1.68 kg net; engine group 9.23 kg |

`TBL 4.2  Performance, median engine, dry and with reheat (installation factor not applied here; installed = x0.935)`

| Mach | Altitude | Dry thrust, lbf (N) | With reheat, lbf (N) | Gain | Reheat fuel, lb/s | Core fuel, lb/s | EGT, C |
|---|---|---|---|---|---|---|---|
| 0.0 | 0 ft | 153 (682) | - | - | - | 0.057 | 750 |
| 0.9 | 13,123 ft | 111 (496) | 168 (747) | x1.51 | 0.087 | 0.052 | 750 |
| 1.02 | 13,123 ft | 120 (534) | 186 (828) | x1.55 | 0.095 | 0.056 | 750 |
| 1.1 | 9,843 ft | 134 (597) | 216 (959) | x1.61 | 0.114 | 0.064 | 735 |
| 1.1 | 13,123 ft | 125 (557) | 199 (884) | x1.59 | 0.102 | 0.059 | 746 |
| 1.1 | 16,404 ft | 115 (514) | 182 (810) | x1.58 | 0.091 | 0.054 | 750 |
| 1.2 | 13,123 ft | 130 (579) | 215 (955) | x1.65 | 0.112 | 0.062 | 729 |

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
| Core mass +15 % / -10 % | +2.41 / -1.61 | +0 / +0 |
| Dash duration 40 s / 12 s (nominal 20 s) | +2.41 / -0.96 | +0 / +0 |
| Reheat module mass x1.5 / x0.7 | +2.07 / -1.24 | +0 / +0 |
| Reheat thrust gain scale 0.7 / 1.2 (x(ratio-1)) | +0.00 / +0.00 | -51 / +7 |
| Reserve fuel +0.5 kg / -0.3 kg | +1.23 / -0.74 | +0 / +0 |
| Cruise fuel +15 % / -10 % | +0.92 / -0.62 | +0 / +0 |
| Mass spiral 1.25 / 1.05 | -0.73 / +0.39 | +0 / +0 |
| Rating gain realised 50 % / 100 % | +0.00 / +0.00 | -23 / +0 |
| Rating thrust slope k: 2.0 / 4.5 (nominal 2.6-3.5) | +0.00 / +0.00 | -15 / +7 |
| Reheat efficiency 0.65 / 0.90 (fuel only) | +0.56 / -0.27 | +0 / +0 |
| Small-core lapse factor 0.93 / 1.00 | +0.00 / +0.00 | -15 / +3 |
| Installation factor -0.03 / +0.03 | +0.00 / +0.00 | -8 / +5 |
| Drag sigma 0.10 / 0.03 | +0.00 / +0.00 | -7 / +5 |

![tornado](figs/fig3_tornado.png)

**Reading.** Mass is controlled by core mass, dash duration, reheat module mass and the reserve; dash probability by the reheat thrust gain and the rating. If the reheat gains only 70 % of the modelled increase, dash falls 51 points; this is the biggest threat and is the first thing the rig tests must measure. The dash duration is a design variable: 20 s assumes the 5 s Mach-1 requirement plus the transonic acceleration; a 40 s dash adds 2.4 lb.

`TBL 5.2  Ramjet concept 8 (0.004 m2)`

| Factor | MTOW, lb | P(dash 4 km), points |
|---|---|---|
| Ramjet module mass x1.5 / x0.6 | +4.18 / -3.35 | +0 / +0 |
| Ramjet combustion efficiency 0.6 / 0.92 | +1.25 / -0.60 | +10 / -7 |
| Bypass inlet recovery 0.90 / 0.97 | +0.00 / +0.00 | -21 / +20 |
| Module drag +50 N / 0 | +0.00 / +0.00 | -22 / +16 |
| Dash duration 40 s / 12 s | +3.79 / -1.52 | +0 / +0 |
| Mass spiral 1.25 / 1.05 | -0.54 / +0.29 | +0 / +0 |

![td](figs/fig6_td.png)

![ladder](figs/fig7_ladder.png)

## 6. Cost and time (team of 3, 20 h/week each, 75 % productive)

`TBL 6.1  Engine programme only, Monte-Carlo with 5,000 draws; hours and dollars P50 (P10-P90); months include 6-10 weeks of lead time`

| Programme | Person-hours | Cost | Months | P(done by 31 Dec 2030) |
|---|---|---|---|---|
| 1 P1000 lite | 312 (198-482) | $18k ($13-25k) | 3 (2-4) | 100 % |
| 2 P1000 dash uprate | 1,220 (811-1,823) | $37k ($27-51k) | 8 (6-11) | 100 % |
| 3 P1000 + reheat 1550 | 1,003 (654-1,528) | $40k ($29-56k) | 7 (5-9) | 100 % |
| 4 water injection | 351 (222-542) | $16k ($11-23k) | 3 (3-4) | 100 % |
| 5 C-D nozzle | 330 (208-518) | $16k ($12-23k) | 3 (2-4) | 100 % |
| 6 electric assist | 1,712 (1,135-2,533) | $40k ($29-55k) | 10 (7-14) | 100 % |
| 7 P550 + reheat 2000 K | 996 (654-1,502) | $40k ($28-56k) | 6 (5-9) | 100 % |
| 8 P550 + ramjet bypass | 1,944 (1,301-2,878) | $87k ($59-124k) | 12 (9-17) | 100 % |
| 9 P550 + ramjet + rating | 3,107 (2,165-4,441) | $111k ($80-154k) | 18 (13-25) | 100 % |
| A custom core + reheat + rating | 10,107 (6,963-14,721) | $231k ($170-317k) | 54 (38-78) | 34 % |
| 11 turbocharger-based core + reheat | 5,675 (3,875-8,404) | $97k ($70-134k) | 31 (22-45) | 93 % |

Concept A at other staffing: P(done by 2030) = 34 % at 20 h/week each, 83 % at 30, 97 % at 40, 100 % at 60. These are my task estimates (ASSUMED triangular ranges), not vendor quotes; hardware prices are placeholders pending quotes, since no vendor was contacted. They exclude the airframe, flight test and range costs.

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

**Does not close, stated plainly.** (a) Concept A depends on a 6.5 kg 682 N core and on a 2000 K reheat that has never been demonstrated on an engine this size by me; the published small-engine reheat test (TJ-90) hit flameout and fell short of its target. (b) The dash model assumes the reheat realises 85-112 % of the cycle prediction; the rig must confirm. (c) Fuel volume: 5.8 kg of Jet A plus oil needs about 7.5 L; the F.1 annulus holds 4.2 L, so a shell bump or forward tank is needed (same open item as F.2). (d) T/D excludes about -0.03 for F.2 externals. (e) No 3-D CFD of the aft body with the larger nozzle area ratio. (f) Takeoff and climb with a 0.62-scale core were not re-run in the six-DOF sim; core T/W at takeoff is 0.28 N/N (682 N over 245 N) and the reheat can be lit for takeoff within the 20 s liner limit. (g) The 25 kg result is nominal: with the stated spread 64 % of draws are under the cap.

## 8. Sources

- Wikipedia, General Electric J85 (afterburning variants dry/AB thrust). Wikipedia, Water injection (engines) (J33-A-35 +17 %).
- M-DOT Inc. 1993 final report, DTIC ADA263727, as summarised in docs/research/notes/propulsion_and_inlets.md.
- JetCat PRO 2024 table, JetCat P1000 datasheet V1.2, PBS brochure 24-01, AMT Nike, KingTech, Swiwin, Frank Turbine (as listed in engine_survey/ENGINE_SURVEY.md).
- Garrett G42-1200 product page (wheel sizes, 118,000 rpm).
- Boom prize rules via docs/research/notes/boom_rules_and_prior_efforts.md and docs/boom_mass_cap/memo.html.
- Project models: PR #74 (engine_survey, closure study), PR #82 (propulsion/ deck, reheat, weight).
