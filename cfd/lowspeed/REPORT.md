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
