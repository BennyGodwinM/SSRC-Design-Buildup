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
