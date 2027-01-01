# SSRC-1 Rev G.2 rc8: dead-stick (core engine loss) pattern (units: US customary, SI in parentheses)

Thread "Design dead-stick landing pattern", successor to the rc8 six-DOF reruns (REV_G2_RC8_SIXDOF.md sec. 5, REV_G2_RC8_LANDING_RECOVERY.md). Code: `src/ssrc/sixdof/mission.py` (ds phases, `ds_lat`, `dubins_len`), harness `src/ssrc/sixdof/rc8_deadstick.py`, data `analysis/sixdof/rc8_ds_*.json`. Sim configuration as the landing recovery (d3h6 fairing, final low-speed increments, 5 deg elevon reflex on final and flare, rc7 CG table). Engine dead means windmill drag area 0.0025 m2 (ASSUMED, as before).

## 1 Answer (what works, what does not)
**Works:** the aircraft no longer crashes after a core loss at the dash. From the dash point (8 km / 26,247 ft, M1.03, 9.4 km from the field, failure 0.5 s before detection) **24 of 24 draws land** with the new pattern, against 0 of 8 with the old guidance. Lift margin holds along the whole path (alpha max 13.2 deg in turbulence, 12 deg limiter; lowest speed 158 kt / 81 m/s above 1,000 ft; speed fell to 49 m/s only inside the flare).
**Does not work yet:** the landing is not precise. Only **10 of 24** touch down inside the limits (sink under 7 ft/s = 2.13 m/s, within 12 m of the centerline). 9 draws exceed the sink limit (P50 1.74, P90 2.82 m/s), 7 exceed 12 m lateral (P50 2.9 m, P90 25.7 m), and the touchdown point scatters **P10/P50/P90 = 1,330 m short / 160 m short / 1,340 m long** (4,360 ft / 520 ft / 4,400 ft) about the aim point. The 2,900 ft (884 m) strip is not enough for a dead-stick return as designed. **Requirement consequence: a dead-stick return needs an open hard surface of at least 8,000 ft (2.4 km) along the centerline plus 1,000 ft (300 m) either side, or an accepted off-field outcome.** One 3.2 km long touchdown and one 70 m lateral miss were in the 24. No run stalled or lost control.

## 2 Pattern as simulated (ds phases in mission.py)
1. Detect (ASSUMED 0.5 s), reheat off, engine idle/windmill, gear up, pitch to speed: glide at 80 m/s (156 kt) with a feed-forward glide angle of -15.5 deg (sink 19 m/s in straight flight, L/D about 4.2; in a 30 deg bank sink is 25 m/s, L/D about 3.2: these two numbers drive everything).
2. High key: if above 2,400 m (7,900 ft), spiral clockwise (30 deg bank, R about 1.2 km) on a circle west of the extended centerline until the downwind gate.
3. Downwind north along y = -2.4 km; the base turn (right) starts when altitude equals the energy needed by the exact Dubins path to the final-leg start (turn arcs at 3.2, straights at 4.1, margin 1.3, plus 100 m flare height and the final leg, wind corrected from ground minus air velocity). If energy is already short the turn starts at once.
4. Final on the centerline, gear down at 820 ft (250 m), speed 90 m/s (175 kt), flare starts at 330 ft (100 m) with exponential sink command k 0.20 per s, nz limit 2.2, reflex 5 deg TED (R5) on.
5. Touchdown then chute and brakes as for a normal landing.
Tried and dropped: a fixed-radius loiter with exit at any pose (exit at the worst pose, path estimate off by one lap), weave on the centerline (lateral error up to 126 m), flare height 130 m with k 0.17 (P50 sink 3.5 m/s) and 90 m with k 0.24 and 95 m/s (bimodal, P90 sink 17 m/s). Final flare parameters are therefore a local optimum by hand tuning, not optimized.

## 3 Results
| Case (draws) | landed | inside limits | sink P50/P90 m/s | note |
|---|---|---|---|---|
| Dash failure, baseline (24) | 24 | 10 | 1.74/2.82 | light turbulence, wind to 10 m/s |
| Windmill drag x1.3 (8) | 7 | 5 | 1.5/6.6 | one crash-class miss |
| Windmill drag x0.7 (8) | 8 | 5 | 1.6/3.1 | |
| Moderate turbulence (8) | 7 | 1 | 1.6-6.6 (seven values 1.6 to 6.6) | not flyable to limits |
| Climb, 3,000 m (9,800 ft) at 5 km, heading home (8) | 8 | 4 | 1.48/2.3 | |
| Return, 3,000 m at 4 km (8) | 8 | 2 | 1.61/2.71 | |
| Return, 1,500 m (4,900 ft) at 1.5 km (8) | 8 | 4 | 1.58/2.7 | |
| 600 m (2,000 ft) at 2 km, heading home (8) | 8 | 4 | 1.79/2.89 | |
| 600 m, heading away from the field (8) | 1 | 0 | - | cannot return; land straight ahead |
Eight or twelve draws per row: intervals are wide (4 of 8 is 16-84 %). Pass criterion of the flight-code list was 20 of 24 within 12 m and sink under 2 m/s: **not met (10 of 24)**.

## 4 Elevon servo and hinge loads at the reflex (item 2)
Model: PR #21 fit in `ssrc/sas/actuators.py`: hinge torque linear in q and deflection (k 1.34e-5 per deg per Pa, rated peak 2.35 in PR #21 units, SF 1.25). Not modelled: separated flow on a deflected elevon behind the fairing wake, so add margin.
| Condition | q | 5 deg | 8 deg | 12.4 deg (peak traced) |
|---|---|---|---|---|
| Approach 126 kt | 2.6 kPa | 7 % of peak torque | 12 % | 18 % |
| Approach 140 kt | 3.2 kPa | 9 % | 14 % | 22 % |
| Dead-stick final 175 kt | 5.0 kPa | 14 % | 23 % | 35 % |
Reading: the 5-8 deg reflex and the traced 12.4 deg single-surface peak stay below 40 % of the rated servo peak torque at every approach speed, so the servo and hinge are not the limit. Rate: the reflex is a 1-2 s ramp, far below the 242 deg/s rate limit. Open: hinge load with the wheel-down fairing wake, bench torque test of the ServoMax20HD at 12 deg and 5 kPa equivalent.

## 5 Requirements (copied into avionics_f/G2_RC8_SAS_REQUIREMENTS.md R3 and R6)
See that file. Main changes: pattern rules above, gate equations with the two glide ratios, open-surface length, the "land ahead" rule at low altitude and heading away, and moderate turbulence excluded.

## 6 Open
1. Touchdown scatter (1.3 km either way) needs a better energy controller: wind estimate is crude, flare fixed by hand; try a glidepath-tracking final with speed-for-height trading and a lateral re-plan, run 48+ draws.
2. Moderate turbulence 1 of 8; windmill x1.3 lost a run.
3. Windmill drag, L/D in turns, and the CL with gear down are assumptions; measure with a subsonic engine-off flight.
4. Failure during the reheat transient, and failure between 0 and 1,000 ft (takeoff/climb-out) are not covered: land ahead.
5. Not HIL tested; thresholds in R3 are ASSUMED.
Run: see sixdof/HANDOFF.md; `DS_SCEN='{"t_det":0.5,"tmax":900}' DS_TAG=x DS_N=12 python3 -m ssrc.sixdof.rc8_deadstick` with the rc8 env (SSRC_RC6=1 SSRC_REV=G SSRC_CFDLS=1 RC6G=up RC6CSV=rc7_cg_curve.csv RC6DRY=18.233 GEAR_DCL=-0.031 GEAR_DCM=0.0062 DRAGN=30 GEAR_LSAL=1 GEAR_LSFIN=1 APPR_BIAS=0,5 FUEL0F=0.89091 PYTHONPATH=src). 12 draws about 4 min on 4 cores.
