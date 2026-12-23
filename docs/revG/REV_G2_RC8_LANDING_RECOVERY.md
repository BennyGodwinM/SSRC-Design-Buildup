# SSRC-1 Rev G.2 rc8: landing recovery with the d3h6 gear fairing (units: US customary, SI in parentheses)

Thread "Recover landing with gear fairing", successor to the six-DOF rc8 rerun (REV_G2_RC8_SIXDOF.md sections 7-8). Branch claude/project-thread-7ugj80 on claude/project-thread-va7l79 (PR #132).

## 1 Answer
A symmetric elevon reflex of 5 deg trailing-edge down during the final approach and flare recovers the landing and beats the no-fairing level. With the final low-speed CFD increments (PR #144), 48 paired draws, 140 kt concept, light turbulence, wind to 10 m/s (19.4 kt), 1.0 kg (2.2 lb) fuel at start:

| Case | inside limits | go-arounds | sink P50/P90 m/s (ft/s) | roll P50/P90 ft (m) |
|---|---|---|---|---|
| no fairing (reference, REV_G2_RC8_SIXDOF.md) | 35/48 | 5 | 0.78/1.40 (2.6/4.6) | 425/501 (130/153) |
| fairing as is, final increments | 28/48 | 9 | 0.95/3.80 (3.1/12.5) | 448/543 (137/166) |
| fairing + elevon reflex 5 deg TED | **41/48** | 2 | 0.71/1.08 (2.3/3.5) | 457/585 (139/178) |
| fairing + elevon reflex 8 deg TED | **41/48** | 2 | 0.63/0.92 (2.1/3.0) | 461/592 (141/180) |

Draw-level pass rate is noisy (about +-3 of 24); the ranking is consistent over 24 and 48 draws and the sink tail (the real risk) is clearly better. Recommended flight-code requirement: approach/flare reflex 5 deg (limit to 8 deg), phase-gated on final and flare, ramped out at touchdown. No airframe change is needed for landing.

## 2 Method
Same sim, draws and autopilot as REV_G2_RC8_SIXDOF.md section 8 (24/48 draws, seeds 300+i). New in this run:
- GEAR_LSFIN=1 (with GEAR_LSAL=1): final fine-mesh low-speed increments, linear in alpha from the alpha 6 and 10 points: dCL = -0.0235 - 0.000725 a, dCm = +0.0028 + 0.001675 a (a in deg; Sref 0.25 m2, Cm about x 2.0066 m), converted to S 0.20 m2 / cbar 0.4324 m exactly as before. LS_KCL / LS_KCM scale them (1.2/1.15 = upper end of the CFD range).
- APPR_BIAS="<canard deg>,<symmetric elevon deg>": adds a canard bias and/or symmetric elevon offset (positive = trailing edge down = nose-down, adds lift) in phases final and flare only (ctrl.py, mission.py sets sas.appr).
- Static trim check (rc8 trim script not kept; same result as the predecessor within 0.3 deg): 126 kt, 1.0 kg fuel, alpha 8.6 deg no fairing, 10.5 deg with final increments (10.9 interim), canard +1.0 to -3.0 deg, Cm_alpha -0.02 to +0.17 per rad; 0.45 kg: 8.9 to 11.0 deg, canard -0.8 to -5.3 deg, Cm_alpha +0.22 to +0.41.
- Bug found and fixed during the run: a first batch had the fairing silently switched off (my comment swallowed the `CL += ...` tail). Those results were discarded and rerun; trust only the files listed in section 6.

## 3 What did not work (24 draws, same draws, final increments)
| Case | inside limits | go-arounds | sink P50/P90 m/s |
|---|---|---|---|
| no fairing | 17 | 3 | 0.76/1.06 |
| fairing as is | 14 | 5 | 1.06/3.25 |
| canard bias -3 deg | 14 | 4 | 1.10/4.48 |
| canard bias -5 deg | 14 | 4 | 1.01/4.26 |
| alpha limiter 13 deg | 13 | 6 | 0.86/2.46 |
| alpha limiter 14 deg | 13 | 7 | 0.84/2.46 |
| elevon reflex +3 deg | 19 | 1 | 0.81/2.09 |
| elevon reflex +5 deg | 20 | 1 | 0.72/0.90 |
| elevon reflex +8 deg | 21 | 1 | 0.63/0.90 |
| reflex 5 + limiter 13 | 19 | 1 | 0.69/0.88 |
| reflex 3, upper-bound CFD (x1.2 / x1.15) | 17 | 2 | 0.88/3.41 |
| reflex 8, upper-bound CFD | 21 | 1 | 0.61/0.77 |

Why: the loss is lift, not moment. At 140 kt the approach trims at about 9 deg alpha and the nz-demand taper starts 4 deg below the limiter (8 deg), so the lost lift cannot be bought back with alpha. Nose-down canard bias costs lift too. The elevon reflex adds lift and nose-down moment together: in the traced draw the approach flies alpha 3-5 deg, canard +2 to +3 deg, elevons 6-12 deg, far from the limiter. Raising the limiter does not help (13 deg 13/24, 14 deg 13/24); the pitch-up/tail-scrape check was therefore not needed and the G.2 pitch-up alpha was not established (no G.2 low-speed RANS beyond alpha 10 deg).
Separate increments (24 draws): lift loss only (moment zeroed) 14/24, sink P90 2.67; moment only 18/24, 1.71; half increments 15/24, 2.68; quarter increments 18/24, 1.85 (no-fairing 17/24, 1.06).

## 4 Control authority, strip, side effects
- Elevon limit at approach q (3.2 kPa, 66 psf) is 20 deg, canard 12 deg. Traced draw (reflex 8): mean elevon 8 deg, roll/yaw differential up to +-4 deg, peak single surface 12.4 deg, margin 7.6 deg (5 deg reflex: about 10 deg margin). Canard +2 to +3 deg, 9 deg of margin.
- Strip: roll P90 585-592 ft (178-180 m) against 501 ft without fairing (reflex adds lift and drag; touchdown speed 140-141 kt P50), well inside the 2,900 ft (884 m) strip.
- Takeoff, dash trim, fuel: the reflex is gated to final and flare, so takeoff, dash and fuel burn through the start of the approach are unchanged by construction. Takeoff with the final increments (16 draws, CG table of rc7, canard +15 deg, nose leg +60 mm): liftoff 118/121/122 kt P50/P90/P99, roll 305/330 ft, no tail strike, against 122/126/126 kt, 317/350 ft with no fairing (the nose-up moment helps rotation). Fuel at touchdown over the 48 draws (1.0 kg at start): P50 0.512 kg with reflex 5 (0.526 as is, 0.514 no fairing), minimum 0.297 against 0.298, so the reflex drag costs no measurable fuel. Moderate turbulence (24 draws, 1.0 kg): reflex 5 deg 12/24, sink P90 4.4 m/s; fairing as is 5/24 (9 go-arounds), P90 5.4; no fairing 10/24, P90 4.6. All remain weak (as in earlier reports); the reflex is no worse than no fairing.
- CG forward with a re-derived flare law (item 3 of the request) was not repeated: the reflex alone already passes, and the predecessor's CG-only test (43 mm forward) gave 31/48 with the interim increments.

## 5 What the airframe has to deliver if the reflex is not accepted, and belly c2
Without any flight-control change the landing tolerates about a quarter of the final increments: at alpha 6-10 deg, dCL no worse than about -0.007 and dCm no worse than about +0.003 to +0.005 (Sref 0.25 m2, about x 2.0066 m); half (dCL -0.014) already loses (15/24 vs 17/24 with a P90 sink of 2.7 m/s). Lift is the limiting term: a moment-only error of the full CFD size is nearly tolerable (18/24). With the 5-8 deg reflex the tolerance grows to at least 1.2x the final CFD increments (dCL -0.037, dCm +0.023): 21/24 at the upper bound.
Belly stowage c2 (M1.05 true-skin CFD: +10.6 N, dCL +0.0005, dCm +0.0012): ASSUMED zero low-speed increments, which is the no-fairing case: 35/48 inside limits, sink 0.78/1.40 m/s. With the same reflex and no fairing, 24 draws gave 18/24, sink 0.61/0.79, so c2 is landing-safe; the reflex also helps the no-fairing aircraft. The low-speed c2 assumption is not CFD-checked (and c2 was reported with a mass and mechanism penalty in the belly studies).

## 6 Files
src/ssrc/sixdof/aero.py (GEAR_LSFIN, LS_KCL, LS_KCM), ctrl.py and mission.py (APPR_BIAS), analysis/sixdof/revg_landing_rc8_{N0,F0,F_*,T_*,N_el8}.json (24 draws), *_48.json (F0_48, F_el5_48, F_el8_48), F_el8_trace.json.
Run: `. env; SSRC_RC6=1 SSRC_REV=G SSRC_CFDLS=1 RC6CSV=rc7_cg_curve.csv RC6DRY=18.233 RC6G=down CANLIM=15 NOSEDN=0.06 FUEL0=4.9 FTURB=light WMAX=10 LANDFUEL=1.0 GEAR_LSAL=1 GEAR_LSFIN=1 GEAR_DCL=-1 GEAR_DCM=-1 APPR_BIAS=0,5 PYTHONPATH=src python3 -m ssrc.sixdof.rc8_land <tag> 48` (24 draws about 13 min, 48 about 26 min on 4 cores).
Flight-code requirement R5 is in avionics_f/G2_RC8_SAS_REQUIREMENTS.md (copied into this PR). Open: flight code must implement the reflex (phase-gated, ramp, dsym saturation priority with roll differential); servo and hinge loads at 8 deg symmetric TED on the approach; gear-down fairing shape differs from the gear-up CFD shape; moderate turbulence not tested.
