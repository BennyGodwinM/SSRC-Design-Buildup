---
status: DRAFT REV A
date: 2026-12-22
---
# SSRC-1 P550 reheat: dash target Mach, rating and measurement margin

`SECTION 1  RESULT`

**Highest joint probability: P550 + 2000 K reheat + 6 % rating, target M1.03 (89 % at 10 km, 88 % at 9 km).** That target has only 0.03 above Mach 1.0, which is not prudent against the measurement error below. The recommended target is **M1.05 with the same hardware: joint 83 / 85 / 85 % at 8 / 9 / 10 km, MTOW 23.67 kg P50, P90 25.16 kg, P(<= 25 kg) 88 %, reheat budget 30 s.** Going to M1.1 costs about 35 points of joint probability (the reheat fuel budget grows from 30 s to 59 s, which pushes MTOW up 0.8 kg). Without the 6 % rating the best joint is about 66 % (4 %, M1.03, 9-10 km) and 48 % (no rating); the 45 s budget I used there is a cap because the pessimistic case never reaches the target.

`SECTION 2  TABLE`

Same engine and mass model as the preliminary design (bottom-up module, 0.30 kg relight, 0.25 kg own controller when a rating is used). Reheat budget = time to the target Mach in the pessimistic case (thrust x0.93, reheat gain x0.85, drag +10 %, 22.5 kg, level at 9 km, reheat lit at M0.80) + 5 s hold + 3 s margin. Where the pessimistic case never reaches the target (0 and 4 % ratings) I capped the budget at 45 s. Dash probability = P(T/D >= 1) at the target Mach; thrust and reheat gain interpolated between the M1.02 and M1.10 engine points; drag interpolated between the PR #91 table points. Joint = P(<= 25 kg) x dash.

| Rating | Reheat | Target | Reheat fuel budget | MTOW lb (kg) P50 | P90 kg | P(<= 25 kg) | P(dash) 8 / 9 / 10 km | Joint 8 / 9 / 10 km |
|---|---|---|---|---|---|---|---|---|
| 0 % | 2000 K | M1.03 | 45 s (cap) | 52.4 (23.78) | 25.20 | 85 % | 38 / 49 / 56 | 32 / 42 / 48 |
| 0 % | 2000 K | M1.05 | 45 s (cap) | 52.4 (23.78) | 25.20 | 85 % | 33 / 44 / 51 | 28 / 37 / 44 |
| 0 % | 2000 K | M1.10 | 45 s (cap) | 52.4 (23.78) | 25.20 | 85 % | 23 / 34 / 45 | 19 / 29 / 38 |
| 0 % | 1800 K | M1.03 | 45 s (cap) | 51.5 (23.37) | 24.76 | 94 % | 11 / 18 / 27 | 11 / 17 / 26 |
| 0 % | 1800 K | M1.05 | 45 s (cap) | 51.5 (23.37) | 24.76 | 94 % | 8 / 15 / 22 | 8 / 14 / 21 |
| 0 % | 1800 K | M1.10 | 45 s (cap) | 51.5 (23.37) | 24.76 | 94 % | 4 / 10 / 17 | 4 / 9 / 16 |
| 4 % | 2000 K | M1.03 | 45 s (cap) | 53.1 (24.06) | 25.55 | 72 % | 88 / 91 / 92 | 63 / 66 / 66 |
| 4 % | 2000 K | M1.05 | 45 s (cap) | 53.1 (24.06) | 25.55 | 72 % | 84 / 90 / 91 | 61 / 65 / 66 |
| 4 % | 2000 K | M1.10 | 45 s (cap) | 53.1 (24.06) | 25.55 | 72 % | 76 / 85 / 89 | 55 / 62 / 65 |
| 4 % | 1800 K | M1.03 | 45 s (cap) | 52.1 (23.65) | 25.10 | 89 % | 56 / 65 / 75 | 50 / 58 / 66 |
| 4 % | 1800 K | M1.05 | 45 s (cap) | 52.1 (23.65) | 25.10 | 89 % | 53 / 61 / 71 | 47 / 54 / 63 |
| 4 % | 1800 K | M1.10 | 45 s (cap) | 52.1 (23.65) | 25.10 | 89 % | 43 / 53 / 60 | 38 / 47 / 53 |
| 6 % | 2000 K | M1.03 | 23 s | 51.8 (23.48) | 24.97 | 91 % | 95 / 97 / 98 | 87 / 88 / 89 |
| 6 % | 2000 K | M1.05 | 30 s | 52.2 (23.67) | 25.16 | 88 % | 94 / 97 / 98 | 83 / 85 / 85 |
| 6 % | 2000 K | M1.10 | 59 s | 53.9 (24.45) | 25.94 | 52 % | 92 / 94 / 97 | 48 / 49 / 51 |
| 6 % | 1800 K | M1.03 | 23 s | 51.1 (23.19) | 24.64 | 96 % | 81 / 88 / 90 | 78 / 84 / 86 |
| 6 % | 1800 K | M1.05 | 30 s | 51.5 (23.34) | 24.79 | 94 % | 78 / 86 / 89 | 73 / 81 / 83 |
| 6 % | 1800 K | M1.10 | 59 s | 52.8 (23.95) | 25.40 | 76 % | 69 / 79 / 84 | 52 / 60 / 64 |

*TBL 2.1 Interpolation check: the interpolation function reproduces the composer at M1.10 and M1.02 within 0.5 points.*

`SECTION 3  MEASUREMENT MARGIN`

Rule text (docs/research/references-report.md, from the Boom prize page): "true Mach of at least 1.0 for **5 continuous seconds**"; "Mach must be shown above 1.0 net of measurement uncertainty, using calibrated pitot-static data or GNSS with atmospheric data"; the same note says a separate M&V protocol "reportedly" requires a nominal indicated Mach of at least **1.02**, **not retrieved, unverified**. Two reciprocal flights on one day are required.

Error budget, 1-sigma in Mach, all ASSUMED (no calibration data for the airframe exists):

| Source | sigma (Mach) | Basis |
|---|---|---|
| Pitot-static (static-port position error through the transonic range, calibration) | 0.015 | assumed 1.5 % of Mach; to be cut by flight calibration against GNSS in low-wind passes |
| Air temperature for the speed of sound (3 K at 9 km) | 0.007 | a = sqrt(gamma R T) |
| Wind aloft, single run, GNSS ground speed minus wind (8 m/s) | 0.030 | 8 m/s is an assumed forecast error |
| Wind, mean of two reciprocal runs (2 m/s residual) | 0.007 | first-order wind cancels in the mean of opposite headings |
| GNSS ground speed | 0.002 | 0.5 m/s |

Combined: pitot-static run 0.017; GNSS single run 0.031; GNSS mean of the reciprocal runs 0.011. At 2 sigma the margin above 1.0 is therefore about 0.033 (pitot), 0.021 (GNSS reciprocal mean) or 0.061 (GNSS single run). **A target of M1.05 clears the 2-sigma margin of every method; M1.03 clears only the reciprocal-mean and pitot methods and leaves 1.8 sigma on the pitot run; and a 5 s hold needs the whole window above the margin, so the engine must produce the target Mach for 5 s, not 1 s.** Prudent margin: 0.05 (target M1.05); 0.02-0.03 only if the indicated Mach is cross-checked against GNSS with measured winds.

`SECTION 4  WHAT TO DO`

Take M1.05 as the dash target, run reheat at 2000 K from M0.80 with a 30 s budget, and a 6 % rating. If the 6 % rating is refused or fails its test, M1.05 falls to about 65 % joint at 9 km with a 4 % rating, so there is no fallback in this engine class. The thrust margin and the measurement margin trade directly: calibrating the pitot-static system on a low-speed GNSS pass program is the cheapest way to move the target from M1.05 toward M1.03 (about +3 points joint).
