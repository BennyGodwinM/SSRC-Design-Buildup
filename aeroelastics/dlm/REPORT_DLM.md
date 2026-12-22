# Flutter verification with the doublet-lattice method (SSRC-1 Rev E.3)

STATUS: DRAFT, 2026-12-18. Replaces the piston-theory screening in `aeroelastics/REPORT.md` for Mach 0.3 to 0.95 and re-bases every surface on the structures threads' FE data. Units: US customary with SI in parentheses where a number is a result; tables use SI. Requirement IDs F1 to F9 are traced in Section 8 and in `GVT_PLAN_DLM.md`.

## 1. Summary and verdicts

> **ERRATUM (2026-12-18, after PR #40 comparison).** The first tip-fin results (margin 0.55) were wrong for two reasons in `tipfin.py`: (1) the fin mass and side force were doubled (modal mass is already per half-wing); (2) the fin followed the wing's local slope point by point along its root chord, which gives a fin roll inertia of several times the wing's modal mass (a rigid fin cannot do that). Both fixed: the fin is now a rigid body fitted (least squares) to the wing along its root line, and all tip-fin cases were rerun (`dlm_results7/8/10`). Result: margin **4.5** with the 12-ply skin (3.0 with the fin side force removed), which agrees with the FE-coupled p-k run of PR #40 (3.4 to 4.0). The old red flag is withdrawn. Statements below quoting 0.55 to 0.8, 53/72 Hz or 'move fins forward' are superseded by this erratum and Section 6.2 table.


1. **Baseline without tip fins is flutter-free to Mach 0.95** with a 6.4 to 7.6 speed margin (requirement 1.15; 1.53 if the transonic dip is allowed for as 1.15/0.75). Fin, wing with balanced pivoting elevon panels, canard and fuselage bending are all clear. Piston theory above Mach 1.05 with the FE-calibrated surfaces also shows no fin flutter (Section 3.5).
2. **Up/down tip-fin pairs at 70 % span (0.39 kg (0.86 lb) per side) at y = 0.221 m (0.725 ft): margin 4.5 (12-ply), 2.9 (8-ply), 2.1 (6-ply), Mach 0.7 to 0.95**, above the 1.53 requirement, and consistent with the FE-coupled result of PR #40 (3.4 to 4.0). Without the fin side force the margin is 3.0, so the fin side force helps in this model. Still screening: no wing-fin aerodynamic interference, the fin root is idealised as rigid on the wing, fuselage side rigid. Moving the fins forward does not help (0.20 m forward: 2.1).
3. **Avionics' heavily balanced elevon (hinge arm 0.10 of flap chord, about 40 % overhang, DA 26) is feasible on flutter grounds only if mass-balanced to zero static unbalance** (35 g (1.2 oz) of lead per panel at the 25 %-chord, outboard-60 % geometry, 71 g (2.5 oz) per pair, below the 88 g (3.1 oz) avionics assumed). Left unbalanced it flutters at hinge stiffness 30 to 100 N-m/rad (22 to 74 lbf-ft/rad) with margins 0.96 to 6.1 depending on where the flap mode falls relative to wing bending. The over-balanced hinge is aerodynamically unstable subsonic (floating flap diverges): the servo must hold at least 1.5 x 0.00036 x q (35 N-m/rad at q = 64 kPa, Mach 0.95 sea level) or free-play becomes a limit cycle. Space: the wing is only 18 mm (0.72 in) thick at the inboard end of the elevon (Section 5).
4. **Wing skin (PR #43, 12 plies, 8 of them +-45 deg): 4 of the 8 +-45 plies can be dropped** (12-ply to 8-ply, 4 x +-45 and 4 x 0) with no tip fins: margin 6.4, wing 1B 188 Hz against the 167 Hz pivot-panel mode. Saves about 0.10 kg (0.23 lb) per side (wingstruct sweep rate 0.026 kg per ply per side). **Do not drop further**: at 6 plies wing 1B falls to 159 Hz, coalesces with the 167 Hz panel mode and flutters (margin 0.48). The governing rule is frequency separation: wing 1B at least 1.1 x the pivot-panel mode. Strength is the structures thread's call (their FE margin at fewer plies was not re-run here). With tip fins all layups tested (down to 6 plies) clear 1.53 in the corrected model (4.4 / 2.9 / 2.1); the 6-ply no-fin case (0.48) is a frequency-separation effect and stays excluded.
5. **Fin installed (FE: 80.7 Hz) is flutter-free** to Mach 0.95; flutter appears only below installed f1 of 66 Hz (0.74 of 89.7 Hz clamped). R1 (at least 67 Hz) stands; the FE-based expectation is 80.7 Hz, 20 % above it.
6. **Rudder: mass balance is mandatory** (an unbalanced rudder flutters at hinge stiffness 0 and 60 N-m/rad, has margin 1.47 at 200 (148 lbf-ft/rad) and is clear only at 1,500 N-m/rad (1,100 lbf-ft/rad) or more; balanced margin 1.9 to 2.1).
7. **Placard (M1.3 above 10,000 ft, q at most 85 kPa (1,775 psf) below): confirmed as sufficient, not shown necessary** for the tip-fin-free baseline. Keep it as the flight-test envelope; do not relax before GVT and flight flutter testing. Between Mach 0.95 and 1.05 no method here is valid (Section 7).
8. **Free-play of 0.5 deg: acceptable on flutter grounds for balanced elevon, rudder and canard** (balanced elevon and rudder with arm 0.5 pass at zero hinge stiffness; with arm 0.3 or less a floating flap diverges at zero stiffness but is clear at 10 N-m/rad or more; canard pitch stiffness down to 3 N-m/rad makes no difference). For an unbalanced surface, free-play produces a limit cycle of about 2.5 x the half-width (0.6 deg at 0.5 deg total play) and a flutter at low hinge stiffness; for the over-balanced arm 0.10 hinge a free floating flap diverges, so the allowance only holds with a stiff servo (F9).
9. **Fuselage first bending is 58.6 Hz (FE), below the 60 Hz floor.** The flutter margin with the fuselage mode coupled to the fin is 4.9; the SAS loop needs the gyro notch or filter (F6).
10. **Method caveat found and fixed:** a 10-box lattice under-resolves the flap hinge moment (the hinge-arm 0.10 case had zero aerodynamic stiffness at 10 boxes and an over-balanced one at 16). All flap results in this report that depend on the hinge arm use 16 chordwise boxes (Section 4.3).

## 2. Method

**Aerodynamics.** Doublet-lattice method of Albano and Rodden (1969), planar surfaces, subsonic, with the kernel in the Rodden-Taylor-McIntosh (1998) form: coplanar kernel K = exp(-i kr x0) K1 / r^2, K1 = -I1(u1, k1) - (M r/R) exp(-i k1 u1)/sqrt(1 + u1^2), I1 evaluated by Gauss-Legendre in u = sinh t, and the parabolic-numerator, analytic 1/y0^2 integration with the finite-part self term. The wing, canard and (as a separate planar problem) the tip fins are lattices of 1/4-chord doublet lines with 3/4-chord control points; symmetric or antisymmetric motion by mirror images. `dlm_core.py`.

**Validation** (`validate.py`, Fig 1): steady lift slope of rectangular wings of aspect ratio 2, 4 and 8 at Mach 0, 0.5 and 0.8 is within 1 to 5 % of Helmbold (the lifting-surface value is a few percent below Helmbold at aspect ratio 4 and 8); plunge lift of an aspect-ratio-24 wing at mid-span is within 6 to 7 % of Theodorsen in magnitude and 2.3 deg in phase for reduced frequency 0.05 to 1.0 (the remainder is finite span). Prandtl-Glauert behaviour checked at Mach 0.5.

**Structure.** Each surface is a Rayleigh-Ritz plate (`aeroelastics/ae_core.py`) whose stiffness is scaled so its first mode equals the structures thread's FE value, then mass-normalised modes enter the DLM (`modes.py`): fin 89.7 Hz clamped (fin FE, PR #28), installed 80.7 Hz (FE root-row stiffness in series with the fuselage FE root stiffness 53.7 kN-m/rad (39.6 klbf-ft/rad) and the 810 kN-m/rad joint); wing 209 Hz (wingstruct FE, original layup) and, for the Rev E.3 rework, 225.5 Hz with the pivot-panel mode at 167.4 Hz (PR #43); canard exposed panel 1,726 Hz (FE) with a rigid pitch mode about the fixed pivot x = 0.757 m (PR #35, 2 in exposed per side); fuselage free-free beam tuned to the FE 58.6 Hz.

**Flutter solver.** Hassig p-k with Q(M, kr) tabulated at eight reduced frequencies per Mach number (kr above 10 per metre held at the kr = 10 value, so only low-speed damping is approximate), 1 % modal structural damping (assumed), one root tracked per dry mode with a root already claimed excluded (a branch-collapse bug in the first version was found and fixed; results were re-run). The margin is a density multiplier s at fixed Mach number and altitude at which any root first has positive real part; the **speed margin is sqrt(s)** (constant Mach and altitude), scanned from s = 0.3 to 80. A value of 0.55 therefore means "unstable already at the lowest scanned density", and "none" means stable to s = 80 (speed margin 8.9).

## 3. Results, baseline structure

### 3.1 Fin (installed, clamped, degraded roots)

| Installed f1 (Hz) | Ratio to 89.7 | Worst speed margin M0.5-0.95 | Where |
|---|---|---|---|
| 89.7 (clamped) | 1.00 | none (above 8.9) | |
| 80.7 (FE installed) | 0.90 | none | |
| 71.8 | 0.80 | none | |
| 70.0 | 0.78 | none | |
| 66.4 | 0.74 | 1.82 | M0.8 SL |
| 64.6 | 0.72 | 1.59 | M0.9 SL |
| 62.8 | 0.70 | 1.38 | M0.9 SL |
| 80.7 + fuselage lateral mode 58.6 Hz | 0.90 | 4.9 | M0.9 SL, 100 Hz |

Fig 2. R1 is unchanged at 67 Hz (0.75 ratio, margin about 1.9). The fuselage mode lowers the margin from above 8.9 to 4.9 (coupled flutter near 100 Hz) but it stays clear.

### 3.2 Rudder (16 boxes)

| Rudder (cf 0.32), installed fin | k (N-m/rad) | Margin |
|---|---|---|
| arm 0.5, as built | 0 | unstable (0.55 floor) |
| | 200 | 1.47 (below 1.53) |
| | 1,500 | none |
| arm 0.5, mass-balanced | 0 / 60 | 1.98 / 1.93 |
| arm 0.3, mass-balanced | 60 | 2.12 |

Fig 3 (right). Mass balance is required. The 60 N-m/rad rudder mode (58 to 73 Hz) is close to fin f1 (81 Hz), which is why the balanced margin is only about 2.

### 3.3 Wing and elevon (original 25 % chord elevon, 16 boxes)

| Elevon | k (N-m/rad) | Margin |
|---|---|---|
| arm 0.5, as built | 60 / 150 / 300 | 0.87 / 0.69 / 6.14 |
| arm 0.5, balanced | 0 / 300 | 4.64 / 4.96 |
| arm 0.3, as built | 100 / 300 | 0.62 / 6.14 |
| arm 0.3, balanced | 0 / 30 / 100 | diverges / 5.43 / 5.45 |
| arm 0.1, as built | 30 / 100 / 300 | 6.14 / 0.96 / 6.13 |
| arm 0.1, balanced | 0 / 10 / 30 / 100 / 300 | diverges / 5.42 / 5.42 / 5.44 / 5.49 |

Fig 3 (left). Two distinct failure modes: (a) an unbalanced elevon flutters when the flap-mode frequency lands near a wing mode (flap about 220 to 325 Hz against wing 1B 181 to 208 Hz); (b) a balanced elevon with a hinge arm of 0.3 or less and zero hinge stiffness diverges (floating flap, aerodynamic hinge stiffness -0.00035 m3 x q). Wing root compliance does not matter: installed wing f1 down to 0.4 of clamped gives margins of 5.3 to 6.2 (compliance moves wing 1B away from the elevon mode). The engine cut-out was not modelled with FE (open, Section 9); the compliance bracket above covers it for flutter. Antisymmetric motion equals symmetric to within 1 %.

### 3.4 Canard and fuselage

Canard, wing and fuselage bending, coplanar, symmetric: margin 4.5 to 4.6 for canard pitch stiffness of 3, 25, 100 and 400 N-m/rad (2.2 to 295 lbf-ft/rad), limited by the wing, not the canard. The canard has no flutter even at 3 N-m/rad (free-play bound). The coplanar lattice puts the canard wake on the wing (conservative for flutter, wrong for the wake position). Pivot x = 0.757 m: hinge moment results are in the canard thread's chapter.

### 3.5 Supersonic bridge (piston theory, FE-calibrated surfaces)

Re-running the existing corrected piston and line-load models (`aeroelastics/ae_run.vf_methods`, with the 0.75 dip) on the FE-calibrated fin and wing: **no fin flutter** at any Mach up to 3.2 at 0, 3,000 and 5,000 m (installed or clamped); no wing flutter except one line-load point (margin 2.38 at sea level against the q = 85 kPa limit). The old fin result (margin 1.43) was for a fin 17 % softer (74 Hz) than the FE.

### 3.6 Predicted flight-test tracks

`dlm_tracks.json` and Fig 9.15 give the expected frequency and damping of fin 1 and the fuselage mode (fin installed: 80 Hz at Mach 0.3 rising to 90 Hz at Mach 0.9, damping 4.5 % to 12 %; fuselage 59 to 60 Hz at 1.4 to 1.8 %) and of the wing (179 Hz, 1.8 to 2.1 % at Mach 0.3 to 187 Hz, 5.5 % at Mach 0.9), for flight-flutter envelope expansion.

## 4. Flap hinge moment and resolution

4.1 Aerodynamic hinge stiffness per unit dynamic pressure (m3, positive restoring; Mach 0.7, steady) from a converged lattice: elevon arm 0.5: +0.00054; arm 0.3: +0.00010 (balanced and unbalanced share the geometry); arm 0.10: -0.00035; rudder arm 0.5: +0.00224. At a 10-box lattice the arm 0.10 value was -0.00002 and arm 0.3 was +0.00021: the lattice puts only 2 to 3 boxes on a 25 % flap. The converged values (16 boxes, flap 4 boxes) change at most by 6 % when going to 24 boxes (`dlm_results6_*.json`).

4.2 Consequence: avionics' hinge torque model (supersonic, load centre aft of the hinge) holds above Mach 1.05; subsonic the load centre moves forward (0.25 c) and the arm 0.10 hinge reverses sign (Section 5).

4.3 All cases in 3.2, 3.3, 5 and 6 that depend on the hinge arm were re-run at 16 chordwise boxes; the 10-box cases (`dlm_results.json`) are retained for the fin, wing and canard elastic modes, where flap resolution does not enter.

## 5. Avionics elevon feasibility (PR #39: arm 0.10 c, pivoting outboard panel, about 40 % overhang, DA 26)

Geometry from `avionics/src/hinge.py` (25 % chord, outboard 60 % of semispan), 4 %-thick wing, FE-calibrated wing (209 Hz), 16-box lattice.

| Check | Result |
|---|---|
| Static unbalance as built | 0.00034 kg-m per panel (small: the 40 % overhang already balances most of the panel) |
| Lead to reach zero unbalance | 35.4 g (1.25 oz) per panel, 71 g (2.5 oz) per pair; avionics assumed 88 g per pair (OK) |
| Lead capacity (strip 0.4 cf ahead of the hinge, half the local thickness, lead 11,340 kg/m3) | 223 g (7.9 oz) per panel (OK, 6 x) |
| Flutter, balanced, k = 0 to 300 N-m/rad | margin 5.4 to 5.5 for k at least 10; k = 0 diverges (floating flap) |
| Flutter, unbalanced | k = 300: 6.13; k = 100: 0.96 (flutters); k = 30: 6.14; flap mode against wing 1B decides |
| DA 26 (0.270 kg) or ServoMax20HD (0.156 kg) in the wing at y = 0.15 m, balanced | margin 5.9 / 5.9 (k = 300) and 5.7 / 5.7 (k = 100): servo mass is not a flutter driver |
| Hinge stiffness needed against flap divergence | 1.5 x 0.00036 x 64 kPa = 35 N-m/rad (26 lbf-ft/rad) per full panel at Mach 0.95 sea level; the DA 26 stiffness is not published |
| Subsonic hinge moment (5 deg, Mach 0.95 sea level) | about 2 N-m (1.5 lbf-ft), reversed sign relative to the supersonic torque; within the 5 N-m DA 26 peak |
| Thickness | 18.4 mm (0.72 in) at the inboard end of the elevon (y = 0.126 m), less outboard |

**Verdict.** Feasible for flutter if (1) mass-balanced to zero static unbalance, (2) servo plus linkage stiffness at least 35 N-m/rad (26 lbf-ft/rad) per panel, measured on the bench, and (3) free-play at most 0.5 deg (a free-play region of a floating over-balanced flap is a bounded limit cycle, not a divergence). **Not feasible unbalanced.** Packaging is not demonstrated: a DA 26 does not fit inside an 18 mm wing and needs a fairing or a fuselage-side servo with a torque tube; its datasheet envelope is not in the repository. The Rev E.3 rework (hinge at 75 % chord, 38 % flap, arm 0.158) has a milder aerodynamic stiffness (-3 to -10 N-m/rad at sea level Mach 0.7 to 0.95 for the single panel, -0.6 to -9.9 for the split panels): `dlm_hinge_stiffness_rework.json`.

## 6. Rev E.3 baseline: reworked wing, split pivoting panels, tip fins

Model: PR #43 wing FE data (pivot panel 167.4 Hz, wing 1B 225.5 Hz, 0.2828 kg exposed half-wing mass including the balance weight), elevon split at y = 0.221 m into two pivoting panels of 38 % chord (hinge at 75 % chord, arm 0.158; panel stiffness set so each panel's servo mode is 167.4 Hz: k = 231 N-m/rad inboard and 26 N-m/rad outboard), mass-balanced. Plate bending and twist scaled from the skin laminate A-matrix (CLT, T700 data in `wingstruct/params_ws.json`) for the ply study. Tip fins: up/down pairs at 70 % semispan, up 0.2575 m (10.1 in) and down 0.1408 m (5.5 in) tall, chord 0.239 m (9.4 in), area 0.1334 m2 for the pair of pairs (`fin/results/tipfin_struct.json`), 0.39 kg (0.86 lb) per side (coordinator figure; the candidate file gives 0.38 kg), fin first bending 289.9 Hz. Fin inertia (translation and roll of the fin about the wing plane, which is the dominant term) enters the modal mass matrix; fin side forces come from a separate planar DLM of the fin plane driven by the wing bending slope (roll) and twist gradient.

### 6.1 Skin plies (no tip fins)

| Skin | +-45 plies | 0 plies | Wing 1B (Hz) | Pivot panel (Hz) | Worst margin | Mass vs 12-ply |
|---|---|---|---|---|---|---|
| 12 (baseline) | 8 | 4 | 226 | 167 | 7.6 | 0 |
| 10 | 6 | 4 | 208 | 167 | 7.1 | -0.052 kg |
| 8 | 4 | 4 | 188 | 167 | 6.4 | -0.104 kg |
| 6 | 4 | 2 | 159 | 164 | 0.48 (flutter at 159 Hz) | -0.156 kg |
| 4 | 2 | 2 | 132 | 163 | 0.74 | -0.208 kg |

Answer: **drop 4 of the 8 +-45 plies (to the 8-ply skin) if strength allows; keep at least 4 plies at 0 deg** and wing 1B at least 1.1 x the pivot-panel frequency. The model uses an isotropic-scaling plate, so the real torsion mode could move; the GVT must confirm wing 1B and the panel mode.

### 6.2 Tip fins (12-ply skin)

| Case | Worst margin | Lowest modes (Hz) |
|---|---|---|
| Fins at the candidate position (fin TE at wing TE - 0.01 m), rigid root | 4.48 | 94, 161, 167 |
| Fin mass only (fin aerodynamics off) | 2.97 | |
| Fin mass 0.25 kg per side | 5.24 | |
| Fin mass 0.15 kg per side | 5.81 | |
| Fins 0.10 m forward | 5.92 | |
| Fins 0.20 m forward | 2.07 | |
| Antisymmetric, 12-ply / 8-ply | 4.47 / 2.89 | |
| 12-ply / 10-ply / 8-ply / 6-ply, symmetric | 4.48 / 4.40 / 2.89 / 2.10 | |
| Superseded: point-by-point fin kinematics (v1 model, mass and side force corrected) | 0.61 | 73, 100, 167 |

The case with the fin aerodynamics on and mass off is not meaningful (the fin mode has no mass, a spurious 2.2 kHz flutter results) and is excluded. Fig 6.

Reading: the flutter is a low-frequency wing bending and torsion coalescence driven by the aft-placed fin mass and enlarged by the fin side force. It persists at lower fin mass, so mass reduction alone does not cure it; moving the fin mass forward does (margin 2.0 at 0.20 m, about the wing mid-chord at the fin station). The first two wing modes with fins are 53 and 72 Hz against 226 Hz without, so the fin inertia changes the wing structurally, not slightly. **These numbers are a red flag, not a prediction**: no wing-fin interference is modelled, the fin attaches rigidly at one station, and the Ritz wing modes give large mode slopes at the fin station.

## 7. Placard and transonic coverage

The DLM stops at Mach 0.95 and has no shock dynamics. Piston theory begins at Mach 1.05 (3.5). Between 0.95 and 1.05, and for flap buzz (a shock-driven, single-degree-of-freedom flap instability at transonic and low supersonic speed; Control-surface buzz, Aeronautical Research Council report, Cranfield Aerade 1826.2/3947 gives the mechanisms: negative aerodynamic damping, shock-induced separation ahead of the hinge, and shocks on the flap), nothing here applies. What this analysis supports: (a) at Mach 0.95 the baseline margins are 4.6 (wing), 1.9 (balanced rudder) and none (fin), so the dip would have to cut the speed margin by 75 % (wing) or 40 % (rudder) for the 1.15 requirement to fail; (b) keep every flap mass-balanced and stiff, which is the standard defence against buzz; (c) test it: Section 6 of the GVT plan. **Placard recommendation unchanged**: M1.3 above 10,000 ft, q at most 85 kPa below; revisit after GVT and flight flutter at 10,000 ft. The q limit is not flutter-driven in this analysis; it stays as an envelope-expansion limit.

## 8. Requirements (supersede R1 to R6 of `aeroelastics/REPORT.md`)

| ID | Requirement | Basis |
|---|---|---|
| F1 | Installed fin f1 at least 67 Hz (FE 80.7 Hz) | 3.1 |
| F2 | Fin f2, f3 within 10 % of 307 and 374 Hz installed | model update |
| F3 | Flap-mode frequency outside 0.7 to 1.5 x wing 1B (or flap balanced and wing 1B at least 1.1 x flap) | 3.3, 6.1 |
| F4 | Every flap (elevon panels, rudder) mass-balanced to zero static unbalance about the hinge (elevon 35 g per panel at arm 0.10, 85 g at arm 0.30) | 3.2, 3.3, 5 |
| F5 | Free-play at most 0.5 deg (elevon, rudder) and 0.05 deg (canard) | 8, canard thread |
| F6 | Fuselage f1 at least 60 Hz or gyro notch (FE 58.6 Hz: notch or filter required) | 3.4 |
| F7 | Wing f1 installed at least 150 Hz; wing 1B at least 1.1 x pivot-panel frequency | 3.3, 6.1 |
| F8 | Modal damping at least 0.5 % | assumption 1 % |
| F9 | Servo plus linkage stiffness of a balanced hinge at least 1.5 x |k_aero| x q_max (35 N-m/rad for the arm 0.10 elevon, 25 x 1.5 for the Rev E.3 panels) | 4, 5 |
| F10 | Tip fins at y = 0.221 m clear the 1.53 requirement (4.5, FE-coupled PR #40 3.4 to 4.0); keep fin mass at or below 0.39 kg per side and repeat when the fin attachment FE and interference are available | 6.2 |

## 9. Open items

1. Wing engine cut-out and carry-through FE (root stiffness bracketed only; wing flutter is insensitive to it in this model).
2. Tip-fin flutter: FE-coupled model, interference (CFD or non-planar DLM), real fin attachment and mass distribution; fin thread's final geometry.
3. Transonic: CFD-coupled or unsteady Euler check at Mach 0.95 to 1.05; flap buzz by test.
4. Servo stiffness data (DA 26, ServoMax) and elevon/rudder hinge free-play measurements.
5. The plate model's torsion stiffness is isotropic-scaled from CLT ratios; wing FE torsion mode not reproduced (FE third mode 576 Hz versus 655 Hz).
6. Canard wake not offset from the wing plane.
7. Fuselage damping and shell thickness (FE gives f1 only).
8. Strength check of the 8-ply skin (structures thread).

## 10. Sources

- Albano, E., Rodden, W. P., "A Doublet-Lattice Method for Calculating Lift Distributions on Oscillating Surfaces in Subsonic Flows," AIAA J. 7(2), 279-285, 1969.
- Rodden, W. P., Taylor, P. F., McIntosh, S. C., "Further Refinement of the Subsonic Doublet-Lattice Method," J. Aircraft 35(5), 720-727, 1998.
- Theodorsen, T., "General Theory of Aerodynamic Instability and the Mechanism of Flutter," NACA Report 496, 1935.
- Helmbold lift-slope formula and Prandtl-Glauert rule: Bisplinghoff, Ashley, Halfman, Aeroelasticity, Dover, 1996.
- Hassig, H. J., "An Approximate True Damping Solution of the Flutter Equation by Determinant Iteration," J. Aircraft 8(11), 1971 (p-k method).
- Control-surface buzz, Aeronautical Research Council report, Cranfield Aerade record 1826.2/3947 (https://aerade.cranfield.ac.uk/handle/1826.2/3947), abstract used for the buzz mechanisms.
- Martin, D. J., NACA TN 4197, 1958; Ashley and Zartarian, J. Aeronautical Sciences 23(12), 1956; Yates, AGARD-R-765, 1988; MIL-A-8870C (15 % speed margin); Zimmerman and Weissenburger, J. Aircraft 1(4), 1964.
- Repository data: fin FE `fin/results/fea.json`, `fea_installed.json`, `attach.json`; fuselage `fuselage/data/finroot_lean2.json`, `sizing_lean2.json`; wing `wingstruct/out/wing_structure_results.json` (PR #43); canard `analysis/canard/*.json`, `params/canard_act.json` (PR #35); tip fins `fin/results/tipfin_struct.json` (PR #40); avionics `avionics/src/hinge.py`, `roll_option.py` (PR #39).
