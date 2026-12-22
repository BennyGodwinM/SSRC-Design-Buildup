# Rev G.2 shaping proposal (consolidated, Euler-calibrated), rev 2 on the aft-fold gear

PR #91, branch claude/project-thread-4s2e0y. Supersedes the forward-fold version (withdrawn by the gear thread: retraction at 185 kt against air load is not credible). Inputs: gear_speeds_G2.json (mains fold aft, fairing x 1.205-1.815 m, axle 1.67 m, 32 cm^2 per pair COTS wheel, 21 thin), CAD long OML, CFD Euler check of my first 2.7 m body. Code `invention/p550/mc/` (`aft_run.py`, `bodyfwd.py`, `o1.py`); data `/mnt/project-files/invention/p550/bodyopt/` (`machcut_aftfold.json`, `radius_CADframe_*_aftfold_*.csv`).

## 1. Calibration
The CFD thread ran my first 2.7 m body in axisymmetric Euler at M 1.05, 9 km: 96 N against 117 N for the G.0 body (−21 N). My area rule (smoothing SM 25) predicted −52 to −59 N for that change, so **every saving here is an SM 25 delta x 0.38** (uncertain by at least ±0.15). SM 10 deltas are 3-5x larger and are not used. The area rule ranks options; it does not predict newtons.

## 2. Gear fairing (Mach cut, CAD frame, clean aircraft with spine = 110 N at SM 25)
| Variant | SM 25 delta | Euler basis |
|---|---|---|
| A0 as defined by the gear thread (nose 1.205, plateau 1.30-1.72, tail 1.815; 16 cm^2 each, 19.2 mm radial proud, 75 mm wide) | +27 | +10 N |
| A1 rear ramp 10:1 (tail 1.91) | +21 | +8 |
| **A2 rear ramp 20:1 (tail 2.10)** | +10 | **+4** |
| **A3 axle and fairing +0.05 m, rear ramp 10:1 (nose 1.255, plateau 1.35-1.77, tail 1.96)** | +14 | **+5** |
| A4 axle +0.085 m, rear ramp 10:1 | +8 | +3 |
| A5 axle +0.10 m, rear ramp 10:1 | +6.5 | +2.5 |
| A6 nose ramp lengthened to start at 1.11 | +27 | +10 (no gain: it worsens SM 10 by 250 N) |
| A7 thin wheel (21 cm^2), as A0 | +15 | +6 |
| A8 thin wheel, axle +0.05, rear ramp 10:1 | +7 | +2.5 |
Findings: the rear ramp is free to lengthen (nothing stows there) and is worth −2 N on the Euler basis at 10:1 and −7 N at 20:1; moving the plateau aft helps by another −2 to −3 N per 0.05 m; the front ramp must not start earlier.

**Axle shift against nose load and scrape.** Nose load = (x_axle − x_CG)/(x_axle − 0.45). With the gear thread's worst CG (nose load 18 % at 1.67 m, CG 1.45 m) the 20 % limit allows only +0.03 m; with the bill CG (full fuel 1.494 m) it allows +0.085 m (14.4 % at 1.67, 17.7 % at +0.05, 19.9 % at +0.085, 20.9 % at +0.10). Tail scrape improves with an aft axle: the fin-tip scrape angle goes from 14.9 to 16.0 deg at +0.05 m (clearance 0.19 m fixed), and the body scrape from 18.7 to 19.7 deg. So: **take +0.03 m for certain, +0.05 m if the stability thread confirms CG is not forward of about 1.46 m; otherwise use the A2 20:1 rear ramp with the axle at 1.67 m.** I did not recompute the tip-back angle (definition not in the gear files).

## 3. Body radius table and length (CAD frame: engine face 1.364 m, wing LE 1.6745 m, fin root 2.175 m)
| Case | SM 25 | vs CAD long with the same fairing | Euler basis |
|---|---|---|---|
| A2 fairing, L 2.57 m | 116.7 N, fuel 7.3 L (short) | −3 | −1 N |
| A3 fairing, L 2.57 m | 115.0 N, fuel 6.9 L (short) | −9 | −3 N |
| A2 fairing, L 2.70 m (0.13 m plug) | 79.6 N, fuel 9.0 L | −40 | −15 N |
| A3 fairing, L 2.70 m | 87.4 N, fuel 8.9 L | −36 | −14 N |
Radius (mm), A3, L 2.70 m: x 0: 40.0 | 0.27: 56.0 | 0.54: 72.2 | 0.81: 85.8 | 1.08: 96.8 | 1.35: 102.0 | 1.62: 99.3 | 1.89: 88.9 | 2.16: 75.8 | 2.43: 61.2 | 2.70: 59.8 (101 points in `radius_CADframe_L270_aftfold_A3_sm25.csv`; A2 and the 2.57 m profiles in sibling files). At 2.57 m the optimal profile does not reach the 8.9 L tank volume (6.9-7.3 L), so it is a drag-optimal shape, not a feasible one; the volume shortfall there has to come from the existing 10-12 mm bump.

## 4. Is 2.7 m worth it?
Length alone (same fairing): −28 to −37 N at SM 25, **−10 to −14 N on the Euler basis**, more than the −8 N I gave for the forward-fold case because the aft-fold fairing leaves the body more room.
- Mass +0.05 to +0.08 kg (skin 0.03, duct liner 0.014, frames and wiring 0.02): about 3 points of joint probability at 11 points per 0.25 kg.
- Plug at x about 1.0 (between canard and wing) so the nose gear, canard and avionics stay: masses aft of it move 0.13 m, the CG relative to wing and mains moves forward about 0.02 m, nose load unchanged (14 % full, 1-3 % empty); canard-to-wing arm grows 0.13 m (stability thread must recheck trim and canard size). Tail scrape unchanged for a plug (a tail extension instead would cut body scrape from 18.7 to 16.4 deg).
- Value: 10-14 N is about 10-14 points of dash at 1 point per N.
Verdict: **worth it on paper (+10 to +14 points against about −3), but it rests on one Euler calibration point and costs a CAD re-flow of everything aft of the plug.** Adopt the 2.57 m body with the A2 or A3 fairing now; carry 2.7 m as the next step if the 3-D Euler run of the 2.7 m body (running now) confirms at least −10 N.

## 5. Fin sweep and the rest
Fin sweep (E1): tip LE x = 2.175 + 0.292 tan(L), L = 40 deg (2.420) or 45 deg (2.467), same root, height, area, thickness; expected −10 to −14 N of the 22 N (leading-edge normal Mach 0.999 now, 0.80 / 0.74 after). Physical argument, not an area-rule number, so not scaled by 0.38. In a 2.7 m body the fins move with the plug (root 2.305 m); the tip at 2.55-2.60 m is then within 0.1 m of the body end. Thickness x 0.75 (E2) and root fillet (E3) as in REPORT_P550_O1.md.

## 6. Predicted saving (Euler basis) and what CFD must confirm
| Item | N |
|---|---|
| Gear fairing A2 or A3 against none | +4 to +5 |
| Reshaped body at 2.57 m | −1 to −3 |
| 2.7 m plug (option) | −10 to −14 |
| Thin wheel (option) | −3 |
| Fin sweep 40-45 deg (E1, unconfirmed) | −10 to −14 |
| Thickness x 0.75 (E2, unconfirmed) | −15 to −30 |
Net external cost of the gear with shaping at 2.57 m: about +2 to +4 N, inside the 20 N budget. Shaping alone cannot supply 40 N off the clean aircraft (−1 to −3 N at 2.57 m, about −15 N at 2.7 m); the rest has to come from E1 and E2. CFD must confirm: (1) A2 or A3 fairing against none in 3-D (+4 to +5 N expected); (2) the 2.7 m body against the CAD long body in 3-D; (3) E1 and E2.

## 7. Limits
One Euler calibration point; fairing lofts are area-equivalent sectors (azimuth 45 deg assumed); the CAD-frame optimiser has not been checked in Euler at 2.57 m; the 2.57 m profile is volume-short; the CG and nose-load numbers use the bill CG (1.494-1.653 m) and the gear thread's own 8-18 % range, which disagree by about 0.04 m.
