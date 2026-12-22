# Canard check for Rev F.2 (area toward 0.068 m2), 2026-12-22

Basis: Rev E canard thread sizing (`analysis/canard/sizing.json`, S = 0.035 m2, CFD x1.3 hinge-torque uncertainty, Volz DA 26 5.0 N.m peak / 2.7 rated, 10 x 8 mm 17-4PH shaft, SKF 61800 x4). Geometric scaling at fixed shape (AR 1.8, taper 0.4, same pivot at 0.41 exposed MAC): load per panel x S/0.035, arm x sqrt(S/0.035), hinge torque x (S/0.035)^1.5, panel mass x S/0.035, shaft and housing mass x sqrt. These are first-order scalings of a CFD-derived load table, not a rerun: the CFD cases (body interference, CP at M0.8-1.3) must be repeated on the F.2 geometry. `out/canard_F2_scaling.json`.

| Canard area (m2) | Shaft vm (MPa) / MS | Bearing R (N) / MS (C0 585 N) | Hinge torque mission / 6 deg / 10 deg (N.m) | Peak/mission | Deflection at servo peak 5.0 N.m (deg) | Mass delta (kg) |
|---|---|---|---|---|---|---|
| 0.045 (F.1) | 170 / +5.3 | 195 / +2.0 | 1.50 / 2.95 / 4.17 | 3.3 | 10.2 | +0.024 |
| 0.055 | 229 / +3.7 | 238 / +1.5 | 2.02 / 3.98 / 5.64 | 2.5 | 7.5 | +0.048 |
| 0.068 | 315 / +2.4 | 295 / +0.98 | 2.78 / 5.47 / 7.75 | 1.8 | 5.5 | +0.076 |
Mass delta is against the E.6 canard (0.035 m2) line in the canard thread (0.416 kg total): panels +0.039, shaft +0.014, housings +0.018 at 0.068 m2.

## Findings at 0.068 m2
- Shaft and bearings survive unchanged hardware (MS +2.4 and +0.98 on ultimate); the bearing is the first to go, so use two 61801-class (12 x 21 x 5) bearings or keep four and accept MS +0.98.
- The DA 26 stops being enough at the structural corners: 6 deg at M1.1 needs 5.5 N.m (peak 5.0) and the 10 deg flutter-check case 7.7 N.m. Mission torque (2.8 N.m) is still within 1.8x peak. Options: (a) schedule the deflection to under 4.4 deg above 50 kPa (5.0 N.m / 1.25 factor = 4.0 N.m at 0.91 N.m per deg), costs pitch authority at the dash; (b) split servo (one DA 26 or HV70-class per panel, tied by the pivot shaft) +0.27 kg for a DA 26 (HV70 mass to be confirmed with avionics, tracker V5 assumes lighter); (c) move the pivot aft by 0.02 m of exposed MAC to cut the supersonic arm, which raises the subsonic nose-up arm: needs the CFD table at F.2.
- 20 deg low-q (about 2.3 kPa at 119 kt): normal force about 70 N per panel at CL 0.9, arm to pivot about 0.024 m, torque about 3.4 N.m total on the shaft, below peak (SF 1.47). The shaft torsion (10 x 8 mm) is 47 MPa at 5.5 N.m: no problem. Panel tip deflection and the 1.5 mm foam-sandwich panel skin under 20 deg need the flutter and bending recheck at the larger span (the exposed span grows to 0.14 m; hinge-to-tip stiffness falls roughly with span cubed).
- Mass recommendation: +0.076 kg for hardware at 0.068 m2 and +0.27 kg if the servo is split with a DA 26 (total +0.35 kg); with option (a) only +0.076 kg.
