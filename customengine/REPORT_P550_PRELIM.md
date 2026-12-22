---
status: DRAFT REV A
date: 2026-12-22
---
# SSRC-1 preliminary design: JetCat P550 + dash reheat + rpm rating

`SECTION 0  SUMMARY`

**Decision for the coolest reheat that clears 90 % at 9 km.** With a 4 % rating nothing in the 1300-2000 K range reaches 90 % (best 85 %). With a 6 % rating the coolest temperature is about **1950 K** (interpolated between computed points at 1800 and 2000 K), and with an 8 % rating about 1800 K. I recommend the **2000 K design point with a 6 % rating**, throttled back in flight, because 1950 K has no margin and cooler reheat also loses flameholder stability margin (equivalence ratio 0.89 at 2000 K, 0.77 at 1800 K, 0.62 at 1550 K, so lean blow-out margin falls as the burner runs cooler). Dash probability at 8 / 9 / 10 km: **92 / 94 / 97 %**.

**Honest mass.** Bottom-up module 3.4 kg net (the first-pass formula said 1.4 kg), a 45 s reheat budget, relight hardware and an own controller bring MTOW to **53.1 lb (24.06 kg)** P50, P90 25.55 kg, and P(MTOW <= 55 lb) falls to **72 %**. The joint probability of mass and 9 km dash is then about 68 %, not 90 %. The route still has the best margin of any COTS option, but it does not give a 90 % joint answer without a further 0.5-1 kg saved elsewhere.

**What it still depends on** (unverified): the reheat gain at 1.0-1.3 bar and 1,130 K (the deck is 4 % above a closed-form check, and 8 % below the J85 and 25 % below the TJ-90 measured gains); the 6 % rpm rating on an engine whose controller is locked; the Reynolds-number loss above 8 km. All three have a test in section 6.

`SECTION 1  RULE CHECK AND BASIS`

Rule text (docs/research/references-report.md, from the Boom prize page): true Mach of at least 1.0 for **5 continuous seconds**; acceleration from M0.8 through M1.0 must be **level or climbing**, altitude not falling more than **10 m** below the phase peak; **two supersonic flights on reciprocal headings on one day**, refuel and minor repair allowed between flights; air-breathing only, no stored gas, no steam injection, only fuel shed. Consequences used here: (a) one dash per flight, so reheat fuel is sized for one dash, with a 90 s two-dash case shown as a sensitivity; (b) a shallow dive is not available: the 10 m limit is worth 98 J/kg against a kinetic-energy gain of 26.2 kJ/kg for M0.8 to M1.1 at 9 km, under 0.4 %; (c) Mach 1.0 must be shown net of measurement uncertainty, so the design target is M1.1 with M1.02 as the accept line.

Basis: the Rev G model of the previous report (PR #91 drag and mass baseline, calibrated P1000 deck scaled by 0.5, installation factor 0.935, spiral 1.12). Same Monte-Carlo, 40,000 mass draws, 400 engine draws.

`SECTION 2  DASH PROBABILITY AGAINST REHEAT TEMPERATURE`

![FIG 2.1 P(dash) vs reheat temperature at 9 km](figs/figP1_dash_vs_T.png)

*FIG 2.1 Dash probability at M1.1, 9 km against Tt7 for four rpm ratings. Points computed at 1300, 1400, 1550, 1800 and 2000 K; lines are straight interpolation.*

| Tt7 | no rating | +4 % rating | +6 % rating | +8 % rating |
|---|---|---|---|---|
| 1300 K | 0 / 0 / 0 | 0 / 0 / 1 | 0 / 1 / 3 | 2 / 6 / 11 |
| 1400 K | 0 / 0 / 0 | 0 / 1 / 3 | 3 / 6 / 12 | 12 / 19 / 30 |
| 1550 K | 0 / 0 / 1 | 4 / 11 / 17 | 18 / 28 / 40 | 42 / 52 / 62 |
| 1800 K | 4 / 10 / 16 | 43 / 53 / 61 | 69 / 78 / 85 | 89 / 92 / 94 |
| 2000 K | 23 / 34 / 45 | 76 / 85 / 89 | 92 / 94 / 97 | 98 / 99 / 99 |

*TBL 2.1 P(dash) in % at 8 / 9 / 10 km. MTOW 19.4-20.5 kg before the module re-estimate, so mass is not the constraint in this table.*

Reading: at 9 km 1550 K gives 11 / 28 % with a 4 / 6 % rating and 1800 K gives 53 / 78 %, so a cooler design point does not pay for a single P550 (the reviewer's 40 % at 1700 K sits between these two rows). The reheat temperature range that matters is 1800-2000 K, and the answer is set by the rating.

`SECTION 3  ANSWERS TO THE INDEPENDENT REVIEW`

**3.1 Reheat duration.** The rule needs M1.0 for 5 s, not M1.1. Acceleration at 9 km, level flight (T - D along M, deck thrust x 0.5, drag from the mission tables at the load L = m g, mass 22.5 kg):

| Case | t to M1.02 (s) | t to M1.10 (s) | Min excess thrust (N) | Reheat on-time to M1.02 + 5 s hold + 3 s margin |
|---|---|---|---|---|
| dry stock | does not reach M1.0 (T < D near M1.0, deficit 17 N) | - | - | - |
| dry +6 % rating | does not reach M1.0 (T < D near M1.0, deficit 18 N) | - | - | - |
| RH 2000 K from M0.80, no rating | 10.4 | 27 | 27 | 18 s / 548 g |
| RH from M0.80 + 4 % rating | 7.2 | 14 | 79 | 15 s / 273 g |
| RH from M0.80 + 6 % rating | 6.3 | 11 | 107 | 14 s / 223 g |
| RH from M0.95 + 6 % rating | 9.6 | 15 | 107 | 11 s / 158 g |
| pessimistic RH from M0.80 + 6 % | 12.4 | 51 | 8 | 20 s / 1049 g |

*TBL 3.1 Excess thrust is thrust minus drag at the worst Mach number (transonic drag rise near M0.95-1.0). On-time and fuel at 21 g/s. The 24.5 kg case is within 1 s of these.*

The reviewer's 45 s is the time to reach **M1.1** when excess thrust is small (the pessimistic row: 51 s). Reaching M1.02 needs about 12 s in that case and 6.3 s nominal. I budget **45 s** of reheat (0.95 kg of fuel) so a slow acceleration is not cut off, and I light the reheat at M0.80 (the drag step between M0.95 and M1.0 is where the dry engine runs out; lighting at M0.95 saves 65 g nominal but cuts off the light-off margin to 3 s). The dry engine with a 6 % rating alone does not reach M1.0 at all.

**3.2 Reheat gain and the 1.3 reading.** The measured gains in the validation are *above* the model, not below: J85-GE-5 1.44 measured against model 1.22-1.45 (median 1.32), TJ-90 1.57 measured against 1.13-1.18 (that test also injected water-methanol). A gain 1.3 times the model is therefore the optimistic end (100 / 100 / 100 % with 6 % rating, 72 / 79 / 85 % with none, at 8 / 9 / 10 km). I cannot reproduce 5 / 13 / 27 % from a x1.3 gain. The pessimistic end is the gain x0.7 row: 52 / 60 / 72 % with 6 % rating, 25 / 37 / 46 % with 4 %, 1 / 4 / 9 % with none. Second method: a closed-form fully expanded jet with the same flow and burner pressure loss gives a wet/dry thrust ratio of **1.50** against 1.56 from the deck (4 % lower), confirming the order of magnitude but sharing the same combustion-efficiency assumption (0.8). The two things no model here can tell us are the combustion efficiency and the flameholder pressure loss at this size, which is why section 6 measures them.

**3.3 Module mass, bottom-up.** 3.77 kg gross (P10 3.53, P90 4.02), minus 0.35 kg for the stock nozzle and tail pipe replaced = **3.41 kg net**. The reviewer's 1.25 kg is lower because it assumes a 0.3 mm liner with no heat-sink or film capability; the transient wall model in section 4.3 shows a 0.3 mm liner reaching 1519 K in 20 s, which is beyond any sheet alloy. Nozzle area ratio is 1.59 at 2000 K (41 to 66 cm²), 1.47 at 1800 K; a fixed 1.4-1.5 nozzle is not enough at 2000 K and costs thrust dry, so a two-position nozzle stays.

**3.4 The rating without vendor approval.** Needs an own controller: fuel metering (own pump, own valve), rpm pick-up, EGT, and the start sequence. This is the biggest unknown here: whether the P550 sensors can be driven by an aftermarket turbine controller is unverified (published information only; no vendor contact). Life at the higher temperature (Larson-Miller, 100 h at 1200 K blade metal, C = 20, ASSUMED): +4 % rpm, +55 K gives 10.9 h; +6 %, +85 K gives 3.5 h (631 dashes of 20 s); +8 %, +115 K gives 1.2 h. Stress rises as rpm squared: x1.08, x1.12, x1.17; **wheel burst margin is unknown** and a sacrificial-engine overspeed run is the only test.
Without the rating: 2000 K gives 23 / 34 / 45 % at 8 / 9 / 10 km, and 2100 K / 2200 K (equivalence ratio about 0.95 / 1.01, combustion efficiency falling) give 40 / 51 / 58 % and 55 / 63 / 72 %. A larger dry nozzle in dash lowers EGT but cannot raise rpm without the controller, so it does not substitute. The route without rating does not exceed 63 % at 9 km.

**3.5 Where the mass margin goes.**

| Case | MTOW lb (kg) | P90 kg | P(<= 25 kg) | Tank kg |
|---|---|---|---|---|
| 20 s reheat | 50.2 (22.78) | 24.12 | 100 % | 4.48 |
| 45 s reheat | 51.7 (23.45) | 24.79 | 94 % | 5.01 |
| 45 s + relight 0.30 + own ECU/metering 0.25 kg | 53.1 (24.06) | 25.55 | 72 % | 5.01 |
| 90 s (two dashes in one flight)+ relight + ECU | 55.7 (25.27) | 26.76 | 17 % | 5.97 |

*TBL 3.2 Same baseline distribution; module mass is the bottom-up value. Includes spiral 1.12 on engine group, fuel and tank hardware. Wing area is not changed here; a wing-area increase would come out of the same margin.*

The 25 kg cap leaves 2.2 kg at P50 for the 20 s case and about 0.9 kg at P50 after the realistic budget. It is already spent.

`SECTION 4  PRELIMINARY DESIGN`

![FIG 4.1 Reheat module layout, to scale](figs/figP2_layout.png)

*FIG 4.1 Module layout from the 9 km M1.1 sizing, inside the P550 mount tube; dimensions in mm.*

**4.1 Cycle point (M1.1, 9 km, 2000 K).** Core flow 0.55 kg/s, Tt5 1131 K, flameholder Mach 0.3504024816262375, burner exit Mach 0.56, pt5 116 kPa (17 psi), pt7 101 kPa, NPR 3.28, wet/dry thrust 1.56, reheat fuel 21 g/s (1.6 L/min). At 8 km pt5 is 130 kPa and at 10 km 102 kPa. This **corrects my earlier 0.85 bar estimate**: the burner total pressure is 1.0-1.3 bar, roughly sea-level.

**4.2 Geometry.** Duct inside diameter 97 mm (3.81 in), flow area 74 cm². Burner length 0.70 m; mean velocity 355 m/s, so residence about 2.0 ms (the 0.8 combustion efficiency assumed is for this short stay; 3.5 ms would need 1.24 m). Two V-gutter rings of diameters 44 and 78 mm, blockage 35 %, static pressure at the flameholder 107 kPa. Four radial spray bars of 8 holes of 0.45 mm each; injection pressure drop 0.2 bar at full flow, which is low: use 0.30 mm holes or a stepped pump pressure to get atomisation (~3 bar). Nozzle: two-position, throat 73 mm dry to 91 mm wet (petals or a translating plug on one servo; plug rod is the hot part). Igniter: surface-discharge or spark plug with pilot fuel jet at the first gutter, 3 s hot-streak injection trial as backup. Fuel: separate pump (about 2 L/min, 10 bar), because the engine pump and ECU are not rated for it.

**4.3 Liner and cooling.** Lumped wall under 2000 K gas, h = 213 W/m²K, gas emissivity 0.2 (ASSUMED values):

![FIG 4.2 Liner wall temperature](figs/figP3_liner.png)

*FIG 4.2 Liner wall temperature during a 20 s reheat. Dash line: 1250 K IN625 continuous limit.*

| Liner | Wall T at 20 s (K) |
|---|---|
| 0.3 mm, no film | 1519 |
| 0.8 mm, no film | 1494 |
| 0.5 mm + film | 1161 |
| 0.8 mm + film | 1099 |

A heat-sink liner alone does not survive; film cooling is required, fed by **compressor bleed** (about 4 % of core flow, roughly 650 K) because external ram pressure (about 66 kPa at 9 km) is below the burner pressure (about 110 kPa). The bleed costs 1-3 % thrust: with a 3 % loss the dash stays 91 % at 9 km (nominal 94 %). Materials: liner 0.8 mm Inconel 625 sheet (COTS), flameholders 310 stainless 1 mm, outer shell 304 stainless or titanium tube, spray bars 3 mm stainless tube, insulation blanket on the aft fuselage side.

**4.4 Controller and sequencing.** Order: engine at dash rpm; fuel pump to idle prime; spark on; open fuel valve 25 % (light-off detected by pressure rise in duct and Tt7 thermocouple); ramp to full in 1.5 s; nozzle opens with fuel-flow schedule (area follows fuel with a lag of 0.3 s to avoid a surge); shutdown reverses. Interlocks: no light below 80 % rpm; abort on duct pressure drop, EGT above the limit, burn-through sensor, or pilot command. The same controller holds the rating: rpm demand +6 %, EGT limit +85 K, for the reheat window only.

**4.5 Mass breakdown (bottom-up, kg).**

![FIG 4.3 Mass breakdown](figs/figP4_mass.png)

*FIG 4.3 Module mass items (modes).*

| Item | Mode (kg) |
|---|---|
| transition diffuser (SS, 0.5 mm) | 0.14 |
| liner (IN625 0.8 mm, heat-sink + film slots) | 1.44 |
| outer shell / mounting tube (304 SS 0.9 mm or Ti) | 0.26 |
| flameholder rings (310 SS 1.0 mm) | 0.08 |
| spray bars, manifold, fittings | 0.12 |
| igniter, harness, spark unit | 0.08 |
| variable nozzle (petals/plug, rod, servo) | 0.45 |
| fuel pump + valves + filter (dash circuit) | 0.30 |
| film-cooling bleed line + valve | 0.08 |
| reheat controller, sensors (EGT, pressure, burn-through) | 0.10 |
| blanket insulation and aft heat shield | 0.25 |
| brackets, fasteners, sealant | 0.16 |
| **Gross, P50 (P10-P90)** | 3.77 (3.53-4.02) |
| Stock nozzle and pipe credit | -0.35 |
| **Net** | 3.41 |

`SECTION 5  FAILURE CASES`

| Failure | Cause | Immediate effect | Consequence for the airframe | Mitigation |
|---|---|---|---|---|
| Reheat no-light | spark, fuel, flow | no thrust gain; dash not possible | no hazard; abort dash, glide home; flight is not a Boom attempt | double igniter; ground light-off count; abort rule: no gain in 2 s |
| Blow-out during dash | lean at lower pressure, flameholder wake | thrust drops to dry, M falls back through drag step | no hazard; deceleration; unburnt fuel dump into hot tailpipe risk | reduce fuel on blow-out, relight attempt once; stability margin from test |
| Burn-through of liner | film failure, hot spot, bleed valve fails | hot gas on the aft fuselage; fire risk | possible aft structure loss and fuel fire; loss of aircraft | burn-through thermocouple, titanium heat shield, fuel shutoff and engine stop, liner life count |
| Nozzle stuck closed in wet | linkage, thermal bind | pressure rise, engine EGT rise, possible surge | engine damage; loss of thrust | pressure-limit abort, spring-open default |
| Nozzle stuck open | servo | no reheat gain | no dash | abort |
| Surge from reheat pressure spike | pressure pulse upstream | flame out of core engine | engine-off glide; relight needed | ramp rate; nozzle follows fuel; relight (limit not published) |
| Rating overspeed or hot section failure | uprate, ECU fault | rotor burst risk | engine fragment penetration: loss of aircraft | containment ring (0.5 kg, not booked); overspeed limit in own ECU; limit run time |
| Fuel pump failure | pump | no reheat | none | abort |

`SECTION 6  GROUND TEST PLAN`

**6.1 Principle.** At 9 km and M1.1 the engine inlet has Tt2 about 285 K, close to a 288 K ground day, and burner total pressure is 1.0-1.3 bar (section 4.1), about ambient. A sea-level static test with a **throttled inlet** (plate or butterfly with bellmouth, set for inlet total pressure about 0.64 bar, 0.5 bar for M0.8) puts the engine at the same corrected state and the burner at flight pressure, temperature, mass flow and velocity. What it does not copy is the nozzle pressure ratio (about 1.1-1.2 against 3.3 in flight, nozzle not choked), so the test measures the burner (combustion efficiency, pressure loss, stability, wall temperature), not flight thrust. The thrust gain at flight conditions is then computed from the tested burner values. A cold-flow rig cannot measure combustion; an exhaust ejector or vacuum cell (full NPR) is the optional second stage, not needed to prove light-off and stability.

**6.2 Stages.** (0) Bench: igniter and spray-bar water test, duct pressure loss on a blower (cold): 2 weeks. (1) Hot static, sea-level, unthrottled: sequencing, nozzle schedule, liner temperature at about 2x flight burner pressure (a worse case for thermal load, a different case for blow-out): 4 weeks. (2) Hot static, throttled inlet: map light-off and blow-out over equivalence ratio 0.3-0.9 and inlet pressure 0.45-0.75 bar; log pt5, pt7, Tt7 rake, thrust, fuel flows, wall thermocouples; **measure wet/dry thrust at the same throttled state and compare with the model run at ground NPR** (validation of the gain, not the flight number): 6 weeks. (3) Rating run: own ECU on a sacrificial P550, step 2 % rpm with burst-shield, EGT +85 K for 20 s x 20: 4 weeks. (4) Captive duty cycle: 20 reheat runs of 20-45 s. Pass criteria: light-off in 20 of 20 at 0.45-0.75 bar; no blow-out between phi 0.4 and 0.9 at 0.6 bar; liner below 1250 K; burner efficiency at least 0.8 and pt7/pt5 at least 0.87 from the measurements; wet/dry within 8 % of the model at the same state.

**6.3 Safety.** Hot exhaust at 2000 K in a 100 mm jet: 15 m clear zone, remote ignition, fuel shutoff valve, thrust-stand restraint cable, burst shield on the rating test, fire extinguisher, test only in open air with a measured observer distance.

`SECTION 7  COST AND SCHEDULE`

P550 + reheat + rating (hours, USD, months; team of 3 at 20 h/week each at 0.75 productivity; WBS Monte-Carlo from the previous report, includes the throttled-inlet rig and the rating controller): 3,010 h P50 (2,088-4,242), **$93k** ($69-124k), **17 months P50** (P10 12, P90 23). Not included: a second sacrificial P550 for the rating test and containment ring (add about 5-6k USD, estimate; engine prices not in published lists reviewed here).

`SECTION 8  OPEN ITEMS`

1. Burner efficiency and pressure loss at 1.0-1.3 bar: model only; test first.
2. Rating on a locked ECU: controller compatibility and wheel burst margin unverified.
3. Film bleed and thrust cost: effectiveness 0.4 is assumed; 3 % thrust cost tested above.
4. 0.8 combustion efficiency requires burner length 0.7 m; shorter burners need a different efficiency.
5. Six-DOF mission with this thrust and mass, reheat transient and drag are not re-run.
6. Dash probability at M1.1 includes the Reynolds-index extrapolation beyond 8 km (+11 / -30 points).
7. The joint probability with mass is about 68 % once all margins are booked; achieving 90 % needs 0.5-1 kg removed elsewhere or a 30 s reheat budget.

`SOURCES`

Boom prize rules via docs/research/references-report.md; PR #82 deck and reheat model; PR #91 drag, mass baseline and fuel model; customengine/out/p550.json, p550b.json (this study); validation V1-V6 of the first report (J85-GE-5, M-DOT TJ-90). No new external data was retrieved in this round.
