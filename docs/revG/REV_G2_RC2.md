# Rev G.2 rc2 (11:25Z) — SSRC_REV=G2C, params/ssrc1_revG2C.json, revG2/rc2.py -> revG2/out/rc2.json
Changes vs rc1/G2F: chain increment x1.87 (CFD-calibrated), deck-law rating in engine.py (P550RG gain 1.12 -> 1.19 = (1.06)^3.05), tank 5.0 -> 5.6 kg (six-DOF P90 5.0 at k=1 plus ~2.6 kg per unit k at k 1.24), R-lite booked (module 2.96 kg, G16).

## Result
Bill ex-C01 24.03 kg (53.0 lb); C01 contingency 0.55 held; 24.58 kg incl. C01. Chain drag M1.05: 443.8 N at 9 km, 510.3 N at 8 km (k = 1.24 vs the 357 N chain G.0).
| Basis (growth) | P50 | P80 | P(<=25) |
|---|---|---|---|
| Policy F (1.71 kg) | 25.65 | 26.62 | 27% |
| Audited (1.09 kg) | 25.01 | 25.72 | 49% |

Dash P(T/D>=1, M1.05) mid Reynolds: 8 km 6% rating 31%, R-lite 63%; 9 km 44% / 73%. Joint (x flame 0.85, wall 0.99, eff 0.92), mid Reynolds:
| Case | 8 km policy | 8 km audited | 9 km policy | 9 km audited |
|---|---|---|---|---|
| 6% rating | 7% | 12% | 9% | 17% |
| R-lite | 12% | 23% | 14% | 27% |
8 km none/full Reynolds: R-lite audited 27%/18%, 6% audited 15%/8%. The tank rise (+0.6 kg) costs about 20 points of P(<=25); at 9 km the lower q helps drag more than the larger Reynolds loss hurts, but the 9 km tank is not re-run.

## Still PLACEHOLDER
Fitted-skin CFD drag (calibration x1.87 holds only at 9 km M1.05 and is assumed at 8 km, M1.1); fairing 15 N (Euler basis +4 N pending 3-D run); shaping/fin-sweep/thickness credit 0 N; R-lite nozzle Cv +8 N (no cold-flow test); flame 0.85, efficiency 0.92 (rig priors); shell volume for 5.6 kg (+1.4 mm equivalent, not in drag or mass); six-DOF dash criterion (>= 5 s above M1.02, break-even k ~1.25) is marginal at k 1.24; tank linear in k; 9 km fuel not re-run; engine.py has no R-lite engine (R-lite only in rc2.py).

## rc2b (11:58Z): tank from six-DOF 20 s-burn fuel (sixdof_g/REPORT_REVG_SIXDOF.md)
The 5.6 kg tank above used 2.6 kg per unit k, which came from a 15 s burn limit forcing a long dry push; the 20 s burn gives 4.41 kg (6% rating) / 4.26 kg (R-lite) at k 1.22. Tank booked 4.9 kg = 4.43 (k 1.24, extrapolated) + 0.15 ground + 0.30 reserve; fits the 5.0 kg volume. Dash time above M1.02 is 9.5-10 s at k 1.10-1.22 (criterion passes); k 1.24 is just outside the tested range.
| | P50 | P(<=25) |
|---|---|---|
| Policy F (1.67 kg) | 24.84 | 56% |
| Audited (1.09 kg) | 24.24 | 82% |
Joint, mid Reynolds, flame 0.85: 8 km 6% rating 14% policy / 20% audited; 8 km R-lite 26% / 39%; 9 km 6% 19% / 28%; 9 km R-lite 31% / 46%. Dash probabilities unchanged (31/63% at 8 km, 44/73% at 9 km). Tank placeholder: Monte-Carlo (100 runs) and k 1.24-1.34 runs pending; dutch-roll damping with down fins out 0.089 and fin-load scatter 16-18% are not yet in the structure booking.

## rc2c (12:00Z): gear + chute 1.94 kg (135 kt touchdown design, coordinator 11:55Z)
G14 now -0.01 vs 1.95. Policy F P50 24.80 kg, P(<=25) 57%; audited P50 24.20, 82%. Joint 8 km mid Reynolds: 6% rating 14% / 20% (policy / audited), R-lite 27% / 40%; 9 km R-lite 32% / 46%. Strip requirement with a failed chute about 2,100 ft; roll-out with chute 694-745 ft.
