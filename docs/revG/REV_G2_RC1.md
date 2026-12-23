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
