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
| Cone plume (jet exit 47 mm to 55 mm) | 212.9 | -2.8 vs capped | cap artefact removed: total 225.9 N |
| Expanded plume (75 mm bulge) | 204.4 | -11.3 | boat-tail -8 N |
| Dry jet (35 mm exit, annulus exposed) | 227.4 | +11.7 | boat-tail +7, annulus +5.4 |
| Pointed nose (x^1.5 area growth) | 198.9 | -14.0 vs cone | flat nose face artefact |

Capped plume stand-in total 383.6 N includes a 164 N end-cap artefact.

## Sideslip 3 deg (Cn_beta per rad, stable positive, about x_cg 2.0066 m, Sref 0.25, b 0.6325)
| Case | Cn_beta fins | Cn_beta airframe | C_Y beta | Root bending windward / leeward fin N.m |
|---|---|---|---|---|
| Baseline 292.5 mm fins 18 deg | +0.207 + 0.152 = +0.359 | -0.334 | -1.27 | 24.5 / 21.2 |
| 235 mm fin swept 45 deg | +0.232 + 0.116 = +0.348 | -0.357 | -1.07 | 21.3 / 11.7 |
| Dorsal | pending | pending | pending | pending |
Euler only: the airframe without fins is strongly unstable in Euler (about -0.7 per rad); the chain's +0.8 to +1.2 does not reproduce. Root bending = |sum Fy (z - z_root)| from pressure on the fin faces at 3 deg, linear scaling to larger beta is not verified.
