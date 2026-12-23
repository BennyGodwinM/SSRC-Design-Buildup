# Drag-cut results (M1.05, 8 km, q 27.47 kPa, Euler pressure drag, medium mesh about 255k cells, OpenFOAM v2406)
Airframe-only force = body + canard + wing + fins + annulus at the body end; plume surfaces excluded. Baseline g2c (CAD G.2 long, 18 deg 292.5 mm tip fins, capped plume stand-in) 215.7 N impulsive; mapped control 214.8 N (offset 0.9 N). Variants are 36 ms mapped runs; force spread over the last 5 write times about 0.3 N.

| Case | Airframe N | Delta N | Notes |
|---|---|---|---|
| Baseline (impulsive, 56 ms) | 215.7 | 0 | body 148.0, canard 6.8, wing 46.8, fins 15.9, annulus -1.8 |
| Mapped control | 214.8 | -0.9 | noise floor |
| E1 fin sweep 40 deg, 292 mm | 203.3 | -12.4 | fins 15.9 to 4.1 |
| E1 fin sweep 45 deg, 292 mm | 199.8 | -15.9 | fins 15.9 to 1.0 |
| 235 mm fin swept 45 deg | 205.4 | -10.3 | fins 4.4 |
| E2 thickness x0.75 (wing, canard 3%, fins 2.25%) | 189.9 | -25.8 | wing -17.5, canard -2.9, fins -6.6 |
| E5 dorsal fin 0.07 m2, 45 deg, 3% | 211.0 | -4.7 | dorsal about 16.5, body -5.3 |
| 235 mm fin straight 18.1 deg | 218.0 | +2.3 | fins 15.8, wing +5.1, body -2.6; Cm -0.0003 about 2.0066 m |
| gear_d3 (21:55Z files), wing-root bulge + leg cover | 290.8 | +75.1 | wing+fairing +82.0, body -6.7; Cm +0.0012; CL -0.033 |
| gear_d3c_cadskin | 330.4 | +114.6 | wing+fairing +123.2, body -7.1; +107 N at x 1.90-2.00 m, |y| 0.08-0.15; Cm -0.0364 |
| gear_d3d_cadskin | 294.3 | +78.5 | wing+fairing +85.3; +54 N at x 1.90-2.00; Cm -0.0303 |
| gear_d3e_cadskin | 285.3 | +69.4 | wing+fairing +72.6; +63 N at x 1.90-2.00, cover +14; Cm -0.0100 |
| Cone plume (jet exit 47 mm to 55 mm) | 212.9 | -2.8 vs capped | cap artefact removed: total 225.9 N |
| Expanded plume (75 mm bulge) | 204.4 | -11.3 | boat-tail -8 N |
| Dry jet (35 mm exit, annulus exposed) | 227.4 | +11.7 | boat-tail +7, annulus +5.4 |
| Pointed nose (x^1.5 area growth) | 198.9 | -14.0 vs cone | flat nose face artefact |

Capped plume stand-in total 383.6 N includes a 164 N end-cap artefact.

## Sideslip 3 deg, Euler pressure forces (plume surfaces excluded)
Conventions: body axes x aft, y right, z up; beta > 0 = wind from the right (flow towards -y); Sref 0.25 m2, b_ref 0.6325 m, q 27.47 kPa, beta 3 deg = 0.05236 rad. Yaw moment Mz = sum[(x - x_ref) Fy - y Fx]; Cn_beta (stable positive) = -Mz / (q S b beta). Moving the reference from 2.0066 m to x': Mz' = Mz + (2.0066 - x') Fy, with Fy about -430 to -460 N, so moving forward adds stability. Mapped runs 44 ms from the alpha-0 case. C_Y-beta = Fy / (q S beta).
| Case | Cn_beta about 2.0066 m (the CFD reference) | about 1.51 m | about 1.55 m (dash CG) | about 1.58 m | C_Y-beta per rad | fin root bending N.m (windward / leeward) |
|---|---|---|---|---|---|---|
| Baseline 292.5 mm fins, 18 deg | -0.334 | +0.662 | +0.582 | +0.522 | -1.27 | 24.5 / 21.2 |
| 235 mm fin swept 45 deg | -0.357 | +0.484 | +0.416 | +0.365 | -1.07 | 21.3 / 11.7 |
| 235 mm fin straight 18.1 deg | -0.430 | +0.484 | +0.410 | +0.355 | -1.16 | 17.1 / 15.9 |
| Dorsal 0.07 m2, 45 deg | -0.698 | +0.245 | +0.169 | +0.112 | -1.20 | 27.3 (single fin) |
Fin-only contribution about 2.0066 m: baseline +0.207 / +0.152; 235 mm swept +0.232 / +0.116; dorsal +0.039 (its force acts near the reference, so its weight shows up only when the reference moves forward). The chain's Cn_beta of +0.8 to +1.2 (M1.05, reference not known to me) is not reproduced: at the dash CG 1.55 m the CFD gives +0.58 (baseline), +0.42 (235 mm swept) and +0.17 (dorsal) per rad. Euler is inviscid, uses the equivalent body (no inlet flow) and 3 deg only; the forebody and the wing contribute the destabilising part. Root bending is |sum Fy (z - z_root)| on the fin faces at 3 deg (root z 0 for tip fins, 0.055 m for the dorsal); linear scaling to larger beta is not verified.

## gear_d3f_cadskin (swept LE-parallel cover front), M1.05, 8 km, alpha 0, medium mesh
Airframe-only force 286.5 N (body 146.0, canard 6.8, wing+fairing 120.1, fins 15.5, annulus -1.9) vs 215.7 N baseline: **+70.8 N**, CD 0.06579, CL -0.0329, Cm -0.0111 about 2.0066 m. Same as d3e (+69.4 N): the swept cover front did not help.
x band 1.90-2.00 m on wing-labelled faces: 63.3 N (baseline 3.3); span band |y| 0.08-0.15 m: 86.5 N (baseline 16.5). Face groups in that box: fairing 50.3 N on 170.8 cm2 (d3e 52.9 N on 188 cm2), wing LE 3.2, lower 3.9, upper 0.2 N. The hot band is the fairing's own forward-facing area at stagnation pressure; only less frontal area helps (gear_d3g teardrop, belly gear_c).
