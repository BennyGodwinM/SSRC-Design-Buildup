# SSRC-1 Rev E: GVT and flutter-clearance plan, detail update (DLM-based)

STATUS: DRAFT, 2026-12-18. Extends `aeroelastics/GVT_PLAN.md` (still the master); this file replaces its Section 5 acceptance table and Section 7 envelope-expansion rules with values traced to the FE-calibrated doublet-lattice analysis (`REPORT_DLM.md`, requirement IDs F1 to F9).

## 1. What changed from the screening plan

| Item | Screening plan | This update | Why |
|---|---|---|---|
| Wing exposed-panel f1 | 377 Hz (Ritz, 0.55 mm skins) | **209 Hz** (wingstruct FE, 8-ply skin on foam) | structures thread FE is the design; the Ritz model was 4x too stiff in EI |
| Fin f1 clamped / installed | 74 / 67 Hz | **89.7 / 80.7 Hz** (fin FE; installed from fuselage FE root K = 53.7 kN-m/rad in series with the 810 kN-m/rad joint) | fin and fuselage FE results (PR #28, PR #23) |
| Canard | 2.6 kHz, pivot 30 % root chord | **1.73 kHz**, pivot x = 0.757 m (0.41 exposed MAC), about 2 in exposed per side | canard thread (PR #35) |
| Fuselage f1 | 64 to 111 Hz (assumed t_eff) | **58.6 Hz** (fuselage FE, lean2 design) | below the 60 Hz floor of the SAS note, see F6 |
| Flap hinge requirement | k at least 37 / 150 lbf-ft/rad | by **mass balance and frequency separation**, see F3 to F5 | DLM shows subsonic flap-wing coalescence and flap divergence |

## 2. Pre-test analysis to freeze before the test

1. Fix the DLM correlation model: `python3 aeroelastics/dlm/run_dlm.py 0 1` and `run_dlm6.py` with the measured frequencies. Surfaces enter through `modes.py` (E_scale per surface solved so the Ritz f1 equals the FE or measured value).
2. Pre-test mode table (target values from FE, Hz): fin 89.7 / 342 / 465 clamped (installed 80.7 / 307 / 374); wing 209 / 440 / 577 / 970 (elevon hinge stiff); canard exposed panel 1,726 / 2,924; canard pitch mode 222 Hz at hinge K = 50 N-m/rad of the pair to 545 Hz at 300 (analysis/canard/sizing.json); fuselage 58.6 / 123 / 230 Hz (free-free, 60 % fuel).
3. Pre-test MAC check: compute the MAC between FE shapes (wingstruct/out/modal_modes.json, fin/results) and measured shapes at the accelerometer points; accept MAC at least 0.85 for modes used in the flutter model (fin 1 to 3, wing 1 to 3, fuselage 1).

## 3. Test matrix

| Run | Configuration | Fuel | Servos | Purpose | Criteria |
|---|---|---|---|---|---|
| G1 | fin, wing panel, canard panel, elevon on bench (clamped root plates) | none | n/a | clamped baselines, hinge stiffness, free-play | compare Table 1; hinge k and play per F3 to F5 |
| G2 | complete airframe, engine inert | 60 % | powered, holding | modes 1 to 6 per surface | F1, F2, F6, F7 |
| G3 | same | 60 % | unpowered | linkage-only stiffness | no mode below G2 minus 10 % |
| G4 | same | 15 % | powered | landing mass case | fuselage f1 shift, SAS coupling |
| G5 | G2 with 0.5 and 2 lbf rms random, 5 amplitudes stepped sine | 60 % | powered | amplitude dependence, free-play signature | frequency rise with amplitude at most 3 % |
| G6 | structural coupling test with SAS running | 60 % | closed loop | loop margin at fuselage f1 | at least 6 dB all modes below 200 Hz |

Accelerometers: 24 triaxial (as the master plan). Added: two per elevon outboard end (to see flap rotation and wing torsion apart), and one at each servo case (servo-on stiffness).

## 4. Acceptance criteria (replaces master Section 5)

| ID | Quantity | Predicted | Accept | Action if outside |
|---|---|---|---|---|
| F1 | Fin installed f1 | 80.7 Hz (FE series K) | at least 67 Hz (0.75 of 89.7 Hz clamped; DLM margin about 1.9 at 0.75) | stiffen aft bulkhead pair / root joint; re-run DLM with measured f1 |
| F2 | Fin f2, f3 | 307 / 374 Hz installed | within 10 % | update model |
| F3 | Elevon flap-mode frequency (servo-on, mass-balanced) | 190 to 460 Hz depending on k | must lie outside 0.7 to 1.5 times the wing 1B frequency (about 125 to 310 Hz if the wing reads 209 Hz), or the elevon static unbalance at or below 0 | add balance lead, stiffen linkage |
| F4 | Elevon static unbalance about the hinge | 0.0003 to 0.001 kg-m as built at arms 0.10 to 0.30 | at most 0 (lead 35 g per panel at arm 0.10, 85 g at arm 0.30, per the lattice model) | add lead and re-weigh |
| F5 | Hinge free-play (elevon, rudder, canard) | 0.5 deg datasheet | elevon and rudder at most 0.5 deg if F4 holds, canard at most 0.05 deg (canard thread) | re-shim, preload |
| F6 | Fuselage f1 | 58.6 Hz | at least 55 Hz with the SAS gyro filter set per `ae_beam` loop; at least 60 Hz without a notch | notch at measured f1 |
| F7 | Wing 1B (installed) and pivot-panel mode | 225.5 / 167.4 Hz (PR #43 FE, 12 plies); 188 / 167 Hz at 8 plies | wing 1B at least 150 Hz and at least 1.1 x the pivot-panel mode (DLM: 6-ply wing 1B 159 Hz flutters) | wing attachment study, restore plies |
| F10 | Tip-fin pairs (if adopted): wing modes with fins | about 94 / 161 Hz (rigid-root model), margin 4.5; PR #40 FE-coupled 3.4 to 4.0 | wing modes measured with real fins; DLM re-run with FE-coupled model before any flight | check attachment stiffness, stiffen wing |
| F8 | Modal damping, modes 1 to 4 | 1 % assumed | at least 0.5 % | re-run with measured damping |
| F9 | Flap hinge stiffness servo-on (elevon), subsonic flap divergence | aero negative stiffness 0.00035 m3 x q at arm 0.10 | k at least 1.5 x q_max x 0.00036 = 35 N-m/rad (26 lbf-ft/rad) at q = 64 kPa (M0.95 SL) for the arm 0.10 elevon per full panel | stiffer servo or linkage |

## 5. Free-play measurement fixture

Torque arm and dial gauge per master plan; add a two-sided measurement: apply 0 to +/-2 lbf-ft in 0.2 lbf-ft steps, record angle hysteresis at the surface tip; free-play is the width of the dead band at zero load, stiffness is the slope outside it. Repeat servo-on (holding, closed position loop) and servo-off. Free-play in the elevon is acceptable on flutter grounds only with F4; the limit-cycle amplitude of an unbalanced surface with free-play half-width d is about 2.5 d (describing-function stiffness ratio below 0.5 for A/d below 2.5).

## 6. Flight-flutter envelope expansion (replaces master Section 7)

The DLM covers Mach 0.3 to 0.95 only (tip fins: margin 4.5, F10, screening) and has no shock dynamics, so the transonic dip and flap buzz are covered by flight test.

1. Altitude first: 10,000 ft (q at M0.95 is 38 kPa, 5.5 psi), then 5,000 ft (q at M0.95 about 52 kPa), then sea level (64 kPa at M0.95). Never open sea-level above M0.95 before the 10,000 ft run to M1.1 is complete and reviewed.
2. Step Mach 0.05 to 0.80, 0.02 from 0.80 to 1.05, 0.05 above; dwell 10 s at each point.
3. Excitation: canard doublet (0.5 deg, 40 ms) and swept sine (10 to 400 Hz, 0.2 deg) from the SAS; elevon and rudder pulse (0.3 deg) at 0.90 and above to excite the flap modes directly.
4. Track modal frequency and damping of fin 1, wing 1B, fuselage 1 and each flap mode and compare with the predicted tracks in `dlm_tracks.json` (Fig 9.15). Extrapolate flutter speed with the Zimmerman-Weissenburger flutter margin. **Abort** if any tracked damping falls below 0.8 %, falls to less than half the predicted track, or the extrapolated V_f is below 1.15 x the next target speed (1.53 x if the extrapolation uses subsonic points only, 1.15 / 0.75 transonic knock-down).
5. Buzz watch: any flap oscillation at the flap-mode frequency with constant amplitude (a limit cycle, not a decay) between Mach 0.85 and 1.05 is a stop condition, since buzz is shock-driven and outside the DLM.
6. Between flights: fin root bond inspection, free-play of each hinge (F5), tap-test fin f1 (at least 67 Hz), flap-mode frequency tap test, weigh balance lead.

## 7. Sources

- Albano, E. and Rodden, W. P., "A Doublet-Lattice Method for Calculating Lift Distributions on Oscillating Surfaces in Subsonic Flows," AIAA J. 7(2), 1969.
- MIL-A-8870C; MIL-F-9490D (structural coupling).
- Zimmerman, N. H. and Weissenburger, J. T., "Prediction of Flutter Onset Speed Based on Flight Testing at Subcritical Speeds," J. Aircraft 1(4), 1964.
- Ewins, D. J., Modal Testing, 2nd ed., 2000.
