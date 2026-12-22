---
id: test
num: 20
title: Test programme and flight operations
group: Program
status: draft
blurb: Why and in what order to test, the two engine de-risk gates (afterburner bench, gate A; 6 % to 8 % rating test, gate B) on the Rev G.2 rc7 plan, the added rc7 gates (SAS bench BT-03, engine weigh on receipt, wheel-well coupon, wheel spin test), thrust rig, bench and structural tests, GVT, taxi, the flight ladder with go/no-go gates and range path. Procedures live in sections 23 and 24.
chapters: [test]
links: [propulsion, avionics, risks, testplan, cost]
---
::key Gate A, afterburner bench (task T25), P50 | week {{j:pf:cost/out/results.json#options.G-F.tasks.15.f50|x|0}} from 2026-12-28 (about 2028-02, cost model rc7 run; gate A pass about 77 %); go at burner efficiency 0.72 or more, repeat or review at 0.64 to 0.72, stop below 0.64 (ABM build pack 30_GATE_A.md, R3.4, 2026-12-22)
::key Gate B, stepped rating test (task T27), P50 | week {{j:pf:cost/out/results.json#options.G-F.tasks.17.f50|x|0}} (about 2028-06, cost model rc7 run); +2, +4, +6 % steps, then 8 % for 10 s twice, proof at +11 % on the second engine only (build pack 40_GATE_B.md); 6 % from light-off and 8 % for the dash seconds is the R-lite schedule
::key Gate A stop causes in the cost plan (analysed) | efficiency {{j:pf:cost/out/results.json#events.g_eff.p|pct|0}}, flame holding {{j:pf:cost/out/results.json#events.g_flame.p|pct|0}}, wall limit {{j:pf:cost/out/results.json#events.g_wall.p|pct|0}}; any one ends the program ({{j:pf:cost/out/results.json#options.G-F.p_stop|pct|0}} of campaigns)
::key Gate B rating shortfall in the cost plan (ASSUMED placeholders) | 6 % full 45 %, 4 % rating {{j:pf:cost/out/results.json#events.g_r4.p|pct|0}}, none {{j:pf:cost/out/results.json#events.g_r0.p|pct|0}}
::key Program over (cost plan G-F, two airframes, rc7 run), P50 | week {{j:pf:cost/out/results.json#options.G-F.tasks.34.f50|x|0}} from 2026-12-28 (P50 / P80 dates 2030-11-08 / 2031-10-31, about November 2030, from cost/out/results.json end.dates)
::key P(Boom attempt flown), two airframes (cost model; campaign dash chance 0.98 at k 1.1, loss rates ASSUMED) | {{j:pf:cost/out/results.json#airframe_trade.6.p_success|pct|0}} with rate uncertainty, {{j:pf:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} at modal flight rates given gate A passed (ASSUMED rates and gate B odds)
::key Failed-chute strip requirement | about 2,100 ft (640 m) of runway with the chute failed (REV_G2_RC2.md rc2c entry, hand-typed, earlier basis); roll-out with chute about 465 ft (142 m) P50 in the rc6 six-DOF landing runs at CG 1.573 to 1.594 m (counted from analysis/sixdof/revg_landing_rc6_f1_*.json). A test-site requirement.
::key Thrust-shortfall gate (Rev E dash point M1.1 at 4 km, kept as the static acceptance test; not the G.2 dash) | {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} below deck net thrust, or a {{j:prop:propulsion/rig/out/rig.json#thresholds.1.egt_cap_for_TD1_C|x|0}} °C EGT cap
::key Rig measurement uncertainty | {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss|x|1}} N RSS, {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss_frac|pct|2}} of 1,100 N class thrust
::status The program is a sequence of gates chosen by risk reduction per dollar. Rev G.2 rc7 keeps <b>two engine gates first</b>: the afterburner bench (gate A) and the rating test on a sacrificial P550 (gate B; 6 % from light-off, 8 % for the dash seconds in the R-lite schedule). The reheat gain and the rating are the numbers the Mach 1.05 dash at 8 km rests on; on the rc7 table P(dash) is {{rc5.dash.a.mid}} at k 1.0 and {{rc5.dash.k11.a.mid}} at k 1.1 (6 % rating, mid Reynolds loss, booked drag {{rc5.drag8}} plus a +10 N tail carried), and neither gate has run on hardware. rc7 adds <b>three cheap gates that cost no airframe</b>: bench BT-03 (servo bandwidth at or above 60 rad/s, the SAS gate, because the landing CG is 0.03 to 0.05 m aft of the neutral point, R25), weighing the engine on receipt (a GL variant at +0.305 kg lowers P(≤ 25 kg) by about 10 points, R26), and the three-coupon wheel-well test with the wheel spin test to 36,800 rpm (R28). The cost plan (rc7 run) makes the airframe build wait for gate A and the integration wait for gate B, books {{j:pf:cost/out/results.json#options.G-F.p_stop|pct|0}} for a stop at gate A (analysed priors: efficiency, flame holding 0.85, wall limit) and ASSUMED odds for the gate B rating shortfall; the program ends at about November 2030 at P50. The flight ladder is the nine stages S0 to S8 of the cost model (two airframe sets), with go/no-go criteria in section 24A (still Rev F.2), and the range and airspace route for a supersonic attempt does not exist. This section is the overview and the reasoning; procedures are in sections 23 (build) and 24 (test procedures and flight-test plan).

## 20.0 Rev G.2 rc7: what changes in the test program

- <b>Gate A</b> tests the 127 mm ABM-1 burner on the throttled-inlet stand (0.64 bar, nozzle pressure ratio about 1.15). It can prove efficiency, cold loss, flame stability, wall temperature and the exit profile; it <b>cannot</b> prove the flight nozzle Cv 0.99 (+8 N of R-lite's +24 N) or any C-D benefit, because flight pressure ratio is 3.3 to 3.9 (REPORT_ABM_R3.md, R3.4 correction; REV_G2F_PREP.md 11:25Z). That credit stays unproven until a cold-flow nozzle test (buildpack 70_NOZZLE_CV_TEST.md) or flight.
- <b>Light-off at Mach 0.9</b> at 8 km (REV_G2F_PREP.md 11:40Z, afterburner R3.5): flame hold is 0.83 to 0.87 there against 0.94 at the dash point, needs spark ignition and about 50 % fuel at light-off. This is a <b>new hard-light risk for gate A</b>; the stand must test the relight state, and the cost model does not contain it.
- <b>Gate B</b> now covers 6 % (88,000 rpm) and 8 % (89,600 rpm, 8 to 10 s per dash) rather than 6 % alone; burst-speed margins from the crude screen are Ti 1.23, aluminium 1.08, hot Inconel wheel 1.04 at 8 % (wheel material unpublished). If 8 % cannot be cleared, R-lite falls from +24 N to about +8 N (REPORT_ABM_R3.md); if neither the 8 % rating nor the Cv credit holds, R-lite gives nothing over the 6 % case.
- <b>Burn window:</b> a 20 s burn costs +0.09 kg fuel and no liner mass (wall 1,314 K hot against the 1,400 K limit); 25 s is at the wall limit. The six-DOF dash criterion is at least 5 s above Mach 1.02 within the burn limit (about 9.5 to 10 s at k 1.10 to 1.22; k 1.24 was just outside the tested range at rc2b (history, REV_G2_RC2.md); the rc7 table books k 1.0 to 1.025).
- <b>Tail fit:</b> the untapered 127 mm burner has zero clearance on the 2.57 m skin flat (R3.4 layout: diffuser 0.15 m, burner 0.40 m, nozzle 0.17 m). Any added insulation or a shrinking 5 mm gap costs radius directly; the gate A hardware must be built to the G.2 drawing, not the earlier 0.20 m diffuser.
- <b>Landing and strip:</b> the failed-chute strip is about 2,100 ft with the chute failed (rc2c entry, earlier basis), design touchdown 135 kt (coordinator); the earlier six-DOF G.2 run (REV_G2F_PREP.md 11:50Z) gave touchdown P50 143 kt with the 12 degree alpha limiter and liftoff P50 119 kt, P90 127 kt (history); the rc6 landing runs give touchdown P50 about 140 kt, max about 153 kt, roll P50 about 465 ft (counted from the files). The flight ladder (24A) needs the strip requirement and the limiter set as go/no-go items.
- <b>Bench BT-03, SAS bandwidth (new gate, rc7):</b> the landing CG (1.573 to 1.594 m) sits 0.03 to 0.05 m aft of the low-speed neutral point (1.544 m core, 1.556 m d3; PR #95 addenda), so the vehicle is slightly unstable at landing and the stability augmentation system is flight-critical. The six-DOF rc6 landing runs pass 22 of 24 at CG 1.573, 1.581 and 1.594 m (counted from analysis/sixdof/revg_landing_rc6_f1_cg0.011, .019 and .032.json, branch l8rgy8), with the 0.45 kg reserve left after approach (8 to 10 of 24 pass without it). BT-03 must show the closed-loop bandwidth the six-DOF assumed before any flight; the outcome sets the allowed landing CG range (R25).
- <b>Engine weigh on receipt (new, rc7):</b> the bill books the engine at 5.00 kg (datasheet 4.90 kg PRO-GH + 0.10 kg). A GL variant weighs 5.305 kg (+0.305 kg) and lowers P(MTOW ≤ 25 kg) by about 10 points; the weighing gate is a day's task before the order is accepted (R26).
- <b>Wheel-well root coupon and wheel spin test (rc6, tasks T35 and T38):</b> three coupons on the wheel-well doubler (booked 0.075 kg; structure result 0.049 kg is conditional on them and on moving the rib from y 0.12 to 0.15 m) and a spin test of the wheel to 36,800 rpm (X11, X12 in the cost bill). They are cheap and come before the structure freeze (R28).
- <b>Drag rerun (rc7):</b> the jet-on dash drag at M1.05, 8 km must be rerun on the CAD skin with the ABM-1 tail growth (+18.4 mm radius) and the d3b gear; the booked {{rc5.drag8}} carries +10 N for it until the drag-cut CFD runs. It is an analysis gate, not a bench test (R04).
- <b>Weigh-in task (T41b, rc6):</b> the cost model schedules a weigh-in against 25 kg after T41, with an 8 week (4 to 16) delay and +150 % task effort when the mass exceeds the rule (probability {{j:pf:cost/out/results.json#events.g_mass.p|pct|0}}, rc7; ASSUMED fix rate 70 %).
- <b>Cost plan and afterburner build pack:</b> the gate A rig and module build pack is $32.6 k, $40.7 k with contingency (R3.4); gate B budgets two engines at $12 k (R3.2). The cost model prices the module, bench and two engines at ${{j:pf:cost/out/results.json#options.G-F.det_groups.Afterburner|int|0}} (Afterburner group) and the thrust rig at ${{j:pf:cost/out/results.json#options.G-F.det_groups.Thrust rig|int|0}} (rc7 run); the two are not yet reconciled.

::fig pf:customengine/abm/buildpack/figR1_rig.png | Throttled-inlet burner rig for gate A (ABM build pack, G.2). | customengine/abm/buildpack (PR #92), 2026-12-22
::fig pf:customengine/abm/buildpack/figC1_sequence.png | Reheat arm, light-off and nozzle-release sequence the gates must exercise. | customengine/abm/buildpack (PR #92)

## 20.1 Theory: testing buys information

The project has a handful of large uncertainties: the reheat gain and the rating of the P550 (neither measured), the thrust (log-sigma 0.09 before any rig data on the F.2 dry engine), the drag (±12 %), the structure at the stated gauges, the flutter margin and the closed-loop response. Each test is worth running in proportion to how much it narrows an uncertainty that matters, divided by its cost and by the risk it adds. A one-at-a-time sensitivity gives the test its pass threshold. If net thrust <i>T</i> must exceed drag <i>D</i> for the dash, the allowable shortfall below the predicted thrust is

$$ \delta_{max} = 1 - \frac{D}{T_{pred}} = 1 - \frac{1}{T/D} $$

For the Rev E rig threshold (a dry-engine point, kept as the static-thrust acceptance test; the Rev G dash is at 8 to 9 km) at M1.1 and 4 km the thrust thread finds {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} (T/D of {{j:prop:propulsion/rig/out/rig.json#thresholds.1.TD|x|3}} with the Rev E drag), and for 3 and 5 km {{j:prop:propulsion/rig/out/rig.json#thresholds.0.shortfall_to_TD1|pct|1}} and {{j:prop:propulsion/rig/out/rig.json#thresholds.2.shortfall_to_TD1|pct|1}}. A measured thrust more than that below the deck means the dash does not close at that altitude; a measurement inside it leaves the margin quoted in section 12. This is how every gate below is written: <b>a threshold taken from a sensitivity, a measurement, and a decision</b>.

### Value of a de-risk gate
A gate in front of an expensive stage has an expected value that can be written down. Let <i>P<sub>s</sub></i> be the probability that the gate says stop, <i>C<sub>full</sub></i> the cost of the campaign that would have followed and <i>C<sub>stop</sub></i> the cost of ending at the gate. Running the gate first saves, in expectation,

$$ \Delta C = P_s\,(C_{full} - C_{stop}) - C_{gate}, $$

where <i>C<sub>gate</sub></i> is already inside <i>C<sub>stop</sub></i> (the bench is paid whatever the result). With the cost plan's gate A stop probability of {{j:pf:cost/out/results.json#options.G-F.p_stop|pct|0}} (analysed priors, not measurements; the assumed gate B shortfall odds are not in this term), a stop cost near the P10 of ${{j:pf:cost/out/results.json#options.G-F.cost.p10|int|0}} and a full-campaign P50 of ${{j:pf:cost/out/results.json#options.G-F.cost.p50|int|0}}, the first term is about $30 k (arithmetic on the three quoted values), and it grows if the second airframe set is ordered only after the bench. The gate also has an information value beyond saving money: the dash probability is the product of the burner and rating outcomes (section 21.1), so each gate tells the program whether to continue, fall back (rating capped at 4 % or 6 %, M1.03, a shorter module) or stop. This is why the gates come before the airframe, not after it. The thresholds themselves are sensitivities (the table in section 21.1): a burner efficiency of 0.72 is the go line (gain scale 0.9 in the G.0 de-risk report, where below it the joint falls by about 14 points per 0.1 even with the full rating; that table is the G.0 reference, not a rc2c result).

### Build-up approach
Verification proceeds from component to system, so that a failure is found where it is cheap: component bench (servo, pack, FPV unit), subsystem (engine on the rig, wing proof load), integrated ground (engine in the airframe, taxi) and finally flight, expanding the envelope in small steps with a decision after each. Verification methods are analysis, inspection, demonstration and test [@NASASEH]; this programme uses test wherever the model carries an ASSUMED input.

### Measurement uncertainty
A thrust rig measures force on load cells, corrected for the momentum of the air entering the intake of a static engine. Independent error terms combine in quadrature,

$$ u_F = \sqrt{\sum_k u_k^2}, $$

and the rig workstream lists six terms (load cell, friction, calibration, tare and umbilicals, thermal zero, DAQ) with a root-sum-square of {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss|x|1}} N, small against the {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} gate. The rig is therefore limited by the exhaust-gas-temperature (EGT) offset between the probe the controller limits and the model turbine temperature, not by load-cell accuracy.

## 20.2 Test ladder

The ordering below follows the cost model's tasks (rc7 run, G-F option: full test, two airframe sets), with each finish week at P50 from the cost Monte-Carlo. Gates A and B come before the airframe build; the flight tasks T50 to T52 are a campaign simulation, so their weeks include losses, rebuild waits and re-flown stages, and the stop branch of gate A (which ends the program) is included in the weeks of everything after T25.

::gen prog.ladder | Test and flight-test tasks of the cost plan (rc7 run) with P10 to P80 spread and P50 dates. | cost/out/results.json (PR #84)

| Gate | Test | Decision it supports | Cost-plan task, P50 week |
|---|---|---|---|
| G1 | Thrust rig phase A: static thrust, EGT offset, acceptance | Engine accepted; confirms R03 | T21, week {{j:pf:cost/out/results.json#options.G-F.tasks.13.f50|x|0}} |
| **GA** | **Gate A: throttled-inlet afterburner bench (T24 build, T25 test)** | **Go, amber or stop for the reheat route (R19)** | T25, week {{j:pf:cost/out/results.json#options.G-F.tasks.15.f50|x|0}} |
| **GB** | **Gate B: stepped rating test on the sacrificial P550, controller on the stand (T26, T27)** | **Rating 6 %, 4 % or none (R20, R21)** | T27, week {{j:pf:cost/out/results.json#options.G-F.tasks.17.f50|x|0}} |
| G2 | Structural proof tests: wing, fin, aft tube | Release to integration (R12) | T37, week {{j:pf:cost/out/results.json#options.G-F.tasks.26.f50|x|0}} |
| G3 | Weigh, CG, GVT, servo frequency response; weigh-in against 25 kg (T41b); SAS bench BT-03 bandwidth (R25) | Flutter margin, CG, mass rule (R01, R10, R25) | T41, week {{j:pf:cost/out/results.json#options.G-F.tasks.28.f50|x|0}} |
| G4 | Taxi, brakes, retract, engine-in-airframe runs | Flight readiness (R05, R06) | T42, week {{j:pf:cost/out/results.json#options.G-F.tasks.30.f50|x|0}} |
| G5 | Flight readiness and range safety review | Flight approval | T43, week {{j:pf:cost/out/results.json#options.G-F.tasks.31.f50|x|0}} |
| G6 | Subsonic envelope, chute and landing data, stages S0 to S4 ({{j:pf:cost/out/results.json#stages.0.1|int|0}}, {{j:pf:cost/out/results.json#stages.1.1|int|0}}, {{j:pf:cost/out/results.json#stages.2.1|int|0}}, {{j:pf:cost/out/results.json#stages.3.1|int|0}} and {{j:pf:cost/out/results.json#stages.4.1|int|0}} successful flights) | SAS tuning, drag calibration | T50, week {{j:pf:cost/out/results.json#options.G-F.tasks.32.f50|x|0}} |
| G7 | Transonic, supersonic and dash build-up, stages S5 to S7 ({{j:pf:cost/out/results.json#stages.5.1|int|0}}, {{j:pf:cost/out/results.json#stages.6.1|int|0}} and {{j:pf:cost/out/results.json#stages.7.1|int|0}} flights) and the 30-day Boom notice | Dash performance, flutter in flight | T51n, week {{j:pf:cost/out/results.json#options.G-F.tasks.33.f50|x|0}} |
| G8 | Boom attempt (S8): two qualifying flights in one day | The goal | T52, week {{j:pf:cost/out/results.json#options.G-F.tasks.34.f50|x|0}} |

The Phase B ram-air rig of the F.2 plan (old gate G2, task T23) is dropped from Rev G.0 on; the throttled-inlet bench of gate A replaces it. The figure shows the same plan with P10 to P80 ranges. The week values are from the Monte-Carlo and are crew-limited estimates (3 people at 20 h/week), not commitments. These gate labels (GA, GB, G1 to G8) are the cost-plan labels of this section; section 24A numbers its own ladder G0 to G10.

### Campaign policy: two airframe sets, ordered after gate A
The ladder is flown with a spare airframe. In the cost model a lost airframe sends the campaign back through half of the earlier stages once the spare is ready (rebuild wait {{j:pf:cost/out/results.json#dist.rebuild_wk.lo|x|0}} to {{j:pf:cost/out/results.json#dist.rebuild_wk.hi|x|0}} weeks), and the engine is lost in {{j:pf:cost/out/results.json#events.p_engloss.p|pct|0}} of airframe losses (ASSUMED). The mean number of airframe losses per G-F campaign is {{j:pf:cost/out/results.json#options.G-F.losses_mean|x|1}} and the Boom attempt is reached in {{j:pf:cost/out/results.json#options.G-F.p_success|pct|0}} of runs. The test consequence is that the first-flight gates (G4, G5) must be passed with margin: each lost airframe costs a rebuild wait of weeks to months plus re-flown stages, and the spare set can only absorb a small number of losses. Because gate A can stop the program, the second airframe set should not be committed before the bench result is known. Section 24A holds the flight-by-flight criteria.

## 20.2a De-risk programme: afterburner bench (gate A) and rating test (gate B)

Everything in the dash rests on two modelled numbers: the reheat gain of the ABM-1 module (burner efficiency, flame holding and pressure loss at 0.64 bar) and the engine rating (6 % from light-off, 8 % for the dash seconds). <b>Two source documents are used and kept apart.</b> The G.2 build-pack procedures (20.2b) come from the ABM build pack (customengine/abm/buildpack/30_GATE_A.md and 40_GATE_B.md, R3.4, 2026-12-22, draft). The instrumentation, prediction and fallback tables below it come from the earlier G.0 P550 de-risk report (customengine/p550, REPORT_P550_DERISK.md, draft Rev A, 2026-12-22), written for the 2000 K M6 module; they are hand-typed and labelled, and where they disagree with the build pack the build pack governs.

::gen prog.gates_tree | Gate tree of the cost plan: gate A (analysed stop events: efficiency, flame holding, wall), gate B (ASSUMED rating shortfall) and the controller branch with the dash-chance multipliers booked in the cost model. | cost/out/results.json events; multipliers from cost/HANDOFF.md

::gen prog.gates_map | Joint probability of mass and dash at Mach 1.05 and 9 km against realised reheat gain scale and rating (G.0 reference, hand-typed from REPORT_P550_DERISK.md, its own mass distribution): go above the 0.9 line, amber 0.8 to 0.9, stop below 0.8. | customengine/p550 (DERISK report, TBL 1.1)

### Gate A: throttled-inlet burner bench (instrumentation and prediction, G.0 de-risk report)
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

The result is available about 3 to 4 months after the engine is on the stand and costs roughly $15 to 20 k (the report's own estimate, not a cost-plan line). Decision: <b>go</b> at gain scale ≥ 0.9 (burner efficiency ≥ 0.72) with 6 % realised; <b>amber</b> 0.8 to 0.9 (efficiency 0.64 to 0.72; every rating point is then needed; the G.0 cost run added a redesign loop of {{j:pf:cost/out/results.json#dist.d_amber.lo|x|0}} to {{j:pf:cost/out/results.json#dist.d_amber.hi|x|0}} weeks; the rc7 cost run models only the stop events, not an amber loop); <b>stop</b> below 0.8 (efficiency below 0.64), after which the program ends in the cost plan.

### Gate B: stepped rating test
**Own controller.** The stock P550 controller is locked, so the plan uses two COTS boards: engine control (rpm, EGT, pump, start sequence, limits) and reheat sequencing (fuel valve, spark, nozzle servo, bleed valve, burn-through sensor), with a shared watchdog and a hard overspeed trip wired outside the software. In the G.0 report the rating schedule raises the rpm limit to +6 % and the EGT limit by 85 K only when reheat is armed above M0.80 and for at most 45 s; the rc2c schedule is 6 % from light-off (about Mach 0.9) and 8 % for about 10 s at the dash (20.2b). Whether the P550 sensors, start sequence and pump can be driven by an aftermarket controller is unverified; a controller bench spin-up on the first sacrificial engine decides it (task T26; the cost plan books {{j:pf:cost/out/results.json#events.p_ctrl.p|pct|0}} (ASSUMED) for incompatibility and a rework of {{j:pf:cost/out/results.json#dist.d_ctrl.lo|x|0}} to {{j:pf:cost/out/results.json#dist.d_ctrl.hi|x|0}} weeks).

**Protocol (G.0 de-risk report; superseded by 20.2b).** A sacrificial P550 behind a burst shield: dwell 20 s each at +2, +4 and +6 %, then 20 dwells at +6 %. Stop if casing vibration at the blade-pass line rises more than 10 % or a new line appears, EGT exceeds the limit by more than 10 K, rpm overshoots by more than 1 %, or the spool-down time changes. Borescope after the first, 5th and 20th dwells; wheel material and mass checked on the sacrificial engine.

**Burst margin.** On a crude screen (hub stress 0.4 ρ U², tip speed 521 m/s, burst at 0.9 of ultimate; ASSUMED, DERISK report TBL 3.1) the speed margin at +6 % is about 1.26 for a titanium wheel, 1.10 for aluminium and 1.06 for Inconel 718, against 1.20 typical for certified engines. The wheel material of the P550 is not in the published documents reviewed, so the stepped test is the proxy; if the wheel is aluminium the rating is capped at 4 %. A Larson-Miller screen (ASSUMED) gives about 3.5 h of blade life at +6 % and +85 K, about 630 dashes of 20 s, so the turbine is a consumable with a count limit rather than a campaign risk; burst margin, not creep, is the limiting evidence.

### Fallbacks and the decision tree (G.0 de-risk report, reference)
| Case (DERISK report, hand-typed, G.0) | Hardware | MTOW P50, P(≤ 25 kg), report's basis | P(dash) M1.05, 8 / 9 / 10 km | Joint at 9 km |
|---|---|---|---|---|
| Baseline | 6 % rating, 30 s reheat | 23.67 kg, 88 % | 94 / 97 / 98 % | 85 % |
| Rating limited to 4 % | 45 s budget | 24.06 kg, 72 % | 84 / 90 / 91 % | 65 % |
| No rating | 45 s | 23.78 kg, 85 % | 33 / 44 / 51 % | 37 % |
| Twin TJ40 with 1400 K reheat | no rating, 30 s | 24.90 kg, 42 % | 93 / 96 / 97 % | 41 % |

After gate A, a gain scale below 0.8 means the route is no longer the best. If the gain is fine but the rating is capped at 4 %, accept Mach 1.05 at a joint near 65 % on the report's basis or drop the target to Mach 1.03 (joint 66 %) with GNSS-cross-checked winds; if the rating is capped at 0 %, nothing in the COTS family closes and the remaining routes are the custom 0.85-scale core (23.6 kg, $294 k, 64 months) or a waiver. These joint figures use the report's own G.0 mass distribution and 9 km; on Rev G.2 rc2c the joint at 8 km, mid Reynolds loss, is {{g2c.joint.a.h8.mid.pol}} / {{g2c.joint.a.h8.mid.aud}} (6 % rating, policy / audited growth) and {{g2c.joint.b.h8.mid.pol}} / {{g2c.joint.b.h8.mid.aud}} (R-lite), so the rows above are history (see the conflict in 21.4).

**Order of work (G.0 DERISK report).** Months 0 to 3: buy one P550 for the stand and one sacrificial; build the burner and throttled-inlet rig; first light-offs unthrottled. Months 3 to 5: burner gain test, gate A. Months 4 to 9: own controller on the stand with the stock sensors, wheel material identified, stepped rating test, gate B. Months 9 to 15: duty cycle, flight hardware, integration, then the six-DOF and flight tests. The cost-plan P50 dates (G.2 provisional run; gate A week {{j:pf:cost/out/results.json#options.G-F.tasks.15.f50|x|0}}, gate B week {{j:pf:cost/out/results.json#options.G-F.tasks.17.f50|x|0}}) are later than that month count because the three-person crew and lead times are modelled.

## 20.2b Gate procedures on the Rev G.2 build pack (ABM-1, R-lite; rc7 plan)

Source: customengine/abm/buildpack/30_GATE_A.md and 40_GATE_B.md (R3.4, 2026-12-22, DRAFT; hand-typed, labelled), with the R3.2 and R3.5 addenda of REPORT_ABM_R3.md. All thresholds except efficiency 0.72 are the afterburner thread's own choices, not requirements derived from the dash.

### Gate A stages

| Stage | Setup | Runs | Pass |
|---|---|---|---|
| 0 | cold-flow blower, diffuser, plate | 2 weeks | recovery at least 0.9 of ideal, no separation, plate uniformity within 3 % |
| 1 | hot static, plate removed (about twice the flight burner pressure, thermal worst case) | 6 to 10 | sequencing, nozzle release 10 of 10, liner skin at most 1,300 K at 15 s, no leaks |
| 2 | throttled 0.64 bar (and 0.55 bar), 6 % rating off first | 40 to 60 | criteria below |
| 3 | duty | 20 reheat runs of 15 s | no gutter or liner damage |

Stage 2 matrix: fuel split by total equivalence ratio 0.4, 0.55, 0.65, 0.79, 0.90, three 5 s steps rising then falling (hysteresis), each point twice. Staging is tested on and off (staging, +0.10 kg, is kept unless the flame holds to phi 0.79 with margin on the 26 mm gutter alone and lean blow-out is below phi 0.70 without staging). The late outer-layer fuelling test is the 2100 K fallback and runs only after the 2000 K points. <b>New in R3.5:</b> light-off at the Mach 0.9 burner state (inlet 0.45 to 0.55 bar, with 6 % rating on first) with spark ignition and about 50 % fuel (flame factor 0.85 in the rc2c joint).

| Quantity | Go | Amber | No-go |
|---|---|---|---|
| Efficiency (mean of thermocouple and momentum methods, agreeing within 0.05) | at least 0.72 | 0.64 to 0.72: repeat, review the measurement | below 0.64 |
| Blow-out | none above phi 0.79 | between 0.7 and 0.79 | below 0.7 |
| Light-off | 20 of 20 | 18 or 19 of 20 | fewer than 18 |
| Screech | below 3 % of pt7 | 3 to 5 % | above 5 % |
| pt7 / pt5 | at least 0.87 | 0.83 to 0.87 | below 0.83 |
| Liner skin peak at 15 s | at most 1,300 K | 1,300 to 1,400 K | above 1,400 K or any burn-through |
| Wet / dry thrust at the throttled state | at least 1.12 | 1.05 to 1.12 | below 1.05 |
| Outer layer (wall-side gas rise / bulk) | at most 0.8 | 0.8 to 0.9 | above 0.9 |

After an amber, one redesign loop (gutter width, bar position, spray angle) and repeat only the failed rows; after any no-go stop and report to the design owner. Records: run sheet per criterion, raw 1 kHz logs, photos every 5 runs, module weight before and after. <b>Unproven:</b> the stability model's wake-factor prior (log-uniform 0.2 to 3.6) is what these runs replace; the cost model's analysed gate A odds (efficiency 0.92, flame 0.94, wall 0.99 pass) are priors, not these results. The nozzle discharge coefficient is measured only at the unchoked stand pressure ratio; flight Cv stays unproven.

### Gate B sequence (6 % and 8 % rating)

1. Baseline on the stock controller: 30 s holds at 70, 85 and 100 % rpm to log the thrust-versus-rpm slope (the real exponent k, deck 2.6 to 3.5), EGT and vibration.
2. Wheel identification without disassembly beyond the inlet (magnet and spark test; density of a scrap wheel if obtainable). It does not replace the proof.
3. Own controller, steps +2, +4 and +6 % above 83,000 rpm, 15 s each with 60 s cooling. Accept a step if vibration at the 1x line is below 1.5 times baseline, probe EGT below 750 C, rpm overshoot below 1 %, no rub tone and thrust inside the deck band; any failure stops the sequence at the previous step.
4. 8 % dash hold: 10 s at 89,600 rpm, twice, 5 min cooling between, blade-tip clearance by feeler or borescope after each and after 3 hot cycles. R3.5 adds 25 s at 6 % three times (the 20 to 25 s burn) before the 8 % holds.
5. Proof on the second engine only: 5 s at +11 % (92,100 rpm) behind containment, personnel 10 m away behind a wall. The screen puts the hot wheel's burst speed near 92,900 rpm, so this is 0.99 of it: a pass means the screen is conservative, a burst means it was right. Do not fly an engine that has seen the proof.

Hardware: own controller with an independent hardware overspeed trip at 109 % of 83,000 rpm (90,500 rpm), two case accelerometers, EGT probe plus a bare thermocouple at turbine exit, remote fuel valve, containment ring (10 mm A36, 300 mm ID, 60 mm wide, 25 mm gap, 6 mm backup, coupon-tested with a 25 g slug at 250 m/s). Rotor energy 2.1 kJ at 83,000 rpm (assumed wheel mass 0.07 kg, radius 40 mm) rises 17 % to 2.45 kJ at 89,600 rpm. Retire an engine after 150 s above 83,000 rpm (suggested; creep and low-cycle fatigue not computed). <b>Decision:</b> pass for flight at 8 % needs steps 1 to 4 clean and the proof passed; otherwise fly 6 % (R-lite gain falls from +24 N to about +8 N, Cv only); if even 6 % fails step 3, fly 4 % and the dash chance falls by roughly 30 points (build pack). The extra thrust of 8 % over 6 % is +17 N P50, so the rating is only needed for the 8 to 10 s of the dash.

The rating credit is split (REV_G2F_PREP.md, 11:25Z): 8 % rating +17 N (decided at gate B) and nozzle Cv +8 N (not decidable on the stand; needs the cold-flow nozzle test in buildpack 70_NOZZLE_CV_TEST.md or flight). The cost model has no 8 % branch; its gate B is the 6 / 4 / 0 % test with assumed odds.

::fig pf:customengine/abm/figs/figE1_envelope.png | Envelope of the ABM-1 module against the G.2 tail skin (zero clearance on the flat; R3.3 and R3.4). | customengine/abm/figs (PR #92)
::fig pf:customengine/abm/figs/figA4_stability.png | Flame-stability map used for the gate A criteria (wake-factor prior replaced by the bench). | customengine/abm/figs (PR #92)

## 20.3 Thrust rig

In Rev G the thrust rig keeps its Phase A role: a static stand on a concrete pad with load cells, an EGT probe, DAQ and safety, which runs the P550 to measure thrust against throttle, the EGT offset and the acceptance limits. The F.2 Phase B (ram-air plenum for the M1.1 points) is dropped; the throttled-inlet burner bench of gate A (20.2a) takes its place for the reheat, and drag and thrust at the dash are calibrated in flight. The rig workstream (PR #82, Rev E/F.2 basis, P1000 engine) costs Phase A at ${{j:prop:propulsion/rig/out/costs.json#phaseA|int|0}} including a dry P1000 ({{j:prop:propulsion/rig/out/costs.json#phaseA_ex_engine|int|0}} without it); the Rev G.0 cost model prices the whole rig group at ${{j:pf:cost/out/results.json#options.G-F.det_groups.Thrust rig|int|0}} and the reheat module and bench group at ${{j:pf:cost/out/results.json#options.G-F.det_groups.Afterburner|int|0}} in G-F, against ${{j:pf:cost/out/results.json#options.G-L.det_groups.Thrust rig|int|0}} for the rig in the lean test. Hazards (hot plume, fire, noise, overspeed) and the stand design are in the rig report; the procedure is in section 6.3 and 24.4. The static-thrust decision thresholds below are the Rev E drag values and remain the acceptance test for the engine on the stand: T/D reaches 1.00 at {{j:prop:propulsion/rig/out/rig.json#thresholds.1.shortfall_to_TD1|pct|1}} below deck net thrust, or at a {{j:prop:propulsion/rig/out/rig.json#thresholds.1.egt_cap_for_TD1_C|x|0}} °C probe EGT cap (M1.1, 4 km); they are not the Rev G dash thresholds (see the open items).

## 20.4 Bench, structural and ground vibration tests

**Bench tests** (avionics BT-01 to BT-09 and gear tests) are in 24.1 and 24.2: servos, packs and the FPV thermal case must pass before the weight levers that rely on them are counted. **Structural proof tests** load the wing, the fin and the aft tube to limit load plus the program's factor; they verify the FEA at the real layup. A failure forces a rebuild; the cost model gives it {{j:pf:cost/out/results.json#events.p_proof.p|pct|0}} chance.

**Ground vibration test.** A GVT excites the assembled airframe, usually with a shaker or an impact hammer, measures the response at many points and extracts mode frequencies, shapes and damping. The estimate of the frequency response function <i>H(ω)</i> from force <i>F</i> and acceleration response <i>X</i> uses averaged spectra,

$$ H_1(\omega) = \frac{S_{FX}(\omega)}{S_{FF}(\omega)}, $$

and the measured frequencies are compared with the finite-element and flutter models; a mode-shape match is scored with the modal assurance criterion, <i>MAC = |φ<sub>a</sub><sup>T</sup>φ<sub>e</sub>|² / ((φ<sub>a</sub><sup>T</sup>φ<sub>a</sub>)(φ<sub>e</sub><sup>T</sup>φ<sub>e</sub>))</i>. The measured frequencies update the flutter screen of section 10, whose minimum ratio is {{flutter.min}} (chain value from the facts register; no DLM on the G.2 wing yet) against the 1.15 criterion, so a large downward shift in the fin or canard mode is the signal to stop. The plan is in 24.3; the cost model gives a {{j:pf:cost/out/results.json#events.p_gvt.p|pct|0}} chance of a finding that needs a modification.

## 20.5 Ground and taxi tests

Engine-in-airframe runs check intake and exhaust, EGT in the installation, fuel feed and the hot-section heating that threatens the avionics (R11). Taxi tests check steering, brakes, retraction cycles, gear loads and, at the last step, a high-speed taxi to the rotation speed. The six-DOF simulation on Rev G.2 (REV_G2F_PREP.md, 11:50Z, wing 0.20 m&sup2;, 24.9 kg) puts liftoff at P50 119 kt and P90 127 kt with a roll of 318 to 359 ft and touchdown at P50 143 kt (P99 154 kt) with the 12 degree alpha limiter; the F.1 six-DOF figure was {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.1|kt|0}} (history). The G.2 figures set runway length and the speed at which a rejected takeoff is still possible; the strip needed with a failed chute is about 2,100 ft (rc2c basis, history) and the test site must provide it; the taxi gate is only passed when the actual runway and brake capacity are compatible with the simulated roll and a rejected-takeoff case.

## 20.6 Flight test

The flight-test plan itself (sortie by sortie, with gates, chase and recovery procedures) belongs to section 24. The principles it should follow are standard envelope expansion: one variable changed per flight, a build-up in airspeed, altitude and control gain, an abort criterion before each step and data review before the next, and a go/no-go table tied to sensitivities. For this vehicle the gates that matter, and the sections that supply them, are:

| Flight phase | What is checked | Source of threshold |
|---|---|---|
| First flights | Trim, SAS sign and gain, canard authority, rotation | Six-DOF modes and margins (section 16) |
| Approach and landing | Flare, sink rate, chute deployment | Landing Monte-Carlo (section 16), gear (section 13) |
| Subsonic envelope | Drag calibration, thrust against rig, flutter-free to M0.9 | Section 12, section 10 |
| Transonic ladder | Acceleration through M0.95 to 1.02, SAS stability at dash | T/D sensitivity (section 12), Dutch-roll damping (section 16) |
| Boom attempt | Mach above 1.02 for the required time (G.2: at 8 km, M1.05, at least 5 s above M1.02 within the 20 s burn) | Boom rules [@BoomRules], six-DOF dash criterion (REV_G2F_PREP.md 11:30Z) |

## 20.7 Range, airspace and operations

A supersonic radio-controlled attempt (4 to 5 km in the F.2 plan, 8 km in G.2) is not covered by the model-aircraft rules the project knows of [@FAR]. The cost workstream carries the route as task T08 (agreement lead 12 to 60 weeks) with no model for a refusal, so the {{j:pf:cost/out/results.json#airframe_trade.6.p_success|pct|0}} P(attempt flown) is conditional on the airspace being granted (and the G.2 dash at 8 km needs a range approval of its own). The test programme is crew- and range-limited, so a hosting range with airspace, a recovery plan and a witness arrangement for the Boom attempt must be approached before the airframe is built, not after.

::open Gate A and gate B are untested. The cost-plan gate A odds (efficiency {{j:pf:cost/out/results.json#events.g_eff.p|pct|0}}, flame {{j:pf:cost/out/results.json#events.g_flame.p|pct|0}}, wall {{j:pf:cost/out/results.json#events.g_wall.p|pct|0}} fail) are analysis priors and the gate B odds (4 % rating {{j:pf:cost/out/results.json#events.g_r4.p|pct|0}}, no rating {{j:pf:cost/out/results.json#events.g_r0.p|pct|0}}) are ASSUMED and predate the CFD. The pass criteria of 20.2b are a draft build pack; the P550 wheel material, altitude relight envelope (including the Mach 0.9 light-off) and aftermarket-controller compatibility are unknown. The nozzle Cv 0.99 cannot be shown on the stand.
::open The G.0 de-risk report's joint probabilities (85 % at 9 km) use a mass distribution (P(≤ 25 kg) 88 %) that conflicts with the rc7 basis ({{mass.p_le25}} policy, {{g2c.aud.p_le25}} audited); only the gate thresholds, not the joint levels, are carried here.
::open Flight-test plan with go/no-go gates: section 24A is Rev F.2 and awaiting rerun for the G.2 ladder (dash M1.05 at 8 km, strip 2,100 ft, alpha limiter, 20 s burn, relight).
::open Range, airspace and the legal route for a supersonic attempt, and for a dash at 8 km: unknown, ASSUMED cost and lead time in the cost plan; P(attempt flown) assumes the route is granted.
::open Per-flight loss and repeat rates in the campaign model (stage table in section 19.2) are ASSUMED and no common-cause failure is modelled, so the campaign probabilities are upper bounds until the first subsonic flights give real rates.
::open Rig thresholds quoted in 20.1 and 20.3 use the Rev E drag table at M1.1 and 4 km; the G.2 dash is Mach 1.05 at 8 km (booked drag {{rc5.drag8}} + 10 N tail, P(T/D ≥ 1) {{rc5.dash.a.mid}} at k 1.0 and {{rc5.dash.k11.a.mid}} at k 1.1 with the 6 % rating, mid Reynolds loss; rc2c chain drag {{g2c.D8}} is history), so the shortfall thresholds must be recomputed on the rc7 drag and mass before the rig runs. The F.2 chain gave a T/D of {{f2.td.h4.m1p1}} at M1.1, 4 km.
::open Six-DOF dash at k up to 1.24 (P(dash) {{rc5.dash.k124.a.mid}}, marginal against the break-even k of about 1.25) and the landing figures with the 12 to 14 degree limiter, the new CG range and the BT-03 bandwidth are not yet closed on the final vehicle; the cost model carries fuel adequacy 0.80 against the package {{rc7.adeq}}.
::open GVT acceptance criteria (frequency shift, MAC) are not set.
::open Instrumentation and data plan for the flights (what is logged, how the aero and thrust models are updated) is a gap in section 24.
