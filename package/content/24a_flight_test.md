---
id: flighttest
num: 24A
title: Integrated test ladder, flight test plan and campaign risk
group: Program
status: draft
basis: mixed
blurb: Component to Boom-attempt test ladder with go/no-go gates (Rev G.2 rc7 insert: 8 km Mach 1.05 dash, 140 kt minimal-flare landing with the chute at touchdown, strip of about 2,900 ft, light turbulence and wind up to 10 m/s, 25 m go-around decision height, fuel load 4.90 kg), flight cards, envelope expansion, wind limits, emergencies, data plan, risk register and Monte-Carlo of the campaign (F.2 model, history).
links: [testplan, test, propulsion, avionics, gear, sixdof, cost]
---
::key Dash point, Rev G.2 rc7 | Mach 1.05 at 8 km, 20 s burn limit, dynamic pressure cap 28 kPa; booked drag {{rc5.drag8}} (CFD basis, +10 N tail term carried); P(dash) {{rc5.dash.a.mid}}
::key Landing concept, rc6 and rc7 | 140 kt touchdown, minimal flare, chute at touchdown; light turbulence only, wind up to 10 m/s (19 kt); moderate turbulence not flown (5 of 11 inside limits)
::key Strip requirement | about 2,900 ft (operating limit, REV_G2_RC6.md); roll with the chute 613 to 835 ft; history: 2,100 ft at rc2c
::key Go-around decision height | 25 m (82 ft) or more
::key Fuel load | {{g2c.tank}} (light-air P90 burn 4.31 kg + 0.45 reserve + 3 % unusable); weigh at every flight, the 0.45 kg reserve must remain after approach
::status Rev G.2 rc7 insert on top of the Rev F.2 ladder. The ladder structure (G0 to G10, bench, rig, GVT, taxi, envelope build-up, flight cards) is unchanged and its theory holds; the numbers that moved are in 24A.0: the dash is Mach 1.05 at 8 km (not Mach 1.1 at 3 to 5 km), the landing is a 140 kt minimal-flare touchdown with the chute out at touchdown (six-DOF rc6: 22 of 24 inside limits in light turbulence at CG 1.573 to 1.594 m, 5 of 11 in moderate turbulence), **the test site needs a strip of about 2,900 ft** (operating limit; the 2,100 ft of rc2c is history), the go-around decision height stays at **25 m**, and the fuel load is {{g2c.tank}}. P(dash) at the rc7 drag basis is {{rc5.dash.a.mid}}, per attempt including fuel {{rc7.attempt.pol}} (policy) and {{rc7.attempt.aud}} (audited), so the rc2c dash gates (marginal at {{g2c.dash.a.h8.mid}} on the old chain drag) are history. The Monte-Carlo of the campaign (24A.13) is the Rev F.2 model and is not rerun; the cost workstream's G.0 campaign figures (24A.13a) are history. Gates and limits are proposals for review; every number that comes from another workstream names its source. Per-flight loss and repeat probabilities in 24A.13 are judgement (ASSUMED) and are the largest source of uncertainty in the campaign estimate. Nothing here involves contact with Boom or any outside party; range and airspace are covered in general terms only.

## 24A.0 Rev G.2 rc7: what changed in the test plan

| Item | Rev F.2 ladder (history) | Rev G.2 rc7 | Source |
|---|---|---|---|
| Airframe | P1000, 27.5 kg bill | P550 + 127 mm afterburner, bill {{rc5.bill_c01}} incl. C01 ({{g2c.bill}} ex-C01), P50 MTOW {{g2c.pol.p50}} policy / {{g2c.aud.p50}} audited, P(<= 25 kg) {{g2c.pol.p_le25}} / {{g2c.aud.p_le25}} | REV_G2_RC7.md |
| Dash point | Mach 1.1, 3 to 5 km | Mach 1.05, 8 km; 20 s burn lit at Mach 0.9; booked drag {{rc5.drag8}} | REV_G2_RC7.md, REV_G2F_PREP.md 11:40Z |
| Fuel load | 5.2 kg tank (F.2) | {{g2c.tank}}: burn P50 / P90 / P99 3.98 / 4.70 / 5.15 kg, 59 of 60 hold Mach 1.02 for 5 s | six-DOF rc6 Monte Carlo (16.0.4) |
| Liftoff | 119 kt P50 (F.2) | 121 / 126 / 130 kt (P50 / P90 / P99) at CG 1.40 m with canard +15 deg and nose leg +60 mm, roll 331 / 370 ft | six-DOF rc6 (16.0.3) |
| Touchdown | approach 125 kt (F.2) | 140 kt P50 (131 to 156 kt P1 to P99), minimal flare, chute at touchdown | REV_G2_RC6.md, gear_sink27_G2.json |
| Roll-out with chute | 564 to 614 ft (F.1) | 613 to 835 ft (140 to 156 kt) | gear_sink27_G2.json |
| Strip with a failed chute | 1,916 ft (F.2) | **about 2,900 ft** (about 2,200 ft at 140 kt, about 2,900 ft at 156 kt) | LEVER_TRACKER.md, gear_sink27_G2.json |
| Landing weather | light turbulence, 88 to 100 % (F.1 MC) | light turbulence, wind up to 10 m/s: 22 of 24 inside limits; moderate 5 of 11 (lateral offset) | six-DOF rc6 (16.0.2) |
| Go-around | no logic | decision height 25 m or more | six-DOF G.2 (rc2c, not re-flown) |
| Main gear | forward fold, ER-200 + 90 mm oleo | wing-root gear d3: custom skew-axis retract, wheel stowed flat aft at x 2.085 m, 150 kt gear-down limit; wheel-well coupon test is a gate | gear_f, REPORT_GEAR_D3.md |
| CG | one CG | full tank 1.40 m, landing 1.573 m, 0.03 to 0.05 m aft of the neutral point (1.544 to 1.556 m): SAS flight-critical, BT-03 bandwidth is a gate | six-DOF rc6, CG_TRAVEL.md, REV_G2_RC7.md |

**Test-site requirements added by rc7.** (1) A paved strip of at least about 2,900 ft usable length with a clear overrun for the chute-failed landing at the 156 kt P99 touchdown (the 4,000 ft general requirement of 24A.7 covers it; the number matters for any shorter site and the choice of landing direction); (2) a go-around decision height of 25 m (82 ft) on every approach, flown from a gate that is stabilised by then, with a callout from the safety pilot; (3) landing only in light turbulence and wind of at most 10 m/s (19 kt), which is looser than the 8 kt steady-wind limit that this plan sets for the first flight G4 (24A.6), so the first flights keep the stricter limit; (4) the gear-down limit speed of 150 kt and the retraction window (retraction complete at 170 to 185 kt at 35 % throttle, six-DOF) enter the cards for G4; (5) the stuck-open nozzle case (dry thrust x0.44 to 0.73) means no full-weight go-around: land from the first approach below 25 m only if the nozzle is confirmed closed; (6) the 0.45 kg fuel reserve must remain at touchdown (8 to 10 of 24 landings pass without it), so the fuel quantity is checked at the gate and a low-fuel landing is a no-go for the minimal-flare approach.

## 24A.0a Rev G.2 rc2c insert (history, superseded by 24A.0)

| Item | Rev F.2 ladder (history) | Rev G.2 rc2c | Source |
|---|---|---|---|
| Airframe | P1000, 27.5 kg bill | P550 + 127 mm afterburner; the rc2c bill is history, the rc7 bill is in 24A.0 | REV_G2_RC2.md |
| Dash point | Mach 1.1, 3 to 5 km | Mach 1.05, 8 km; 20 s burn lit at Mach 0.9; 6 % rating, 8 % for about 10 s | REV_G2F_PREP.md 11:40Z |
| Predicted T/D at the dash | 1.09 to 1.19 (F.1 model) | median {{g2c.td.a.h8.mid}} (6 %) and {{g2c.td.b.h8.mid}} (R-lite), chain drag {{g2c.D8}} at 8 km | revG2/out/rc2.json |
| Liftoff | 119 kt P50 (F.2) | 119 / 127 kt (P50 / P90), roll 318 / 359 ft, G.2 six-DOF | sixdof_g report |
| Touchdown | approach 125 kt (F.2) | gear design 135 kt; six-DOF 140 kt P50 (12 deg limiter), 120 kt P50 with a 14 deg limiter at 62 m/s approach | gear_f, six-DOF |
| Roll-out with chute | 564 to 614 ft (F.1) | 694 to 745 ft | REV_G2_RC2.md |
| Strip with a failed chute | 1,916 ft (F.2) | **about 2,100 ft** | REV_G2_RC2.md |
| Go-around | no logic | decision height 25 m or more | six-DOF G.2 |
| Main gear | forward fold, ER-200 + 90 mm oleo | aft-fold, over-centre spring assist, free-fall extension to a 150 kt gear-down limit | gear_f, REV_G2F_PREP.md 11:55Z |

**Test-site requirements added at rc2c (history; see the rc7 list above).** (1) A paved strip of at least about 2,100 ft usable length with a clear overrun for the chute-failed landing (the 4,000 ft general requirement of 24A.7 covers it; the number matters for any shorter site and for the choice of landing direction); (2) a go-around decision height of 25 m (82 ft) on every approach, flown from a gate that is stabilised by then, with a callout from the safety pilot; (3) the gear-down limit speed of 150 kt and the retraction window (retraction complete at 170 to 185 kt at 35 % throttle, six-DOF) enter the cards for G4; (4) the stuck-open nozzle case (dry thrust x0.44 to 0.73) means no full-weight go-around: land from the first approach below 25 m only if the nozzle is confirmed closed.

::fig pf:flighttest_f/figs/fig24_2_envelope.png | Planned expansion points against Mach and altitude with dynamic-pressure lines (Rev F.2 figure; the G.2 dash point is Mach 1.05 at 8 km, q about 27 kPa, under the 28 kPa cap). | flighttest_f/figs (Rev F.2, history)

## 24A.1 Strategy and theory of the ladder

A test programme for a first-of-a-kind vehicle follows a build-up principle: each step expands the envelope by a small increment, and the next step is allowed only if the data from the last step agree with the prediction within a stated band ("predict, test, compare, update"). The increments are chosen so that the extra risk at each step is small compared with the information gained. Three ideas make that quantitative:

1. **Distance to the unknown.** Consider the margin between the tested point and the predicted failure boundary (flutter, thrust deficit, stability loss). The step size is a fraction of that margin; where the margin is thin (transonic drag rise, M1.1 thrust) the step shrinks. The sensitivity results (section 12) say T/D at M1.1 is the thinnest margin, so the rig and the dash build-up are designed around it.
2. **Cheap tests first.** Order tests by cost of failure and by information per dollar: bench, then rig, then ground, then low flight, then high flight. A failure on a bench costs a servo; one in flight costs an aircraft (the Monte-Carlo in 24A.13 counts the aircraft).
3. **Gate on data, not on schedule.** The team signs each gate on a written criterion. A passed gate can be revoked if a later test contradicts the model.

The ladder (FIG 24.1) has eleven gates, G0 to G10.

::fig base:flighttest_f/figs/fig24_1_ladder.png | FIG 24.1 Integrated test ladder with gates G0 to G10 | flighttest_f/figs.py

## 24A.2 Ladder summary and gates

| Gate | Test | Objective | Accept (go) | Abort or no-go | Source procedure |
|---|---|---|---|---|---|
| G0 | Component and avionics bench | prove every COTS part and avionics function | BT-01 to BT-10 pass | any fail: replace or redesign the part | avionics BENCH_TESTS (PR #78) |
| G1 | Thrust rig (A0-A5, then B1-B7), GVT | measure thrust, EGT and fuel flow; measure modes | T/D margin still >= 1.00 at M1.1 with measured thrust; EGT within 695 C probe cap; fin f1 >= 67 Hz | T/D < 1.0 at M1.1 with measured thrust loss > 7.9 %, or EGT > cap | propulsion/rig (PR #82), GVT_PLAN |
| G1a | **Rev G gate A: throttled-inlet afterburner bench (T24 build, T25 test)** | measure burner efficiency, pressure loss, wet/dry thrust, liner temperature, light-off and duty | burner efficiency >= 0.72 (go); light-off 20 of 20; wet/dry >= 1.12 at the bench state (model 1.21); liner < 1,250 K | efficiency 0.64 to 0.72: amber, redesign loop; below 0.64: stop | DERISK report (customengine/p550), section 20.2a |
| G1b | **Rev G gate B: stepped rating test on the sacrificial P550 (T26 controller, T27 test)** | verify +6 % rotor speed thrust and burst-margin proxy | +6 % with no new vibration line, EGT within limit, rpm overshoot < 1 %, borescope clean after dwells 1, 5 and 20 | casing vibration rises > 10 % or a new line appears, EGT > limit + 10 K; fall back to a 4 % rating if the wheel is aluminium | DERISK report, section 20.2a |
| G2 | Gear drop, retract cycling, brakes, chute proof and tow | prove gear and chute hardware | T1 to T7 pass | stroke > 85 mm or load > 450 N at limit drop; CdA < 0.40 m² | gear_f/TEST_PROCEDURES.md |
| G3 | Airframe ground: assembly holds, static engine run in airframe, taxi 20 kt to 100 kt | integrated systems at rest and on the ground | H1-H8 closed; steering and brakes verified; chute T4 steps pass | yaw > 5 deg on chute test; brakes fade | 23A, gear T4, T7 |
| G4 | First flight | take off, gear up, low-speed handling, landing | liftoff within runway; normal landing | see cards; abort rules in 24A.5 | card C-5 |
| G5 | Handling and SAS gain tuning | SAS gains, trim, gear and chute use in flight | gains stable at three speeds; no limit cycles | any divergence in a gain step | card C-6 |
| G6 | Subsonic envelope M0.5 to M0.8 | drag, trim, stability and loads | measured drag within 15 % of CFD; SM per sim | flutter signal, trim out of range | card C-7 |
| G7 | Transonic M0.85 to M0.95 | transonic drag rise, trim change | no buffet at > 0.4 g; trim travel within canard limit | pitch-up, buffet, rate-limit saturation | card C-8 |
| G8 | Supersonic M1.02 at 5 km (16.4 kft) | first supersonic point | T/D >= 1.0 measured via acceleration; EGT in limit | T/D < 0.95, EGT > cap | card C-9 |
| G9 | Dash M1.1 build-up, 3 to 5 km | verify dash thrust, drag and stability | reaches M1.1 for 5 s; margins as predicted | flutter, EGT, fuel below reserve | card C-10 |
| G10 | Boom attempt | one qualifying flight per the contest rules | meets rule definitions with the data package | not met | card C-11; rules held by Benny |

### 24A.2.1 Gate rules
- A gate is "GO" only when every accept criterion is met and all open non-conformance reports for that stage are closed.
- "NO-GO" lists the reason, who owns the fix, and the test to be repeated; it returns the programme to the named earlier gate, if safety or model is affected.
- A test crew of three attends every gate review: pilot, test lead (inspector), range safety. One person may hold two roles for ground tests but not for flights.

## 24A.3 Component and bench tests (G0)

**Objective.** Prove every servo, packet, link and sensor before it is installed.

| Test | Setup | Procedure (summary) | Data | Accept | Abort |
|---|---|---|---|---|---|
| BT-01 backlash | clamp servo, dial indicator at r = 100 mm | cycle +/-0.5 N m, 5 cycles, 3 temps | width of dead band | <= 0.5 deg at surface (goal 0.3) | fail: DA 26 |
| BT-02 stiffness | same | slope outside dead band | N m/rad | >= 35 N m/rad per elevon panel; canard >= 100 goal | below: stiffen linkage |
| BT-03 bandwidth | chirp 0.5-30 Hz | gain and phase | -3 dB frequency | >= 60 rad/s, phase lag < 45 deg at 10 Hz | below: change servo |
| BT-04 rate | 3 deg step at 50 % load | 10-90 % time | slew rate | >= 150 deg/s | |
| BT-05 current and thermal | 20, 50, 100 % torque, 10 min each | log | current, case T | idle <= 0.45 A at 12 V; case <= 70 C | |
| BT-06 pack energy | discharge at 43 W avg with 120 W peaks | cut-off at 3.4 V/cell | Wh, sag | >= 33 Wh; sag < 1.2 V at 12 A | |
| BT-07 failover | pull pack A then B under load | scope bus | bus voltage | >= 9.5 V, no reset | |
| BT-08 GNSS and latency | static lock; logic analyzer | IMU to PWM edge | ms | <= 8 ms | |
| BT-09 FPV | O4 Pro running in closed fairing, 25 C and 50 C | 30 min | current, case T | <= 0.9 A; <= 40 C at 25 C ambient | add heat spreader |
| BT-10 range and latency | LED and photodiode loop; ground walk to 2 km, then air tests | glass-to-glass; C/N0 | latency, link margin | <= 40 ms; margin >= 10 dB at 11 km slant; C/N0 drop <= 3 dB-Hz | |

Full procedures are in the avionics report (PR #78, avionics_f/BENCH_TESTS.md); this table gives the gate view. An extra bench test is added here:

**BT-11 Flight-controller loop-in-the-bench (HIL).** Run the six-DOF simulation (PR #80) against the real flight computer through a serial link, fly the take-off, climb, dash and landing, and check that the hardware controller and the simulation controller produce the same surface commands to within 1 deg. Record any loss of frames. Accept: no dropped frames in 30 min and outputs match within 1 deg. Abort: mismatch, fix the code or the gain table.

## 24A.4 Thrust stand, GVT, gear and chute (G1, G2)

### 24A.4.1 Thrust stand (PR #82)
The stand uses two Loadstar RAS1-500S cells (162 Hz, 0.16 % uncertainty, 1.8 N). Phase A runs sea-level thrust and fuel flow; Phase B uses a plenum to simulate flight conditions B1 to B7 (M0.9 at 13,123 ft to M1.2 at 9,843 ft). The procedure is in the rig report: A0 receiving inspection, A1 calibration and tare, A2 start, idle and throttle ramp, A3 transients, A4 repeatability and EGT offset, A5 fuel feed and attitude.

**Decision thresholds (PR #82).** At M1.1 and 13,100 ft, T/D reaches 1.00 at 7.9 % below deck net thrust or at a 695 C probe EGT cap, with 1.4 N per K of EGT cap. Go: measured net thrust and EGT leave a T/D margin >= 1.00 at each B point (B4 and B5 are the dash points). No-go: measured thrust loss above 7.9 % or an EGT above the cap; then either remove mass, enable the afterburner option (+2.7 kg, T/D 1.41 per PR #82) or limit the dash altitude.

Thrust-uncertainty Monte-Carlo from the propulsion thread gives a median T/D of 0.97 and P(T/D >= 1) = 37 % at M1.1 and 4 km before the rig; the rig result replaces this prior (see section 12). The campaign Monte-Carlo in 24A.13 shows what a thrust shortfall costs.

### 24A.4.1a Rev G gates A and B and the dash prior
Rev G.0 replaces the dry-engine prior above (median T/D 0.97, 37 % at M1.1 and 4 km, F.2 P1000) by two measurements taken before any airframe is built: the burner efficiency of the custom M6 reheat module (gate A) and the realised rating of the P550 (gate B). The procedure, instrumentation, pass criteria and fallbacks are in section 20.2a. The Rev G.2 rc2c dash is Mach 1.05 at 8 km, where the package gives P(T/D >= 1) of {{gd.bill.none}} / {{gd.bill.mid}} / {{gd.bill.full}} at 8 km with the 6 % rating (none / mid / full Reynolds-index loss; R-lite {{g2c.dash.b.h8.none}} / {{g2c.dash.b.h8.mid}} / {{g2c.dash.b.h8.full}}) and a booked joint with the 25 kg rule of {{gj.bill.mid}} (mid, policy growth; audited {{g2c.joint.a.h8.mid.aud}}). The cost plan (section 19, current cost-model events) books gate A failures as efficiency below 0.72 {{j:cost:cost/out/results.json#events.g_eff.p|pct|0}}, flame holding {{j:cost:cost/out/results.json#events.g_flame.p|pct|0}} and liner wall {{j:cost:cost/out/results.json#events.g_wall.p|pct|0}} (each stops the programme), and gate B at a 4 % rating {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}} and no rating {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}}, all ASSUMED. The static-thrust gate numbers of G1 (7.9 % shortfall, 695 C cap, M1.1 at 4 km) are Rev E drag values and must be recomputed for the dash point.

### 24A.4.2 Ground vibration test (G1)
The GVT plan (aeroelastics/GVT_PLAN.md) applies unchanged; Rev F.2 differences: new canard (0.068 m²), tip fins variant b. Weights: dry and at two fuel states using water ballast. Accept per its table: fin f1 >= 67 Hz installed; canard pitch mode >= 78 Hz at hinge 50 N m/rad; fuselage f1 >= 60 Hz; flutter speed margin 1.15 x V_D after measurement. Abort and stiffen if fin f1 is between 63 and 67 Hz.

### 24A.4.3 Gear and chute (G2)
Use T1 to T8 from the gear thread: T1 chute proof (1.7 kN, 30 s), T2 canister cycles (50 cycles at 3.5 and 7.4 V, 0 and 60 C), T3 tow test (25, 40, 55 mph; CdA >= 0.40 m²; opening shock <= 1.7; inflation < 1.5 s), T4 aircraft deployment (60, 80, 100 kt), T5 single-leg drop (0.115, 0.231, 0.474 m; peak <= 450 N, stroke <= 85 mm), T6 retract cycling (200 cycles plus 20 under airload), T7 brake and taxi (25 kJ; rotor < 850 K), T8 landing sequence. Rev F.2 changes (history): ER-200 retracts with 90 mm oleos and a 0.4 m² chute that is kept; the T5 drop mass uses the F.2 landing mass (check against 22.9 kg) and the main-leg position 1.72 m. <b>Rev G.2 rc2c changes:</b> the drop mass is the 20 kg landing mass with the 135 kt design (energy and roll-out in 13.4), the legs are the aft-fold mix (ER-200 mains, ER-150 nose) with test T9 for any all-ER-150 set (static 589 N per leg, 12.5 kg drop from 0.28 m, 50 cycles under 1.25 x airload, bench retract and extend under a 3,220 Pa wind load), the riser is 1,000 lb, and the chute CdA used for the roll-out is 0.31 m² against the 0.40 m² of the T3 acceptance (to be reconciled). Retract cycling T6 adds an air-load case: extension of the aft-fold mains must work to 150 kt, and after a dead-stick event.

**Abort criteria for the gear series:** any retract failure in the cycle test, any stroke bottoming at limit drop, rotor above 850 K, chute canopy damage on T4, or yaw above 5 deg.

## 24A.5 Taxi and first flight (G3, G4)

### 24A.5.1 Ground and taxi (G3)
1. **Static engine run in the airframe (H8).** Chocks, tie-down to a ground anchor with a load cell, exclusion cone 25 ft behind and ahead. Run idle, 50 %, 90 %, full for 10 s each. Compare thrust with the stand (accept within 5 %). Check hot-section temperatures and hatch distortion. Abort: EGT over cap, fire, vibration alarm.
2. **Taxi series.** Taxi at 10 kt, 20 kt (brake and steer), then 40 kt, then 60 kt with chute deployed at 60 kt (T4), then 80 kt then 100 kt. The taxi series also verifies the nose-gear steering authority, canard pitch response with the aircraft on the ground (nose rotation at 60 kt) and the live data link.
3. **Fast taxi with nose lift.** Hold the nose wheel off the ground at 100 kt for 3 s; accept: pitch response within 20 % of sim. Abort: porpoising or pitch divergence.

### 24A.5.2 First flight (G4)
- **Objective.** Get airborne, fly the pattern with gear down at a speed of about 125 kt approach (F.2 design, history; sixdof gave 138 kt with a 20 deg low-q canard limit and 125 kt with the larger canard). On Rev G.2 rc7 the landing is the 140 kt minimal-flare concept with the chute out at touchdown (six-DOF rc6: touchdown 131 / 140 / 156 kt at P1 / P50 / P99); first-flight landings are flown at light fuel (lower landing mass) but with the 0.45 kg reserve on board, a go-around decision height of 25 m and the failed-chute strip of about 2,900 ft available, retract gear, cycle gear and land. The approach speed of card C-5 is the rc7 value (72 m/s, 140 kt), not the 125 kt of the F.2 text below.
- **Weather.** Wind <= 8 kt steady, crosswind <= 5 kt, no gusts above 5 kt, light or no turbulence (24A.6).
- **Mass and fuel.** Fuel for 6 min at lowest tank weight (about 3 kg) so mass stays lower and the airframe lighter; landing mass about 22.9 kg or lower. Higher mass raises speeds.
- **Procedure (card C-5).** Brief; walk-around; start; check; taxi; take-off roll with full-up canard authority check; rotate at the speed from the sim for the weight; lift off; climb at 40 deg of climb angle at most; gear up at a safe altitude and speed; level; trim; one gentle bank; gear down; pattern; approach at the speed of the current design (F.2 history: 125 kt; rc7: 140 kt with minimal flare); touchdown; chute; brake. Time in the air is 4 to 6 minutes.
- **Data.** Logger at 200 Hz, telemetry downlink, FPV recording, ground video.
- **Accept.** Normal take-off and landing within the runway; no control saturation; engine within limits; gear works both ways.
- **Abort criteria (any).** Take-off roll > 80 % of the runway available without liftoff; EGT over limit; engine flameout; asymmetrical drag; link loss for > 2 s; any caution from the checklist.

## 24A.6 Weather and operating limits

::fig base:flighttest_f/figs/fig24_3_wind.png | FIG 24.3 Landing MC shows that moderate turbulence cuts landings inside limits from 88-100 % to 40 % | sixdof/HANDOFF.md

The six-DOF landing Monte-Carlo (F.1, N = 48, wind 0 to 10 m/s, 15 to 40 % fuel) gives 88 % of landings inside the sink and offset limits with no turbulence, 100 % with light and **40 % with moderate**; moderate turbulence together with a 20 kt wind lands at about 7 m/s sink. The proposed limits follow:

| Condition | Limit | Reason |
|---|---|---|
| Steady wind at ground | <= 8 kt for G4; <= 12 kt later | six-DOF landing sink and offset |
| Crosswind component | <= 5 kt for G4; <= 8 kt later | gear and nose steering |
| Gust spread | <= 5 kt | autopilot has no wind-drift correction beyond a track fix |
| Turbulence | none or light only | moderate lands 40 % inside limits (F.1); rc6 six-DOF 5 of 11 in moderate turbulence, 22 of 24 in light |
| Temperature | 40 F to 95 F | engine, brake, battery limits (pack data) |
| Visibility | >= 5 mi and clear sky for the pilot | visual line of sight and FPV |
| Density altitude | below 5,000 ft at the field | take-off roll and liftoff speed |
| Cloud ceiling | none below 20,000 ft AGL for supersonic | no instrument conditions |
| Surface | dry paved, at least 4,000 ft usable | no-chute roll P90 about 2,590 ft with brakes (F.1); chute P90 464 ft |

These limits are first-pass; the F.2 landing MC with the new canard must replace them before G4.

## 24A.7 Range and airspace needs (general terms)

- A paved runway at least 4,000 ft long and 100 ft wide with a clear overrun; a site where a turn-around at the end of the runway and an approach path that is free of people and buildings are available.
- Airspace that allows a unmanned aircraft with a safety-pilot-in-command at the speeds and altitudes of each gate. Supersonic points (M1.02 and M1.1 at 9,800 to 16,400 ft AGL) need airspace in which supersonic flight and the sonic boom are permitted; the earlier Rev E flight-test workstream found no known authorisation path at those altitudes (flighttest/HANDOFF.md). This is a programme risk (R17), flagged for Benny; no outside party is contacted by this plan.
- A ground station with FPV and telemetry, a safety line for spectators, a fire extinguisher (CO2 and dry powder), a medical kit and a way to call for help; crew of three plus at least one extra person as spotter for the supersonic phase.
- Test area for the engine: a paved pad 100 ft from buildings.
- A written pre-flight brief and a go/no-go checklist for each flight (card C-0).

## 24A.8 Envelope expansion (G5 to G10)

::fig base:flighttest_f/figs/fig24_2_envelope.png | FIG 24.2 Planned expansion points 1 to 10 against Mach and altitude with q lines | ISA | flighttest_f/figs.py

**Rule.** Each step moves one variable at a time (speed, altitude or g) and holds the others. Before each step the test lead compares the prediction with the last step's data and fills the "predict, test, compare" sheet. Accept a step only if the data fall within the band.

| Step | Mach | Alt (kft) | Purpose | Predict | Band to accept | Next if fail |
|---|---|---|---|---|---|---|
| 1 | 0.50 | 3 | trim, SAS | trim within 3 deg canard | +/-1.5 deg | retune gains |
| 2 | 0.65 | 5 | SAS, loads | flutter-free, damping 0.14-0.2 DR | no growth | add lag |
| 3 | 0.80 | 10 | first high-speed check | drag from CFD | +/-15 % | CFD update |
| 4 | 0.85 | 12 | drag rise | Cm trim | +/-1 deg | |
| 5 | 0.90 | 14 | buffet, flutter | no flutter, pitching moment | accel < 0.4 g | |
| 6 | 0.95 | 14 | transonic | pitch trim | within canard limit | stop |
| 7 | 1.02 | 16.4 | first supersonic | T/D >= 1.0, trim | measured T/D >= 0.95 | go back to rig |
| 8 | 1.10 | 13.1 | dash | T/D 1.09 (3 km), 1.14 (4 km), 1.19 (5 km) | +/-8 % | |
| 9 | 1.10 | 16.4 | dash at higher T/D | T/D 1.19 | | |
| 10 | 1.10 | 9.8 | dash at 3 km | T/D 1.09; marginal | only after 8 and 9 | |

T/D values at M1.1 are model values for Rev F.1 (section 12, history); they are marginal and depend on the rig result. Boom-attempt altitude is therefore chosen from the measured dash data, not before.

**Rev G.2 build-up toward the dash (written at rc2c, dash point unchanged at rc7).** The last steps change to the Mach 1.05, 8 km point: after the M1.02 step, the next steps are Mach 1.05 at 5 km (low q, T/D measured by acceleration), then Mach 1.05 at 8 km with the afterburner lit at Mach 0.9 (light-off at 8 km works with flame-hold 0.83 to 0.87, marginal at 9 to 10 km; spark ignition and about 50 % fuel at light-off, REV_G2F_PREP.md 11:40Z), 20 s burn limit, 6 % rating from light-off and 8 % for about 10 s, peak q below 28 kPa (six-DOF peak 27.9 kPa at k 1.22, rc2c). Predict at rc7: booked drag {{rc5.drag8}} at Mach 1.05, 8 km (CFD basis; the rc2c chain drag of {{g2c.D8}} and T/D median {{g2c.td.a.h8.mid}} are history), time above Mach 1.02 of at least 5 s in 59 of 60 six-DOF runs (rc6 Monte Carlo; the rc2c 9.5 to 10 s at k 1.10 to 1.22 is history); accept band +/-8 % on drag and T/D; next if fail: repeat at 5 km with measured drag. The gear-up CG is 1.408 m at full tank and the dash CG about 1.43 to 1.55 m (CG_TRAVEL.md and the rc6 curve), so the SAS gain check at the dash is repeated at the measured CG. These are proposals, not a Rev G.2 flight-test result.

**Step increments.** Mach steps are 0.05 to 0.10 and never more than 0.05 for the last step before an unmodelled region (M0.95 to M1.02); altitude moves in 2,000 ft steps. Each flight explores at most two steps. A buffet, pitch-up or rate-limit saturation stops the progression and repeats the previous step.

**Flutter clearance.** At each Mach step above 0.7 a swept-sine or a gust excitation of the canard and fin is applied by the SAS test input (1 deg, 5 to 60 Hz) and the response damping is read from the accelerometers on the fin and the canard. Accept damping ratio >= 0.03 and no growth of amplitude. This follows the flight-flutter-clearance practice described in the aeroelastic section.

## 24A.9 Flight cards

Every flight has a card with: brief, configuration, weights, fuel, weather check, go/no-go, test points in order, abort criteria, and post-flight tasks. Skeleton:

**Card C-0 Pre-flight (all flights).** (1) Weather and wind within 24A.6; (2) walk-around with checklist; (3) weigh fuel; (4) gear and chute check; (5) battery voltage per pack >= 12.3 V; (6) comm and failsafe check (range check at 50 % power, 100 ft); (7) crew call: pilot, spotter, range safety; (8) start engine; (9) go/no-go roll call.

| Card | Flight | Configuration | Points (in order) | Data | Abort criteria |
|---|---|---|---|---|---|
| C-5 | first flight (G4) | gear down at take-off, fuel about 3 kg | take-off, gear up, 1 bank, gear down, land | all logs, FPV | EGT limit, flameout, link loss > 2 s, roll > 80 % |
| C-6 | handling and SAS (G5) | full mission fuel not yet | trim; step inputs; gain steps +/-25 %; gear cycle; chute use at touchdown | step responses | divergence, limit cycle |
| C-7 | subsonic to M0.8 (G6) | fuel 4 kg | steps 1-3 | speed, g, drag | flutter, trim out of range |
| C-8 | transonic (G7) | fuel 4.5 kg | steps 4-6 | | pitch-up, buffet |
| C-9 | M1.02 (G8) | fuel 5.0 kg | step 7 | T/D from acceleration | T/D < 0.95, EGT cap |
| C-10 | dash build-up (G9) | fuel 5.2 kg | steps 8-10 | | flutter, EGT, fuel below reserve |
| C-11 | Boom attempt (G10) | full | one dash at the best altitude | full data pack | |

### 24A.9.1 Fuel plan
Six-DOF PR #80 found that the mission needs 5.4 to 5.9 kg of fuel against a 4.5 kg tank in F.1; F.2 carries 5.2 kg. Carry at every flight: fuel needed for the planned profile plus a **return-to-field reserve of at least 1 kg** (about 3 min of idle and approach). If the reserve is below the plan at any point the test point is skipped and the aircraft returns. No flight with less than the plan.

## 24A.10 Failures and emergency procedures

The six-DOF failure cases (pitch gyro loss, frozen alpha vane at approach, flameout at approach or dash start, roll gyro loss at dash, elevon hard-over at dash) all depart because no fault detection is modelled. **Therefore each failure below is handled by procedure and by reducing exposure,** not by assuming recovery. The sim result is a reason to put a fault-detection monitor on the list of improvements (section 8).

| Event | Immediate action | Follow-up |
|---|---|---|
| Engine flameout | pilot: throttle idle, relight if inside the envelope, else glide to the nearest field; gear down by 800 ft AGL | do not attempt a dash restart; investigate |
| EGT above trip | reduce throttle by 10 %; if > cap for 2 s, idle; return | log; rig test |
| Link loss | failsafe: throttle to idle, hold heading, gear down after 10 s, circle in the field area | recover; check link margin |
| FPV or telemetry lost only | continue on visual and RC; land | |
| Gear fails to extend | recycle once; if still up, belly landing on grass or the runway edge at lowest weight, with chute | (rule wording on belly landing unverified) |
| Chute fails to deploy | brakes only; use full runway; do not retry | |
| Fire in the bay | shut engine, fuel off, land; extinguish from outside, 25 ft | |
| Loss of control surface (stuck) | center other controls; reduce speed; land if control at least 70 % | |
| SAS gain divergence | switch to manual/damper mode; reduce speed | gain retune |
| Battery low | land at once; shed non-essential loads (FPV) | |
| Flutter indication | idle and slow below the step speed; land | |
| Ground fire or hot start | engine shut-off, extinguish with CO2 from the side | |

**Crew emergency rules:** (a) no one stands in front of the inlet or behind the nozzle; (b) the range-safety person can call "abort" and any crew member can too; (c) an abort call is obeyed without discussion; (d) the pilot calls aloud all caution lights.

## 24A.11 Data plan and instrumentation

| Quantity | Sensor | Rate | Use |
|---|---|---|---|
| attitude, rates, accelerations | flight-computer IMU | 400 Hz | stability, SAS |
| airspeed, Mach, alpha, beta | pitot and vanes on air-data boom | 100 Hz | drag, trim, stability derivatives |
| position and ground speed | GNSS pair | 10 Hz | performance, range |
| engine: RPM, EGT, fuel flow, thrust setting | ECU | 20 Hz | thrust model |
| control deflections | servo feedback | 200 Hz | control effectiveness |
| accelerometers on fin, canard, wing tips | 6 channels, 5 kHz, 3 g | 1 kHz | flutter clearance |
| strain on fin root and wing root | 4 channels | 500 Hz | loads |
| gear and chute | load pin, position switches | 100 Hz | landing loads |
| battery voltage and current | shunt | 10 Hz | power |
| video | O4 forward, one tail camera, ground cameras | 30 fps | review |
| weather | ground station | 1 Hz | records |

**Dual logging.** Onboard SD and telemetry downlink; the downlink is never the only copy.

**How data update the models.** After each flight: (1) extract the points flown; (2) compare thrust, drag and trim with the predicted values (CFD, section 5; propulsion, section 6); (3) estimate derivatives from the doublet responses (system identification with output-error); (4) update the six-DOF vehicle database and rerun the SAS design if the poles moved by more than 10 %; (5) revise the next step bands and the Monte-Carlo inputs.

## 24A.12 Risk register

::fig base:flighttest_f/figs/fig24_5_risk.png | FIG 24.5 Risk matrix, risk IDs from the register below | team judgement

| ID | Risk | L | C | L x C | Gate | Mitigation |
|---|---|---:|---:|---:|---|---|
| R01 | Engine thrust below deck (T/D < 1 at M1.1) | 4 | 3 | 12 | G1 | Thrust rig A0-A5 and B-series before any flight; accept limits 7.9 % net thrust / 695 C EGT cap (PR #82). |
| R02 | Engine EGT above datasheet 750 C at dash power | 3 | 4 | 12 | G1 | EGT trip at 740 C on the ECU; rig run to dash-equivalent; abort dash on trip. |
| R03 | Engine flameout in flight (no FDI; six-DOF departs) | 2 | 5 | 10 | G4 | Dead-stick procedure, fly with overhead field, fuel computed with reserve; no dash below 2,500 ft AGL margin to field. |
| R04 | Hot start / fire at ground start | 2 | 4 | 8 | G1 | Start crew with CO2, 25 ft exclusion, rig start procedure A2 repeated before airframe start. |
| R05 | Gear fails to extend or lock | 2 | 4 | 8 | G2 | 200-cycle retract test (T6); manual blow-down not available: plan belly-landing on grass at lowest weight. |
| R06 | Brake fade or overheat on landing | 3 | 3 | 9 | G2 | T7 25 kJ stop test; chute used every landing; rotor temp <850 K. |
| R07 | Drag chute fails to deploy or burns through | 3 | 3 | 9 | G2 | T1-T4; riser heat check (aramid section near the exhaust); backup: brakes plus a strip of about 2,900 ft (rc7, chute failed at 156 kt P99; about 2,200 ft at 140 kt; rc2c history 2,100 ft at 135 kt; F.2 history: 2,590 ft P90 no-chute roll). |
| R08 | Liftoff speed too high or pitch authority limit | 3 | 4 | 12 | G3 | Taxi to 80 kt then 100 kt hops; abort-by-speed decision card; canard travel check; runway at least 4,000 ft. |
| R09 | Landing outside limits in wind or turbulence | 3 | 4 | 12 | G5 | Wind and turbulence limits (section 24.6); 29 % no-turbulence MC bound; diversions. |
| R10 | Flutter or structural resonance during dash | 2 | 5 | 10 | G1 | GVT; flutter margin 1.15 x V_D; step buildup with telemetry accelerometers; abort on divergent signal. |
| R11 | Canard hinge backlash or servo failure (HV70 vs DA26) | 3 | 4 | 12 | G0 | BT-01 to BT-05 before install; fallback DA 26 (+0.478 kg). |
| R12 | SAS gain error causes pitch or Dutch-roll departure | 3 | 5 | 15 | G5 | Gain schedule sweep in sim; tethered ground checks; gain-adjust at altitude with return switch; pilot override. |
| R13 | Fuel quantity short of mission (F.2 history: 5.2 kg tank vs 5.4-5.9 kg need; rc2c history: need of 4.2 to 4.4 kg burned plus 0.15 and 0.30 kg; rc7 load {{g2c.tank}} against a burn of P90 4.31 kg in light air and P99 5.15 kg in all air, 0.45 kg reserve) | 4 | 3 | 12 | G4 | Weigh fuel, fly with 1 kg reserve at every landing; accept only if flameout margin; tank bump (shell 5 mm). |
| R14 | C-band/FPV link loss | 3 | 3 | 9 | G0 | BT-10; ELRS 900 backup; failsafe = idle, hold last heading, gear down on timeout. |
| R15 | GNSS jamming by video TX | 2 | 3 | 6 | G0 | BT-10 C/N0 test; antenna separation. |
| R16 | Weight above 25 kg rule at flight tests | 3 | 2 | 6 | G3 | Rev G.2 rc7 bill {{rc5.bill_c01}} incl. C01 (F.2 history: 27.52 kg); P(MTOW <= 25 kg) {{g2c.pol.p_le25}} policy / {{g2c.aud.p_le25}} audited; the engine group is weighed on receipt (+0.305 kg if it is the GL version, about -10 points). Weigh-as-built log (L re-scored from 5 to 3, judgement, ASSUMED). |
| R17 | Airspace or site approval delay | 4 | 3 | 12 | G3 | Programme-level; general-terms range need only (section 24.7); no outside contact in this plan. |
| R18 | Sonic-boom or noise complaint | 2 | 3 | 6 | G8 | Fly M>1 only away from structures; altitude 4-5 km; see Rev E boom estimate. |
| R19 | Crew injury from jet blast, inlet ingestion, shrapnel | 2 | 5 | 10 | G1 | Exclusion zones, inlet screen, no one in front, ear and eye protection. |
| R20 | Parachute or hardpoint damages tail on deploy | 2 | 3 | 6 | G2 | T4 stepped speed; inspection after each run. |
| R21 | Rebuild time after a loss exceeds plan | 3 | 3 | 9 | all | Spare structural kits and jig kept; section 23 holds repeat-build hours; campaign MC shows effect. |
| R22 | Data loss (no logger redundancy) | 2 | 3 | 6 | G4 | Dual logger plus telemetry; check data before next flight. |

| R23 | Chute-failed landing overruns a short strip | 2 | 4 | 8 | G2 | Strip of about 2,900 ft or longer (rc7); chute pack checks T1 to T4; chute deployment tested to 160 kt; brake energy 9.3 to 10.3 kJ at 135 to 156 kt with the chute, 36.9 kJ at 156 kt without it (gear_sink27_G2.json; the rc2c 12.5 kJ at 154 kt is history). |
| R24 | Aft-fold main gear does not extend (air load, dead-stick) | 2 | 5 | 10 | G2 | T6 with wind load, spring assist and free-fall; 150 kt gear-down limit; failure stuck-up is a belly landing (REV_G2F_PREP.md risk list). |
| R25 | Go-around below 25 m with a stuck-open nozzle | 2 | 5 | 10 | G4 | Decision height of 25 m or more; open-nozzle go-around has minimum altitude P50 5.6 m (worst 1.2 m, six-DOF); reclosable nozzle +0.10 to 0.15 kg is the fallback. |
| R26 | Afterburner hard light at 8 km (Mach 0.9 light-off) | 3 | 3 | 9 | G1a | Gate A bench with spark ignition and 50 % fuel at light-off; flame-hold margin 0.83 to 0.87 at 8 km. |
| R27 | Touchdown faster than the 140 kt concept (P99 156 kt) | 3 | 4 | 12 | G4 | The 50 mm wheel spins at 30,700 rpm at 156 kt (gear_stow_cd_G2.json, spin test to 36,800 rpm planned) while the tyres were spin-tested to 28,300 rpm so far (LEVER_TRACKER.md): finish the spin test, fallback 75 mm wheels (+0.03 kg); chute at touchdown; light turbulence only; the rc2c 135 kt design and the 14 deg limiter route are history. |
| R28 | Wing-root wheel well fails at the root (d3 not proven) | 3 | 5 | 15 | G2 | Three-coupon proof test (four-point bending to 125 N m plus 600 N shear) before any airframe is built; fallback variant c (+0.07 kg). |
| R29 | Landing CG 0.03 to 0.05 m aft of the neutral point and SAS bandwidth short | 3 | 5 | 15 | G1 | Bench test BT-03 bandwidth gate; ground-based SAS check at the landing CG; fuel reserve of 0.45 kg kept (it fixes the landing CG at 1.573 m). |

L is likelihood and C is consequence on 1 to 5 scales; scores of R23 to R27 are new in G.2 and are judgement (ASSUMED); the scores are team judgement (ASSUMED). Risks with a score of 12 or more are reviewed at every gate.

## 24A.13 Monte-Carlo of the test campaign

### Model
Campaign = nine stages S0 to S8 (taxi to Boom attempt). Each flight in a stage can end in (a) success, which counts towards the gate, (b) no-go, so it must be repeated, or (c) loss of the airframe. After a loss the campaign loses the airframe, adds a rebuild time and repeats the earlier stages with a share of the flights (re-test fraction 0.5). Stages S7 and S8 use the dash success probability from analysis/revF2_mc.json at 4 km (92.5 %). The weather gives 0.35 flyable days a week with 1.5 flights a day. The campaign ends successfully when the Boom-attempt stage is completed or fails when the last airframe is lost.

**Per-flight loss and repeat probabilities (ASSUMED):**

| Stage | Flights to clear | P(loss) per flight | P(repeat) per flight |
|---|---:|---:|---:|
| S0 Taxi and brake | 3 | 0.015 | 0.15 |
| S1 First flight | 1 | 0.080 | 0.20 |
| S2 Handling, gear cycle, SAS | 3 | 0.050 | 0.20 |
| S3 Chute and landing data | 2 | 0.060 | 0.20 |
| S4 Subsonic envelope to M0.8 | 3 | 0.040 | 0.15 |
| S5 Transonic M0.85-0.95 | 3 | 0.060 | 0.20 |
| S6 Supersonic M1.02 at 5 km | 2 | 0.080 | 0.25 |
| S7 Dash M1.1 build-up | 2 | 0.100 | 0.30 |
| S8 Boom attempt (M1.1, 4 km) | 1 | 0.100 | 0.00 |

These are judgement values for a first-of-its-kind jet vehicle with no fault detection; they must be revised as soon as data from the first flights exist.

::fig base:flighttest_f/figs/fig24_6_campaign_mc.png | FIG 24.6 Campaign Monte-Carlo: flights, weeks, airframe count | flighttest_f/mc.py

### Results (12,000 campaigns, 2 airframes)
- (Rev F.2 model, history) The Boom-attempt stage is flown in **55 %** of campaigns with 2 airframes; with 1 airframe 26 %; with 3 airframes 74 %; with 4 airframes 85 %.
- Median flights 23 (P80 28). Median flight-phase calendar 57 weeks (P80 73).
- Mean airframes lost 1.21; the chance of no loss at all is 24 %.

**Interpretation.** One spare structural kit and the three-airframe build are the main levers for the chance of finishing. With one airframe, fewer than 30 % of campaigns reach the attempt. Nothing in this model says the dash will succeed; it says that the campaign survives long enough to try.

### Sensitivity
::fig base:flighttest_f/figs/fig24_7_tornado.png | FIG 24.7 Tornado on P(attempt flown) and median weeks | flighttest_f/mc.py

| Variable (low / high) | P(attempt) at low | at high | Median flights low | high | Median weeks low | high |
|---|---:|---:|---:|---:|---:|---:|
| Per-flight loss probability x0.5 / x2 | 83 % | 19 % | 24 | 17 | 57 | 49 |
| Repeat (no-go) probability x0.5 / x2 | 60 % | 47 % | 21 | 27 | 53 | 66 |
| Engine thrust factor on dash P (0.6 / 1.0) | 50 % | 57 % | 24 | 23 | 60 | 57 |
| Flyable days per week (0.2 / 0.6) | 57 % | 57 % | 23 | 23 | 89 | 39 |
| Rebuild time after a loss (20 / 5 wk) | 57 % | 57 % | 23 | 23 | 63 | 55 |
| Airframes built (1 / 3; base 2) | 26 % | 75 % | 16 | 25 | 36 | 69 |
| Re-test fraction on new airframe (1.0 / 0.25) | 45 % | 65 % | 24 | 22 | 59 | 55 |

Reading the tornado: airframe count and per-flight loss probability dominate the probability of finishing; flyable days per week dominate the calendar. The engine thrust factor affects only the dash stages; since the rig (G1) tests it before flight, a thrust shortfall is found at the cost of rig hours, not airframes. Median weeks for a 1-airframe campaign is shorter only because campaigns end early on a loss; it is not a benefit.

### 24A.13a Rev G.0 comparison (cost model, section 19)
The cost workstream runs the same S0 to S8 logic inside its Monte-Carlo (it is not the 12,000-run model above) and adds gates A and B as branches before the airframe build. For Rev G.0, full test and two airframes (G-F), the Boom-attempt stage is flown in {{j:cost:cost/out/results.json#options.G-F.p_success|pct|0}} of campaigns with rate uncertainty ({{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} at modal rates given gate A passed), {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} of campaigns stop at gate A, the mean airframe loss is {{j:cost:cost/out/results.json#options.G-F.losses_mean|x|1}} and the median number of flights is {{j:cost:cost/out/results.json#options.G-F.flights_p50|int|0}}. One, two and three airframes give {{j:cost:cost/out/results.json#airframe_trade.5.p_success|pct|0}}, {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} and {{j:cost:cost/out/results.json#airframe_trade.7.p_success|pct|0}}. The same model run on the F.2 bill gave {{j:cost:cost/out/results.json#f2.options.D-F.p_success|pct|0}} for two airframes. The F.2 numbers in 24A.13 (55 %, 26 %, 74 %) are from the PR #89 model and are kept as comparison; the difference between the two models is that the cost model includes rate uncertainty and, for Rev G.0, the gates. The tornado row "engine thrust factor" no longer applies in Rev G: dash capability is set by the gate branches.

### Limits of the model
Loss probabilities are not independent in reality (a bad gain table can affect all flights); a common-cause term is not modelled. Weather days are independent draws; seasons are ignored. The cost of each loss is in the cost thread (section 19), not here.

## 24A.14 Open items

1. All gate limits are proposals; Benny to review.
2. The six-DOF F.2 rerun (landing MC, takeoff study with canard 0.068 m²) is needed for G4 limits; this section uses F.1 numbers and says so.
3. The rig result (G1) and gates A and B (G1a, G1b) replace the thrust prior; the dash probability in the campaign model must then be rerun. The F.2 ladder points of 24A.8 (Mach 1.02 at 5 km, M1.1 at 3 to 5 km) remain as the table, with the rc2c build-up paragraph below it; the campaign Monte-Carlo (24A.13) was not rerun for Mach 1.05 at 8 km with a 28 kPa dynamic-pressure cap (section 11B); its dash probability is the F.2 prior, whereas the rc7 value is {{rc5.dash.a.mid}} at the CFD drag basis (per attempt incl. fuel {{rc7.attempt.pol}} / {{rc7.attempt.aud}}), and the gate of the wheel-well coupon test (G2) is not in it.
3a. Strip: confirm a test site with about 2,900 ft usable for the failed-chute case at the 156 kt P99 touchdown (rc7 operating limit; the rc2c 2,100 ft is history); the gear thread's 2,800 to 3,000 ft at 154 kt (REV_G2F_PREP.md 11:55Z) agrees with it. Source note: the 2,900 ft appears in REV_G2_RC6.md without a derivation; gear_sink27_G2.json gives about 2,200 ft at 140 kt and 2,900 ft at 156 kt with a failed chute.
3b. Landing limits: light turbulence and wind up to 10 m/s only; moderate turbulence 5 of 11 until the lateral retune. The six-DOF landing set was not re-flown on the rc7 mass.
4. Range and airspace: general terms only; the earlier Rev E workstream found no authorisation path for supersonic flight at those altitudes. This is a programme-level risk for Benny.
5. Fault detection and isolation is not designed; the emergency table is procedural.
6. Sound level and boom estimate: see Rev E flight-test chapter.
