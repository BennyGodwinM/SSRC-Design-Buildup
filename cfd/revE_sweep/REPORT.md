## 1. Scope and method

Full-aircraft inviscid (Euler) CFD of the Rev E canard-delta, run with OpenFOAM v1912 (ESI) `rhoCentralFoam` (Kurganov central-upwind flux, vanLeer reconstruction, second order; first order for the first 6 ms of the impulsive start). Altitude 9,843 ft (3,000 m) ISA; Mach 1.1 unless stated. Reference quantities: S_ref 2.69 ft2 (0.25 m2), c-bar 19.0 in (0.4835 m), b 24.9 in (0.6325 m); moments about the dash CG x = 79.0 in (2.0066 m) from the nose, nose-up positive. Raw moments are also stored about the nose, so any other CG can be applied later.

* Mesh: snappyHexMesh, 252-256 thousand cells, surface cells 0.49 in (12.5 mm), refinement boxes to 0.5 in around the airframe. The closed body is the inlet-subtracted equivalent body; wing, canard and fins are closed solids unioned to it (`geom.py`).
* The freestream direction sets alpha and beta; the aircraft does not move. Far-field patches are `inletOutlet`.
* **Euler pressure forces only.** There is no skin friction, inlet additive drag, base drag or jet in these numbers. Use them for increments, derivatives and component splits, not as a drag total.
* Force and moment extraction: pressure integrated on the `aircraft` patch from `foamToVTK`; patch split by position (body, canard, wing, up fin, down fin).
* The database is `results/runs.jsonl` (one row per run, last three written times kept for the spread), `results/history_*.json` (force history, 56 ms runs), `results/database.json` (derivatives), and `results/canard_hinge.json`.

## 2. Convergence in time (important)

At alpha = 0 the solution settles in 20 ms. Any change of attitude needs about 50 ms (about 5.5 body-lengths of flow) to settle. A 16 ms restart at alpha = 4 overestimated CL by 14 % (0.166 against 0.145 converged) and Cm by a factor of 1.8 (-0.030 against -0.017); a single 20 ms run from an impulsive start behaves the same way. The 56 ms histories are in `results/history_*.json`. Cases mapped from the baseline (control surfaces, tip-fin variants, canard-off, winner geometry) ran 36 ms; for those, increments against the baseline are reliable to about 3 % and absolute CL/Cm to about 0.01.

## 3. Results at Mach 1.1 (3 km)

Centre-fin Rev E (converged, 56 ms): CL_alpha 2.56 per rad; Cm_alpha -0.893 per rad; neutral point 85.6 in (2.175 m); static margin +35 % MAC; alpha-0 offsets CL -0.033, Cm +0.044. Alpha 8 deg: CL 0.372, Cm -0.118, CD 0.086. Sideslip: CY_beta -2.12, Cl_beta -0.565, Cn_beta +1.12 per rad (Cl_beta agrees with the model's -0.54 within 5 %).

Canard off: neutral point 87.5 in (2.221 m), static margin +44 %. The canard moves the neutral point forward 1.8 in. Canard +10 deg (TE down): dCm +0.044 on the centre-fin baseline, +0.058 on the tip-fin winner; dCL only +0.015 and +0.002, so at dash the canard is a pitch-moment device and not a lift device.

Tip-fin winner (up/down fin pairs at 70 % span, root limited to the aft 60 % of the local wing chord, 3.0 % t/c; params/tipfins_variants.json `b_aft60`): neutral point 83.9 in (2.131 m), static margin +26 %, CL_alpha 2.72 per rad. Sideslip: CY_beta -1.68, Cl_beta -0.19, Cn_beta +0.43 per rad: the dihedral effect falls to about a third of the centre-fin value and the directional stiffness to 38 %. Elevons (both TE down 10 deg): dCL +0.071, dCm -0.089 (-0.51 per rad), dCD +0.0087. Differential elevon (each surface 10 deg, right down, left up): Cl -0.0198, so Cl_da -0.114 per rad of each surface (-0.057 per rad of the full 20 deg difference); Cn_da about +0.001 per rad.

Drag (Euler pressure drag, alpha 0, lbf with N in parentheses): centre fin 127 (564); tip fin 4.5 % t/c 149 (662); 3.5 % 137 (611); 3.0 % 132 (585); variant a (taper 0.20) 144 (642); variant b (aft 60 %) 136 (606); variant c (a at 3.5 %) 133 (592); variant b at 3.0 % 120 (534). The tip-fin penalty is mostly wing interference (wing patch 140 N at 4.5 % against 66 N for the centre-fin wing, the latter from the 20 ms snapshot of the baseline; its fin patch was 111 N); limiting the fin root to the aft 60 % of the chord cuts it, and thinning the fin cuts the fin patches.

Canard hinge moment and centre of pressure (centre-fin baseline): the canard CP is at 0.57-0.62 MAC for alpha -2 to 8 deg and 0.65 MAC with the canard at +10 deg, so a pivot at 0.35-0.45 MAC sees a nose-down hinge moment of Ch about -0.03 to -0.04 (`canard_hinge.json`).

## 4. Caveats and open items

* Euler only: no boundary layer, so shock-boundary-layer effects, friction and base drag are missing. Absolute drag must come from the engineering model.
* The 36 ms mapped cases are not as converged as the 56 ms baseline runs (section 2).
* Mesh-convergence study (coarse/medium/fine) is still open; the 12.5 mm surface mesh matches the earlier Rev D-E work, and the earlier fin-on-cylinder study showed 6 % change with a halved cell size.
* Low-speed high-alpha (M0.15, alpha 10-30 deg), where canard stall and vortex lift matter, is not covered here: compressible Euler at M0.15 is too stiff and has no separation physics, and needs a RANS solver; it is queued after the transonic work.
* Mach 1.02 and 1.2 were left to the aero-calibration thread, using the same force pipeline.
