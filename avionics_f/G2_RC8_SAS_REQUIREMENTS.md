---
status: DRAFT REV B (Rev G.2 rc8 PROVISIONAL), supersedes G2_RC7_SAS_REQUIREMENTS.md section 2 items F1 only; all other rc7 items stand
date: 2026-12-23
sources: sixdof_g/REPORT_RC8_SIXDOF.md (PR #132, sections 2, 3, 5), sixdof_g/REPORT_RC6_RC7_SIXDOF.md section 5, customengine/abm/REPORT_ABM_R3.md section C
units: US customary, SI in parentheses
---
# rc8 flight-code requirements: reheat, engine failure, canard jam, landing reflex

Scope: four items from the rc8 six-DOF rerun. Every threshold marked ASSUMED is a starting value for the six-DOF/HIL tuning runs, not a result. Numbers quoted as results come from the cited reports (24 paired draws per point, so intervals are wide: 17/24 is 51-85 %).

## R1 Reheat (afterburner) light-off schedule
Source: six-DOF rc8 sec. 2-4.
- Requirement R1.1: command light-off at **M0.95** (accept M0.90-0.95); never above M0.95. At +85 lbf-equivalent extra drag (+85 N, 19 lbf) hold-and-land was M0.975 9/24, M0.95 18/24, M0.93 17/24, M0.90 17/24. Why: at M0.975 dry margin is only +56 N (12.6 lbf), and above about +50 N extra drag the aircraft stalls at M0.96-0.97 on dry thrust and the tank empties with reheat never lit (12 of 15 failures at +85 N in the rc7 sets).
- R1.2 The rc7 autopilot value (M0.975) is replaced. Flame-hold prior 0.83-0.87 is the M0.90 number from ABM R3 sec. C; M0.95 is better by interpolation (ASSUMED), so keep M0.95 as the default and M0.90 as the fallback if the Gate A rig shows the flame holds better at lower Mach.
- R1.3 Burn limit 20 s per dash (ABM Gate A item; 25 s only after the petal test). Enforce in the engine controller, not only in the FC. Burn counter starts at spark confirm.
- R1.4 Light-off sequence (ABM R3): spark at about 50 % fuel for 1 s, then full. Confirm light with the nozzle position and a thrust proxy (rise in EGT after the aft thermocouple delay, or longitudinal acceleration step >= 0.05 g within 1.0 s, both ASSUMED). No confirm in 1.5 s: shut reheat, count as a flameout (R2).
- R1.5 Expiry rule (new, from six-DOF open list): if the 20 s limit expires and M1.02 has not been held for 5 s, abort the dash (reheat off, idle or cruise power, return). Six-DOF expects this to save the two lowest-thrust draws (ratio 0.93 reaches only M1.012; 0.98 only M1.041); not yet simulated.
- R1.6 Pre-dash go/no-go on the ground and in the climb: tank at least 4.90 kg (10.8 lb) at brake release; abort the dash if dry thrust margin at M0.90 (from measured acceleration) is lower than the rc8 curve minimum (ASSUMED; tune in six-DOF).
- Sensors: Mach from the two air-data nodes (2oo2); engine controller telemetry (RPM, EGT, fuel flow); nozzle position; IMU acceleration. No new sensor. Detection/latency: light-off command is a Mach threshold with 0.005 hysteresis, trivial; confirm window 1.5 s.
- Tests: ABM Gate A (light-off and hold from M0.90 to M1.05 inlet conditions on the rig, 20 s, repeated light-off); bench: FC-controller handshake with simulated Mach ramp (HIL), burn counter survives FC reset; six-DOF regression at +25, +46, +69 N with light-off M0.95.

## R2 Reheat flameout at the dash
Source: six-DOF sec. 5. Autopilot without a rule: 1/8 land (tank dry because dry full power was kept for 38 s). With abort-to-idle at detection: **8/8 land**, sink 0.5-0.8 m/s, fuel left 0.6-1.4 kg, touchdown |y| up to 18 m on 3 of 8 (limit 12 m, not retuned).
- R2.1 Detect flameout: reheat commanded and (nozzle open and fuel flow on) and either EGT falls more than 150 K (270 F) in 0.5 s (ASSUMED) or longitudinal acceleration steps down by more than 0.08 g (ASSUMED, drag is about 150-350 N at M0.95-1.0 so 0.08 g is about 20 N-class on a 24 kg airframe, check) AND the dry core is still turning (RPM above idle). Detection time target <= 0.7 s total; the six-DOF run failed the engine 2 s into the dash with the detection time as an input (state it in the rerun).
- R2.2 Reaction (controller then FC): close reheat fuel, return the nozzle to the dry schedule, command idle (not dry full power), no relight attempt above M0.90 (ASSUMED; one relight attempt below M0.80 is an option once Gate A shows reliable relight). Cancel the dash, announce STATUSTEXT "FAIL=reheat", start the return profile: 75 m/s class descent to the landing pattern with the SAS unchanged.
- R2.3 Reason: dry thrust at M1.02 is 52 N (11.7 lbf) below drag, so the dash is lost, the aircraft is not. Idle holds the fuel (0.6-1.4 kg left) for the return.
- R2.4 Touchdown lateral error: retune the final approach lateral guidance before the HIL; goal |y| <= 12 m on all draws (open).
- Sensors: as R1 plus an aft EGT/thermocouple reading in the controller telemetry (confirm that the P550 ECU or the custom ABM controller exports it; ASSUMED). 
- Tests: rig flameout injection (cut gutter fuel at M0.95 and M1.05 inlet conditions, measure detection delay), HIL replay of the 8 draws with abort, then 24 draws.

## R3 Core engine loss at the dash: dead-stick return pattern
Source: six-DOF sec. 5: **0/8 land** today, also with V_glide 85-95 m/s, orbit bank 30-45 deg, orbit radius 1.8 km. Glide data: 8 km (26,247 ft) to the ground in about 400 s at 75 m/s (146 kt) true airspeed, L/D about 3.5-4, about 11 km out, range ample (about 30 km). The loss is the end: after the descent orbit the final turn at 500-1,000 m (1,640-3,280 ft) bleeds V from 75 to 49 m/s (95 kt) and stalls 2.5-6 km short at alpha 11 deg. Windmill drag model ASSUMED.
Requirements:
- R3.1 Detection: RPM below idle minus 10 % and falling (or EGT below the idle band) for 0.3 s, AND commanded thrust above idle, AND no reheat-only explanation (R2 discriminates by core RPM). Detection time target <= 0.5 s. Confirm with a second source (acceleration drop, 2oo3 with the two air-data nodes' speed derivative).
- R3.2 Immediate reaction: reheat off, nozzle to its stuck/windmill-safe position (ABM R2: stuck-open nozzle thrust 0.44 SL), reduce pitch rate, nose to the glide speed V_glide = **1.3 Vs-equivalent, not less than 72 m/s (140 kt)** (ASSUMED; the rc8 landing already uses 72 m/s with minimal flare, six-DOF rc8 report and sixdof memory), which is faster than the 75 to 49 m/s decay seen in the failing runs only because the pattern below keeps it there.
- R3.3 Energy management ("total energy gate"): continuously compute specific energy E = h + V^2/2g relative to the runway threshold, the required energy for the remaining path (distance, turn, flare at 72 m/s) with a 15 % margin and a windmill-drag term (ASSUMED, then measured). Choose the pattern entry (high key at about 3,000 ft / 900 m over the field, low key at about 1,500 ft / 450 m on downwind) from the gate; dissipate excess energy by lateral S-turns/orbit before low key, never after.
- R3.4 Pattern rules (the new content): (a) no turn at below 72 m/s; (b) bank limited to 25 deg below 1,000 m (3,280 ft), 30 deg above (ASSUMED, load factor 1.1 and 1.15 keep V margin; the previous 30-45 deg bank bled speed); (c) final turn complete above 500 ft (150 m) and 1.5 km (4,900 ft) from the threshold; (d) no pull-up below the profile (the profile, not the stick, owns energy: the rule that stopped the stall at alpha 11 deg); (e) alpha limiter 8-12 deg stays active (rc7 S3), with the final-turn alpha target 8 deg; (f) land minimal flare at 72 m/s, deploy the chute at touchdown; (g) off-field outlanding choice if the energy gate fails: straight ahead on the most open heading, gear down above 300 ft.
- R3.5 Pattern is a landing, not a recovery of the dash: no reignition attempt below the pattern entry unless the controller offers a windmill restart (unknown; ASSUMED none). One attempt above 20,000 ft is allowed only if it never delays the pattern entry.
- Sensors: no new sensor. Needs reliable baro height, GNSS position, wind estimate (from airspeed minus ground velocity), ECU RPM/EGT telemetry, airspeed from the air-data nodes. Power: the avionics packs run the FC and servos without the engine (the generator, if any, is out: rc7 power 29.4 Wh of 37.2 Wh on pack A is enough for the 400 s glide and landing, about 45 W x 0.2 h = 9 Wh, check against the gear rail shed rule F3).
- Validation needed in six-DOF (not done): (1) rerun the 8 draws with the new pattern at the same failure time (2 s into the dash), then 24 draws; pass criterion 20/24 or better landing within 12 m of the centerline, sink < 2 m/s; (2) sweep failure time (at dash, climb, return, 1.5 and 4 km from the field), (3) windmill drag +-30 %, (4) wind to 10 m/s and light/moderate turbulence, (5) pattern entry choice (high key vs low key) and field elevation, (6) the stall margin along the whole path: alpha and V at every point must stay under alpha 10 deg, V above 68 m/s, (7) re-run with the belly stations only if the gear file changes. Then HIL on the real FC with the pattern code and a flight-test dead-stick on a surrogate (shut the engine on a subsonic flight).
- Bench tests: engine-out injection at the controller (RPM sensor unplug) with the FC; timing of detection; failure while the nozzle is moving.

## R6 Dead-stick pattern as simulated (thread "Design dead-stick landing pattern"; supersedes the assumed values in R3.3-R3.4 where they differ)
Source: docs/revG/REV_G2_RC8_DEADSTICK.md. Result: 24/24 land from the dash (was 0/8) but only 10/24 inside limits; touchdown scatter P10/P50/P90 1,330 m short / 160 m short / 1,340 m long. Not a closed requirement.
- R6.1 Glide 80 m/s (156 kt), pitch-to-speed with feed-forward flight-path angle -15.5 deg; planning glide ratios: **4.1 straight, 3.2 in a 30 deg bank** (measured, sink 19 and 25 m/s).
- R6.2 High key at 2,400 m (7,900 ft): clockwise 30 deg bank spiral west of the centerline until altitude meets the energy gate; downwind north on y = -2.4 km; base turn when altitude <= 100 m + 1.3 x (arcs/3.2 + straight/4.1 + final-leg/(4.1 x ground-speed ratio)), with the Dubins path (turn radius from actual speed and 30 deg bank) to the final-leg start 1.5 km from the aim point; short of energy: turn at once.
- R6.3 Wind estimate = ground velocity minus air velocity, used only for the final-leg ground-speed ratio.
- R6.4 Final 90 m/s (175 kt), gear down below 820 ft (250 m), flare from 330 ft (100 m) with sink command 0.20 x height + 0.8 ft/s, nz cap 2.2, R5 reflex on, chute at touchdown.
- R6.5 Requires >= 8,000 ft (2.4 km) open hard surface along the centerline; below 2,000 ft (600 m) heading away from the field: land straight ahead (1/8 survived the turn-back).
- R6.6 Servo/hinge: reflex 5-8 deg and the 12.4 deg traced peak use <= 35 % of rated elevon peak torque up to 175 kt (PR #21 linear model; separated flow not modelled).
- Not met: 20/24 inside 12 m and 2 m/s. Moderate turbulence 1/8 inside limits; windmill x1.3 lost 1 of 8.

## R4 Canard jam: detect and reconfigure (replaces rc7 F1)
Source: six-DOF rc6/rc7 sec. 5: elevon-only pitch works, linear gain margin 0.3-2.7x at 60 ms lag, **22/24 landings with the canard jammed at 5 s, provided nz feedback is cut to 30 %** (elevon lift reverses). Detection logic required.
- R4.1 Detection (unchanged from rc7 F1): |command - encoder| > 2 deg for > 50 ms on one panel while the other tracks; detection <= 100 ms. Add a hold: jam also if the encoder is unchanged within 0.5 deg for 150 ms while the command changes by more than 3 deg (stall, ASSUMED).
- R4.2 Reaction: drive the healthy panel to the jammed angle (symmetry, no roll couple), cut nz feedback to 30 %, switch pitch SAS to elevon only, announce FAIL=canard; set the alpha limiter to the reduced elevon authority. Land with the chute on touchdown.
- R4.3 Flight phase specifics: at the dash (q 27-28 kPa) the canard trim is 2.5-3.6 deg of about 8 deg authority; a jam at the dash needs the elevon-only check at M1.05 (not simulated; open): abort the dash on jam, reheat off. The six-DOF run covered the landing case only.
- Sensors: the AS5600 per-shaft encoders (H10, in the harness), 12-bit, 1 kHz. No new sensor.
- Tests: iron-bird jam injection (hold the horn) at 3 deg and at full deflection; six-DOF cases rc6_canfail.json at the dash and at landing with 24 draws; BT-01/02/03 on the X10 set.

## R5 Approach and flare elevon reflex (gear fairing d3h6 landing fix)
Source: sixdof_g/REV_G2_RC8_LANDING_RECOVERY.md (PR 145). The d3h6 fairing loses lift at low speed (final CFD dCL -0.028 to -0.031, dCm +0.013 to +0.020); without a fix landing is 28/48 inside limits, sink P90 3.8 m/s. With the reflex: 41/48, P90 1.08 m/s (5 deg) and 41/48, 0.92 (8 deg), against 35/48 and 1.40 with no fairing.
- R5.1 Command a symmetric elevon offset of **5 deg trailing-edge down** (nose-down, adds lift), upper limit 8 deg, added to the pitch SAS output on the symmetric channel. Active only in autopilot phases final and flare (gear down and landing configuration); zero in climb, dash, descent and takeoff.
- R5.2 Ramp in over 2 s at final entry (ASSUMED; the sim steps it) and ramp out over 1 s at weight-on-wheels (rollout). Not scheduled with alpha or speed (not tested).
- R5.3 Authority: elevon limit 20 deg at approach q (3.2 kPa); traced draw at 8 deg reflex peaks at 12.4 deg on one surface with roll/yaw differential. Surface saturation priority: roll and yaw differential first, then pitch SAS, then reflex (reflex is shed, not the SAS). Reflex 5 deg leaves about 10 deg margin.
- R5.4 Failure, reflex not deployed (servo failure, FC fault, gating error): six-DOF equivalent is the as-is case, 28/48 inside limits, 9 go-arounds, sink P90 3.8 m/s; the aircraft still lands (39/48 landed). Reaction: no abort needed; the go-around rule (sink above 7.5 m/s at 46 ft) stands; with the reflex stuck at 5-8 deg after touchdown the effect is a nose-down offset the rollout canard/elevon trim absorbs (not simulated; ASSUMED).
- R5.5 Alpha limiter stays 12 deg: raising it to 13 or 14 deg gave no benefit. Canard bias stays at the trim schedule.
- Tests: six-DOF regression of the flight-code reflex (48 draws, expect 40/48 or better, sink P90 at most 1.4 m/s); moderate turbulence sample (24 draws: reflex 12/24, as is 5/24, no fairing 10/24, all weak, see report); servo load and hinge moment at 8 deg symmetric TED on the approach (open); HIL check of the saturation priority.

## Parts, mass, power
- No parts and no mass change expected: all four items are flight/engine-controller code plus a telemetry map. Two flagged dependencies (not a mass issue): (a) the controller must export RPM, EGT, nozzle position and fuel flow over CAN/serial (ASSUMED for the P550 ECU and the custom ABM controller; if it does not, an aft EGT thermocouple amp, about +0.005 kg, is the fallback); (b) R3 needs the energy-gate code and a wind estimator (software).
- Power: unchanged (rc7 29.4 Wh of 37.2 Wh pack A, 1.27).
- Cost and schedule: HIL runs and the dead-stick surrogate flight are test-programme items; no hardware price.

## Open
1. Six-DOF reruns: R1.5 expiry abort, R2 detection-time sweep and lateral error retune, R3 pattern validation (list above), R4 jam at the dash.
2. ECU/controller telemetry list and the thresholds (all ASSUMED values).
3. Rc8 six-DOF is still plant-only for the gear fairing increments (SAS trim model unaware).
