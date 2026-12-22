# SSRC-1 Rev G.2 rc1 (2026-12-22 10:05Z): provisional G.2 plus CAD, structure and drag-basis inputs (PROVISIONAL until CFD prices the fitted skin)
Run `SSRC_REV=G2R` (params/revG2R_spec.json -> params/ssrc1_revG2R.json; levers G12, G13 in massprops/revf.py; analysis/revG2R_*; MC `revG2/g2_mc.py` -> revG2/out/g2r_mc.json; dash `revG2/dash_scen.py` -> revG2/out/dash_scen.json). Supersedes e540b34 (G.2 provisional).
Definition: G.1 + ABM-1 127 mm + O6 (module 3.025 kg), **fuselage 2.57 m with the engine at its master station (tail gap 0.72 m)**, tank 5.0 kg (six-DOF P90 at 8 km), shaped shell growth 8.1 mm equivalent over x 0.08-1.35 m (CAD 6.87 L usable, max radius 98.6 mm), 2.0 mm solid tank wall, avionics layout L with buried elevon servos, dorsal chute pack at x 1.04-1.24 m, nose-gear 14.6 mm blister, 3 mm wing-root bump, 28 kPa operating cap, SAS sideslip limiter, 24-ply up-fin patch, down fins and hatches deleted.
**Bill 24.07 kg (53.1 lb); margin after growth -0.31 kg vs 24.9 (-0.21 vs 25.0). MC basis F: P50 25.11, P80 26.10 kg, P(<=25 kg) 46 %** (D smooth policy growth 38 %, old flat-0.77 basis 85 %). The bill rose 0.25 kg from the provisional: structure net +0.13 (vs -0.03), layout L +0.066, longer fuselage scaling about +0.05 (about 0.04 kg of it duplicates the structure thread's tail +0.015).
## Dash on a CFD-based drag budget (M1.05, P(T/D >= 1), none/mid/full Reynolds, 9 km and 8 km)
Chain drag is 357 N at 9 km; the CFD of clean G.0 gives 440 N (body 117 + wing 42 + fins 22 + canard 9 + about 98 N interference + 145 friction + 7 base). Scenarios below use the CFD drag, 8 km scaled by the chain ratio:
| Drag scenario (9 km) | D9 N | 9 km | 8 km |
|---|---:|---|---|
| CFD clean G.0 | 440 | 23/10/4 % | 8/5/2 % |
| + placeholders (growth +10, nose gear +4, chute +1, tail friction +3, layout L +15 = +33) | 473 | 3/1/0 % | 1/0/0 % |
| + down fins out -9 | 464 | 6/2/1 % | 2/1/0 % |
| + shaping -40 (area distribution, nose bevel, duct ramp: drag study) | 424 | 38/21/13 % | 22/14/8 % |
| + shaping -70 (adds waisting, small items) | 394 | 72/56/34 % | 57/44/32 % |
| + thin-surface -20 % (-15) | 379 | 86/70/51 % | 72/62/52 % |
| + reheat 2100 K (+15 N equivalent) | 364 | 94/85/68 % | 85/78/68 % |
**Joint (mass 46 % x dash x flame 0.94 x wall 0.99 x efficiency 0.92, mid Reynolds, 9 km):** 0.2 % with the placeholders and fins out, 8 % with -40 N shaping, 22 % with -70 N, 28 % adding thin-surface, 33 % adding 2100 K reheat. Without the CFD drag (chain 357 N + placeholders) the dash would read about 85 % and joint 33 %; the CFD says the design needs about 100 N of drag recovery or 100 N of extra thrust to be where the chain said it was.
## What matters most now (ranked, effect on joint at the -70 N scenario, mid Reynolds, 9 km)
1. Drag recovery: each 10 N is about 8-10 points of dash at the margin (394 N -> 424 N: 56 % -> 21 %). Interference (98 N) shaping and the area-distribution smoothing are the only levers big enough.
2. Thrust: reheat 2100/2200 K +15/+32 N, rating 8-10 % +20-30 N: worth about 8-20 dash points each; both need bench tests (reheat gain x1.59-1.61 assumed).
3. Mass 46 %: conditional liner -0.4, DA15 servos -0.2, tank 4.8 kg -0.3 L; each 0.25 kg is about 11 points of mass probability.
4. Rig-test priors: flame 0.94, efficiency 0.92, wall 0.99 (product 0.86).
Placeholder table (replace when the owner reports): tail drag 3 N and closure CFD; growth 10 N (CAD screen 4.3 N, my linear 22 N); layout L 15 N (48 N screening); chute +1, nose gear +4; 3 mm wing-root bump (CFD); Reynolds loss; thrust prior; tank 5.0 kg; structure +0.13 kg. See LEVER_TRACKER.md and REV_G2_SOURCE_CONFLICTS.md.

## Update 10:15Z: gear and chute on G.2 (gear_f/gear_fairings_G2.json)
Externals now +44.5 N: growth 10, chute 0.5 (flat pack 9.8 mm proud), tail friction 3, layout L 15, **main gear fairings 16 N (lower bound, 27 N before; 34 cm2 per pair, 0.61 m, x 1.205-1.815 m)**, nose blister 0 (45 x 8 mm wheel, tyre load unrated, test needed). Doors -0.09 kg (book in G.2 final). The fairings sit in the x 1.1-1.8 m interference region, so they belong in the area-rule shaping work.
Dash P(T/D>=1) at M1.05 (none/mid/full Reynolds; revG2/out/dash_scen.json): CFD clean 440 N: 9 km 23/10/4 %, 8 km 8/5/2 %. With externals 484.5 N: about 0 %. Down fins out 475.5 N: 3/1/0 % (9 km). Shaping -40 N (435.5 N): 26/14/5 % (9 km), 11/6/4 % (8 km). Shaping -70 N (405.5 N): 61/39/25 % (9 km), 41/31/21 % (8 km). + thin-surface -15 N (390.5 N): 76/59/37 %, 60/49/36 %. + 2100 K reheat: 87/74/56 %, 75/66/57 %. Instead 2200 K: 95/89/73 %, 90/83/74 %.
Joint at mid Reynolds, 9 km, mass 46 % x flame 0.94 x wall 0.99 x efficiency 0.92: 0.1 % with externals and fins out; 5.6 % with -40 N shaping; 15 % with -70 N; 23 % adding thin-surface; 29 % adding 2100 K reheat; 35 % adding 2200 K instead. The extra 11.5 N of externals (main fairings in, nose blister out) costs about 17 points of dash at the -70 N shaping scenario (56 % -> 39 %), so the main-gear fairings are now one of the largest single items.

## Update 10:20Z: main gear O1 (gear_main_options_G2.json)
O1 (65 mm wheel stowed flat on the body, leg in a trough, fairing 75 mm wide, 18 mm proud, 0.68 m, about 21 cm2 per pair vs 34 upright, 60 G.0) booked in G.2 final; fairing drag placeholder 16 N scaled by area = 10 N (lower bound, CFD pending; relies on an assumed twist-flat retract the gear thread is confirming); O2 (50 mm wheel, 13 cm2) is test-gated. Gear plus chute 1.85 kg nominal on G.2 vs 1.95 booked: **-0.10 kg** (includes the -0.09 kg doors; not additive), booked in G.2 final.
Externals now +38.5 N (478.5 N at 9 km with clean-CFD base). Dash P at M1.05, 9 km none/mid/full: 478.5 N about 0 %; fins out 469.5 N 4/1/0 %; shaping -40 N (429.5 N) 32/18/9 % (8 km 16/8/4 %); -70 N (399.5 N) 66/48/30 % (8 km 50/37/28 %); + thin-surface (384.5 N) 82/65/45 %; + 2100 K (369.5 N) 91/78/64 %; 2200 K instead (352.5 N) 97/93/77 %. Joint at mid Reynolds, 9 km, mass 46 % x rig 0.86: 0.3 % with fins out, 6.9 % with -40 N, 19 % with -70 N, 25 % adding thin-surface, 31 % with 2100 K, 36 % with 2200 K. O1 recovers 6 N, worth about 9 dash points at the -70 N point.

## Update 10:30Z: afterburner configuration R priced (revG2/thrust_R.py -> revG2/out/thrust_R.json; PR #92 round 3 thrust numbers, their model)
R (2100 K with late outer-layer fuel, 0.8 mm liner +0.40, C-D nozzle +0.15, fuel +0.05, 8 % rating) = +0.7 kg module, +56 N at P50 (+39 N without the 8 % rating). Mass: P(<=25 kg) falls from 46 % to 21 % at +0.7 kg (each 0.1 kg is about 3.5 points). Joint at M1.05, 9 km, mid Reynolds, rig priors 0.86 (dash / joint, %), by drag D9:
| D9 N | baseline | R no 8 % (+39 N, +0.7) | R with 8 % (+56 N, +0.7) | R-lite: 8 % rating + nozzle Cv (+25 N, +0.05 kg) | R-mid: R-lite + late fuel/liner (+49 N, +0.45 kg) | thrust only +56 N, no mass |
|---:|---|---|---|---|---|---|
| 478.5 | 2 / 1 | 13 / 2 | 23 / 4 | 9 / 3 | 18 / 5 | 23 / 9 |
| 429.5 | 18 / 7 | 56 / 10 | 73 / 13 | 43 / 16 | 67 / 17 | 73 / 29 |
| 399.5 | 49 / 19 | 84 / 15 | 93 / 17 | 74 / 28 | 88 / 22 | 93 / 37 |
| 384.5 | 65 / 26 | 93 / 17 | 97 / 18 | 86 / 32 | 97 / 24 | 97 / 38 |
| 369.5 | 81 / 32 | 97 / 18 | 99 / 18 | 94 / 35 | 99 / 25 | 99 / 39 |
**Verdict: full R is not net positive once drag is within about 30 N of 400 N; it only helps below that recovery, and at the best case it gives 18 % joint against 32 % baseline, because the +0.7 kg costs 25 points of mass probability and the dash saturates. The joint with R peaks near D9 about 430-440 N at 13 % (vs 7 % baseline), which is the region where R is a rescue, not an optimum. R-lite (8 % rating plus nozzle Cv, +25 N, +0.05 kg) is net positive everywhere (joint 16 % at 429.5 N vs 7 %, 28 % at 399.5 N vs 19 %, 35 % at 369.5 N vs 32 %); the liner and late-fuel part (+24 N for +0.4 kg) is positive only above about 430 N.** Thrust-only gains (no mass) would peak the joint at 39 %, which shows the mass cost is the issue: the 8 % rating is free in mass but is Gate B (burst margin Ti 1.23, Al 1.08).
Baseline thrust check at M1.05, 9 km: PR #92 baseline P10/P50/P90 420/446/479 N; chain deterministic thrust 493 N (no Reynolds loss, no prior); my Monte-Carlo median with the mid Reynolds loss and the wide prior is 397 N, 11 % below their P50: part of why my dash probabilities sit below the afterburner thread's (99 % at 9 km). Reheat fuel flow 17.4 g/s (not the booked 21.2) saves about 0.07 kg of fuel over 20 s; not booked.

## Update 10:40Z: corrected rating law (revG2/thrust_fix.py -> revG2/out/thrust_fix.json)
Finding: `P550RG.rating_gain` 1.12 and the Monte-Carlo uplift U(0.5,1) x 0.12 (x1.06-1.12) correspond to a 4 % rating on the deck law (1.04^2.9 = 1.12) and then halve it; G.0 specifies 6 %, which on the deck law (thrust ~ N^k, k 2.6-3.5, PR #92) is x1.16-1.23 (8 % is x1.22-1.31). Every dash number above (and in the earlier tables) used the old x1.06-1.12, i.e. it was a 4 % rating at half realisation: median thrust at M1.05, 9 km, mid Reynolds 397 N (the afterburner thread reproduced it), against 437 N with the deck law at 6 %, 471 N for R-lite (8 % + nozzle Cv +8 N), 495 N with the tapered 2100 K liner (+24 N). Params and `engine.py` are unchanged (frozen G.2 rc1); the corrected law is in the scripts only and goes into engine.py for G.2 final.
Reheat haircut: the triangular realisation tri(0.75, 0.92, 1.08) of the cycle reheat gain (median 0.92) is kept in the main table. Justification is weak: the reheat model is -8 % vs J85 and -25 % vs TJ-90 data already (customengine), and ABM efficiency is 0.89 P50 (0.98-1.0 in model B). I show both; a first-of-kind small reheat plus the nozzle two-position and the 0.89 efficiency justify some haircut, not a large one.
Dash / joint (%, mid Reynolds, 9 km; mass P(<=25) 46 % at +0 kg, joint = mass x dash x 0.86 rig priors). Columns: old rating (= 4 %) | 6 % deck law | R-lite 8 % + Cv (+0.05 kg) | R-lite + tapered 2100 K (+0.15 kg):
Haircut 0.92:
| D9 N | old | 6 % | R-lite | R-lite + 2100 K |
|---:|---|---|---|---|
| 478.5 (externals) | 2/1 | 16/6 | 40/15 | 65/22 |
| 440 (clean CFD) | 14/6 | 44/17 | 78/29 | 93/32 |
| 429.5 | 19/8 | 57/22 | 87/33 | 96/33 |
| 399.5 | 46/18 | 85/34 | 99/37 | 100/34 |
| 384.5 | 66/26 | 94/37 | 100/38 | 100/34 |
No haircut:
| D9 N | old | 6 % | R-lite | R-lite + 2100 K |
|---:|---|---|---|---|
| 478.5 | 4/2 | 21/8 | 56/21 | 77/27 |
| 440 | 19/7 | 62/24 | 87/33 | 96/33 |
| 429.5 | 30/12 | 73/29 | 91/34 | 98/34 |
| 399.5 | 63/25 | 92/36 | 99/37 | 100/34 |
Full Reynolds (haircut 0.92), 9 km: 478.5 N: 10/4, 29/11, 45/16 (6 %, R-lite, R-lite + 2100 K); 429.5 N: 39/15, 69/26, 87/30; 399.5 N: 67/26, 91/34, 98/34. At 8 km the dash is 5-10 points lower (6 %, haircut, mid: 440 N 35 %, 399.5 N 78 %).
Conclusions: (1) with the corrected 6 % rating the dash closes at about 400 N (85 %), i.e. needs about 40 N of drag recovery from the CFD clean value and about 80 N from the externals-included 478.5 N; before it needed 90-100 N. (2) The joint is now limited by mass (46 %) and the rig priors: its ceiling is 0.46 x 0.86 = 40 %; R-lite saturates the dash at 399.5 N (37 %), and the 2100 K liner costs 0.1 kg of mass points for no gain beyond 429 N. (3) The 6 % rating itself is Gate B (cost model: 6 % 0.45, 4 % 0.30, none 0.25); the old column is the 4 % outcome, and without any rating the dash is far lower. The 8 % rating (burst margin Ti 1.23, Al 1.08) should be treated as a stretch.
