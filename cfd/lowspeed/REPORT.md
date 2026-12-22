# Low-speed canard and takeoff CFD, Rev F.2 and G.0

`DRAFT` · Benny · 2026-12-22 · PR #95 · tables in this folder, raw runs in `../converge/results/runs_lowspeed.jsonl`

## 1 Method
Incompressible steady RANS (OpenFOAM `simpleFoam`, k-omega SST, wall functions) at 126 kt (64.8 m/s) sea level, Re_L about 7.7e6 scale. Geometry is the frozen params file (`params/ssrc1_revF2.json`, `ssrc1_revG.json`) with the F.1 external items (avionics pod, FPV fairing, gear blisters, nose fairing) from `cfd/converge/ext_geom.py`. Three meshes, ratio 1.4: coarse 99k, medium 254k, fine 692k cells. Force = surface pressure only (OpenFOAM function objects fail in this build), so **CD is pressure drag only**; add skin friction (about 0.01 on S 0.25 m2) for performance use. Each value is the mean of the last 5 write-outs (100 iterations apart), 1200 iterations; the recorded iteration spread is at most 0.0013 in CL or Cm.

Reference: S 0.25 m2, cbar 0.4835 m, CG x 2.0066 m (the Rev E dash CG, not the F.2 or G.0 CG), Cm nose-up positive. Re-reference with Cm' = Cm + (x_cg - x_ref)/cbar * CN. **G.0 has a 0.20 m2 wing but the same S 0.25 reference**: multiply CL, CD, Cm by 1.25 for wing-referenced values (cbar differs slightly; the figures apply the 1.25 only). Canard deflection is about a pivot at 30% root chord, positive trailing edge down.

Theory: a canard adds lift L_c = q S_c CL_c at an arm l_c ahead of the CG, so dCm/d(delta) = (S_c l_c / S cbar) dCL_c/d(delta) (1 + small upwash term), a moment device. Its wake reduces wing lift (Rev E VLM: 0.80x, see `reve-canard-delta` notes), so net CL changes little with delta. The incompressible slope is capped when local canard incidence alpha + delta reaches stall, which explains the roll-off in section 3.

## 2 Grid convergence (F.2, alpha 4, canard 0, 0.068 m2)
| | coarse | medium | fine | order p | GCI fine |
|---|---|---|---|---|---|
| CL | 0.1153 | 0.1465 | 0.1505 | 6.1 | 0.5% |
| Cm | 0.1143 | 0.1188 | 0.1210 | 2.0 | 2.3% |
Monotone convergence (Roache, Fs 1.25). Coarse is 23% low in CL, so coarse sweeps are used for slopes and shape only; levels use medium or fine. The CL order of 6 is a coincidence of three points; treat the 0.5% GCI as optimistic and use 3% for CL.

## 3 Canard effectiveness (dCm per deg, S 0.25 reference)
| | alpha 0 | 4 (medium) | 8 | 12 | 14 |
|---|---|---|---|---|---|
| F.2 0.068 m2, 0 to 10 deg | 0.0086 | 0.0091 | 0.0083 | 0.0048 | 0.0050 |
| F.2 0.068 m2, 10 to 20 deg | 0.0111 | 0.0055 | 0.0001 | 0.0010 | 0.0007 |
| F.2 0.045 m2, 0 to 10 deg | 0.0026 | 0.0034 | 0.0034 | 0.0013 | 0.0012 |
| F.2 0.045 m2, 10 to 20 deg | 0.0055 | 0.0026 | 0.0027 | 0.0015 | 0.0012 |
| G.0 0.068 m2, 0 to 10 deg | 0.0146 | 0.0127 | 0.0135 | 0.0103 | 0.0098 |
| G.0 0.068 m2, 10 to 20 deg | 0.0112 | 0.0046 | 0.0018 | 0.0020 | 0.0026 |
Findings: (a) the 0.068 m2 canard gives 2.7x the moment of 0.045 m2, more than the 1.5x area ratio; the small canard is partly stalled by alpha 4 plus 10 deg of deflection. (b) Beyond 10 deg the canard adds little once alpha is 4 or more, so a 20 deg low-q limit only helps at alpha near 0. (c) G.0 slope is larger than F.2 (0.0127 vs 0.0091 per deg) because the shorter body puts the canard farther from the CG relative to the reference; moments here use the unchanged reference CG, so this is partly a CG effect. (d) Net CL changes by at most 0.02 per 10 deg: moment device, not lift device.

## 4 CL, Cm, CD against alpha
See `figs/f2_sweep.png`, `figs/g0_sweep.png`, `f2_table.csv`, `g0_table.csv`. CL is linear to alpha 14 (F.2) and 18 (G.0 canard 0: CL 0.625 coarse on S 0.25) with no break; Cm slope increases mildly above alpha 8 (0.033 to 0.041 per deg for F.2 0.068). **No pitch-up onset was found in the 126 kt RANS up to alpha 14 on F.2 or 18 on G.0**, unlike Rev E.6 (about 9 deg). Steady RANS can miss unsteady separation, so keep the SAS alpha limiter. Bare airframe is statically unstable at the reference CG (Cm_alpha about +0.033 per deg), as the SAS design assumes; canard-off Cm at alpha 4 is 0.064 vs 0.114 with the 0.068 canard at 0 deg.

## 5 Rotation authority at 125 kt
At q = 2,533 Pa (125 kt), moment per 10 deg of canard (S 0.25, cbar 0.4835): F.2 0.068 m2: 27.9 N m (20.6 lbf ft); F.2 0.045 m2: 10.4 N m (7.7 lbf ft); G.0 0.068 m2: 38.9 N m (28.7 lbf ft). Rotation needs this against the main-gear pitching moment and the unstable bare moment at the reference alpha, which the six-DOF thread evaluates with its own mass and CG. From CFD only: a canard below about 0.05 m2 has too little moment (above), 10 deg is the efficient deflection, and 20 deg adds only 0 to 40% beyond 10 deg depending on alpha. Recommendation: 0.068 m2 and plan for 10 to 12 deg; ask six-DOF to confirm.

## 6 Sensitivity and uncertainty
- Mesh (GCI, F.2 alpha 4): CL 3% (use), Cm 2.3%. Coarse levels: 23% low in CL.
- Iteration noise: at most 0.0013.
- Model form (RANS, wall functions, no transition, pressure force only): not quantified; expect 10% on slopes. Use +/-15% on canard dCm for Monte-Carlo.
- Not modelled: ground effect (use the analytic image-vortex correction in six-DOF; downwash falls near the ground so the unstable moment and wing lift rise), gear down (only blisters), speed other than 126 kt (not run: coefficients are expected to change only through Reynolds number in this incompressible model, forces scale with q; untested).
- Rev G.0 body edits beyond params (pod, gear blisters) reuse F.1 dimensions.
- The fall of canard effectiveness with alpha (section 3) is larger than the iteration and mesh bands, so it is a stall effect, not noise.

## 7 Sources
OpenFOAM v1912 simpleFoam; Menter 1994 (SST); Roache 1998 (GCI); Raymer, Aircraft Design (canard effects); project VLM canard-wake result (`/channel_private` note, PR #34).

---
# Addendum: G.0 landing and takeoff-roll set (2026-12-22)
Set-up: `lowspeed_g.py` adds a slip ground plane (wheels on ground at z = -0.28 m, 20 mm below the body if the tail goes lower), the body rotated nose-up about the mains (x 1.72 m) with horizontal freestream, forces rotated back to body axes. Gear legs and wheels are not modelled, only the F.1 blisters. Ground is inviscid. Reference S 0.25 m2, cbar 0.4835 m, nose-up Cm. Re-referencing, NP and trim scripts: `npcalc.py`, `trim.py`, `takeoff_table.py`; data `g0_np_moments.json`, `g0_landing_trim.json`, `g0_takeoff_ground.json`.

## A1 Free-air and ground, canard 0 (medium)
| alpha | CL air | CL ground | Cm@1.4625 air | Cm@1.50 air | Cm@1.65 air | Cm@1.65 ground |
|---|---|---|---|---|---|---|
| 4 | 0.126 | | -0.035 | -0.025 | +0.014 | |
| 8 | 0.259 | 0.269 | -0.047 | -0.026 | +0.056 | +0.066 |
| 12 | 0.410 | 0.437 | -0.068 | -0.034 | +0.098 | +0.081 |
| 14 | 0.495 | 0.531 | -0.088 | -0.048 | +0.113 | +0.094 |
| 16 | 0.576 | 0.633 | -0.098 | -0.051 | +0.138 | +0.068 |
Ground effect raises CL 4 to 10% and moves the NP aft. No pitch-up break in CL or Cm up to alpha 16 (coarse to 18). Fine mesh (670k cells) CL: alpha 12 0.424 (medium 0.410, +3.4%), alpha 16 0.594 (medium 0.576, +3.1%).

## A2 Neutral point
Secant x_np (canard 0, medium): free air 1.50 (alpha 4-8), 1.52 (8-12), 1.57 (12-14), 1.52 (14-16); ground 1.61, 1.59, 1.76 (tail-limited). Fine mesh (670k cells, canard 0): 1.489 (alpha 4-8), 1.556 (8-12), 1.569 (12-16), i.e. 0.00 to +0.05 m aft of medium; NP moves aft with alpha by about 0.08 m between alpha 6 and 14. Scatter between intervals is +/-0.03 m, the same size as the mesh effect, so a margin below 0.03 m is not resolved.

## A3 Canard past saturation (medium, free air, Cm@1.65)
Deflection -10 / 0 / +10 / +15 / +20: alpha 8: -0.071 / +0.056 / +0.143 / +0.159 / +0.169; alpha 12: -0.032 / +0.098 / +0.153 / +0.159 / +0.187. The negative side is linear (0.0127/deg); the positive side saturates beyond 10 deg. At CG 1.65 m (aft of NP) the airframe pitches nose-up and trims with negative canard: -4.4 deg at alpha 8 (CL 0.25), -7.5 deg at alpha 12 (CL 0.38), about -11 deg at alpha 16.

## A4 Elevon (medium, free air, canard 0, Cm@1.65 / CL)
Up -5 / -10: alpha 8: +0.091 / +0.131 / CL 0.227 / 0.190; alpha 12: +0.133 / +0.182 / 0.371 / 0.332: nose-up and a loss of lift. Droop +5 / +10: alpha 12: +0.090 / +0.053 / CL 0.412 / 0.452. Droop 5 and elevon up 5 meshed with 7% more cells than the 10 deg cases; treat the 5 deg points as lower confidence.

## A5 Larger canard 0.115 m2 (medium, free air)
Slope at alpha 8: 0.0203/deg (0.068 m2: 0.0080); alpha 12: 0.0155 (0.0053), about 2.5 to 3 times. But at canard 0 it carries lift, so the NP moves forward to x 1.41 m (0.068 m2: 1.52); Cm@1.65 at canard 0 is +0.167 / +0.251 (alpha 8 / 12), so trim needs -8 deg (alpha 8) and -16 deg (alpha 12): a larger canard does not help trim at an aft CG at high alpha.

## A6 Takeoff roll in ground effect (alpha 0 / 2.5 / 5)
See the table in `g0_takeoff_ground.json`. Canard +10 and +15 do not stall: slope about 0.013/deg (0-10) and 0.010 to 0.012/deg (10-15); the first CL drop appears at alpha 5 with +15 (CL 0.172 vs 0.186). Elevon up -20 adds +0.14 to +0.16 in Cm about 1.49 at a cost of 0.10 to 0.12 in CL.

## A7 Sensitivity
Mesh: fine vs medium CL +3%, Cm +3%; NP scatter +/-0.03 m. Model form (RANS, slip ground, no gear legs, pressure force only) not quantified; treat moment values as +/-15%.

---
# Addendum 2: Rev G.2 long OML neutral point and main-gear stowage variants (2026-12-22)
Geometry: `build_g2.py` fuses the STEP bodies of `/mnt/project-files/cadasm/g2/oml3d/<folder>` (BODY, spine, nose pocket, main-gear fairings, wing, canard, upper fins; chute blister excluded) into one closed solid; `lowspeed_f.py --stl`. Medium mesh (about 250k cells), 126 kt, free air, canard 0, S 0.25 m2, cbar 0.4835 m, Cm nose-up about x 2.0066 m unless stated. x_np = secant between alpha 8 and 12.

| variant | CL a8 | Cm a8 | CL a12 | Cm a12 | Cm@1.582 a8 / a12 | x_np 8-12 (m) |
|---|---|---|---|---|---|---|
| core (body+wing+canard+fins) | 0.244 | 0.242 | 0.397 | 0.395 | +0.024 / +0.036 | 1.544 |
| long, original sponsons 95x40 mm | 0.252 | 0.375 | 0.439 | 0.628 | +0.149 / +0.230 | 1.382 |
| a: low profile 60x26 mm | 0.242 | 0.287 | 0.407 | 0.482 | +0.071 / +0.113 | 1.463 |
| b: under and behind wing | 0.236 | 0.254 | 0.392 | 0.407 | +0.042 / +0.053 | 1.551 |
| c: centreline belly bulge | 0.242 | 0.239 | 0.394 | 0.392 | +0.022 / +0.036 | 1.541 |
| d: wing-root bulge | 0.240 | 0.245 | 0.398 | 0.399 | +0.030 / +0.039 | 1.556 |
Other alpha intervals (original sponsons): 4-8 1.287, 12-16 1.342 m; core: 4-8 1.573 m. Fine mesh (670k cells) full model: alpha 8 and 12 CL and Cm are 1 to 2% above medium.

Findings: (1) body size is not the cause (core NP 1.54-1.57 m matches G.0 1.50-1.52 m); the original sponsons alone move the NP forward 0.17 to 0.29 m; spine and nose pocket have no effect. (2) Mechanism (alpha 12, full minus core, bins in `runs_lowspeed.jsonl` field `bins`): about +0.13 lift on the fairing region x 1.1-1.6 m and about -0.09 lift on the inboard wing and body x 1.8-2.3 m, net +0.04; Cm +0.233, of which +0.22 from the forward lift. (3) Variants b, c and d are within 0.003 to 0.013 m of the core NP; a (low profile) keeps 0.08 m of the shift. (4) Wing +0.06 m on the original-sponson model moves the NP +0.031 / +0.014 / +0.034 m (alpha 4-8 / 8-12 / 12-16), mean +0.026 m, about half of the +0.056 m estimate. (5) Ground effect at alpha 10 (original sponsons, mains x 1.67): CL 0.393, Cm 0.526 about 2.0066.
Uncertainty: mesh +/-2% in CL and Cm, NP interval scatter +/-0.03 m; RANS, pressure force only; fairings are lifting lofts only through their shape, gear legs and wheels not modelled.

## Addendum 3: gear_d2 (chosen stowage)
Medium, canard 0, free air, alpha 8 / 12 (CL, Cm about 2.0066, Cm about 1.582, x_np 8-12): earlier d2 version: 0.240 / 0.243, 0.396 / 0.399, +0.028 / +0.041, NP 1.543 m. Updated d2 (cover plateau 1.62-1.82 m, ramp from 1.55 m, 13 mm bulge): 0.238 / 0.243, 0.395 / 0.399, +0.031 / +0.042, NP 1.548 m. Core 1.544 m: gear_d2 is stability-neutral within the 0.01 m interval scatter.
