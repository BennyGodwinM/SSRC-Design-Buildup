# Rev G.2 rc8: belly gear structure check (hardpoint, credit, cut-outs)

Scope: structure for belly stowage (variant c; mechanism options A shrink strut at pivot x 1.67 m and B trailing link at pivot x 1.521 m, PR #123). Code: `structlight/pivotfe_belly.py` (wraps `pivotfe2.py` from PR #117), `structlight/belly_hardpoint.py` (hand checks, mass, net). Raw results `structlight/out/pv_*.json`, `belly_hardpoint.json`. US customary first where read; SI in parentheses. ASSUMED = no source.

## Answer in four lines
1. **The S52/S48 credit is real but the hardpoint that replaces it is not 0.05 kg.** S52 (0.160) and S48 (0.049) both vanish (-0.209 kg). A belly pivot needs its own external Ti saddle, pedestal, 360 degree band and doubler: **0.253 kg (0.56 lb), range 0.20 to 0.30**. The gear check booked 0.050.
2. **Net structure credit about -0.02 kg, not -0.16 kg** (range -0.10 to +0.07). Detail in section 3. rc8 should book **0.0 kg for B and about +0.13 kg for A**, not -0.07.
3. The loads are carried: FE skin failure index 0.44 to 0.72 at 0.12 in (3 mm) mesh, hat and lugs MS above +20 by hand, fuselage bending 4.9 ksi (34 MPa) against about 15 ksi (106 MPa) wrinkling. The saddle-edge corner is a singularity and is NOT proven (as in PR #117); the same 3-coupon test gates release.
4. **No wheel wells are cut into the fuselage.** The wheels stow in a fairing outside the skin; the shell keeps its tank, bladder and casing clearances. Only a linkage pass-through is possible, and it should not exist (section 4).

## 1. Credit check (what S52 and S48 are)
- **S52 +0.160** (lever G24, PR #117) is an *increment over the pivot items already inside the gear mass*: saddle Ti 1.5 mm 0.045/side, pedestal hat 0.006, doubler extension 0.004, band 1.2x25 mm 0.084 (the booked MG-110 0.008, MG-114 0.010, MG-115 0.045 were already in the d3 gear parts). Deleting S52 removes only the increment; the 0.063 kg of MG items stay in the gear mass unless the gear thread deletes them.
- **S48 0.049** (12-ply doubler plus rim, PR #115) is a stand-alone line and goes fully. The rib 1 move and lug plates (0.004, inside S52) also go.
- Total wing-root attachment structure of d3 was therefore about 0.160 + 0.063 + 0.049 = **0.272 kg**.

## 2. Belly hardpoint design (both options)
Why external: the engine bay skin is 0.016 in (0.4 mm) sandwich at R 3.85 in (97.9 mm), 1.5 mm outside the blanket (BUILD_STRUCTURE 10.G, REPORT_PIVOT); no internal frame or ring fits, so the gear thread's "belly frame ring FUS-301" must be an **external** member.
- **One common bracket for both legs** (pivots only 60 mm apart, brace anchors at y 0.085): Ti-6Al-4V saddle 4.7 x 5.5 in (120 x 140 mm) x 0.059 in (1.5 mm), feathered edge, 0.6 in (15 mm) corner radii, curved to the skin, bonded first, 4 M3 per row secondary (hot-rated film adhesive: ground-run skin 150 C with the fan).
- Box pedestal 60 x 90 mm, 1 mm walls, 8 mm tall, carrying two pivot lugs and two brace lugs (machined, 6 mm pin, 3 mm double shear).
- Doubler: 6-ply CFRP tapered to 3 under the saddle, plus a 3-ply ring 0.5 in (12 mm) outside it.
- 360 degree band 7075, 0.047 x 0.98 in (1.2 x 25 mm) at the saddle station (ovalisation, as PR #117).
- Why 120 x 140 and not the 100 x 80 of PR #117: the roll couple is 121 to 139 N m (89 to 103 lbf ft) about the centreline, 1.6 to 1.8 times the 77 N m of d3, so a 40 mm pedestal base sees a 2.9 kN couple. A 90 mm base halves it. FE: the old 100 x 80 saddle with a 50 x 40 pedestal gives skin FI 1.8, band 841 MPa (fails, MS -0.46); the 54 x 84 pedestal on a 110 x 130 saddle gives skin FI 1.75 at 0.08 in (2 mm) mesh (fails); 60 x 90 on 120 x 140 passes.

FE method (calibrated first): PR #117 case reproduced exactly (skin FI 0.94, Ti 219 MPa, band 386 MPa; PR said 0.92, 219, 386). Deformable shell, 0.375 mm [45,-45,0] skin, doubler, Ti saddle, band, 8 mm pedestal on a rigid footprint; loads at the pedestal top.

| Case (ult. loads per leg) | Mesh | Skin FI at saddle edge | Doubler FI | Ti saddle MPa (MS ult) | Band MPa (MS yield) |
|---|---|---|---|---|---|
| A, x 1.67, R 94.0, Mx 139, My 90, Fy 257, Fz 578; band 1.2 | 3 mm | 0.80 | 0.51 | 290 (+2.3) | 246 (+0.85) |
| A same | 2 mm | 1.51 | 0.61 | 354 (+1.7) | 262 (+0.73) |
| A, band 1.6 | 3 / 2 mm | 0.76 / 1.29 | 0.49 / 0.57 | 274 / 333 | 182 / 192 (+1.4 / +1.4) |
| A, no band | 3 mm | 1.18 | 0.57 | 292 | none |
| B equivalent, R 97.8, Mx 121, My 94; band 1.2 | 3 / 2 mm | 0.47 / 0.50 | 0.57 / 0.68 | 174 / 212 (+4.5 / +3.5) | 146 / 155 (+2.1 / +1.9) |
| B band 1.6 | 3 / 2 mm | 0.44 / 0.46 | 0.53 / 0.64 | 164 / 199 | 108 / 113 |
Hat FE stresses (0.9 to 1.5 GPa) are an artefact of the rigid footprint and are ignored, as in PR #117; hand check: axial 2 + roll bending 16 + pitch bending 15 + shear 3 = 36 MPa against Ti Ftu 950, MS +25. Lug bearing 67 MPa at 2.4 kN, MS +20.
Caveat that matters: B at x 1.521 could not be meshed directly (the structured grid in `pivotfe2` goes singular when the pedestal is not at x 1.67), so B is the same cylinder at x 1.67 with B's radius and loads (a cylinder is x-invariant; the local skin step is not modelled). The edge FI swings 0.47 to 1.51 with mesh and geometry: it is a singular corner, not a margin. Required, as for PR #117: feathered edge, 15 mm radii, 3-ply ring, **3-coupon bend test** on the saddle corner at 1.5 x ultimate with strain gauges 2 mm from the corner (pass below 0.55 x 7,600 microstrain), hot-adhesive peel coupon at 302 F (150 C).

Load inputs are the gear thread's ASSUMED values (578 / 289 / 257 N; pivot 1.0 to 1.8 kN, brace 1.3 to 2.4 kN; B shock 640 to 960 N over 60 to 90 mm reacts inside the leg and does not reach the skin). Moving the brace anchor outboard to y 0.11 m (-30 % brace load) is not needed for the skin; it only helps the lug.

## 3. Mass and net credit against rc7 (kg, both legs, one bracket)
| Item | kg |
|---|---|
| Ti saddle 120 x 140 x 1.5 mm, feathered (method gives 0.045 for the 100 x 80 saddle of PR #117) | 0.095 |
| Pedestal box and four lugs/anchors (ASSUMED) | 0.040 |
| Doubler 6-ply taper + 3-ply ring | 0.024 |
| Band 1.2 x 25 mm 360 degree (PR #117 figure scaled to R 97.8) | 0.085 |
| Adhesive and fasteners (ASSUMED) | 0.010 |
| **Belly hardpoint** | **0.253** (0.20 to 0.30) |
Deleted: S52 -0.160, S48 -0.049, inherited MG-110/114/115 -0.063 (if the gear thread's d3 parts removal does not already cover them; it lists skew unit and knuckle only).
**Structure-only net vs rc7: 0.253 - 0.209 - 0.063 = -0.019 kg** (range -0.10 to +0.07). The gear thread's own number: 0.050 - 0.209 = -0.159. **The credit is overstated by 0.14 kg.**
Applied to the gear check tables: B hardware net +0.049 becomes +0.190 (+0.049 - 0.050 + 0.253 - 0.063), with credit **-0.019** instead of -0.160; A +0.201 becomes +0.342, with credit **+0.133** instead of -0.008. rc8 now books -0.07; the supported figure is **about 0.0 kg for B** (inside the range) and **+0.13 kg for A**. Possible small savings, unbooked: band 0.8 x 25 mm (B FE band MS +1.0, -0.03 kg) but skin corner FI then rises; saddle trimmed when the CAD fits.

Option A versus B: A pivot x 1.67 (saddle x 1.61 to 1.73, directly under the wing LE root at 1.6745), shrink strut loads in the leg only; B pivot x 1.521 (saddle x 1.46 to 1.58). Hardpoint mass is the same for both (roll couple 121 vs 139 N m changes margins, not size). Saddle A starts 10 in (0.26 m) and saddle B 4.2 in (107 mm) aft of the tank end frame at x 1.354 m: both clear it.

## 4. Cut-outs, tank and fuselage bending
- **Wheel wells and doors are outside the skin.** Pod floor z -0.1246 m, skin line z -0.0986 (belly check section 1): the wheel (z -0.103 to -0.123), the 18 mm leg tube and the two 1.6 mm door leaves all sit below the skin. The shell is uncut: no hole in the sandwich, so no Kt, no edge frame, no change to the tank or bladder.
- **Pod over the tank end.** Option B's plateau starts at x 1.258 m, 4 in (96 mm) ahead of the tank end (1.354) and over the aft cell. It is an outside fairing only; the tank wall is untouched. Fuel at 7 to 12 mm annulus is cold (-37 C at altitude), so the stowed wheel and servo see no tank heat. The pod must not be bonded through the tank wall (bond to the skin OML only).
- **Pass-through:** a servo or crank that needs to enter the shell would be a 1 x 1.6 in (25 x 40 mm) hole (BUILD_STRUCTURE 10.13: Kt 3, MS above +3 with a 2-ply rim). The 25 to 40 kg-cm retract servos do not fit in 26 mm of pod depth with a crank: **unresolved, gear thread must place them**; if inside the skin they take tank or casing volume (0.1 to 0.2 L of fuel at x 1.2 to 1.35, not priced).
- **Fuselage bending/shear:** both legs 1,156 N ultimate acting 0.35 m ahead of the wing-root frame x 1.87 gives 404 N m: skin 4.9 ksi (34 MPa) on 0.4 mm faces, shear 1.4 ksi (9.4 MPa); wrinkling allowable about 15 ksi (106 MPa) (ASSUMED Rohacell 71 values, 0.45 knock-down). MS about +2 by hand. The wing-root Ti frames at 1.87 and 2.09 take the shear, as PR #81 loads.
- **Heat:** saddle sits on the casing front section (x 1.46 to 1.73) at flight skin 66 C, ground 150 C with the fan: hot-rated film adhesive for saddle and band, and the mandatory fan stays.
- **What moves:** (1) the "frame ring" becomes an external saddle (no internal member fits); (2) the wing root loses the well, the rim and the rib 1 move, restoring the original rib at y 0.12; (3) drawings: new part MG-110 (bracket), MG-114 (doubler) and MG-115 (band) redrawn at x 1.67 or 1.52, wing-root sheet D-G2-WELL-01 deleted.

## 5. Unproven
Saddle corner (singular, 3-coupon test); hot adhesive allowables; B at x 1.521 not meshed directly; inherited-items overlap with the gear thread's deletions; leg arm bending (121 N m on an 18 mm tube is the gear thread's job, not checked here); servo location; pod depth with real servos; 140 kt landing pitch and drag loads are the gear thread's ASSUMED values.
