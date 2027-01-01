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

## 7 Successor pass: energy management and touchdown scatter (thread "Tighten dead-stick touchdown scatter")
Code: `mission.py` (`ds_lat`: gear-as-airbrake, in-flight L/D estimator, bounded weave, `ds_flc`), defaults in `rc8_deadstick.py` DSAP. Data: `analysis/sixdof/rc8_ds_n_*.json` (final), `rc8_ds_{s1,s2,e1,e2,f1,g1,h1,w1,w2,w3}.json` (12-draw experiments, same seeds 900-911).

**Result (24-draw dash failure, same draws as sec. 3):** 24 of 24 land (no stall). **12 of 24 inside the limits (was 10 of 24); target 20 of 24 NOT met.** Touchdown scatter about the aim point, P10/P50/P90 = 1,137 m long / 551 m long / 468 m short (3,730 ft / 1,810 ft / 1,540 ft); P10-P90 width 1,604 m (5,260 ft) against 2,669 m before; standard deviation 760 m against 1,152 m. Sink at touchdown P50/P90 1.96/3.68 m/s (10 of 24 over 2.13 m/s); lateral at touchdown P50/P90 7.0/21.2 m (7 of 24 over 12 m). Touchdown speed P10/50/90 46/53/67 m/s. Inside the 2,900 ft strip 3 of 24.

**What was wrong (measured in the traces, not assumed):**
1. The planning glide ratios were optimistic. Gear up, 80 m/s: straight 3.2-3.6 (not 4.1), 30 deg bank 2.8-3.1 (not 3.2). On the 87 m/s final the aircraft sinks 31-38 m/s (L/D about 2.4-2.7): the speed-hold loop dives to hold 90 m/s. Gear down costs 24 % of L/D (3.6 to 2.75; CD +0.02 in `aero.py`).
2. The surplus-energy weave (`ds_weave`) was switched off, so every energy error went straight into touchdown position. A weave with 500 m amplitude fixes position (scatter std 756 m) but ends off the centerline (lateral error hundreds of metres); the bounded version (300 m amplitude, 30 deg heading cap, stops 2,800 m from the aim point or 400 m above ground) keeps lateral errors at about 20 m.
3. Flare speed margin. Touchdown speeds of 46-53 m/s sit at the 12 deg alpha limiter (1 g CL about 0.95 needs about 50 m/s). Approach speeds below 90 m/s make the sink worse (75 m/s final: P50 sink 5.1 m/s; 80 m/s with a shorter float: 3.2 m/s), shorter flares (k 0.35 and 0.45) crash (sink 15-22 m/s), and a shorter exponential tail (offset 1.2 m/s) raises touchdown speed to 53-72 m/s but the sink lands at 2.3-2.7 m/s. The flare is the limiting element, not the pattern.

**What was added:** (a) measured glide ratios, margin 1.3 on the energy gate; (b) in-flight L/D estimate from total-energy decay (ratio of sums, 40 s forgetting) that rescales every planning ratio (read 0.91-1.24 in the logged draws); (c) gear extension as an airbrake on the final when altitude exceeds the gear-down requirement by 5 % (retraction tested and dropped: cycling at 300-800 m caused sinks up to 7 m/s); (d) the bounded weave; (e) lateral gain on final (y_gain 0.02, intercept length 250 m). Tried and dropped: gear down from the downwind (short, sink to 14 m/s), slower or faster finals, flare k/offset changes.

**Side cases:** moderate turbulence **0 of 8 inside the limits** (7 landed, sinks 2.5-43 m/s; before 1 of 8): the flare does not survive 3 m/s sigma turbulence at these speeds; dead-stick is no-fly in moderate turbulence. The low-altitude and turn-back side cases were not comparable: the exact start states of the earlier runs were not recorded, my reconstructed starts (600 m at 1.5-2 km, 3,000 m at 4 km, 100 m/s) were largely energy-infeasible with margin 1.3 (0-1 of 8 landed; the pattern turns away from unreachable fields rather than landing short), so those rows of sec. 3 are retained, unverified on this code. Rule stands: below 2,000 ft heading away, land straight ahead.

**Strip length needed (dash failure, this code):** touchdown P10-P90 width 1,604 m plus P90 roll-out with chute and brakes 157 m = 1,760 m (5,800 ft) centred on the aim point if the aim is moved 550 m toward the threshold (median bias, one-line change to `ds_Lf`/aim, not re-run). The all-24 extremes span 3,750 m (12,300 ft). The 2,900 ft (884 m) strip holds 3 of 24. **The 8,000 ft figure of sec. 1 is replaced by 5,800 ft for a 90 % cover and about 12,000 ft for 100 % of 24.**

**Can the 20-of-24 target be met?** Not with this pattern and the present flare. The touchdown sink limit (2.13 m/s) and the 12 deg alpha limiter leave no margin at the 46-53 m/s the dead-stick glide arrives at (L/D 2.5-3.5, no thrust to arrest the sink). Levers outside flight code: a higher alpha limit (13-14 deg) for dead-stick only (6-DOF sweep not run), larger reflex, or relaxing the sink criterion to 3 m/s for dead-stick (check gear stroke/structure loads; the belly landing-gear sizing was 2.13 m/s). **Operating rule instead:** dead-stick = survive the aircraft on the best available surface; plan on 5,800 ft (1.8 km) of hard surface for a planned return, otherwise accept an off-field landing; no dead-stick attempt in moderate turbulence; do not fly the dash over terrain without a reachable surface within the gate geometry (required altitude 5,000-7,000 ft above the field from the dash point).

**Open:** estimator gain and margin were tuned on 12-draw sets (Monte-Carlo noise about plus/minus 2 of 12, so differences of one or two runs are not significant); no HIL; windmill drag x1.3/x0.7 and wind beyond 10 m/s not re-run; sink limit versus gear structure not checked.

## 8 Coordinator levers: dead-stick alpha limit, sink criterion, side cases (24 draws each, seeds 900-923)
| Alpha limit | in limits at sink 2.13 / 2.7 / 3.0 m/s | P10-P90 width | width + P90 roll | stall / tail scrape |
|---|---|---|---|---|
| 12 deg (current) | 12 / 13 / 15 of 24 | 1,604 m | 1,761 m (5,780 ft) | alpha max 13.2 deg, V min 50.6 m/s; touchdown pitch max 9.7 deg (limit 16.7) |
| 13 deg | 10 / 11 / 12 | 2,476 m | 2,613 m (8,570 ft) | alpha max 13.6, V min 49.7, pitch 9.8 |
| 14 deg | 11 / 12 / 13 | 2,843 m | 2,978 m (9,770 ft) | alpha max 26 deg in one draw (departure excursion), V min 47.3, pitch 11.7 |
All land 24/24. **A higher dead-stick alpha limit does not help** (10-11 of 24, inside the plus/minus 2-3 Monte-Carlo noise but not better, and the scatter widens); drop that lever. **Sink criterion:** 2.7 m/s (the gear's design sink, gear_sink27_G2.json, 385 N limit at 0.151 m stroke) gives 13 of 24; 3.0 m/s gives 15 of 24, and needs the gear energy to rise by (3.0/2.7)^2 = 1.23 (stroke or load +23 %), a gear-load check not yet done. Even 3.0 m/s stays far below 20 of 24, because 7 of 24 also exceed 12 m lateral, so the criterion is not the only limit.
**Side cases with recorded start states** (`rc8_ds_s_*.json`, M 0.24 = 80 m/s, gear up, engine dead, detection 0.5 s, distance from the aim point in the runway frame N/E, default heading toward the field, 8 draws each): 3,000 m at 2.97 km (N 2100, E 2100): 1 landed, 0 in limits. 1,500 m at 1.5 km (1200, 900): 0 landed. 600 m at 1.0 km (600, 800): 0 landed. 600 m at 1.0 km heading away (psi 200): 1 landed, 0 in limits. Moderate turbulence from the dash: 0 of 8 (earlier run; repeat cut short when this worker restarted). Reading: the pattern is built around a 2.4 km offset downwind and a 6 km final, so it cannot be flown from inside about 5 km of the field; the real gap is a close-in pattern (direct base or straight-in with weave) for failures near the field at low altitude. Not designed.
**Recommended operating rule for a dead engine:** (1) Gear extension, chute and the 5 deg reflex as R5/R6. (2) Planned return needs an open hard surface of 5,800 ft (1.8 km) centred on the aim point, for 90 % of touchdowns in limits or within the surface; only 3 of 24 fit the 2,900 ft strip. (3) If no such surface is within reach (required altitude about 16,000-23,000 ft above the field from a dash at 26,000 ft, 9 km out), accept an off-field landing under the chute as the planned outcome, aircraft likely lost (about half of touchdowns exceed limits). (4) Below 2,000 ft or within 5 km of the field: land straight ahead, do not turn back. (5) No dead-stick flight in moderate turbulence. (6) Decision for Benny: whether flying only over a 5,800 ft surface, or accepting loss on an engine failure, is acceptable for the Boom attempt; the engine-out probability has not been estimated here.
