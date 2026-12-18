# Aeroelastic clearance of SSRC-1 Rev E (flutter, divergence, control reversal, servo-SAS coupling)

STATUS: DRAFT, REV E, 2026-12-18. Screening-level analysis; ground vibration test (GVT) and a doublet-lattice or CFD-coupled check are required before flight.

## 1. Summary

- **Fin is the critical surface.** With the fin first-mode frequency at its modelled clamped value (74 Hz, 0.756 kg (1.67 lb) fin, Table 9.1) no flutter appears below Mach 3 in either aerodynamic model, and the NACA TN 4197 screen gives a margin of 1.43 at sea level and 1.44 at 10,000 ft against the 1.15 requirement. The margin is lost quickly when the fin root is softer than the model: a 15 % drop in first-mode frequency (installed 63 Hz) gives flutter near Mach 1.0 to 1.1 in the line-load model and a Martin margin of 1.21 (Fig 9.2). **Requirement R1: installed fin first-mode frequency at least 67 Hz (0.90 x 74 Hz), verified by GVT with the fin mounted.** This corresponds to a root bending attachment stiffness of at least 21,300 lbf-ft/rad (28,900 N-m/rad) in the idealised root spring used here.
- **Wing is not flutter-critical.** The exposed delta panel (4 % t/c, 0.55 mm skins) has first mode 377 Hz clamped and shows no flutter, divergence or control reversal in any case run, including attachment stiffness cut to 30 % of nominal. The engine cut-out through the wing root is not modelled; this stays open.
- **Canard hinge location drives servo torque, not flutter.** The all-moving canard shows no flutter or divergence for any hinge spring including free-play (pitch mode is aerodynamically restored and the elastic modes are above 2.6 kHz). But with the hinge at 30 % of root chord the aerodynamic hinge moment is 26 lbf-ft (35 N-m) for both panels at 10 deg and Mach 1.3, 10,000 ft, roughly 360 kg-cm, above hobby-servo capability. **Recommendation R2 (corrected 2026-12-18 after avionics review): move the pivot to 0.35 to 0.45 of the exposed-panel MAC (x about 0.75 to 0.76 m).** Percent-of-root-chord labels used earlier (0.55 = x 0.73 m = only 0.15 MAC) are superseded. With cp rising from 0.25 MAC subsonic to 0.45 (M1.1) and 0.50 (M1.3), +/-0.07, the worst-case total hinge moment at 10 deg is 9.5 N-m at 0.35 MAC, 7.4 at 0.40, 5.2 at 0.45 (minimum), 6.6 at 0.55. A pivot aft of the subsonic cp gives slightly negative aero stiffness subsonic, harmless with hinge stiffness of at least 50 N-m/rad per panel and 0.1 deg free-play (Table 9.4).
- **Servo-SAS-structure coupling is benign if the fuselage first bending frequency is at least 60 Hz or the gyro path is filtered.** With a 150 rad/s servo and 15 ms delay the SAS loop gain at fuselage mode 1 is at most -10.5 dB (shell effective thickness 0.4 mm, 64 Hz). The 6 dB margin is lost without a notch if f1 falls below about 55 Hz. **Requirement R3: GVT-measured fuselage f1 at least 60 Hz, otherwise add a gyro low-pass or notch at f1.**
- **Elevons: no valid-regime flutter or reversal.** Elastic-to-rigid roll effectiveness stays at 0.94 or better at every Mach and altitude tested (no reversal). A piston-theory flutter point at Mach 0.92 sea level for hinge springs of 44 lbf-ft/rad (60 N-m/rad) or less lies outside the model's validity (subsonic) and is not credited; the quasi-steady line-load model shows none. A doublet-lattice check is the stated follow-up. **Requirement R4 (revised): see 3.6: a balanced hinge (arm 0.3 cf) is acceptable only with mass balance; datasheet free-play of 0.5 deg is acceptable on flutter grounds when the surface passes at k = 0.**
- **Placard recommendation R5:** Mach 1.3 above 10,000 ft, and a dynamic-pressure limit of 85 kPa (1,775 psf) below, which is Mach 1.09 at sea level. The previous assumption of Mach 1.2 at sea level (q = 102 kPa) is not supported by the fin margin once installation stiffness is considered.

## 2. Method

1. **Structure.** Each surface is a thin plate with lenticular thickness 4 (t/c) c xi (1 - xi), solved by Rayleigh-Ritz (polynomial basis, 25 terms, clamped at the exposed root) with Kirchhoff bending energy. The wing and fin use a CFRP/foam sandwich stiffness D = E_s t_s (h - t_s)^2 / (2 (1 - nu^2)); for the plate-twist term this equals the closed-box torsion stiffness 4 A^2 G t / s, so a sandwich skin pair is represented consistently in bending and torsion. The canard is solid CFRP. The fin includes the 0.6 mm spar-cap strip at 25 to 45 % chord. Mass is distributed skin + core + spar; the 0.26 kg of root fitting and hinge allowance sits at the root and does not enter the modes.
2. **Validation.** The Ritz modes reproduce the CalculiX homogeneous-equivalent models in analysis/revE_fea.json within 0.6 % (wing mode 1), 0.0 % (canard mode 1) and 0.2 % (fin mode 1); the first four modes agree within 5 % (Table 9.1).
3. **Aerodynamics.** Two quasi-steady models bracket the loads. (a) Corrected piston theory, dp = -2 rho a (w_t + kappa V w_x) with kappa = M / beta capped at 2.5 (Ackeret steady slope; Ashley and Zartarian 1956), run with and without a 3-D relief factor taken from the project lift-curve model (ssrc/stability.py). (b) A line-load strip model with the load at the Mach-dependent aerodynamic centre (0.25 chord subsonic to 0.50 supersonic) and the downwash sampled at the same point, using the 3-D lift slope. Neither includes apparent-mass or wake-lag terms.
4. **Solution.** Eigenvalues of (M p^2 + C p + K + Ka) q = 0, swept in airspeed at the matched density and sound speed of each altitude, 1 % modal structural damping (ASSUMED). V_f is the first speed where the maximum real part crosses zero.
5. **Transonic dip.** Quasi-steady theories miss the transonic dip. Modelled V_f is multiplied by 0.75 (ASSUMED from the drop of the AGARD 445.6 flutter-speed index near Mach 0.96; Yates 1988). The Martin screen (NACA TN 4197, with the 0.8 knock-down already used by ssrc/flutter.py) is reported unmodified.
6. **Requirement.** V_f at least 1.15 x V_D at each altitude, V_D = min(1.3 a, speed at q = 85 kPa) (MIL-A-8870C style 15 % speed margin).
7. **Static aeroelastics.** Divergence from det(K + Ka(V)) = 0 and control reversal from the static solution under a prescribed elevon deflection with line-load wing incidence feedback.
8. **Fuselage and SAS.** Free-free Euler-Bernoulli FE beam with lumped component masses (ssrc.mass), EI = E pi r^3 t_eff with t_eff = 0.4 to 1.2 mm (ASSUMED, drives f1 = 64 to 111 Hz). Loop gain from canard deflection to gyro rate includes a second-order servo (60 or 150 rad/s), 15 ms delay and the Rev E SAS rate gains from analysis/revE_results.json.

## 3. Results

### 3.1 Modal validation (TBL 9.1)

| Surface | Ritz f1/f2/f3/f4 (Hz) | CalculiX f1/f2/f3/f4 (Hz) | Max error |
|---|---|---|---|
| Wing (centreline root) | 277 / 670 / 809 / 1,202 | 275 / 677 / 828 / 1,246 | 3.5 % |
| Canard | 540 / 1,357 / 2,007 / 2,778 | 540 / 1,359 / 2,063 / 2,838 | 2.7 % |
| Fin (homogeneous equivalent) | 68.3 / 230 / 376 / 525 | 68.2 / 234 / 370 / 551 | 4.7 % |

Installed-layup panels (used in all flutter runs): wing exposed panel 377 / 970 / 1,223 Hz (clamped at fuselage radius 0.095 m, 0.216 kg per panel); fin 74.1 / 283 / 384 / 657 Hz (0.496 kg distributed); canard panel pitch mode 25 to 250 Hz for hinge springs 3.7 to 370 lbf-ft/rad (5 to 500 N-m/rad), first elastic mode 2.6 kHz. The CalculiX fin (68 Hz) was built with the default 0.9 mm skin; the actual layup (1.24 mm skins plus spar caps) gives 74 Hz.

### 3.2 Fin flutter (TBL 9.2, FIG 9.1 to 9.3)

| Case | Line-load model margin (SL / 10,000 ft) | Martin TN 4197 margin (SL / 10,000 ft) | Verdict at 1.15 |
|---|---|---|---|
| Nominal, f1 = 74 Hz | no flutter below M3 | 1.43 / 1.44 | pass |
| Installed 0.95 f1 (70 Hz) | no flutter | 1.35 / 1.37 | pass |
| 0.90 f1 (67 Hz) | no flutter | 1.28 / 1.30 | pass |
| 0.875 f1 (65 Hz) | 1.94 / no flutter | 1.25 / 1.26 | pass |
| 0.85 f1 (63 Hz) | 0.72 / 1.27 | 1.21 / 1.23 | fail (SL) |
| 0.80 f1 (59 Hz) | 0.73 / 0.62 | 1.14 / 1.15 | fail |
| 0.70 f1 (52 Hz) | 0.69 / 1.23 | 1.00 / 1.01 | fail |

Margins include the 0.75 transonic knock-down on the line-load result. The line-load failure at 0.85 f1 is a higher mode (about 250 Hz, torsion-like) crossing zero damping near Mach 1.0 to 1.1 (Fig 9.1, right), a signature of the transonic dip. Monte-Carlo over layup stiffness (log-normal, sigma 10 %), mass (sigma 5 %) and attachment ratio (uniform 0.70 to 1.00, N = 150): pass probability is 100 % (52 of 52 samples) when the installed ratio is at least 0.90, 86 % at 0.85 or higher, 67 % at 0.80 or higher and 45 % over the whole range. The attachment ratio is the controlling variable, so the GVT acceptance criterion in R1 is the design control.

### 3.3 Wing and elevon

- Wing exposed panel: no flutter or divergence in either aerodynamic model at 0, 4,900, 9,800 and 16,400 ft to Mach 4, at attachment stiffness down to 30 % (first mode 113 Hz), and with skin stiffness cut to 50 %.
- Elevon (25 % chord, 30 to 95 % of exposed span, hinge at 75 % chord, flap effectiveness tau = 0.61): elastic-to-rigid roll effectiveness is 0.997 at Mach 0.3, 0.975 at Mach 0.9 sea level and 0.944 at Mach 1.1, 10,000 ft. No reversal below 40 times the flight dynamic pressure.
- Elevon hinge-spring sweep: see R4. Flutter points reported by corrected piston theory at Mach 0.92 sea level are outside its validity and are listed as an unresolved item, not as a finding.

### 3.4 Canard (TBL 9.4, FIG 9.4)

Pivot fractions in the table below are of the centreline root chord (0.199 m); the exposed-panel MAC is 0.106 m with LE at x = 0.714 m. Worst-case hinge moment in MAC terms (10 deg, both panels, cp +/-0.07 MAC): 0.35 MAC 9.5 N-m, 0.45 MAC 5.2 N-m. CFD (revE_a3) gives canard lift only (57 N at 3 deg), not hinge moment; a canard-only moment extraction is needed to confirm cp(M).

| Pivot (fraction of root chord, x) | k_aero per panel at M0.3 / M0.9 / M1.1 / M1.3 (lbf-ft/rad) | Total hinge moment at 10 deg, M1.3, 10,000 ft | Note |
|---|---|---|---|
| 0.30 (0.68 m) | 3.4 / 22.8 / 45.0 / 74.9 | 26.2 lbf-ft (35.5 N-m) | baseline, servo too small |
| 0.50 (0.72 m) | 1.1 / 8.1 / 22.9 / 40.5 | 14.1 lbf-ft | positive at every Mach |
| 0.55 (0.73 m) | 0.6 / 4.4 / 17.5 / 31.9 | 11.1 lbf-ft | superseded: this is 0.15 MAC, see R2 |
| 0.65 (0.75 m) | -0.5 / -3.0 / 6.4 / 14.6 | 5.1 lbf-ft | negative subsonic: divergence below k_hinge / 0.0001 per kPa; needs zero free-play |

Divergence at a 0.65 pivot needs k_hinge / |k_aero/q| of dynamic pressure: 246 kPa for a 18 lbf-ft/rad (25 N-m/rad) hinge, 984 kPa for 74 lbf-ft/rad (100), against an 85 kPa limit. With free-play (k = 0) the 0.65 pivot floats to the stops at Mach 0.55, so the hinge needs a preloaded linkage or the 0.55 pivot. At the 0.30 and 0.55 pivots, no flutter or divergence for any k including 0.

### 3.5 Servo and SAS coupling (FIG 9.5)

Fuselage free-free bending at 60 % fuel: 64 / 150 / 292 Hz for t_eff = 0.4 mm, 84 / 198 / 386 Hz at 0.7 mm, 111 / 259 / 505 Hz at 1.2 mm. Worst-case loop gain at mode 1 (open loop, no notch): -10.5 dB (150 rad/s servo) and -26 dB (60 rad/s servo). Gain margin of 6 dB is lost when f1 drops below about 55 Hz without filtering (-6.8 dB at 55 Hz, -1.7 dB at 45 Hz, +6.5 dB at 32 Hz). At the dash points the rate gain is 0.004 or less, and the accelerometer-based alpha path is smaller still. Servo bandwidth (24 Hz) is well below the canard pitch mode (at least 25 Hz for k = 5 N-m/rad, 137 Hz at 150 N-m/rad).


### 3.6 Balanced hinges and free-play (elevon, rudder) (TBL 9.6)

Model: flap = last 25 % of local chord on the wing (elevon, 30 to 95 % exposed span) and last 30 % on the fin (rudder, 30 to 95 % span); rigid flap rotation about a spanwise hinge with spring k; hinge arm 0.5 cf (hinge at flap leading edge) or 0.3 cf (aero-balanced, hinge set back 0.2 cf); flap mass as the skin ("as built") or lead added ahead of the hinge until the static unbalance is zero. Free-play is represented as k = 0 (free-floating flap), the worst case at small amplitude; the describing-function stiffness ratio for half-width d at amplitude A is 1 - (2/pi)(asin(d/A) + (d/A) sqrt(1 - (d/A)^2)) (Woolston, Runyan and Andrews 1957): 0.0 at A = d, 0.61 at 2d, 0.87 at 5d. Margins include the 0.75 dip factor; piston values are valid only for M of at least 1.05.

| Surface, hinge arm, mass | Static unbalance (lb-in per panel) | Lead for zero unbalance (lb per panel) | Margin at k = 200 / 60 / 20 / 5 / 0 N-m/rad, sea level (piston, M of at least 1.05) |
|---|---|---|---|
| Elevon, 0.5 cf, as built | 0.0016 | 0.12 (55 g) | none / 1.59 / 1.60 / 1.65 / 1.67 |
| Elevon, 0.3 cf, as built | 0.00097 | 0.10 (44 g) | none / 1.20 / **1.12** / 1.20 / 1.22 |
| Elevon, 0.5 or 0.3 cf, balanced | 0 | 0.12 / 0.10 | none flutter at any k including 0 |
| Rudder, 0.5 cf, as built | 0.0044 | 0.36 (161 g) | none / 2.31 / 2.15 / 2.10 / 2.08 |
| Rudder, 0.3 cf, as built | 0.0026 | 0.23 (105 g) | 2.62 / 1.24 / **0.73** / **0.75** / **0.75** |
| Rudder, 0.5 cf, balanced | 0 | 0.36 | 1.52 at k = 200, none at k of 60 or less |
| Rudder, 0.3 cf, balanced | 0 | 0.23 | no flutter for k of 60 or less; 0.72 at k = 200 (model edge, see below) |

Findings.
1. **Aero-balancing the hinge (arm 0.3 cf) lowers the flutter margin of an unbalanced surface**: the elevon falls from 1.6 to 1.12 to 1.22 and the rudder from 2.1 to 0.73. It removes aerodynamic restoring stiffness from the flap mode. It is acceptable only with mass balance (static unbalance of about zero), which also removes the free-play sensitivity completely in this model: no flutter at k = 0. The mass cost is 44 g per elevon panel (88 g for the pair) and 105 g for the rudder. That is 0.19 kg against a Rev E margin of about 0.3 kg, so the lighter servo and the balance weight roughly cancel; a hinge arm of 0.5 cf needs less lead (55 g per elevon panel, 161 g rudder) only if full balance is wanted.
2. **Allowable free-play for flutter:** for every configuration that passes at k = 0 (elevon at 0.5 cf as built or balanced at either arm; rudder at 0.5 cf as built or balanced at k of 60 or less; rudder at 0.3 cf only if balanced) free-play does not reduce the flutter margin below 1.15 at any size, so the flutter-allowable free-play is not limited by this analysis and the datasheet backlash of 0.5 deg is acceptable. The wing thread's 0.1 deg placeholder is not needed on flutter grounds. Where the configuration fails at k = 0 (elevon 0.3 cf unbalanced, rudder 0.3 cf unbalanced) the allowable free-play is zero (preload the linkage) or the surface must be balanced.
3. **Keep the flap-mode frequency away from the fin first mode (74 Hz).** The balanced rudder at 0.3 cf with a very stiff hinge (k = 200) flutters at the model edge (M 1.05) because the flap mode falls near the fin bending mode; use a rudder hinge frequency at least 1.5 times the fin f1 or at most 0.7 times it, and let the GVT confirm.
4. Limits: the piston model starts at Mach 1.05; no subsonic flap buzz is covered (the line-load model shows none but has no apparent-mass term), and the canard is not part of this table (its pivot trade is in 3.4). Free-play also matters for SAS limit cycles (backlash inside the control loop), which is a control-design check for the avionics and SAS threads, not a flutter result; this analysis keeps the canard at 0.1 deg because a pivot behind the subsonic cp has slightly negative aero stiffness.

## 4. Requirements and verification

| ID | Requirement | Verified by |
|---|---|---|
| R1 | Installed fin f1 at least 67 Hz; fin root attachment at least 21,300 lbf-ft/rad bending | GVT (fin on airframe) |
| R2 | Canard pivot at 0.35 to 0.45 exposed MAC (x about 0.75 to 0.76 m); hinge spring at least 37 lbf-ft/rad (50 N-m/rad); free-play at most 0.1 deg | bench hinge test, GVT |
| R3 | Fuselage f1 at least 60 Hz, else gyro notch or low-pass at f1 | GVT, loop test |
| R4 | Elevon and rudder: static unbalance about the hinge at or below zero (lead 44 to 55 g per elevon panel, 105 to 161 g rudder) if the hinge arm is 0.3 cf; free-play at most 0.5 deg (datasheet) on flutter grounds; rudder hinge frequency outside 0.7 to 1.5 times fin f1 | bench, GVT |
| R5 | Placard M1.3 above 10,000 ft, q at most 85 kPa below | flight-test card, FTS limit |
| R6 | Re-run this model with measured GVT modes; require V_f at least 1.15 V_D | post-GVT update |

## 5. Open items

1. Doublet-lattice and CFD-coupled flutter checks (project CFD thread) for Mach 0.8 to 1.3; the transonic knock-down 0.75 is assumed.
2. Wing with the engine cut-out and real carry-through (structures thread); wing attachment was an idealised root spring.
3. Fin attachment stiffness from a real fuselage FE model; the 21,300 lbf-ft/rad requirement is for the idealised bending root spring (twist spring set to half).
4. Hinge servo and linkage stiffness data from the chosen servos; dynamic stiffness above servo bandwidth.
5. Fuselage t_eff and structural damping (1 %) are assumptions until GVT.
6. Elevon dimensions (25 % chord, 30 to 95 % span) are assumed; elevon hinge moment and mass-balance weight not sized.

## 6. Sources

- Martin, D. J., "Summary of Flutter Experiences as a Guide to the Preliminary Design of Lifting Surfaces on Missiles," NACA TN 4197, 1958 (via ssrc/flutter.py).
- Ashley, H. and Zartarian, G., "Piston Theory, a New Aerodynamic Tool for the Aeroelastician," J. Aeronautical Sciences 23(12), 1956.
- Lighthill, M. J., "Oscillating Airfoils at High Mach Number," J. Aeronautical Sciences 20(6), 1953.
- Yates, E. C. Jr., "AGARD Standard Aeroelastic Configurations for Dynamic Response I: Wing 445.6," AGARD-R-765, 1988 (NTRS 19880001820 lists the weakened-model frequencies 9.60, 38.17, 48.35, 91.54 Hz).
- MIL-A-8870C, Airplane Strength and Rigidity, Vibration, Flutter and Divergence (15 % speed margin).
- Bisplinghoff, Ashley and Halfman, Aeroelasticity, Dover, 1996 (divergence, reversal, typical-section theory).
