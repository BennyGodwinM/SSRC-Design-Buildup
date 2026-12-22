# Rev G.2 minimum-wave-drag body and the short-inlet question (round 5)

Branch claude/project-thread-4s2e0y, PR #91. Code: `invention/p550/bodyopt.py`, `bodyshort.py`, `areaRule.py`. Data: `/mnt/project-files/invention/p550/bodyopt/` (radius and area CSVs, JSON).

## 1. Bottom line
1. Keep the nose inlet. Replacing it with a short ventral or side inlet gains 0 to 40 N of area-rule drag at equal length, and costs 20 to 45 N-equivalent of thrust in inlet recovery, plus FOD, distortion and +0.05 to +0.15 kg. A dorsal flush inlet is rejected outright.
2. Reshape the body instead. A smooth minimum-wave-drag nose-duct body at 2.7 m (+0.2 m) with the CAD tank window and 8.9 L geometric fuel volume gives 127 N (SM 10) or 70 N (SM 25) of area-rule drag. The CAD G.2 bump layout gives 325 N and 188 N on the same code. That is −198 N and −118 N (−61 % and −63 %) on the area-rule part. Adding the nose-gear pocket and spine to the optimum costs +10 N and +4 N.
3. At 2.5 m the nose layout cannot hold the fuel volume without drag: the optimiser meets only 8.1 to 8.2 L of the 8.9 L, so length is the real lever. A 2.5 m body that meets the volume costs about +60 N (SM 10) or +20 N (SM 25) more than the 2.7 m one.
4. Caveat that matters: the CFD split now says the axisymmetric equivalent body is 117 N and the full 3-D aircraft 288 N. My code at SM 25 gives 107 N for that body (−8 %), so SM 25 is the calibration against the axisymmetric Euler. It cannot see the other ~170 N (wing, fin and canard interference with the body). The saving on the 288 N is therefore bounded below by 0 and above by the 60 % the area rule predicts. Only an Euler or 3-D run can place it.

## 2. Method and validation
- Von Karman slender-body wave drag on the normal-cut net area S(x) = pi r^2 − A_flow + wing + canard + up tip fins (+ pocket and spine where noted), closed to zero over 0.10 m behind the nozzle exit. Validated on Sears-Haack: numeric 1.4075e-3 vs analytic 1.4137e-3 m^2 (D/q).
- Smoothing of S over SM grid points (dx 2.1 mm) sets the absolute value; it is a calibration, not physics. SM 10 reproduced the 3-D split (body 233 N vs 215 N), SM 25 reproduces the axisymmetric Euler body (107 N vs 117 N). Only differences are used here, and both SM values are reported.
- Constraints: duct inner radius 35.3 to 89.3 mm (power law), 4.5 mm duct wall, engine casing r 97.3 mm, reheat envelope variant E (D100) + 2 mm for x past the engine face, cowl r(0) = 40 mm with 4 deg half angle over 0.4 m, |dr/dx| <= 0.06, tank window x 0.30 to (engine face − 0.15) with 2 mm wall and 0.6 mm duct wall, geometric volume 8.9 L (CAD: usable 6.87 L = 0.93 x geo − 0.8 L deductions), dry-jet exit area 57.7 cm^2 (a reheat-on exit area of 66 cm^2 was run once at 2.7 m and was within optimiser noise).
- Optimiser: L-BFGS-B over 24 radius knots, 60 iterations. Run-to-run noise about ±15 %: do not read differences under 15 % as real. The dense 101-point tables reproduce the optimiser drag within 4 %.

## 3. Results (area-rule drag, N)
| Case | SM 10 | SM 25 | fuel geo L |
|---|---|---|---|
| CAD G.2 fit curve (18-25 mm bump, with gear blisters, spine) | 325 | 188 | 8.7 |
| G.2 master body with tail grown to reheat envelope E | 333 | 142 | n/a |
| Nose duct, optimised, L 2.5 m | 241 | 93 | 8.1-8.2 (short) |
| **Nose duct, optimised, L 2.7 m** | **127** | **70** | 8.9-9.2 |
| same + nose-gear pocket and spine | 137 | 74 | |
| Nose duct, L 2.5, variant A (D127) nozzle | 211 | 107 | 8.7-8.8 |
| Short inlet ventral, S-duct 0.30 m, L 2.5 | 199 | 89 | 8.7-8.8 |
| Short inlet twin side scoops | 194 | 89 | 8.8 |
| Dorsal flush | 197 | 92 | 8.7-8.8 |

The tail grown to the reheat envelope is needed in every case and is the main reason the current body is worse than the master (+47 N at SM 10): for the unoptimised body, variant A (D127) costs +52 N (SM 10) and +29 N (SM 25) over variant E; the optimised variant A runs are within optimiser noise of variant E, so the D100 nozzle is not required for drag.

## 4. Short-inlet comparison
| Item | Nose duct (2.7 m optimum) | Short inlet (lip 0.30 m ahead of face) |
|---|---|---|
| Area-rule drag | 127 / 70 N (L 2.7); 241 / 93 N (L 2.5, fuel short) | 199 / 89 N (L 2.5, fuel met) |
| Why | capture area A0 removed at the tip where S ~ 0 (free) | removal of A0 at mid-body is a step in S, even with 6 cm ramp and the 12 cm^2 scoop fairing |
| Pitot recovery M 1.05, 9 km | 0.9998 shock x 0.990 duct friction (my integral, Cf 0.003) = 0.985-0.99 | scoop with diverter 0.90-0.95 (estimate) |
| BL at the lip | none (tip) | 16 mm turbulent at x 1.13 m (Re 1.1e7): diverter 20 mm needed |
| Diffuser | 2.2 deg half angle, no stall | 6.4:1 area in 0.30 m = 10 deg: separation risk, loss 0.15-0.35 q |
| Distortion | low (DC60 ~0.05) | 0.10-0.20 (estimate); P550 tolerance unpublished |
| Thrust effect at dash | reference | −5 to −11 % (dT/T ~ 1.2 x dp_t/p_t) = 20-45 N of ~400 N |
| Takeoff | existing 4 blow-in doors, 0.04 kg | belly scoop near ground: FOD and ground vortex; needs larger lip radius that fights the thin lip |
| Duct mass | liner 0.101 + rings 0.031 = 0.13 kg | saves 0.13, spends 0.2-0.3 on scoop, S-duct, diverter: net +0.05 to +0.15 kg |
| CG | full fuel CG 1.494 m, empty 1.653 m, travel 0.159 m (fuel at x 0.91) | tank forward of x 1.03, centroid ~0.65: full CG 1.44 m, travel 0.21 m |
| Nose gear | pocket x 0.45-0.725 needs a 29 mm bulge in the CAD master; the optimised body is 68-76 mm radius there and the duct 58-62 mm, so a 50 mm wheel still needs about 13.7 cm^2 of pocket | fits in the solid ogive (no bulge) |
| Build | exists | new S-duct, diverter, doors, redesign of fuel and avionics bays |
Dorsal flush: NACA RM A51H20a (Frank and Taylor) tested a submerged and a scoop inlet at M 0.79-1.12: ram recovery is poor at low mass-flow ratio and falls with angle of attack, so a 6-10 deg approach at dash, climb and landing is not acceptable at 0.5 kg/s demand.
Sources: Seddon and Goldsmith, Intake Aerodynamics; MIL-E-5008B recovery (0.9987 at M 1.05); NACA RM A51H20a. Recovery and distortion for the short inlet are my estimates with ±3 points.

## 5. Recommendation
Keep the nose inlet and lengthen the body to about 2.7 m with the profile below. If CFD shows the nose layout cannot meet the tank volume at 2.7 m, the fallback is the ventral scoop, not the dorsal flush. The short inlet's only real gain is nose-gear stowage.

## 6. Radius table (nose duct, L 2.7 m, SM 25 optimum; full table in `radius_nose_L27_sm25.csv`)
x (m): r (mm): 0.000: 40.0 | 0.135: 48.1 | 0.270: 56.2 | 0.405: 64.1 | 0.540: 70.4 | 0.675: 74.8 | 0.810: 81.3 | 0.945: 87.3 | 1.080: 92.6 | 1.215: 96.8 | 1.350: 98.0 | 1.485: 99.4 | 1.620: 99.4 | 1.755: 99.9 | 1.890: 93.8 | 2.025: 87.4 | 2.160: 80.0 | 2.295: 71.9 | 2.430: 64.5 | 2.565: 61.4 | 2.700: 59.8

## 7. Limits
- Linear theory; normal cuts; derate expected savings to about half until the Euler run (I applied no derate in the table).
- The 3-D interference excess (≈170 N in the CFD) is not modelled.
- Engine face and wing stay together with the aft body (+0.2 m moves wing and fins aft); CAD's own G.2 has the engine face at 1.364 m, mine 1.434 m, so absolute radii at the tail need a CAD check.
- `axi_body.py` (PR #86 branch) is not on any pushed branch, so I could not run the Euler myself; the CSVs `area_nose_*` follow its `x_m, S_cm2` format.
