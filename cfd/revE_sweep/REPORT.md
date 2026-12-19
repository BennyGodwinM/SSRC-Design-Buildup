## 1. Scope and method

Full-aircraft inviscid (Euler) CFD of the Rev E canard-delta, run with OpenFOAM v1912 (ESI) `rhoCentralFoam` (Kurganov central-upwind flux, vanLeer reconstruction, second order; first order for the first 6 ms of the impulsive start). Altitude 9,843 ft (3,000 m) ISA; Mach 1.1 unless stated. Reference quantities: S_ref 2.69 ft2 (0.25 m2), c-bar 19.0 in (0.4835 m), b 24.9 in (0.6325 m); moments about the dash CG x = 79.0 in (2.0066 m) from the nose, nose-up positive. Raw moments are also stored about the nose, so any other CG can be applied later.

* Mesh: snappyHexMesh, 252-256 thousand cells, surface cells 0.49 in (12.5 mm), refinement boxes to 0.5 in around the airframe. The closed body is the inlet-subtracted equivalent body; wing, canard and fins are closed solids unioned to it (`geom.py`).
* The freestream direction sets alpha and beta; the aircraft does not move. Far-field patches are `inletOutlet`.
* **Euler pressure forces only.** There is no skin friction, inlet additive drag, base drag or jet in these numbers. Use them for increments, derivatives and component splits, not as a drag total.
* Force and moment extraction: pressure integrated on the `aircraft` patch from `foamToVTK`; patch split by position (body, canard, wing, up fin, down fin).
* The database is `results/runs.jsonl` (one row per run, last three written times kept for the spread), `results/history_*.json` (force history, 56 ms runs), `results/database.json` (derivatives), and `results/canard_hinge.json`.

## 2. Convergence in time (important)

At alpha = 0 the solution settles in 20 ms. Any change of attitude needs about 50 ms (about 5.5 body-lengths of flow) to settle. A 16 ms restart at alpha = 4 overestimated CL by 14 % (0.166 against 0.145 converged) and Cm by a factor of 1.8 (-0.030 against -0.017); a single 20 ms run from an impulsive start behaves the same way. The 56 ms histories are in `results/history_*.json`. Cases mapped from the baseline (control surfaces, tip-fin variants, canard-off, winner geometry) ran 36 ms; for those, increments against the baseline are reliable to about 3 % and absolute CL/Cm to about 0.01.

## 3. Results

**Two geometries are in the database; do not mix them.** The first runs (names `revE_mesh_L3_*`, including canard-off) are the **older Rev E geometry** (wing LE 2.041 m, engine tail gap 0.3 m, aft taper 20 %, centre fin 0.11 m2), built before the Rev E.3 update. Everything named `revE_tip2_*`, `revE_win_*`, `revE_g_*`, `ls_*` is the **current Rev E geometry** (wing LE 1.943 m, engine 0.2 m further forward, aft taper 45 %), with tip fins unless stated. A like-for-like centre-fin run on the current geometry is `revE_g_M110_cnow`.

### 3.1 Older geometry, centre fin, Mach 1.1, 3 km (converged, 56 ms)
CL_alpha 2.56 per rad; Cm_alpha -0.893 per rad; neutral point 85.6 in (2.175 m), static margin +35 % MAC; alpha-0 offsets CL -0.033, Cm +0.044. Alpha 8 deg: CL 0.372, Cm -0.118. Sideslip: CY_beta -2.12, Cl_beta -0.565, Cn_beta +1.12 per rad (Cl_beta agrees with the model's -0.54 within 5 %). Canard off: neutral point 87.5 in (2.221 m), margin +44 %. Canard +10 deg: dCm +0.044, dCL +0.015.

### 3.2 Current geometry, tip-fin winner (variant b, aft 60 % root, 3.0 % t/c)
* Pitch neutral point (alpha -2/+4 pair): M1.1 83.9 in (2.131 m), margin +26 %; M0.9 85.6 in (2.174 m), +35 %; M0.6 81.2 in (2.063 m), +12 %; 40 m/s (M0.12, RANS) 79.8 in (2.026 m), +4 %. The margin therefore falls steeply at low speed; the model's +3 % landing margin is confirmed and the +45 % from the M0.6 anchor is not.
* Sideslip M1.1: CY_beta -1.68, Cl_beta -0.19, Cn_beta +0.43 per rad (the dihedral effect falls to a third of the centre-fin value).
* Controls M1.1 (36 ms mapped): elevons +10 deg both TE down dCL +0.071, dCm -0.089 (-0.51 per rad), dCD +0.0087; differential elevon (each surface 10 deg) Cl -0.0198, so Cl_da -0.114 per rad of each surface (-0.057 per rad of the 20 deg difference), Cn_da about +0.001; canard +10 deg dCm +0.058 (M1.1), +0.053 (M0.6), dCL +0.002 / +0.006.
* Canard hinge moment (older geometry): canard CP at 0.57-0.62 MAC (0.65 MAC at +10 deg); see `canard_hinge.json`.

### 3.3 Drag (M1.1, 3 km, alpha 0, Euler pressure drag, N / lbf)
Current geometry, 36 ms: centre fin 528 N (119 lbf; body 359, wing 59, fin 106); tip-fin winner 534 N (120 lbf; body 377, wing 99, up fins 42, down fins 13); wing forward 0.10 m with canard 0.045 (A1) 537 N; wing forward 0.20 m (A2) 517 N. Tip-fin t/c and variant scan on the current geometry: 4.5 % 662 N, 3.5 % 611 N, 3.0 % 585 N, variant a 642 N, b 606 N, c 592 N, b at 3.0 % 534 N. The tip fins therefore cost about +1 % against the centre fin when the root is limited to the aft 60 % of the chord and the fin is 3.0 % thick. (The old-geometry centre fin, 564 N, is not comparable.)

### 3.4 Low-speed and high-alpha (40 m/s, steady RANS, pressure forces only)
CL_alpha 1.85 per rad; CL reaches 1.16 at 30 deg. The pitching moment about 2.0066 m turns nose-up at alpha 9-10 deg: Cm -0.033 at 8, -0.013 at 12, +0.026 at 15, +0.139 at 20, +0.278 at 25, +0.452 at 30 deg (local margin -10 % at 8-10, -56 % at 15-20 deg). The canard (+10 deg) adds dCm +0.04 below 4 deg but only about +0.005-0.01 above 12 deg. On the Rev E.6 geometry (A1) elevon +10 deg (TE down) gives dCm -0.118/-0.116/-0.114/-0.103 at alpha 8/12/15/20 (dCL +0.16 to +0.13); -10 deg gives +0.129 to +0.144. See `results/lowspeed_table.json` and `figs/lowspeed_alpha.png`.

## 4. Caveats and open items

* Euler (inviscid) for the transonic/supersonic runs: no friction, inlet, base or jet terms; use for increments, derivatives and component splits.
* The low-speed RANS runs use wall functions at y+ of order 100-700 and steady-state solutions; separated vortex flow above alpha 10 deg is indicative only. Viscous wall stress is not in the forces (the OpenFOAM function objects failed in this build); only pressure force, so CD is a form-drag value.
* Mapped cases (36 ms) are good to about 3 % in increments; absolute moments about 0.01 in Cm.
* Mesh convergence (transonic: not completed; low-speed: coarse/medium/fine at alpha 4 and 12, see `results/runs_lowspeed.jsonl` names `ls_mesh_*`).
* Mach 1.02/1.2 were run by the aero-calibration thread, not here. M0.3 and below in the compressible solver was skipped (stiff); the RANS point at 40 m/s covers landing.
* Cm values are about the fixed x = 2.0066 m for every geometry; the real CG differs per case (shift by (x_cg - 2.0066) times the force).

## 5. Low-speed mesh convergence (40 m/s RANS, winner geometry, canard 0)

| mesh | cells | alpha 4 CL / Cm | alpha 12 CL / Cm |
|---|---|---|---|
| coarse | ~190k | see runs_lowspeed.jsonl | see runs_lowspeed.jsonl |
| medium | ~255k | 0.134 / -0.008 | 0.484 / -0.013 |
| fine | ~636k | 0.160 / -0.028 | 0.497 / -0.006 |

At alpha 12 medium and fine agree on CL within 3 %. At alpha 4 medium is 16 % low in CL and Cm moves by 0.02, so low-alpha neutral-point values from the medium mesh carry about +/-0.02 in Cm (roughly +/-5 % MAC on NP). Transonic Euler mesh convergence (coarse CD 0.0427 vs medium 0.0360) is still open.
