---
id: test
num: 20
title: Test programme and flight operations
group: Program
status: draft
basis: F2
blurb: Why and in what order to test, thrust rig, bench and structural tests, GVT, taxi, the flight ladder with go/no-go gates and range path. Procedures live in sections 23 and 24.
chapters: [test]
links: [propulsion, avionics, risks, testplan, cost]
---
::key Thrust-shortfall gate, M1.1 at 4 km | {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} below deck net thrust, or a {{j:prop:propulsion/rig/out/rig.json#thresholds.1.egt_cap_for_TD1_C|x|0}} °C EGT cap
::key Rig measurement uncertainty | {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss|x|1}} N RSS, {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss_frac|pct|2}} of 1,100 N class thrust
::key Boom attempt (cost plan D-F, two airframes), P50 | week {{j:cost:cost/out/results.json#options.D-F.tasks.31.f50|x|0}} from 2026-12-28 (P50 / P80 dates {{ch:cost_schedule:Boom attempt complete P50 / P80, D-F}})
::key P(Boom attempt flown), two airframes | {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} at modal flight rates, {{j:cost:cost/out/results.json#options.D-F.p_success|pct|0}} in the Monte-Carlo with rate uncertainty (ASSUMED per-flight rates)
::status The programme is a sequence of gates chosen by risk reduction per dollar. The rig, the proof tests and the GVT are well enough defined to schedule; the flight ladder is defined as nine stages (S0 to S8) in the Rev F.2 cost model, which simulates losses and carries two airframe sets, but its go/no-go criteria are not yet written, and the range and airspace route for a supersonic attempt does not exist. This section is the overview and the reasoning; the procedures are collected in sections 23 (build) and 24 (test procedures and flight-test plan, written by a separate thread), which this section links to and does not duplicate.

## 20.1 Theory: testing buys information

The project has a handful of large uncertainties: the thrust (log-sigma 0.09 before any rig data), the drag (±12 %), the structure at the stated gauges, the flutter margin and the closed-loop response. Each test is worth running in proportion to how much it narrows an uncertainty that matters, divided by its cost and by the risk it adds. A one-at-a-time sensitivity gives the test its pass threshold. If net thrust <i>T</i> must exceed drag <i>D</i> for the dash, the allowable shortfall below the predicted thrust is

$$ \delta_{max} = 1 - \frac{D}{T_{pred}} = 1 - \frac{1}{T/D} $$

For the rig threshold at M1.1 and 4 km the thrust thread finds {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} (T/D of {{j:prop:propulsion/rig/out/rig.json#thresholds.1.TD|x|3}} with the Rev E drag), and for 3 and 5 km {{j:prop:propulsion/rig/out/rig.json#thresholds.0.shortfall_to_TD1|pct|1}} and {{j:prop:propulsion/rig/out/rig.json#thresholds.2.shortfall_to_TD1|pct|1}}. A measured thrust more than that below the deck means the dash does not close at that altitude; a measurement inside it leaves the margin quoted in section 12. This is how every gate below is written: <b>a threshold taken from a sensitivity, a measurement, and a decision</b>.

### Build-up approach
Verification proceeds from component to system, so that a failure is found where it is cheap: component bench (servo, pack, FPV unit), subsystem (engine on the rig, wing proof load), integrated ground (engine in the airframe, taxi) and finally flight, expanding the envelope in small steps with a decision after each. Verification methods are analysis, inspection, demonstration and test [@NASASEH]; this programme uses test wherever the model carries an ASSUMED input.

### Measurement uncertainty
A thrust rig measures force on load cells, corrected for the momentum of the air entering the intake of a static engine. Independent error terms combine in quadrature,

$$ u_F = \sqrt{\sum_k u_k^2}, $$

and the rig workstream lists six terms (load cell, friction, calibration, tare and umbilicals, thermal zero, DAQ) with a root-sum-square of {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss|x|1}} N, small against the {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} gate. The rig is therefore limited by the exhaust-gas-temperature (EGT) offset between the probe the controller limits and the model turbine temperature, not by load-cell accuracy.

## 20.2 Test ladder

The ordering below follows the Rev F.2 cost model's tasks (D-F option: full test, two airframe sets), with each finish week at P50 from the cost Monte-Carlo. The flight tasks T50 to T52 are a campaign simulation, so their weeks include losses, rebuild waits and re-flown stages.

::gen prog.ladder | Test and flight-test tasks of the cost plan with P10 to P80 spread and P50 dates. | cost/out/results.json (PR #84)

| Gate | Test | Decision it supports | Cost-plan task, P50 week |
|---|---|---|---|
| G1 | Thrust rig Phase A: static thrust, EGT offset, acceptance | Dry or reheat; confirms R03 | T21, week {{j:cost:cost/out/results.json#options.D-F.tasks.14.f50|x|0}} |
| G2 | Rig Phase B: ram-air plenum, M1.1 points | Verifies the dash thrust (full test only) | T23, week {{j:cost:cost/out/results.json#options.D-F.tasks.16.f50|x|0}} |
| G3 | Structural proof tests: wing, fin, aft tube | Release to integration (R12) | T37, week {{j:cost:cost/out/results.json#options.D-F.tasks.24.f50|x|0}} |
| G4 | Weigh, CG, GVT, servo frequency response | Flutter margin, CG window (R10) | T41, week {{j:cost:cost/out/results.json#options.D-F.tasks.26.f50|x|0}} |
| G5 | Taxi, brakes, retract, engine-in-airframe runs | Flight readiness (R05, R06) | T42, week {{j:cost:cost/out/results.json#options.D-F.tasks.27.f50|x|0}} |
| G6 | Flight readiness and range safety review | Flight approval | T43, week {{j:cost:cost/out/results.json#options.D-F.tasks.28.f50|x|0}} |
| G7 | Subsonic envelope, chute and landing data, stages S0 to S4 ({{j:cost:cost/out/results.json#stages.0.1|int|0}}, {{j:cost:cost/out/results.json#stages.1.1|int|0}}, {{j:cost:cost/out/results.json#stages.2.1|int|0}}, {{j:cost:cost/out/results.json#stages.3.1|int|0}} and {{j:cost:cost/out/results.json#stages.4.1|int|0}} successful flights) | SAS tuning, drag calibration | T50, week {{j:cost:cost/out/results.json#options.D-F.tasks.29.f50|x|0}} |
| G8 | Transonic, supersonic and dash build-up, stages S5 to S7 ({{j:cost:cost/out/results.json#stages.5.1|int|0}}, {{j:cost:cost/out/results.json#stages.6.1|int|0}} and {{j:cost:cost/out/results.json#stages.7.1|int|0}} flights) and the 30-day Boom notice | Dash performance, flutter in flight | T51n, week {{j:cost:cost/out/results.json#options.D-F.tasks.30.f50|x|0}} |
| G9 | Boom attempt (S8): two qualifying flights in one day | The goal | T52, week {{j:cost:cost/out/results.json#options.D-F.tasks.31.f50|x|0}} |

The figure shows the same plan with P10 to P80 ranges. The week values are from the Monte-Carlo and are crew-limited estimates (3 people at 20 h/week), not commitments.

### Campaign policy: two airframe sets
The ladder is flown with a spare airframe. In the cost model a lost airframe sends the campaign back through half of the earlier stages once the spare is ready (rebuild wait {{j:cost:cost/out/results.json#dist.rebuild_wk.lo|x|0}} to {{j:cost:cost/out/results.json#dist.rebuild_wk.hi|x|0}} weeks), and the engine is lost in {{j:cost:cost/out/results.json#events.p_engloss.p|pct|0}} of airframe losses. The mean number of airframe losses per D-F campaign is {{j:cost:cost/out/results.json#options.D-F.losses_mean|x|1}} and the Boom attempt is reached in {{j:cost:cost/out/results.json#options.D-F.p_success|pct|0}} of runs. The test consequence is that the first-flight gates (G5, G6) must be passed with margin: each lost airframe costs a rebuild wait of weeks to months plus re-flown stages, and the spare set can only absorb a small number of losses. Section 24A holds the flight-by-flight criteria.

## 20.3 Thrust rig

The rig has two phases. Phase A is a static stand on a concrete pad with load cells, an EGT probe, DAQ and safety; it runs the engine to measure thrust against throttle, the EGT offset and the acceptance limits. Phase B adds a ram-air plenum to represent the dash inlet pressure, so the M1.1 points can be tested. The rig workstream costs Phase A at ${{j:prop:propulsion/rig/out/costs.json#phaseA|int|0}} including the engine ({{j:prop:propulsion/rig/out/costs.json#phaseA_ex_engine|int|0}} without it), Phase B at ${{j:prop:propulsion/rig/out/costs.json#phaseB_ex_B06|int|0}} plus an air-supply item of ${{j:prop:propulsion/rig/out/costs.json#B06|int|0}}, and the cost model prices the whole rig group at ${{j:cost:cost/out/results.json#options.D-F.det_groups.Thrust rig|int|0}} in D-F against ${{j:cost:cost/out/results.json#options.D-L.det_groups.Thrust rig|int|0}} in the lean test. Hazards (hot plume, fire, noise, overspeed) and the stand design are in the rig report; the procedure is in section 6.3 and 24.4. The decision thresholds are: T/D reaches 1.00 at {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} below deck net thrust, or at a {{j:prop:propulsion/rig/out/rig.json#thresholds.1.egt_cap_for_TD1_C|x|0}} °C probe EGT cap (M1.1, 4 km, Rev E drag).

## 20.4 Bench, structural and ground vibration tests

**Bench tests** (avionics BT-01 to BT-09 and gear tests) are in 24.1 and 24.2: servos, packs and the FPV thermal case must pass before the weight levers that rely on them are counted. **Structural proof tests** load the wing, the fin and the aft tube to limit load plus the program's factor; they verify the FEA at the real layup. A failure forces a rebuild; the cost model gives it {{j:cost:cost/out/results.json#events.p_proof.p|pct|0}} chance.

**Ground vibration test.** A GVT excites the assembled airframe, usually with a shaker or an impact hammer, measures the response at many points and extracts mode frequencies, shapes and damping. The estimate of the frequency response function <i>H(ω)</i> from force <i>F</i> and acceleration response <i>X</i> uses averaged spectra,

$$ H_1(\omega) = \frac{S_{FX}(\omega)}{S_{FF}(\omega)}, $$

and the measured frequencies are compared with the finite-element and flutter models; a mode-shape match is scored with the modal assurance criterion, <i>MAC = |φ<sub>a</sub><sup>T</sup>φ<sub>e</sub>|² / ((φ<sub>a</sub><sup>T</sup>φ<sub>a</sub>)(φ<sub>e</sub><sup>T</sup>φ<sub>e</sub>))</i>. The measured frequencies update the flutter screen of section 10, whose minimum ratio is {{f2.flutter.min}} against the 1.15 criterion, so a large downward shift in the fin or canard mode is the signal to stop. The plan is in 24.3; the cost model gives a {{j:cost:cost/out/results.json#events.p_gvt.p|pct|0}} chance of a finding that needs a modification.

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

A supersonic radio-controlled attempt at 4 to 5 km above ground is not covered by the model-aircraft rules the project knows of [@FAR]. The cost workstream carries the route as task T08 (agreement lead 12 to 60 weeks) with no model for a refusal, so the {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} P(attempt flown) is conditional on the airspace being granted. The test programme is crew- and range-limited, so a hosting range with airspace, a recovery plan and a witness arrangement for the Boom attempt must be approached before the airframe is built, not after.

::open Flight-test plan with go/no-go gates is not written (section 24 gaps); the table in 20.6 lists the structure only.
::open Range, airspace and the legal route for a supersonic attempt at 4 to 5 km: unknown, ASSUMED cost and lead time in the cost plan; P(attempt flown) assumes the route is granted.
::open Per-flight loss and repeat rates in the campaign model (stage table in section 19.2) are ASSUMED and no common-cause failure is modelled, so the campaign probabilities are upper bounds until the first subsonic flights give real rates.
::open Rig thresholds quoted here use the Rev E drag table; they shift with the Rev F.2 drag and mass ({{f2.td.h4.m1p1}} T/D at M1.1, 4 km in the F.2 table) and must be recomputed before the rig runs.
::open GVT acceptance criteria (frequency shift, MAC) are not set.
::open Instrumentation and data plan for the flights (what is logged, how the aero and thrust models are updated) is a gap in section 24.
