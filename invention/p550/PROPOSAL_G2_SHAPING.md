# Rev G.2 shaping proposal (consolidated, Euler-calibrated), round 8

PR #91, branch claude/project-thread-4s2e0y. Inputs: gear_kinematics_G2.json (forward-fold mains), CAD long OML, CFD Euler check of the first 2.7 m body. Code `invention/p550/mc/` (`fwd_run.py`, `bodyfwd.py`, `o1.py`), data `/mnt/project-files/invention/p550/bodyopt/`.

## 1. Calibration against Euler
The CFD thread ran my first 2.7 m body in axisymmetric Euler at M 1.05, 9 km: 96 N against 117 N for the G.0 body, −21 N. My area-rule code (SM 25) predicted −52 to −59 N for that change, so **the Euler-calibrated factor is 0.38 of my SM 25 deltas** (the coordinator's "about a third"). All savings below are SM 25 delta x 0.38. SM 10 deltas (3-5x larger) are not credible and are not used. The optimiser is exploiting detail that Euler does not reward, so I now treat the area rule as a ranking tool, not a predictor.

## 2. What the forward-fold gear does
Fairing as defined by the gear thread (x 1.13-1.78, 28 cm^2 pair, plateau about 1.22-1.62 around the wheel at 1.255 and the pivot at 1.585): Mach-cut +23 N (SM 25) against 110 N for the clean aircraft with spine, +9 N on the Euler basis. It is worse than O1 because the wheel sits in the stop zone where the area curve is already rising.
| Variant (CAD frame) | SM 25 delta | Euler basis |
|---|---|---|
| F0 gear-thread shape (tail ramp to 1.78) | +23 | +9 |
| F2 tail ramp lengthened to x 1.96 (about 20:1) | +17 | +6 |
| F3 tail to 2.12 (30:1) | +10 | +4 |
| F4 thin wheel (17 cm^2), tail to 1.96 | +7 | +3 |
| F5 nose ramp from 1.05, tail to 1.96 | +15 | +6 |
Recommendation: fairing F2 (nose 1.13, plateau 1.22-1.62 at 16.8 mm radial proud and 75 mm wide, tail 1.96); the rear ramp is free because nothing stows there. The rear end at 1.96 stays 0.2 m ahead of the fin roots (2.175). The thin wheel is worth another −3 N on the Euler basis, if the gear thread can qualify it.

## 3. Body radius table and length
Optimiser in the CAD frame (engine face 1.364 m, wing LE 1.6745 m, fin root 2.175 m, reheat envelope E, tank window 8.9 L geometric, F2 fairing area in the curve, engine casing floor):
| Case | Area rule SM 25 | vs CAD long + F2 fairing (127 N) | Euler basis |
|---|---|---|---|
| Reshaped, L 2.57 m | 115 N, fuel 7.3 L geo (short of 8.9) | −12 | −5 N |
| Reshaped, L 2.70 m (0.13 m plug) | 93 N, fuel 8.9 L | −34 | −13 N |
At 2.57 m the body cannot reach the 8.9 L tank volume without growing, so the 2.57 m profile in `radius_CADframe_L257_fwdfold_sm25.csv` is volume-short by 1.6 L: it is a drag-optimal shape, not a feasible one. The 2.7 m profile (`radius_CADframe_L270_fwdfold_sm25.csv`) meets the volume.
Radius (mm) at L 2.70 m: x 0: 40.0 | 0.27: 56.0 | 0.54: 72.2 | 0.81: 85.6 | 1.08: 97.0 | 1.22: 101.2 | 1.35: 101.1 | 1.49: 99.9 | 1.62: 99.6 | 1.75: 93.5 | 1.89: 90.1 | 2.02: 83.9 | 2.16: 76.0 | 2.29: 68.0 | 2.43: 61.2 | 2.56: 59.8 | 2.70: 59.8. Engine face 1.494, wing LE 1.8045, fin root 2.305 in this frame (everything aft of the plug moves 0.13 m).

## 4. Is 2.7 m worth it?
Length alone (2.57 to 2.70 with the same fairing): −21 N SM 25, **−8 N on the Euler basis**.
- Mass: +0.05 to +0.08 kg (0.13 m of 0.4 m circumference skin at 0.55 kg/m^2 = 0.03 kg, duct liner 0.014 kg, frames and wiring 0.02 kg). At the project's 11 points of joint probability per 0.25 kg that is about 3 points.
- Plug location: put it between the canard (0.55-0.83) and the wing, at x about 1.0, so the nose gear (0.45), canard and avionics stay. Masses aft of the plug move 0.13 m; the CG relative to the wing and mains moves forward by about 0.02 m (bill: full 1.494 m, empty 1.653 m, 5 kg fuel at 0.91 m); nose load stays 14 % full and 1-3 % empty (limit 20 %). The canard-to-wing arm grows 0.13 m: the stability thread must recheck trim and the canard size.
- Tail strike: unchanged for a nose plug (main-to-tail distance is the same: scrape 14.9 deg at the fin tip, 18.7 deg at the body). A tail extension instead would cut the body scrape from 18.7 to 16.4 deg.
- Dash value: about 8 N, worth roughly 8 points at 1 point per N (360 to 320 N moved the dash 40 points).
Verdict: marginal (about +8 points for about −3 points of mass, plus a CAD re-flow of everything aft of the plug). **Adopt 2.57 m with the F2 fairing now; hold 2.7 m as an option that 3-D Euler must justify (the CFD thread is running it).** The volume shortfall at 2.57 m must then come from the existing 10-12 mm bump, not from the profile.

## 5. Fins and the rest
- Fin sweep (E1): tip LE x = 2.175 + 0.292 tan(L) for L = 40 deg (2.420) and 45 deg (2.467); expected −10 to −14 N of the 22 N fin drag. This is a physical argument (normal Mach of the leading edge 0.999), not an area-rule number, so it is not calibrated by the 0.38 factor. Fin position is unchanged (root x 2.175-2.317).
- Thickness (E2) and root fillet (E3) as in REPORT_P550_O1.md.

## 6. Predicted saving (Euler basis) and what CFD must confirm
| Item | N |
|---|---|
| Forward-fold fairing F2 vs none | +6 |
| Body reshaped at 2.57 m (vs CAD long) | −5 |
| 2.7 m plug (option) | −8 |
| Thin wheel (option) | −3 |
| Fin sweep 40-45 deg (E1, unconfirmed) | −10 to −14 |
| Thickness x 0.75 (E2, unconfirmed) | −15 to −30 |
Net external cost of the gear with shaping is about +1 N at 2.57 m, inside the 20 N budget; shaping cannot supply the 40 N off the clean aircraft (it gives −5 to −13 N); that has to come from E1 and E2. CFD must confirm: (1) the fairing F2 against none in 3-D (+6 N expected); (2) 3-D Euler of the 2.7 m body against the CAD long body; (3) E1 and E2.

## 7. Limits
Area-rule tool calibrated on one Euler point (factor 0.38, uncertain by at least ±0.15); the CAD-frame optimiser is not re-validated by Euler at 2.57 m; fairing lofts are area-equivalent sectors (azimuth 45 deg assumed); the volume numbers do not include the 0.8 L CAD deductions beyond the 8.9 L target.
