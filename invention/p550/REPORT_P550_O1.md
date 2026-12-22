# Rev G.2: O1 flat-stow fairings, 2.7 m area-ruled body, and three 3-D Euler experiments (round 7)

PR #91, branch claude/project-thread-4s2e0y. Code `invention/p550/mc/` (`o1.py`, `o1run.py`, `bodyo1.py`). Data `/mnt/project-files/invention/p550/bodyopt/`.

## 1. Bottom line
- O1 flat-stow fairings (gear_main_options_G2.json) cost almost nothing in the area rule if the plateau is moved aft: Mach-cut deltas against the clean aircraft with spine (110 N SM 25, 217 N SM 10): 5:1 ramps at the axle (x 1.67 m) +0.4 / +34 N; 8:1 ramps 0.10 m aft **−0.3 / +5 N**; 8:1 ramps 0.20 m aft −5 / −4 N; 8:1, 0.10 m forward +8 / +43 N (bad).
- Body: with the O1 pair in the area curve, the 2.7 m area-ruled body gives **69 N (SM 25) / 146 N (SM 10)** against 110 / 217 N for the CAD long body without fairings. That is **−41 N / −71 N including the fairings**, which is the 40 N the dash needs, before any wing or fin change. Plan on about half (−20 to −35 N) after derating linear theory.
- Fin leading edge sweep is the most likely cheap win on the nonlinear part: the up-fin LE sweep is 18 deg, so the normal Mach number at M 1.05 is 1.05 cos 18 = 0.999, a sonic leading edge.

## 2. Fairing and body definition
- O1 per side: 75 mm wide, protruding 12.8 mm (area-equivalent to 21 cm^2 frontal per pair; 18 mm at the flat crown), 0.68 m long, on the lower body flank (azimuth about 45 deg from the bottom, assumed), ramps 8:1 on 18 mm (0.144 m each), plateau 0.39 m, **axle at x 1.77 m (0.10 m aft of the gear thread's 1.67 m)**: plateau x 1.575-1.965, nose at 1.43 m, tail at 2.11 m. Protruding area of the pair peaks at 25 cm^2. Table `O1_fairing_pair_area_8to1_axle1p77.csv`.
- Consequence for the gear thread: moving the axle 0.10 m aft changes tip-back and nose load (17.3 deg and 8-18 % at 1.67 m); they must recheck, and the rear ramp ends at 2.11 m, 65 mm ahead of the fin roots (2.175 m).
- Body radius table (L 2.7 m, SM 25 optimum with O1, fuel 9.1 L geometric against 8.9 L needed, tail to reheat envelope E, engine casing floor): `radius_nose_L27_O1_sm25.csv` (SM 10 version also). x: r (mm): 0: 40.0, 0.135: 47.8, 0.270: 55.8, 0.405: 63.7, 0.540: 70.8, 0.675: 74.9, 0.810: 81.8, 0.945: 87.7, 1.080: 91.3, 1.215: 96.0, 1.350: 98.3, 1.485: 98.7, 1.620: 97.9, 1.755: 99.4, 1.890: 94.5, 2.025: 87.9, 2.160: 80.4, 2.295: 72.3, 2.430: 64.3, 2.565: 61.4, 2.700: 59.8.

## 3. Three 3-D Euler experiments (against the clean G.2 long aircraft at M 1.05, 9 km)
Planform facts from the OML: wing LE sweep 64 deg (normal Mach 0.46), TE straight (sweep 0), t/c 4 %; canard LE sweep 43.7 deg (0.76), TE straight, 4 %; up fins LE 18 deg, TE 2 deg, 3 %, root x 2.175-2.317, height 0.292 m, tip chord 0.057 m. CFD thin-surface split: wing 42, fins 22, canard 9 N. Linear theory gives these about 0 N, so they are nonlinear.

**E1 Fin sweep (largest expected return per CAD effort).** Keep root chord (x 2.175-2.317), height 0.292 m, tip chord 0.057 m, area and thickness; move the tip aft: tip LE x = 2.175 + 0.292 tan(L). Run L = 40 deg (tip LE 2.420, tip TE 2.477) and 45 deg (2.467, 2.524; fits the 2.57 m body end). The normal Mach number falls to 0.80 and 0.74 (from 0.999). Expected: fin 22 N to 8-12 N, **−10 to −14 N**; the fin tips gain 0.25-0.30 m of rudder arm, which helps the sideslip limit but moves the rudder hinge and structure (TE sweep 29-34 deg back). Confidence moderate; physical basis is the Korn/Lock critical-Mach argument that the section (3 %, critical about 0.88) is far inside its critical Mach at 0.80 and badly outside at 0.999.

**E2 Pure thickness scaling (diagnostic, then design).** Same planform, thickness x 0.75 on wing (3 %), canard (3 %) and fins (2.25 %); then a second run with thickness x 0.75 outboard only (wing root 4 % kept for the spar, linear to 2.5 % at the tip). If the thin-surface drag follows t/c squared, the 73 N falls by 44 % (−32 N); if the exponent is nearer 1 or the drag is lift-driven, −15 N. The run decides which family of fixes is worth CAD time (section shape, TE sweep) and costs nothing in geometry since only z is scaled. Structure will object to 3 % at the wing root; the outboard-thinning version is the real candidate.

**E3 Root junction and fairings.** Wing root fillet of 20 mm radius along the full root (x 1.674-2.317) plus the O1 fairings at the 8:1, axle 1.77 m position, in one run, then the same without the fillet. Area-rule effect of the fairings is ±5 N; the fillet effect is unpredictable (±10 N) and this is the experiment that tests the 98 N junction term directly. If the fairing-only run is within ±5 N of clean, O1 meets the 20 N externals budget with margin.

Order of value: E1, E2, E3. Each is one 3-D Euler pair (about the cost of the 288 N run).

## 4. Method and limits
Mach-cut tool and calibration as in REPORT_P550_INTERFERENCE.md: body alone at smoothing 25 equals the axisymmetric Euler (117 N); smoothing 10 shown for the range. O1 fairings are lofted sectors (not a CAD surface): their area is right, the cross-section shape and azimuth are assumed. Optimiser noise ±15 %. The thin-surface experiments are my physical proposals, not validated predictions.
