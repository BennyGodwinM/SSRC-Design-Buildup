---
id: test
num: 20
title: Test programme and flight operations
group: Program
status: draft
basis: G
blurb: Why and in what order to test, the two engine de-risk gates (afterburner bench, 6 % rating test), thrust rig, bench and structural tests, GVT, taxi, the flight ladder with go/no-go gates and range path. Procedures live in sections 23 and 24.
chapters: [test]
links: [propulsion, avionics, risks, testplan, cost]
---
::key Thrust-shortfall gate, M1.1 at 4 km | {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} below deck net thrust, or a {{j:prop:propulsion/rig/out/rig.json#thresholds.1.egt_cap_for_TD1_C|x|0}} °C EGT cap
::key Rig measurement uncertainty | {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss|x|1}} N RSS, {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss_frac|pct|2}} of 1,100 N class thrust
::key Gate A, afterburner bench (task T25), P50 | week {{j:cost:cost/out/results.json#options.G-F.tasks.15.f50|x|0}} from 2026-12-28; go at burner efficiency 0.72 or more, amber 0.64 to 0.72, stop below 0.64 (DERISK report, hand-typed)
::key Gate B, 6 % rating test (task T27), P50 | week {{j:cost:cost/out/results.json#options.G-F.tasks.17.f50|x|0}}; go at +6 % with no new vibration line and EGT within 10 K (DERISK report, hand-typed)
::key Gate odds booked in the cost plan (ASSUMED) | A: stop {{j:cost:cost/out/results.json#events.g_stop.p|pct|0}}, amber {{j:cost:cost/out/results.json#events.g_amber.p|pct|0}}; B: 4 % rating {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}}, no rating {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}}
::key Program over (cost plan G-F, two airframes), P50 | week {{j:cost:cost/out/results.json#options.G-F.tasks.32.f50|x|0}} from 2026-12-28 (P50 / P80 dates {{ch:cost_schedule:Program over P50 / P80, G-F}})
::key P(Boom attempt flown), two airframes | {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} with rate uncertainty, {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} at modal flight rates given gate A passed (ASSUMED rates and gate odds)
::key Thrust-shortfall gate, M1.1 at 4 km (Rev E drag, awaiting rerun) | {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} below deck net thrust, or a {{j:prop:propulsion/rig/out/rig.json#thresholds.1.egt_cap_for_TD1_C|x|0}} °C EGT cap
::key Rig measurement uncertainty | {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss|x|1}} N RSS, {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss_frac|pct|2}} of 1,100 N class thrust
::status The program is a sequence of gates chosen by risk reduction per dollar. Rev G puts <b>two engine gates first</b>: the afterburner bench (gate A) and the 6 % rating test on a sacrificial P550 (gate B). The reheat gain and the rating are the two numbers the Mach 1.05 dash rests on and neither has run on hardware; the cost plan makes the airframe build wait for gate A and the integration wait for gate B, and books {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} for a stop at gate A (ASSUMED). The rig, the proof tests and the GVT are well enough defined to schedule; the flight ladder is the nine stages S0 to S8 of the cost model (two airframe sets), but its go/no-go criteria are in section 24A, and the range and airspace route for a supersonic attempt does not exist. This section is the overview and the reasoning; procedures are in sections 23 (build) and 24 (test procedures and flight-test plan), which it links to and does not duplicate.

## 20.1 Theory: testing buys information

The project has a handful of large uncertainties: the reheat gain and the rating of the P550 (neither measured), the thrust (log-sigma 0.09 before any rig data on the F.2 dry engine), the drag (±12 %), the structure at the stated gauges, the flutter margin and the closed-loop response. Each test is worth running in proportion to how much it narrows an uncertainty that matters, divided by its cost and by the risk it adds. A one-at-a-time sensitivity gives the test its pass threshold. If net thrust <i>T</i> must exceed drag <i>D</i> for the dash, the allowable shortfall below the predicted thrust is

$$ \delta_{max} = 1 - \frac{D}{T_{pred}} = 1 - \frac{1}{T/D} $$

For the Rev E rig threshold (a dry-engine point, kept as the static-thrust acceptance test; the Rev G dash is at 8 to 9 km) at M1.1 and 4 km the thrust thread finds {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} (T/D of {{j:prop:propulsion/rig/out/rig.json#thresholds.1.TD|x|3}} with the Rev E drag), and for 3 and 5 km {{j:prop:propulsion/rig/out/rig.json#thresholds.0.shortfall_to_TD1|pct|1}} and {{j:prop:propulsion/rig/out/rig.json#thresholds.2.shortfall_to_TD1|pct|1}}. A measured thrust more than that below the deck means the dash does not close at that altitude; a measurement inside it leaves the margin quoted in section 12. This is how every gate below is written: <b>a threshold taken from a sensitivity, a measurement, and a decision</b>.

### Value of a de-risk gate
A gate in front of an expensive stage has an expected value that can be written down. Let <i>P<sub>s</sub></i> be the probability that the gate says stop, <i>C<sub>full</sub></i> the cost of the campaign that would have followed and <i>C<sub>stop</sub></i> the cost of ending at the gate. Running the gate first saves, in expectation,

$$ \Delta C = P_s\,(C_{full} - C_{stop}) - C_{gate}, $$

where <i>C<sub>gate</sub></i> is already inside <i>C<sub>stop</sub></i> (the bench is paid whatever the result). With the cost plan's ASSUMED stop probability of {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}}, a stop cost near the P10 of ${{j:cost:cost/out/results.json#options.G-F.cost.p10|int|0}} and a full-campaign P50 of ${{j:cost:cost/out/results.json#options.G-F.cost.p50|int|0}}, the first term is about $30 k (arithmetic on the three quoted values), and it grows if the second airframe set is ordered only after the bench. The gate also has an information value beyond saving money: the dash probability is the product of the burner and rating outcomes (section 21.1), so each gate tells the program whether to continue, fall back (rating capped at 4 %, M1.03, M5 module) or stop. This is why the gates come before the airframe, not after it. The thresholds themselves are sensitivities (the table in section 21.1): a gain scale of 0.9 (burner efficiency 0.72) is the go line because below it the joint falls by about 14 points per 0.1 even with the full rating.

### Build-up approach
Verification proceeds from component to system, so that a failure is found where it is cheap: component bench (servo, pack, FPV unit), subsystem (engine on the rig, wing proof load), integrated ground (engine in the airframe, taxi) and finally flight, expanding the envelope in small steps with a decision after each. Verification methods are analysis, inspection, demonstration and test [@NASASEH]; this programme uses test wherever the model carries an ASSUMED input.

### Measurement uncertainty
A thrust rig measures force on load cells, corrected for the momentum of the air entering the intake of a static engine. Independent error terms combine in quadrature,

$$ u_F = \sqrt{\sum_k u_k^2}, $$

and the rig workstream lists six terms (load cell, friction, calibration, tare and umbilicals, thermal zero, DAQ) with a root-sum-square of {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss|x|1}} N, small against the {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} gate. The rig is therefore limited by the exhaust-gas-temperature (EGT) offset between the probe the controller limits and the model turbine temperature, not by load-cell accuracy.

## 20.2 Test ladder

The ordering below follows the Rev G.0 cost model's tasks (G-F option: full test, two airframe sets), with each finish week at P50 from the cost Monte-Carlo. Gates A and B come before the airframe build; the flight tasks T50 to T52 are a campaign simulation, so their weeks include losses, rebuild waits and re-flown stages, and the stop branch of gate A (which ends the program) is included in the weeks of everything after T25.

::gen prog.ladder | Test and flight-test tasks of the Rev G.0 cost plan with P10 to P80 spread and P50 dates. | cost/out/results.json (PR #84)

| Gate | Test | Decision it supports | Cost-plan task, P50 week |
|---|---|---|---|
| G1 | Thrust rig phase A: static thrust, EGT offset, acceptance | Engine accepted; confirms R03 | T21, week {{j:cost:cost/out/results.json#options.G-F.tasks.13.f50|x|0}} |
| **GA** | **Gate A: throttled-inlet afterburner bench (T24 build, T25 test)** | **Go, amber or stop for the reheat route (R19)** | T25, week {{j:cost:cost/out/results.json#options.G-F.tasks.15.f50|x|0}} |
| **GB** | **Gate B: stepped rating test on the sacrificial P550, controller on the stand (T26, T27)** | **Rating 6 %, 4 % or none (R20, R21)** | T27, week {{j:cost:cost/out/results.json#options.G-F.tasks.17.f50|x|0}} |
| G2 | Structural proof tests: wing, fin, aft tube | Release to integration (R12) | T37, week {{j:cost:cost/out/results.json#options.G-F.tasks.25.f50|x|0}} |
| G3 | Weigh, CG, GVT, servo frequency response | Flutter margin, CG window (R10) | T41, week {{j:cost:cost/out/results.json#options.G-F.tasks.27.f50|x|0}} |
| G4 | Taxi, brakes, retract, engine-in-airframe runs | Flight readiness (R05, R06) | T42, week {{j:cost:cost/out/results.json#options.G-F.tasks.28.f50|x|0}} |
| G5 | Flight readiness and range safety review | Flight approval | T43, week {{j:cost:cost/out/results.json#options.G-F.tasks.29.f50|x|0}} |
| G6 | Subsonic envelope, chute and landing data, stages S0 to S4 ({{j:cost:cost/out/results.json#stages.0.1|int|0}}, {{j:cost:cost/out/results.json#stages.1.1|int|0}}, {{j:cost:cost/out/results.json#stages.2.1|int|0}}, {{j:cost:cost/out/results.json#stages.3.1|int|0}} and {{j:cost:cost/out/results.json#stages.4.1|int|0}} successful flights) | SAS tuning, drag calibration | T50, week {{j:cost:cost/out/results.json#options.G-F.tasks.30.f50|x|0}} |
| G7 | Transonic, supersonic and dash build-up, stages S5 to S7 ({{j:cost:cost/out/results.json#stages.5.1|int|0}}, {{j:cost:cost/out/results.json#stages.6.1|int|0}} and {{j:cost:cost/out/results.json#stages.7.1|int|0}} flights) and the 30-day Boom notice | Dash performance, flutter in flight | T51n, week {{j:cost:cost/out/results.json#options.G-F.tasks.31.f50|x|0}} |
| G8 | Boom attempt (S8): two qualifying flights in one day | The goal | T52, week {{j:cost:cost/out/results.json#options.G-F.tasks.32.f50|x|0}} |

The Phase B ram-air rig of the F.2 plan (old gate G2, task T23) is dropped in Rev G.0; the throttled-inlet bench of gate A replaces it. The figure shows the same plan with P10 to P80 ranges. The week values are from the Monte-Carlo and are crew-limited estimates (3 people at 20 h/week), not commitments. These gate labels (GA, GB, G1 to G8) are the cost-plan labels of this section; section 24A numbers its own ladder G0 to G10.

### Campaign policy: two airframe sets, ordered after gate A
The ladder is flown with a spare airframe. In the cost model a lost airframe sends the campaign back through half of the earlier stages once the spare is ready (rebuild wait {{j:cost:cost/out/results.json#dist.rebuild_wk.lo|x|0}} to {{j:cost:cost/out/results.json#dist.rebuild_wk.hi|x|0}} weeks), and the engine is lost in {{j:cost:cost/out/results.json#events.p_engloss.p|pct|0}} of airframe losses. The mean number of airframe losses per G-F campaign is {{j:cost:cost/out/results.json#options.G-F.losses_mean|x|1}} and the Boom attempt is reached in {{j:cost:cost/out/results.json#options.G-F.p_success|pct|0}} of runs. The test consequence is that the first-flight gates (G4, G5) must be passed with margin: each lost airframe costs a rebuild wait of weeks to months plus re-flown stages, and the spare set can only absorb a small number of losses. Because gate A can stop the program, the second airframe set should not be committed before the bench result is known. Section 24A holds the flight-by-flight criteria.

## 20.2a De-risk programme: afterburner bench (gate A) and rating test (gate B)

Everything in the Rev G dash rests on two modelled numbers: the reheat gain of the custom M6 module (burner efficiency and pressure loss at 1.0 to 1.3 bar) and the 6 % engine rating. Source: the P550 de-risk report (customengine/p550, REPORT_P550_DERISK.md, draft Rev A, 2026-12-22); the tables below are hand-typed from it and labelled, the Rev G.0/G.1 probabilities are from section 11B.

::gen prog.gates_tree | Gate tree of the cost plan: gate A (burner bench), gate B (rating test) and the controller branch with the ASSUMED probabilities and the dash-chance multipliers booked in the cost model. | cost/out/results.json events; multipliers from cost/HANDOFF.md

::gen prog.gates_map | Joint probability of mass and dash at Mach 1.05 and 9 km against realised reheat gain scale and rating (hand-typed from REPORT_P550_DERISK.md, its own mass distribution): go above the 0.9 line, amber 0.8 to 0.9, stop below 0.8. | customengine/p550 (DERISK report, TBL 1.1)

### Gate A: throttled-inlet burner bench
**Predicted number to compare against.** On the static stand the nozzle is not choked, so the thrust ratio is lower than in flight. The closed form for the bench state (inlet total pressure 0.64 bar, designed throats exit at 101 kPa) gives dry 230 N, wet 279 N, wet/dry 1.21 (flight: 1.56), burner exit total pressure 132 kPa (dry) and 124 kPa (wet) (DERISK report, a model prediction at the bench state). The bench measures the burner; the flight gain is then recomputed from the measured burner efficiency and pressure-loss ratio and fed back into the dash probability.

**Rig.** Engine on a thrust stand (the bench P550, task P01b), a bellmouth with a butterfly throttle (inlet total pressure 0.64 bar at design, 0.45 bar for the M0.8 light-off case), burner and nozzle at design geometry, reheat fuel from its own pump and flow meter, a burst shield and the bench controller (bill lines AB12 to AB15). The pressure drop across the throttle is about 37 kPa at 0.55 kg/s.

| Measurement | Device | Range / accuracy | Why |
|---|---|---|---|
| Thrust | load cell on a flexure stand | 1,000 N, ±0.25 % | wet/dry ratio |
| Engine inlet total pressure | 4-probe rake, absolute transducers | 0 to 150 kPa, ±0.25 % | corrected state |
| Burner inlet pt5 and exit pt7 | wall taps plus Kiel probes | 0 to 400 kPa, ±0.25 % | pressure-loss ratio, flameholder state |
| Tt5 | 4 type-K thermocouples | to 1,250 K | burner inlet |
| Tt7 | 4-point rake, type B or S thermocouples with radiation correction | to 2,100 K, ±40 K after correction | burner efficiency |
| Fuel flow, core and reheat | two turbine meters | ±1 % | efficiency, SFC |
| Wall temperatures | 12 thermocouples on liner and shell | to 1,400 K | cooling check |
| Dynamic pressure | 5 kHz piezo at the flameholder | screech and rumble | stability |

With Tt7 uncertain by ±40 K on a burner rise of about 870 K and fuel flow ±1 %, burner efficiency is good to about ±0.05, smaller than the go/amber separation (0.72 against 0.64). The error combination is the same root-sum-square as in 20.1.

| Test | Points | Pass |
|---|---|---|
| Light-off | 20 lights at inlet 0.45, 0.55, 0.65, 0.75 bar | 20 of 20, lit within 1 s of fuel |
| Stability map | equivalence ratio 0.3 to 0.9, inlet 0.55 and 0.64 bar | no blow-out above 0.45; screech below 3 % of pt7 |
| Gain | full reheat at 0.64 bar, 3 repeats | burner efficiency ≥ 0.72 go, 0.64 to 0.72 amber; pt7/pt5 ≥ 0.87; wet/dry within 8 % of 1.21 (≥ 1.12) |
| Thermal | 3 runs of 45 s | liner below 1,250 K, no hot spot above 1,350 K, shell below 700 K |
| Nozzle | 20 cycles under load | stays on schedule, no bind |
| Duty | 20 reheat runs of 30 to 45 s | no performance fade above 5 % |

The result is available about 3 to 4 months after the engine is on the stand and costs roughly $15 to 20 k (the report's own estimate, not a cost-plan line). Decision: <b>go</b> at gain scale ≥ 0.9 (burner efficiency ≥ 0.72) with 6 % realised; <b>amber</b> 0.8 to 0.9 (efficiency 0.64 to 0.72; every rating point is then needed; the cost plan adds a redesign loop of {{j:cost:cost/out/results.json#dist.d_amber.lo|x|0}} to {{j:cost:cost/out/results.json#dist.d_amber.hi|x|0}} weeks and ×0.9 on the dash chance); <b>stop</b> below 0.8 (efficiency below 0.64), after which the program ends in the cost plan.

### Gate B: stepped rating test
**Own controller.** The stock P550 controller is locked, so the plan uses two COTS boards: engine control (rpm, EGT, pump, start sequence, limits) and reheat sequencing (fuel valve, spark, nozzle servo, bleed valve, burn-through sensor), with a shared watchdog and a hard overspeed trip wired outside the software. The rating schedule raises the rpm limit to +6 % and the EGT limit by 85 K only when reheat is armed above M0.80 and for at most 45 s. Whether the P550 sensors, start sequence and pump can be driven by an aftermarket controller is unverified; a controller bench spin-up on the first sacrificial engine decides it (task T26; the cost plan books {{j:cost:cost/out/results.json#events.p_ctrl.p|pct|0}} for incompatibility and a rework of {{j:cost:cost/out/results.json#dist.d_ctrl.lo|x|0}} to {{j:cost:cost/out/results.json#dist.d_ctrl.hi|x|0}} weeks).

**Protocol.** A sacrificial P550 behind a burst shield: dwell 20 s each at +2, +4 and +6 %, then 20 dwells at +6 %. Stop if casing vibration at the blade-pass line rises more than 10 % or a new line appears, EGT exceeds the limit by more than 10 K, rpm overshoots by more than 1 %, or the spool-down time changes. Borescope after the first, 5th and 20th dwells; wheel material and mass checked on the sacrificial engine.

**Burst margin.** On a crude screen (hub stress 0.4 ρ U², tip speed 521 m/s, burst at 0.9 of ultimate; ASSUMED, DERISK report TBL 3.1) the speed margin at +6 % is about 1.26 for a titanium wheel, 1.10 for aluminium and 1.06 for Inconel 718, against 1.20 typical for certified engines. The wheel material of the P550 is not in the published documents reviewed, so the stepped test is the proxy; if the wheel is aluminium the rating is capped at 4 %. A Larson-Miller screen (ASSUMED) gives about 3.5 h of blade life at +6 % and +85 K, about 630 dashes of 20 s, so the turbine is a consumable with a count limit rather than a campaign risk; burst margin, not creep, is the limiting evidence.

### Fallbacks and the decision tree
| Case (DERISK report, hand-typed) | Hardware | MTOW P50, P(≤ 25 kg), report's basis | P(dash) M1.05, 8 / 9 / 10 km | Joint at 9 km |
|---|---|---|---|---|
| Baseline | 6 % rating, 30 s reheat | 23.67 kg, 88 % | 94 / 97 / 98 % | 85 % |
| Rating limited to 4 % | 45 s budget | 24.06 kg, 72 % | 84 / 90 / 91 % | 65 % |
| No rating | 45 s | 23.78 kg, 85 % | 33 / 44 / 51 % | 37 % |
| Twin TJ40 with 1400 K reheat | no rating, 30 s | 24.90 kg, 42 % | 93 / 96 / 97 % | 41 % |

After gate A, a gain scale below 0.8 means the route is no longer the best. If the gain is fine but the rating is capped at 4 %, accept Mach 1.05 at a joint near 65 % on the report's basis or drop the target to Mach 1.03 (joint 66 %) with GNSS-cross-checked winds; if the rating is capped at 0 %, nothing in the COTS family closes and the remaining routes are the custom 0.85-scale core (23.6 kg, $294 k, 64 months) or a waiver. These joint figures use the report's own mass distribution; on the reconciled basis F of section 11B the booked joint is {{gj.bill.mid}} (mid) and every row above is lower by the same mass factor (see the conflict in 21.4).

**Order of work (DERISK report).** Months 0 to 3: buy one P550 for the stand and one sacrificial; build the burner and throttled-inlet rig; first light-offs unthrottled. Months 3 to 5: burner gain test, gate A. Months 4 to 9: own controller on the stand with the stock sensors, wheel material identified, stepped rating test, gate B. Months 9 to 15: duty cycle, flight hardware, integration, then the six-DOF and flight tests. The cost-plan P50 dates (gate A week {{j:cost:cost/out/results.json#options.G-F.tasks.15.f50|x|0}}, gate B week {{j:cost:cost/out/results.json#options.G-F.tasks.17.f50|x|0}}) are later than that month count because the three-person crew and lead times are modelled.

## 20.3 Thrust rig

In Rev G the thrust rig keeps its Phase A role: a static stand on a concrete pad with load cells, an EGT probe, DAQ and safety, which runs the P550 to measure thrust against throttle, the EGT offset and the acceptance limits. The F.2 Phase B (ram-air plenum for the M1.1 points) is dropped; the throttled-inlet burner bench of gate A (20.2a) takes its place for the reheat, and drag and thrust at the dash are calibrated in flight. The rig workstream (F.2 basis, PR #82) costs Phase A at ${{j:prop:propulsion/rig/out/costs.json#phaseA|int|0}} including a dry P1000 ({{j:prop:propulsion/rig/out/costs.json#phaseA_ex_engine|int|0}} without it); the Rev G.0 cost model prices the whole rig group at ${{j:cost:cost/out/results.json#options.G-F.det_groups.Thrust rig|int|0}} and the reheat module and bench group at ${{j:cost:cost/out/results.json#options.G-F.det_groups.Afterburner|int|0}} in G-F, against ${{j:cost:cost/out/results.json#options.G-L.det_groups.Thrust rig|int|0}} for the rig in the lean test. Hazards (hot plume, fire, noise, overspeed) and the stand design are in the rig report; the procedure is in section 6.3 and 24.4. The static-thrust decision thresholds below are the Rev E drag values and remain the acceptance test for the engine on the stand: T/D reaches 1.00 at {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} below deck net thrust, or at a {{j:prop:propulsion/rig/out/rig.json#thresholds.1.egt_cap_for_TD1_C|x|0}} °C probe EGT cap (M1.1, 4 km); they are not the Rev G dash thresholds (see the open items).

## 20.4 Bench, structural and ground vibration tests

**Bench tests** (avionics BT-01 to BT-09 and gear tests) are in 24.1 and 24.2: servos, packs and the FPV thermal case must pass before the weight levers that rely on them are counted. **Structural proof tests** load the wing, the fin and the aft tube to limit load plus the program's factor; they verify the FEA at the real layup. A failure forces a rebuild; the cost model gives it {{j:cost:cost/out/results.json#events.p_proof.p|pct|0}} chance.

**Ground vibration test.** A GVT excites the assembled airframe, usually with a shaker or an impact hammer, measures the response at many points and extracts mode frequencies, shapes and damping. The estimate of the frequency response function <i>H(ω)</i> from force <i>F</i> and acceleration response <i>X</i> uses averaged spectra,

$$ H_1(\omega) = \frac{S_{FX}(\omega)}{S_{FF}(\omega)}, $$

and the measured frequencies are compared with the finite-element and flutter models; a mode-shape match is scored with the modal assurance criterion, <i>MAC = |φ<sub>a</sub><sup>T</sup>φ<sub>e</sub>|² / ((φ<sub>a</sub><sup>T</sup>φ<sub>a</sub>)(φ<sub>e</sub><sup>T</sup>φ<sub>e</sub>))</i>. The measured frequencies update the flutter screen of section 10, whose minimum ratio is {{flutter.min}} (Rev G.1 chain, no DLM on the new wing) against the 1.15 criterion, so a large downward shift in the fin or canard mode is the signal to stop. The plan is in 24.3; the cost model gives a {{j:cost:cost/out/results.json#events.p_gvt.p|pct|0}} chance of a finding that needs a modification.

## 20.5 Ground and taxi tests

Engine-in-airframe runs check intake and exhaust, EGT in the installation, fuel feed and the hot-section heating that threatens the avionics (R11). Taxi tests check steering, brakes, retraction cycles, gear loads and, at the last step, a high-speed taxi to the rotation speed. The six-DOF simulation puts the Rev F.1 liftoff at {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.1|kt|0}}, which sets runway length and the speed at which a rejected takeoff is still possible; the taxi gate is only passed when the actual runway and brake capacity are compatible with the simulated roll and a rejected-takeoff case.

## 20.6 Flight test

The flight-test plan itself (sortie by sortie, with gates, chase and recovery procedures) belongs to section 24. The principles it should follow are standard envelope expansion: one variable changed per flight, a build-up in airspeed, altitude and control gain, an abort criterion before each step and data review before the next, and a go/no-go table tied to sensitivities. For this vehicle the gates that matter, and the sections that supply them, are:

| Flight phase | What is checked | Source of threshold |
|---|---|---|
| First flights | Trim, SAS sign and gain, canard authority, rotation | Six-DOF modes and margins (section 16) |
| Approach and landing | Flare, sink rate, chute deployment | Landing Monte-Carlo (section 16), gear (section 13) |
| Subsonic envelope | Drag calibration, thrust against rig, flutter-free to M0.9 | Section 12, section 10 |
| Transonic ladder | Acceleration through M0.95 to 1.02, SAS stability at dash | T/D sensitivity (section 12), Dutch-roll damping (section 16) |
| Boom attempt | Mach above 1.02 for the required time at 4 to 5 km | Boom rules [@BoomRules] |

## 20.7 Range, airspace and operations

A supersonic radio-controlled attempt at 4 to 5 km above ground is not covered by the model-aircraft rules the project knows of [@FAR]. The cost workstream carries the route as task T08 (agreement lead 12 to 60 weeks) with no model for a refusal, so the {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} P(attempt flown) is conditional on the airspace being granted (and the Rev G dash at 8 to 9 km needs a range approval of its own). The test programme is crew- and range-limited, so a hosting range with airspace, a recovery plan and a witness arrangement for the Boom attempt must be approached before the airframe is built, not after.

::open Gate A and gate B are untested and their odds in the cost plan (stop {{j:cost:cost/out/results.json#events.g_stop.p|pct|0}}, amber {{j:cost:cost/out/results.json#events.g_amber.p|pct|0}}; 4 % rating {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}}, no rating {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}}) are ASSUMED. The pass criteria of 20.2a are from the de-risk report (draft Rev A) and are not yet a written test procedure in section 24; the P550 wheel material, altitude relight envelope and aftermarket-controller compatibility are unknown.
::open The de-risk report's joint probabilities (85 % at 9 km) use a mass distribution (P(≤ 25 kg) 88 %) that conflicts with the reconciled basis F ({{mass.p_le25}}); only the gate thresholds, not the joint levels, are carried here.
::open Flight-test plan with go/no-go gates: section 24A is Rev F.2 and awaiting rerun for the Rev G ladder (the gate numbers that change are listed in its status line).
::open Range, airspace and the legal route for a supersonic attempt, and for a dash at 8 to 9 km: unknown, ASSUMED cost and lead time in the cost plan; P(attempt flown) assumes the route is granted.
::open Per-flight loss and repeat rates in the campaign model (stage table in section 19.2) are ASSUMED and no common-cause failure is modelled, so the campaign probabilities are upper bounds until the first subsonic flights give real rates.
::open Rig thresholds quoted in 20.1 and 20.3 use the Rev E drag table at M1.1 and 4 km; the Rev G dash is Mach 1.05 at 8 to 9 km (P(T/D ≥ 1) {{gd.bill.mid}} mid Reynolds loss), so the shortfall thresholds must be recomputed on the G.1 drag and mass before the rig runs. The F.2 chain gave a T/D of {{f2.td.h4.m1p1}} at M1.1, 4 km.
::open Six-DOF liftoff speed (20.5) and the landing figures are Rev F.1/F.2; awaiting a Rev G six-DOF run.
::open GVT acceptance criteria (frequency shift, MAC) are not set.
::open Instrumentation and data plan for the flights (what is logged, how the aero and thrust models are updated) is a gap in section 24.
