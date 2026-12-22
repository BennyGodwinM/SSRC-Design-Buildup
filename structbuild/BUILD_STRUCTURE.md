# SSRC-1 Rev F.2: structural design basis and build instructions
`REV F.2` · `DRAFT` · 2026-12-22 · Benny

Report-ready sections for the detailed design package. US customary units first, SI in parentheses. Every number that is not computed here carries its source or the tag ASSUMED. Figures are in `structbuild/figs/`, numbers in `structbuild/out/` and `structlight/out/`, code in `structbuild/` and `structlight/`. Rules from Benny: buildable in an amateur workshop, COTS first, retractable gear, cut weight as the design matures.

## 1. Scope and status
| Item | Status | Where |
|---|---|---|
| Wing panel, patch, spars, ribs, elevon pivot panel | FE done (Rev F.1 geometry, wing unchanged in F.2) | Sec. 3.1 |
| Tip-fin root fitting | Solid sub-model done; shell stays the margin basis | Sec. 3.2 |
| Fin-case reliability (Monte-Carlo) | Rerun on F.2: P(MS<0) 33 % | Sec. 3.3 |
| Joints: hot slip joint, side hatches | Rerun with F.2 loads | Sec. 3.4 |
| Joints: wing-lug stand-off stack, fin saddle | Wing lug rerun on F.2 loads and 540 C; fin saddle obsolete | Sec. 3.4 |
| Canard: two HV70, stub shafts, bearings, mounts | Sized by hand | Sec. 3.5 |
| Layup schedules, tooling, bonding, fasteners, proof and inspection | Written (this document) | Sec. 4 to 8 |

## 2. Theory and design basis
**2.1 Factors.** Limit load = highest load expected in service (6 g pull-up, dash gust, landing, chute 1.2 kips). Ultimate = 1.5 x limit (project factor, no further factors on composites). Margin of safety MS = allowable / applied − 1, evaluated at ultimate. Failure index FI = applied / allowable = 1 / (1 + MS).

**2.2 Laminates.** Plies are unidirectional T700S-class carbon, t_ply = 0.005 in (0.125 mm), 0 deg along the span (Toray T700S data sheet; transverse and shear values ASSUMED typical). Classical laminate theory gives the membrane stiffness A = Σ Q̄_k t_k and the smeared modulus E_eq = A / t. A ply is checked by strain transformation: ε_ply = T ε_lam, σ_ply = Q ε_ply, then maximum stress in fibre and a Hashin-type matrix/shear interaction (`wingstruct/laminate.py`). Design allowables are the lot-average strengths times a knock-down of 0.55 (ASSUMED, replaced by coupon data, Sec. 7.1).

**2.3 Sandwich.** The fuselage uses thin faces (t_f) on foam (t_c). Section properties: D ≈ E_f t_f (t_c + t_f)² / 2. Failure modes are face stress, core shear (Rohacell 51/71 allowable 1.3 MPa, 190 psi), wrinkling σ_w = 0.5 (E_f E_c G_c)^(1/3), and local dimpling. Buckling of a cylinder under bending uses the NASA SP-8007 knock-down (0.45 ASSUMED). The joints thread models the sandwich as a homogeneous shell with t_eq = √3 h and E_eq = 2 E_f t_f / t_eq (CalculiX S4 has no composite sections).

**2.4 Temperature.** Recovery temperature T_aw = T∞ (1 + r (γ−1)/2 M²) with r = 0.89. At M 1.2 sea level T_aw = 288 K × (1 + 0.89 × 0.2 × 1.44) = 362 K (192 F, 89 C). The Tg rule (CMH-17: wet Tg − 28 C) therefore needs a wet Tg of at least 117 C (243 F) on the outer skin, and more near the engine bay. An epoxy that cures at 250 F (121 C) usually has a wet Tg near 230 F: use a 356 F (180 C) class prepreg, or post-cure the 250 F system at 356 F free-standing. The engine bay uses BMI or high-Tg skins with aerogel and Ti foil (fuel/thermal thread, PR #25).

**2.5 Fastened joints.** Bolt shear V = F / n, bearing σ_br = V / (d t), checked against bearing allowables (7075 800 MPa; CFRP 450 MPa × 0.55 knock-down, ASSUMED). A bolt group reacting a couple M over arm a carries F = M / a per row. Bonded joints are limited by adhesive shear (ASSUMED 20 MPa, 2.9 ksi, for a 0.1 mm paste bond line at 200 F) and by peel; bolts are provided as a mechanical backup, not as the primary path, where Sec. 3.2 says so.

## 3. Verification results
### 3.1 Wing panel (Rev F.1 geometry; F.2 does not change the wing)
`wingstruct/` CalculiX shell model, all ultimate cases. Minimum margin without fin loads **+1.35** (patch region, LC1-LC8). With the tip-fin loads superposed the governing case is FIN+LC2 (+6 g, M 1.1) at **+0.11** in the patch, 1.8 in (47 mm) inboard of the slot edge and 0.6 in (15 mm) ahead of the rear spar line. Mass per wing half: skin 0.037 kg, patch 0.059 kg, total panel 0.239 kg. Wing first bending frequency ≈ 229 Hz (Rev E.3 value; F.1 patch trim leaves modes unchanged within 1 %). Source: `structlight/MC_SENSITIVITY.md`, `structlight/out/wing_trials_F1.json`.

### 3.2 Tip-fin root fitting, solid sub-model (new)
Model `structlight/finfit.py`: C3D8I solid window y = 5.5-11.8 in (0.14-0.30 m), ξ = 0.20-0.62 with skins as laminate-equivalent orthotropic layers, Rohacell 71 core, 10-ply rear spar web, 8-ply double ribs at the slot edges (0.04 in, 1 mm), 0.08 in (2 mm) 7075 angles, 7075 root block, fin loads applied to the block (up + down fin ultimate: F = 72 / 1386 / −14 N, M = −131 N·m), boundary displacements taken from the global shell run of the same case (cut-boundary submodelling). Mesh 0.12 in (3 mm) and 0.08 in (2 mm) agree within 1.5 %.

| Component (FI, ultimate) | LC2 | LC3 | LC8 |
|---|---|---|---|
| Wing patch, solid, bonded angles | 0.37 | 0.40 | 0.37 |
| Wing patch, global shell (same load) | 0.90 | 0.76 | 0.89 |
| Double rib | 0.14 | 0.14 | 0.12 |
| 7075 angle | 0.21 | 0.22 | 0.22 |
| 7075 fin block | 0.18 | 0.21 | 0.18 |
| Bolts-only (no bond), patch / rib / angle | 3.3 / 2.9 / 1.1 | 3.3 / 2.8 / 1.1 | 3.2 / 2.9 / 1.1 |

Findings (FIG 3.4):
1. **The angles must be bonded, bolts are the backup, and the bond area must grow.** With the adhesive neglected (rib 2 mm) the four M3 per edge carry up to 110 lbf (0.5 kN) each and the 0.04 in rib and the patch go to FI 2.9-3.3. With the angle bonded every component is below FI 0.4. The couple force per slot edge is Mx / 0.55 in = 131 N·m / 14 mm = 2,100 lbf (9.4 kN). A flat 0.08 in angle bonds only 0.75 in² (481 mm², web face on the rib): at 2.9 ksi (20 MPa) that is MS +0.03 with no knock-down and **−0.49 with the 0.5 peel and ageing factor (ASSUMED), so it is not acceptable.** Fix (design change FIN-ANGLE-2): make the angle a **7075 channel**, web 0.08 in (2 mm) on the rib and two flanges 0.2 x 0.06 in (5 x 1.5 mm) bonded to the inner skin faces, and add a **3-ply (0.015 in, 0.375 mm) CFRP wrap strap** laid first around the rib end and 0.8 in (20 mm) onto each skin. Bond area 1.9 in² (1,221 mm²): MS +1.61 without and **+0.30 with the 0.5 factor**. The strap carries half the couple force each side, 169 MPa over 74 x 0.375 mm (MS +1.08 against 350 MPa), lap shear 3.2 MPa (MS +2.2 with the factor). Mass +0.2 oz (5.7 g) per slot edge, **+0.023 kg per aircraft** (4 edges). The solid model already assumed a fully bonded angle, so its stresses stand. Coupon: a single-lap 7075 to CFRP bond coupon per batch (Sec. 7.1).
2. **The solid model does not replace the shell margin.** In a model with zero direct fin load the solid skin still shows FI 1.5 at y 10.5 in (0.266 m), 0.2 in (4 mm) ahead of the rear spar line. That hot spot is driven by the displacement boundary (global shell field mapped onto a thin 0.2 in wedge) and exists with the fin load removed, so it is a sub-model artefact, not a fin result; the patch value 0.37 is boundary-driven too. The shell value (MS +0.11) stays the margin basis, the solid result is used for the hardware (angle, block, rib, bolts) and for load path.
3. Not modelled: adhesive peel, bolt preload, rib-to-skin fillet, thermal gradient. Open item.

### 3.3 Fin-case reliability (Monte-Carlo, N = 20,000, F.2 rerun)
Inputs: wing load σ 8 %, fin load σ 20 % (ASSUMED, the sideslip CFD will tighten it), ply thickness σ 3 %, allowable σ 8 %. Response surface from FE trials. **MS mean +0.14, P5 −0.25, P50 +0.11, P95 +0.61; P(MS<0) = 33 %.** Fin load carries 75 % of the spread (elasticity 1.07; allowable −1.00; ply thickness −1.10; wing load −0.08). Eight patch plies stay (coordinator decision); against limit load and mean allowable the probability of failure is about 1 × 10⁻⁵. Source `structlight/out/mc_sens.json`. The margin goes up when the sideslip CFD gives a lower fin load: MS 0.11 → 0.29 at −15 % fin load (FI scales 1.07 per unit fin load).

### 3.4 Joints and local fittings (F.2 rerun)
- **Hot/cold slip joint** (BMI shell to Ti aft tube, 15 degree sector, 24 fingers, `joints/slip.py`, 537 C tube): load flux 26.8 kN/m (Rev E 23.4 kN/m envelope + 3.4 kN/m for the 1.8 kN chute pull; the centre-fin yaw term is no longer a separate load with tip fins, kept as a conservative envelope). Stresses rise 9-10 % over Rev E.6. Adopted finger (12 mm, L12): thermal + ultimate hot-case Ti peak 412 MPa away from the bolts against the 555 MPa hot allowable used in the joints report (MS +0.35, was +0.45). The 716-762 MPa bolt-zone number printed by the model is the point-tie singularity, not a margin (the report always hand-checked it); the hand check uses the tie reactions: hot case 92 lbf (408 N) per M3, bolt line at 370 C (Ti) and 120 C (BMI doubler). Ti tube 0.4 mm bearing (Fbru 1400 MPa x 0.65 hot knock-down ASSUMED): **MS +1.68**. **BMI doubler, 4-ply 0.022 in (0.56 mm): bearing MS +0.02 (Fbr 450 MPa x 0.55, ASSUMED) is the thin item.** Lightest fix: **5-ply doubler 0.028 in (0.70 mm) over x 2.45-2.50 m: MS +0.27, +0.013 lb (6.0 g)**; a 6-ply (0.84 mm) gives +0.53 for 12 g. A bonded Ti bearing washer or 4 bolts per finger cost more mass (+53 g for the bolts). Recommend the 5-ply doubler, then coupon-check the bearing allowable (Sec. 7.1).
- **Side hatches** (Z4, 11.8 x 3.2 in, 0.30 x 0.08 m; loads M 346 N·m, V 1394 N from F.2 zone loads, Rev E 329 / 1396): uncut shell 54 MPa; open cut-out 488 MPa (buckling factor 0.98, fails); with 8 x 2 mm CFRP edge caps plus end bands 187 MPa, buckling factor 1.39 → MS +0.39 for buckling. Same result as E.6 within 3 %. The belly hatch is replaced by the pod cut-out (rim caps 16 x 4 mm plus end frames, `structlight/fus_f1.py`).
- **Wing aft-root stand-off stack** (`joints/unit.py wing`, rerun on F.2: flange couple 5.5 kN vs 4.89 kN, so axial load per post 1,384 N, lateral 258 N; hot face 1,000 F / 540 C as in the propulsion thread's note for any post touching the shroud or frame; lug at x ≈ 2.28 m, rear spar frame x 2.09 m). Adopted stack (18 mm Ti post, 8 mm polyimide break, Ti-6Al-4V M4 bolt): lug underside 123 C (unchanged), combined peak von Mises (sum of maxima, conservative) pad 591, post 909, washer 115, lug block 395, bolt 597 MPa, **3 to 8 % above Rev E.6 (pad 552, post 860, lug 383, bolt 569)**; stack growth 97 µm, axial stiffness 26 MN/m. Conclusions of the joints report stand: CFRP or Ti lug block only (7075 limit 120 C is missed by 3 C), a 0.5 mm radial float is required (rigid mounting turns 0.35 mm of hot-frame growth into 11 kN), radiation onto the lug is not modelled (open). The ground-run and soak-back temperatures are not in this steady model: see Sec. 9, which makes a fan and a starter cool-down mandatory. The fin saddle posts on the hot tube are obsolete (tip fins attach to the wing, Sec. 3.2).
- **Main gear into wing-root frames** (x 1.72 m, one-wheel landing Fz 1099 N, Fx 275 N per leg, `analysis/gear/loads.json`): included in the F.1 fuselage FE (`structlight/fus_f1.py`, results `fus_f1_*.json`).

### 3.5 Canard: two HV70 servos, stub shafts (new, hand sizing)
The shaft cannot cross the 3.2 in (82 mm) duct, so each panel has its own stub shaft, bearing pair and servo (12.7 N·m total, 6.35 N·m per panel). Loads at 0.068 m² (Rev E sizing scaled by S / 0.035): limit panel normal force 45 lbf (101 N x 1.94 = 196 N), ultimate 66 lbf (295 N), overhang 2.4 in (60.8 mm), per-panel torque 1.4 / 2.7 / 3.9 N·m (mission / 6 deg / 10 deg).

Equations (reactions of a bearing pair with spacing L, overhang a):
R_out = N_ult (a + L) / L  and  R_in = N_ult a / L; shaft bending M = N_ult a = 17.9 N·m; σ = M c / I; τ = T c / J; σ_vm = √(σ² + 3 τ²).
Annulus between duct (82 mm) and fuselage skin at x 0.70 m is 1.34 in (34 mm), so with 0.31 in (8 mm) wide bearings centred 0.16 in (4 mm) from each end the centre spacing is L ≤ 1.0 in (26 mm). The SKF 61800 (C0 585 N) fails at any spacing in the annulus (outer reaction 822 N even at 34 mm). **Selected: SKF 6000 deep-groove, 10 x 26 x 8 mm, static rating C0 = 1.96 kN, 0.65 oz (18.5 g), two per panel.** Source: RS Components listing for the SKF 6000 (C0 1.96 kN, C 4.75 kN, 18.5 g); the SKF 61802 listing is inconsistent (0.8 or 1.1 kN) so it is not used. At L = 1.0 in (26 mm): R_out = 221 lbf (984 N), MS +0.99; R_in = 155 lbf (689 N), MS +1.84, against C0 at ultimate load. The 10 x 8 mm 17-4PH stub (σ_vm 321 MPa, MS +2.3) stays. The outer 6000 sits flush with the skin line in a lined housing ring on the canard frame. **Mass delta: four 6000 (74 g) replace four 61800 (10 g) = +64 g; two 14 g stubs replace the single 34 g shaft = −6 g; housings about +10 g: total +0.068 kg per aircraft.** C0 is a permanent-deformation limit, not a fatigue rating; at these loads life is not an issue (canard thread). Servo mount: HV70 output torque 6.35 N·m x 1.5 = 9.5 N·m reacted by a bolt couple on a 1.2-1.6 in (30-40 mm) arm: 27-36 lbf (119-159 N) per bolt pair: M3 A286 shear MS +26, bearing in 0.08 in (2 mm) 7075 mount plate MS +29, in a 0.04 in (1 mm) CFRP plate MS +3.7, so the mount plate is 7075 or a 3-ply local doubler. Result file `structbuild/out/canard_stub.json`.

## 4. Part cards: layup schedules
Ply angles: 0 deg = span (wing, fin, canard), axial (fuselage tube). Ply thickness 0.005 in (0.125 mm) unless stated. Orientation sequence listed bottom to top (tool side first). Prepreg: 356 F class, 0.005 in UD tape and 0.14 mm plain-weave fabric (Rock West; price and availability in `mfg/`). Core Rohacell 71 IG-F (wing, 4.7 lb/ft³, 75 kg/m³), Rohacell 51 IG-F (fuselage).

### 4.1 Wing panel (each of 2) — FIG 3.1, 4.1
| Element | Layup / material | Notes |
|---|---|---|
| Upper and lower skin | [+45, −45, 0, 0, −45, +45], 6 ply, 0.030 in (0.75 mm) | Symmetric, ±45 outer plies against fluttering (flutter screen needs the ±45 plies) |
| Fin patch, both skins | Skin + 8 extra 0 deg plies inserted at mid-plane, 14 ply, 0.069 in (1.75 mm) | From ξ = 0.34 to 0.62, y = 3.9-9.8 in (0.10-0.25 m). Stagger ply drops 0.12 in (3 mm) per ply, shortest ply nearest the skin |
| Core | Rohacell 71 IG-F hot-wire cut, 0.4-0.6 in (10-15 mm) thick root to mid span | Fill 55 % of box volume after cut-outs (ASSUMED) |
| Front spar (30 % c) web | [+45, −45, 0, 0, −45, +45] | Cap bands 10 % chord wide, skin + 4 extra 0 ply |
| Rear spar (62 % c) web | [+45, −45, 0×6, −45, +45], 10 ply, 0.049 in (1.25 mm) | Box closes here; extended through the fin root |
| Pivot beam (75 % c) web | same 10-ply as rear spar | Carries the 3 elevon bearing lugs |
| Ribs | [+45, −45, 0×4, −45, +45], 8 ply (0.04 in, 1 mm) | At the hinge stations and slot edges (double ribs), tip. Root rib 0.12 in (3 mm) |
| Root doubler | 0.064 in (1.625 mm) CFRP, bolt-bearing | 12 M3 (2 rows of 6) into the wing-root frames |
| Elevon pivot panel | Skin [+45, −45, 0, 0, −45, +45] on foam; ribs 6 ply | ±5 deg, 3 bearings per panel, 0.5 mm radial float |

Check list: the document `wingstruct/build_docs.py` mentions 4-ply 0.5 mm root ribs while `params_ws.json` carries 8-ply; this section follows params (8 ply). Confirm with the wing owner. Outer 2 in (50 mm) of each wing is solid laminate (no foam) because the tip is 0.12 in (3 mm) thick (`DFM.md`), +0.01 kg per half.

### 4.2 Tip fins (up and down, each side)
Skin: 12 ply, 0.059 in (1.5 mm) solid, **PROPOSED** [+45, −45, 0, 0, 0, 0]s with the 0 deg plies along the fin height; confirm with the fin thread flutter check (ratio 1.14 at the screen). t/c 3 %, root 0.19 in (4.8 mm) thick, up fin 0.0327 m² each (mass 0.29 kg), down fin smaller (0.095 kg total per side). Root fitting: Sec. 3.2 (7075 block, two 0.08 in angles, four M3 per edge plus bond, wrap-around doubler). No core: laminate cured between two machined plates (Sec. 5).

### 4.3 Canard panels (each of 2)
CFRP skins 2 x 0.020 in (0.5 mm = 4 ply [+45, −45, −45, +45]) on 3.7 lb/ft³ (60 kg/m³) foam, root tang 0.4 oz (12 g) pinned to the 17-4PH stub shaft. Panel mass 0.045 lb (20.7 g) at 0.035 m², x1.94 at 0.068 m² (0.04 kg). Stub shaft, bearings and servo mount per Sec. 3.5. Panel stiffness at 0.14 m exposed span needs the flutter recheck (CANARD_F2.md).

### 4.4 Fuselage shell (lean2, Rev F.2 zones) — FIG 4.2
| Zone | x range, in (m) | Skin | Frames |
|---|---|---|---|
| Z1 nose + lip | 0-13.8 (0-0.35) | 2 ply QI | Pitch 14 in (0.35 m), CFRP 6 x 6 x 1 mm; Al 7075 lip ring x < 5.9 in (0.15 m) |
| Z2 avionics, canard, pod | 13.8-39.4 (0.35-1.00) | 1-ply faces (0.14 mm) on 1.0 mm Rohacell 51 | Pitch 21.7 in (0.55 m); canard stub frame at x 27.6 in (0.70 m), Al 7075; pod rim caps 16 x 4 mm CFRP at the cut-out x 0.40-0.92 m plus end frames |
| Z3 fuel bay | 39.4-57.1 (1.00-1.45) | 1-ply faces on 1.2 mm core | Pitch 21.7 in; 4 annular bladders in the 8 mm (5.5 mm bump) annulus |
| Z4 engine bay | 57.1-86.6 (1.45-2.20) | 1-ply BMI/high-Tg faces on 1.2 mm core + 3 mm aerogel | Pitch 13.8 in (0.35 m), CFRP frames 6 x 8 x 1 mm, Ti mount rings; main gear at x 1.72 m tying into the wing-root spar frames at x 1.86 and 2.09 m (7075 band 2.5 x 25 mm + waterjet CFRP plate) |
| Z5 aft tube | 86.6-92.4 (2.20-2.35) | Ti-6Al-4V 0.4 mm (0.3 mm proven by hand check: buckling MS +10) | Ti rings 6 x 6 x 0.5 mm, pitch 5.9 in (0.15 m); chute hardpoint at the tail frame, 1.8 kN ultimate |
| Z6 hot tail | 92.4-98.4 (2.35-2.50) | Inconel 625, 0.4 mm (0.25 mm proven: buckling MS +242 hand) | same rings |

Faces: single plain-weave ply 0.0055 in (0.14 mm), quasi-iso by bias cut. Local 2-3 ply face patches at hatches (Sec. 3.4). Duct: 0.3 mm CFRP rings and 0.5 mm collapse-proof tube; engine mounts T02/T03 Ti.

### 4.5 Hatches and cut-outs
Side hatches: 11.8 x 3.2 in, corner radius 0.31 in (8 mm), edge caps 8 x 2 mm CFRP (restores I), end hoop bands 2.5 mm x 8 mm, door with 4 M3 per side (quarter-turn latches optional, +0.03 kg). Pod cut-out: rim caps 0.63 x 0.16 in (16 x 4 mm) CFRP, end frames 0.04 in (1 mm) CFRP ring, fairing separate.

## 5. Tooling and mould approach (amateur workshop) — FIG 5.1
Reference shop: vacuum bag and oven or hot box to 356 F, freezer for prepreg, hobby CNC router (about 2 x 3 ft), manual lathe and mill, TIG welder, spot welder, resin and filament printers, hot-wire foam cutter, impulse sealer, and waterjet or laser parts bought in (DFM.md).
| Part | Tool | Build |
|---|---|---|
| Wing panel | Two-part CNC tooling-board mould (epoxy block 50-70 lb/ft³), surface sealed, release agent, 4 alignment pins | Foam core hot-wired from templates; spar and rib webs laid flat and bonded; skins laid in each half, core and webs closed into the mould, vacuum bag over the clamped halves, cure |
| Tip fin | Two machined tooling plates, clamp bolts | 12 ply laid in each plate, closed on the root fitting block, cured under clamp pressure; thickness survey on first part (target 0.002 in, 0.05 mm, tolerance 0.1 mm) |
| Canard panel | Two-part board mould | As wing, 4-ply skins |
| Fuselage shell | Two female half-moulds (upper and lower, or four quarter shells in Z2-Z4) from CNC foam over a fibreglass skin | Face ply, core strips with butt joints filled by micro-balloon epoxy, second face ply, vacuum bag; halves bonded along 0.4 in (10 mm) longeron flanges |
| Frames, doublers, hatch doors | Waterjet CFRP plate 1-3 mm (bought) | Drilled in a printed jig, bonded |
| Duct | Mandrel (rolled aluminium tube or wax core), wet-out as 2 plies | Cured on the mandrel |
| Aft Ti and Inconel tubes | Bought welded blank (outsourced) or rolled sheet with a lap seam (+0.11 kg) | Cut, formed on slip rolls, fitted to rings |
| Engine mount rings | CNC machined from Ti plate (outsourced) | Hat section 8 x 12 mm, web 1 mm minimum |

Mould quality rules: no steps on the aerodynamic surface larger than 0.004 in (0.1 mm); sealed and polished mould; gelcoat or two coats of release; trim line scribed. Tool temperature rating above the cure temperature (epoxy tooling board 356 F, check the grade).

## 6. Process instructions
**6.1 Kitting and storage.** Prepreg stored at 0 F (−18 C), out time logged (ASSUMED 3 weeks at room temperature for OOA tape). Thaw sealed to room temperature before opening. Cut plies with a plotter or a hand template, mark ply number and fibre angle on each, kit each part into a bag.

**6.2 Layup.** Clean mould, release, place plies in the order of Sec. 4, debulk every 3 plies for 5 minutes at 25 inHg (85 kPa) vacuum. Ply drops staggered 0.12 in. Peel ply on bond surfaces. Witness coupon: a 12 x 12 in flat panel of the same layup in the same bag.

**6.3 Bagging and cure.** Breather over peel ply and release film, edge breather every 3 in, bag, check leak rate below 1 inHg in 5 min. Cure per FIG 6.1 (supplier schedule governs); thermocouple on the thickest section (root patch next to the thin tip, thermal lag) and one in the oven; cool below 140 F under vacuum before releasing.

**6.4 Bonding.** Surfaces: peel ply removed immediately before bonding, or abrade with 180 grit, wipe with isopropyl alcohol. Adhesive: two-part structural epoxy paste or film, rated for the local temperature, 3 % glass beads of 0.005 in (0.13 mm) to set bond-line thickness; clamp or bag pressure 5 psi (35 kPa), cure per data sheet. No bonded joint near the engine bay without a heat-rated adhesive (200 F or above).

**6.5 Fasteners.**
| Location | Fastener | Callout |
|---|---|---|
| Wing root to frames, 12 per wing | M3 A286 socket head, bearing washers 7075 | Torque 8 lbf·in (0.9 N·m) ASSUMED; all-metal locknut or safety wire above 250 F; drill through a printed jig |
| Fin fitting, 4 per edge | M3 A286, in addition to bond | Bond first (Sec. 3.2), then bolt; torque 8 lbf·in |
| Fuselage circumferential joints, 24 per flange; hot joint 48 | M3 A286 / Ti M3 on the hot joint | Drill with a jig, 1.5 D edge distance; hot joint holes chamfered; BMI doubler 5 plies (see Sec. 3.4) |
| Hatch doors, 4 per side | M3 or quarter-turn | Captive nut plate |
| Servo mounts, canard | M3 A286 into 7075 plate | Thread locker only on cold side |
| Gear | Bought ER-200 retracts and 90 mm oleos, bolted to wing-root frames | Per supplier torque; one-wheel landing Fz 1099 N, Fx 275 N |
| Chute hardpoint | 7075 eye on tail frame, 1.8 kN ultimate | Proof 1.2 kN limit |

## 7. Proof testing and inspection per part
**7.1 Coupons.** With every batch: 6 plies tension strip coupons (0 and 90 deg) and a short-beam shear coupon from the witness panel, tested on a bench with a luggage scale or hydraulic jack and digital gauge. Required: 0 deg tension ≥ 0.55 × 2860 MPa equivalent after the layup knock-down; otherwise the batch fails and the margin tables are recomputed with the measured value. Fibre volume by burn-off: 55-62 %.
**7.2 Per part.**
| Part | Inspection | Proof / acceptance |
|---|---|---|
| Wing panel | Weigh (±5 % of 0.239 kg half), tap test all bond lines, thickness gauge at 8 points, root-bolt hole check, mould mark | Proof at limit on a six-pad whiffle tree: 154, 145, 132, 115, 91, 51 N per pad root to tip, 688 N (155 lbf) per wing (FIG 7.1); tip deflection within ±15 % of FE; no tap change after. First article to 150 % (1,030 N) on a spare |
| Tip fin | Weigh, thickness survey 0.1 mm, fitting bond coverage (tap) | Side-load proof 100 % limit (≈ 924 N, 208 lbf, combined up + down fin) applied at the fin centroid, 1 in dial gauge at the fin tip; first article to 150 % on a spare |
| Canard panel and stub | Backlash < 0.5 deg at the horn, free rotation with bearing pair, shaft fit 0.0005 in | Hang a 66 lbf (295 N) load at 2.4 in on the panel root: no permanent set; servo stall at 6.35 N·m holds the horn |
| Fuselage shell | Weigh, tap test sandwich, hatch fit | Pseudo-test panel (4 ft strip) in 3-point bend to local buckling to confirm the 0.45 knock-down; hatch cut-out at limit with caps |
| Frames, gear mounts | Bond coverage, bolt hole location | Gear mount 1,099 N vertical + 275 N drag on the bolted fitting |
| Chute hardpoint | Weld or bond coverage | 1.2 kN pull proof, spare to 1.8 kN |
| Hot joint | Hole chamfer, finger gap | Thermal soak to 700 F, fit check cold |
**7.3 Acceptance gate.** No flight part flies until: coupon test passed, mass within 5 % of the bill, proof test passed, no tap indication. Rejected parts are kept to calibrate the tap test.

## 8. Open items
1. Coupon allowables (7.1) replace every ASSUMED knock-down.
2. Fin side load: sideslip CFD from the CFD thread; refine P(MS<0) = 33 % (Sec. 3.3).
3. Wing aft-root lug temperature in the engine bay and unit-stack rerun (Sec. 3.4). Slip-joint BMI doubler 5 plies (MS +0.27 on an ASSUMED bearing allowable).
4. Solid fin-fitting model: adhesive peel and a clean boundary treatment (an artefact in the 6-ply skin behind the fin, Sec. 3.2); first-article test before flight.
5. Servo-stall hinge moment and flutter at the 0.068 m² canard (CANARD_F2.md); bearing C0 values to verify.
6. Mass lines: new stub shafts (about 0.06 lb, 28 g total), patch and doublers; tell the mass thread.

Sources: Toray T700S data sheet; HexPly 8552 data sheet; Evonik Rohacell data (via Rock West table); SKF catalogue (61800, 6000-class: verify); NASA SP-8007; CMH-17 Tg rule; MMPDS-class typical values for 7075-T6 and Ti-6Al-4V (all as cited in `wingstruct/params_ws.json` and `src/ssrc/fus_core.py`).

## 9. Hot-zone operating requirements (ground run and shutdown)
Source: propulsion thread, `propulsion/weight/out/lug_temps.json` (PR #82, b1fc00b): wing lug at x ≈ 2.28 m over the 20 in (0.5 m) IN625 shroud; stack shroud, 0.04 in (1 mm) gap, 0.16 in (4 mm) blanket, 0.4 mm Ti skin. Shroud wall temperature is ASSUMED (1,160-1,430 F, 900-1,050 K). Limits used: CFRP skin 259 F (126 C, wet Tg − 28 C), BMI 450 F (232 C).
| Condition | Outer skin at the lug | Against the limit | Requirement |
|---|---|---|---|
| Flight, M 1.1 at 4 km | 135-145 F (57-63 C) | well below | none |
| Ground run, still air | 497-646 F (258-341 C) | **exceeds CFRP and BMI** | Never run the engine in still air at the airframe |
| Ground run, 25 m/s (49 kt) fan | 206-251 F (97-122 C) | 4 C under the CFRP limit | **Mandatory fan, 25 m/s or more across the lug region, aimed at x 2.0-2.5 m.** Skin thermocouple on the lug frame; abort the run above 230 F (110 C) |
| Shutdown soak-back, no cool-down | 224-428 F (107-220 C), peak 100-170 s after shutdown | **exceeds the CFRP limit** | Do not shut down from high power |
| Shutdown with 60 s starter cool-down | about 150 F (66 C) | below | **Mandatory: starter-motor cool-down of at least 60 s after every run, fan on during it** |
Any bolt or post that touches the shroud or frame sees the hot wall, 1,000 F (540 C), which is the hot-face temperature of the stand-off stack (Sec. 3.4). Operating checklist items: fan positioned and running before start, skin thermocouple reading logged, cool-down cycle completed before the cowl is touched, post-run inspection of the lug stack for discoloured polyimide washers. These belong in the ground-test and flight-test procedures.

`Benny` · 2026-12-22 · FIG/TBL numbers refer to `structbuild/figs/`

---

## 10. Rev G.0 delta (frozen 6e808b9): what changes in the build

`SSRC_REV=G`. Wing 0.20 m² at x_le 1.6745 m, one P550 (engine x 1.434–1.85 m) plus afterburner module (x 1.85–2.5 m, SS321 0.9 mm outer shell). Sources: `structlight/fus_g.py`, `g_fin_q28.py`, `g_skin_q28.py`, `structbuild/aft_thermal_G.py`; outputs in `structlight/out/`, `structbuild/out/`.

### 10.1 Operating requirement: q ≤ 28 kPa (587 psf)
The F-geometry fin load (Mx 148 N·m = 109 lbf·ft) was derived at q ≈ 59 kPa (M1.1, 3 km). G.0 dashes M1.05 at 8–9 km (q 24–27 kPa). With the Rev G envelope cap of **28 kPa** (SAS and flight plan must hold it in climb and descent) fin loads are scaled by 28/59 = 0.475 (ASSUMED linear in q; CFD sideslip load on G.0 will replace it).

| TBL 10.1 Wing fin case, 6-ply skin, ultimate | MS fin | MS non-fin | patch/half |
|---|---|---|---|
| Old q (148 N·m), both fins, 8 plies | −0.55 | +0.87 | 0.045 kg |
| 28 kPa, both fins, 8 plies | −0.05 | +0.87 | 0.045 kg |
| **28 kPa, up fin only, 8 plies** | **+0.16** | +0.87 | 0.045 kg |
| 28 kPa, up only, 6 / 4 / 0 plies | +0.08 / +0.02 / −0.54 | | 0.039 / 0.032 / 0.019 kg |

The up fin carries the moment (148 vs 16.5 N·m for the down fin), so the down-fin deletion helps by about 0.2 of margin, not by half. **Build: 8-ply patch (kept), up fins only.** No hard point needed at 28 kPa. Margin +0.16 is thin and rests on the load scaling: re-confirm with the G.0 sideslip CFD, and re-run the fin Monte-Carlo.
Skin cannot be thinned: 4 plies [45,−45,−45,45] gives MS −0.42 (fin) and −0.04 (non-fin); [45,0,0,45] −0.86 fin. Wing shell is driven by n = 6 g, not by q.

### 10.2 Fuselage and aft module
- Pod cut-out: FE peak 488 MPa (rim 16×4; 20×5 455; 24×6 439; no pod 66) is a sharp-corner singularity. Build with ≥ 10 mm corner radius and a 2-ply face doubler (+~0.01 kg). Hand check net section ×1.8×Kt 2.5 ≈ 170 MPa vs 350 allowable.
- Both wing-root spar frames (x 1.87, 2.07 m) sit on the hot module: **Ti-6Al-4V frames** (+~0.04 kg each, 7075 is limited to ~120 °C). Chute hardpoint moves to the x 1.85 m frame (cold side).
- Z5 module shell: SS321 0.9 mm, buckling MS +15.6 on loads M 236 N·m, V 1044 N. It is over-strength by an order of magnitude (thermal and stiffness set it, not strength).
- Skin temperature (analytic, liner 1100 K wet / 1050 K dry, blanket k 0.05 W/m·K ASSUMED, `aft_thermal_G.json`):

| TBL 10.2 Outer shell °C (°F) | bare | 2 mm blanket | 4 mm |
|---|---|---|---|
| Flight M1.05, 9 km | 131 (268) | 66 (151) | 37 (99) |
| Flight dry M1.1, 4 km | 110 (230) | 72 (162) | 52 (126) |
| Ground, 25 m/s fan | 378 (712) | 219 (426) | 148 (298) |
| Ground, still air | 551 (1024) | 387 (729) | 306 (583) |
Build: 2 mm aerogel blanket on the module shell (+0.09 kg). Ground-run fan (≥25 m/s) and 60 s cool-down stay mandatory (Sec. 9): still-air ground case exceeds BMI and Ti-adhesive limits even with the blanket.

### 10.3 Joints
- Slip joint moves to the engine/module interface x ≈ 1.85 m; flux 14 kN/m vs 23.4 before (R 0.0875, M 330 N·m). FE bolt-zone peak is the point-tie singularity (539 MPa Ti at the finger root, not a margin). Hand bearing on the BMI doubler: MS +0.02 at old flux scales to ≈ +0.70, so the F.2 5-ply doubler (+6 g) is not needed: **back to 4 plies (−0.006 kg)**.
- Wing-lug stack: spar frames now Ti; lug temperature set by module shell (blanketed 66 °C in flight): lug stack rerun not needed beyond the Ti-frame change. Re-check when the CAD thread fixes frame stations.
- Side hatches: see 10.4.

### 10.4 Saving candidates, each tested
| TBL 10.3 | Verdict | kg | Basis |
|---|---|---|---|
| Delete side hatches | **Confirm, conditional** | −0.17 | Uncut shell buckling factor 3.8 vs 1.39 capped; engine access by splitting the x 1.434 / 1.85 joints (needs ops check) |
| Delete down tip fins | Confirm structurally | −0.15 (Rev G figure) | Up-only fin case +0.16 vs −0.05; stability check by six-DOF |
| Module shell as structural aft body (drop separate Ti Z5 tube 0.35 kg, add flange/blanket 0.15) | **Conditional on engine thread** | −0.20 | Shell strength margin +15.6; module mass book shows only 0.26 kg partial tube |
| Slip doubler 5→4 ply | Confirm | −0.006 | Flux ×0.6 |
| Thin-ply faces | **Reject** | 0 | 4-ply skins fail (MS −0.04/−0.42); thin-ply tape is not COTS or amateur-friendly; wing skin already 6 plies at 0.125 mm |
| Paint-free finish | **Reject as extra** | 0 | 0.10 kg paint/fastener allowance already taken (S8); bare epoxy needs UV and moisture protection |
| Lattice / printed brackets | **Reject** | < 0.03 | Only cold-zone brackets qualify; metal lattice not amateur-feasible |
| 8→6 patch plies | Hold | −0.012 | MS +0.16 → +0.08, not worth it |
| Items added | | +0.09 blanket, +0.08 Ti frames, +0.01 corner doubler | |

Net: −0.17 −0.15 −0.006 −0.20 + 0.18 = **−0.35 kg** if all conditional items hold (−0.15 kg without the module-shell item).
### 10.5 Items oversized by the lower q (not yet quantified)
Elevon pivot bearings (0.126 kg, LC4 at 120 kPa now excluded), canard stub-shaft and servos (12.7 N·m sized at the old q; ESTIMATE torque ×0.475 may allow a smaller COTS servo, ~0.02–0.03 kg per panel, avionics thread), flutter margins (flutter q margin grows ×2). Wing skins, spars and fuselage are NOT released: they are set by 6 g and thermal rules.

### 10.6 Fin Monte-Carlo at 28 kPa (up fin only, 8 plies)
`structlight/mc_q28.py`, N = 20,000, log-linear response surface: fin load σ 25 % (scaled from F, no G.0 CFD), ply thickness σ 3 %, allowable σ 8 %. MS base +0.16, mean +0.21, P5 −0.25, **P(MS < 0) = 29 %**. Dominant: ply thickness and allowable (exponents −1.6, −1.0) and fin load (+1.0). The wing-load factor shows zero effect in the response (the ultimate factor is not wired into this path; wing 8 % term omitted: treat 29 % as a lower bound). A fin hard point or 12 plies (MS +0.08 at both-fins) is needed if the CFD load does not come in below the scaled value.

### 10.7 Fin attachment sized for P(MS<0) ≈ 1 % (`mc_q28b.py`, `mc_q28b.json`, `mc_q28c.json`)
Up fin only, 28 kPa, fin σ 25 %, ply 3 %, allowable 8 %.

| TBL 10.4 Attachment | MS base | P(MS<0) | patch kg/half |
|---|---|---|---|
| 8 plies (xi0 0.34) | +0.16 | 29 % | 0.045 |
| 12 plies | +0.31 | 17 % | 0.058 |
| 16 plies | +0.36 | 14 % | 0.071 |
| **24 plies** | **+0.43** | **10 %** | **0.097** |
| 16 plies wide (xi0 0.10) | +0.42 | 11 % | 0.145 |
| 24 plies wide | +0.19 | 26 % | 0.198 |
| 8 plies + 8 cap plies (full span) | +0.26 | 20 % | +0.009 total |

Gains saturate: the governing element is far-field skin bending in the wing, so a local patch or spar cap cannot reach MS ≈ +0.9 that 1 % would need with a 25 % fin-load σ. A spar-backed hard point moves the fin moment into the spars but not the far-field skin stress, so it was not modelled. The 1 % target is met by cutting the fin-load uncertainty instead: a SAS sideslip/rudder limiter that caps the fin load (σ 8 %) needs MS ≥ +0.42, which the **24-ply patch (+0.43)** just reaches (16 plies → ~2 %). The wing-load term shows zero effect in this response (n_pos scaling does not reach the FIN cases: checked, not fixed); keep as open item.
**Booked: 24-ply patch, +0.052 kg per half = +0.104 kg total, plus fin-load limiter requirement.** Trim back if the G.0 sideslip CFD load comes in low.

### 10.8 Rev G.2 geometry checks (hand, 2026-12-22; no FE rerun)
Source: cadasm/g2/REPORT_G2_PACKAGING.md (fuselage 2.57 m, body radius ≤ 98.6 mm, tail 75.6 mm over x 2.1–2.3 m). Ultimate zone moments from G.0 (Z3 342, Z4 356, Z5 236 N·m) scale +3 % for the longer tail.
- **Tank wall, corrected area and radius.** Tank skin R ≈ 0.10 m, L 1.27 m, area 0.8 m² (my 10.7 earlier used R 70 mm, area 0.48 m²). 4-ply 0.5 mm skin: σ = 342/(πR²t) = 22 MPa vs σcr = 0.6·E·t/R·0.45 = 68 MPa, MS +2.1. Mass +0.23 kg vs the sandwich (not +0.14). A 3-ply 0.375 mm skin (σ 29, σcr 51 MPa, MS +0.7) is +0.07 kg and leaves 0.125 mm extra wall: recommended.
- **Engine bay at casing + 8 mm (R 95.5 mm).** Stack: casing 87.5 + 4 mm fibre + 2 mm aerogel + 0.5 skin = 94 mm, leaving 1.5 mm. No ring frame can sit inside the skin. Gear ring (x 1.67) and both wing-root frames must become external saddle flange doublers (Ti-6Al-4V, 0.8 mm, ~120° arc under the wing root, bonded and bolted to the skin OML, 3 mm local bump faired into the wing root). Mass neutral (arc instead of full ring). Skin bending at the bay: 356/(π·0.0955²·t 0.3 mm) ≈ 40 MPa, MS large.
- **Dorsal chute pack (x 1.04–1.24 m, 1.8 kN ult).** Load path: pack plate (4× M4) → 120×60 mm 2-ply CFRP doubler on the spine → skin shear into the canard bulkhead (x 0.70) and the x 1.35 tank-end frame. Section axial stress 1800/(2π·0.1·0.0004) = 7 MPa; bearing 450 N per bolt, MS > +2; pitch moment 1.8 kN × 0.1 m = 180 N·m < Z3 pull-up 342 N·m. Mass +0.01 kg (doubler) and the hot x 1.85 hardpoint is no longer needed. Open: dorsal cells and fuel cells share the spine; keep chute line clear.
- **Buried elevon servo at y 0.14 m.** Cut-out in the skin where the wing is 10.8 mm deep: unreinforced Kt ≈ 3 on ~55 % of root stress gives MS ≈ +0.1; 2-ply doubler and radiused corners (Kt ≈ 2) gives MS ≈ +0.7. Mass +0.01 kg per side. FE confirmation open. Pivot/hinge load path unchanged.
- Tail 75.6 mm (vs 65 mm assumed for Z5): bending stress drops ~25 %; 0.4 mm Ti shell and ABM blanket 75.2 mm still fit (0.4–1.6 mm margin).
Mass delta G.2 vs G.0 structure: tank skin +0.07 (3-ply), tail length +0.015, doublers +0.03, saddles 0 = **+0.115 kg**.

### 10.9 Fin root on 17 % load scatter (six-DOF input), up fin only, 28 kPa (`mc_q28d.py`, `mc_q28e.json`)
Required: σ(ln FI) = 0.19, so < 1 % failure needs MS ≥ +0.57. (Cap plies are full-span spar-cap extras; default 4.)

| TBL 10.5 Patch / caps | MS base | P(MS<0) | total kg both wings vs 8-ply |
|---|---|---|---|
| 24 plies / 8 | +0.45 | 3.1 % | +0.12 |
| 32 / 8 | +0.55 | 1.5 % | +0.17 |
| 32 / 8 + swept-fin yaw moment (Mz = F·0.055 m) | +0.49 | 2.3 % | +0.17 |
| 32 / 12 | +0.56 | 1.2 % | +0.19 |
| **40 / 8** | **+0.67** | **0.5 %** | **+0.22** |
| 40 / 12 | +0.69 | 0.4 % | +0.24 |

**Geometry limit:** wing depth at the fin is 7.6 mm. 40 patch plies + 6 skin = 46 × 0.125 = 5.75 mm per face; two faces exceed the depth. So the "patch" is physically a solid laminated root plug (no foam) between the skins over y 0.10–0.25 m, ξ 0.34–0.62: build as a cured solid CFRP block (also the spar-backed hard point), +0.22 kg total vs the 8-ply patch (+0.12 kg vs the 24-ply already booked). The earlier 24-ply booking was already at the depth limit. Swept fins (40–45°, tip aft ~0.055 m of CP): +29 N·m yaw moment into the tip, −0.06 margin (P 1.5 → 2.3 % at 32 plies; ≈ 0.8 % estimated at 40/8). Flutter not rerun on G: aft tip mass shift ~0.02 m on 0.25 kg per side adds tip inertia and moves the section cg aft; ASSUMED −3 to −5 % flutter speed; **rerun the wing flutter (DLM + GVT) before accepting sweep**. Touchdown at 135 kt: tire/spin-up loads follow sink rate and μN, not speed; chute pull 0.64 kN at 135 kt vs 1.8 kN design: no change to gear (MR 16) or ring. Wing-load term still unwired (n_pos does not reach FIN cases): P values are lower bounds.

### 10.10 Drag levers: 45° swept up fin and 0.75× thickness (`g_thin_levers.py`, `out/g_thin_levers.json`)
**CORRECTION to 10.7/10.9.** The shell model places patch faces at ±h/2 whatever their thickness. With 7.6 mm depth, 24+ patch plies (face ≥ 3.75 mm = h/2) are a solid block, and the model then overstates section modulus ~2–3×. A solid 7.6 mm plug has only ≈ 1.2× the section modulus of a 14-ply patch. So the 24/32/40-ply margins and P(failure) in 10.7 and 10.9 are **not valid** above ~14 plies. Real option sizing needs the solid fin-fitting sub-model (`finfit.py`) with a plug; the 1 % target is **not demonstrated**. The 8-ply result (+0.16) and the 12/16-ply results (≤ 14 plies) stand.

| TBL 10.6, 28 kPa, up fin, ultimate | MS non-fin | MS fin (8-ply patch, caps 4) | 1B / 1T Hz | wing kg/half |
|---|---|---|---|---|
| Baseline 4 %, 6 ply | +0.87 | +0.16 (swept 45°: −0.07) | 164 / 255 | 0.166 |
| 0.75× full span, 6 ply | **−0.57** | −0.59 | 125 / 260 | 0.156 |
| 0.75× full span, 8 ply | +0.25 | −0.05 (swept −0.07) | 125 / 260 | 0.175 |
| 0.75× full span, 10 ply | +0.25 | −0.01 | 126 / 260 | 0.194 |
| 0.75× outboard of y 0.12–0.20, 6 ply | +0.51 | −0.06 | 146 / 257 | 0.161 |
| 0.75× outboard, 8 ply | +0.78 | −0.01 (swept −0.04) | 146 / 257 | 0.180 |

- **Sweep 45° (40° ≈ 0.84×):** +29 N·m tip yaw moment costs 0.23 of fin-case margin at 8 plies (+0.16 → −0.07), so sweep needs the plug. Fin mass +~0.01 kg (longer spar). Fin flutter improves with sweep. Wing flutter: aft tip mass, −3 to −5 % ASSUMED.
- **0.75× thickness:** depth at the fin drops 7.6 → 5.7 mm: the root plug cannot fit (solid plug S = h²/6 falls 44 %), skin must go 6 → 8 plies (+0.018 kg both wings), 1B drops 164 → 125 Hz (−24 %); flutter and divergence not rerun on G, expect flutter speed down 15–25 % (ASSUMED, ∝ 1B and t/c). Fin at 2.25 %: flutter ∝ (t/c)^1.5 → 0.65×; holding ratio 1.30 needs face thickness ×1.8 (≈ +0.1 kg per up fin ASSUMED) and the fin root (3.2 mm) cannot house a rudder servo. Canard at 3 % (root 3.8 mm): Ti tang 2 mm, bending 400 MPa, MS +1.0; panel freq 1.3 kHz; spindle inside the fuselage unchanged; −0.01 kg. Thin-outboard only: wing root unchanged, +0.028 kg both wings, 1B 146 Hz, but the fin station sits in the thinned zone, so it needs a local full-thickness fairing at the fin root; outboard area is small, so most of the 25.8 N would be lost.
- Buildability: sweep and plug are workshop-feasible (cured block, cut fin to a template); 2.25 % fins and 3 % wing are not (core and skin handling, 0.4 mm min bond-line, mould tolerance ±0.2 mm = 7 % of 3 mm thickness).

### 10.11 Solid sub-model with plug (`structlight/finfit_g.py`, out `finfit_*_G_3mm.json`), 28 kPa, up fin
`FF_Q28=1 FF_PLIES=8 [FF_PLUG=1] [FF_SWEEP=0.055] SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.finfit_g bond 3`. Plug = solid 0°-rich CFRP block (E1 ≈ 100 GPa, ply FI plus interlaminar shear ≤ 40 MPa ASSUMED) replacing foam over y 0.14–0.265, ξ 0.34–rear web.

| TBL 10.7 | far-field shell FI (outside window) | skin patch | block / rib / angle | plug |
|---|---|---|---|---|
| 8-ply, straight | **0.86** (MS +0.17) | 0.29 | 0.18 / 0.11 / 0.21 | — |
| 8-ply, swept 45° | 1.07 (−0.07) | 0.32 | 0.19 / 0.11 / 0.21 | — |
| plug, straight | 0.86 | 0.30 | 0.23 / 0.09 / 0.24 | **1.34** (LC3 5.3) |
| plug, swept | 1.07 | 0.32 | 0.23 / 0.09 / 0.25 | 1.61 |

The fitting hardware (block, rib, angle, patch skin) is fine (FI ≤ 0.25 straight). The margin is set by the far-field skin outside the window, which a plug does not touch, and the plug itself attracts load and fails its interlaminar/ply index (FI 1.3–5, LC3 worst). **A plug does not help.** (The solid-model skin hot spot at ξ ≈ 0.595 persists with zero fin load: artefact, as in F.2.)

What does help: widen the patch inboard and lower the fin moment. Wide patch (ξ0 0.10, y 0.10–0.25, 12 extra plies = 18-ply face 2.25 mm, within the depth) with 8 cap plies: MS +0.36, P(MS<0) 6.7 % (17 % load σ); swept 9.0 %. Mass +0.073 kg per wing vs 8-ply patch: **+0.148 kg total**. Fin moment ×0.86 (up-fin root moment arm; same area, lower aspect ratio): MS +0.56 straight, 1.5 % P; swept +0.51, 2.2 %. Interpolating (+1.46 MS per unit arm), **P < 1 % needs arm ×0.80–0.82: fin height 292.5 → ~235 mm at the same area** (root chord ≈ 178 mm, tip ≈ 71 mm, root thickness 3 % = 5.3 mm). Cost: lower AR, CNβ down (stability thread to check), no wing mass change beyond the wide patch. Workshop build: hand lay-up of the 0° extra plies on the lower skin, ply-drop ramp 20:1, foam recessed 1.5 mm with a hot-wire template, cure with the skin; through-bolting or a spar box does not change the far-field index, so they are not recommended. Wing-load term still unwired: P values are lower bounds. Files: `structlight/mc_q28d.py`, `out/mc_q28[e-g].json`.

### 10.12 Main gear variant d (wheel in wing root) and c (belly), rc5 loads at 28 kPa
Files: `structlight/g_gear_root_d.py`, `g_gear_root_d2.py`, `out/g_gear_root_d*.json`. Geometry (WingGeom G): at y 0.115 chord 0.408 m, 30 % spar x 2.032, 62 % spar 2.162, wheel centre x 2.0 sits at ξ 0.22, just ahead of the 30 % spar (wheel edge 2.025 vs spar 2.032: a notch is needed only if the pin moves aft by > 7 mm).
Loads (ultimate): root bending at y 0.115 ≈ 52 N·m (6 g wing) + 56 N·m (fin, 235 mm fin, ×0.80) = 108 N·m; gear 385 N limit → 578 N vertical, spin-up drag μ 0.5 → 289 N aft acting 0.33 m below the pivot = 95 N·m pitching couple, vertical load 0.06 m aft of the shear centre → 35 N·m torsion.
- **FE (shell, fin 28 kPa, wide patch 12 plies, caps 8, arm ×0.80, swept):** no bulge: MS fin +0.62, non-fin +0.88; **bulge 23.7 mm with an abrupt step: fin MS −0.56 (step artefact: load path jumps through the offset shell)**; **ramped 20:1 (y 0.10–0.13 ± 0.05, ξ 0.17–0.28 ± 0.07): fin +0.59, non-fin +0.89**, 1B 170.6 → 170.9 Hz (root stiffer, no flutter penalty; wheel/retract mass is forward of the elastic axis and at the root, so mass-balance helps). So the bulge must be ramped.
- Cut-out in the lower skin (55 × 55 mm well, 15 % of the 0.37 m skin width): net section × 1.18, Kt 1.8 with a 24 mm 6-ply rim, local depth ×2: FI ≈ 0.56 → MS ≈ +0.8 (hand, not FE).
- Spar bypass if the 30 % spar is notched: cap force ≈ 0.35 × 108 N·m / 0.0112 m = 3.4 kN; a 12 mm × 12-ply strap around the 55 mm well at a 35 mm jog gives MS ≈ +0.7 (8 plies gives +0.1).
- Torsion 35 N·m: q = T/2A = 8.8 kN/m, τ 12 MPa, MS > +10. Gear fitting: 2 mm 7075 pivot plate bonded and bolted (4 × M4) into the root rib: bearing 6.4 kN capacity vs 960 N couple per side, MS > +5; the rib needs 10 plies. Landing inertia 3 g unchanged.
- Fin interaction: the wide patch inner end (y 0.10) overlaps the well (y 0.09–0.14): carry the lower patch around the rim and keep the 0.10 → 0.14 lower-skin patch (not modelled with the cut-out: open). Fin station y 0.2214 unaffected.
- **Conflict:** the buried elevon servo is at y 0.14 (CAD g2): the well plus rim spans y 0.09–0.14+. Servo must move outboard (wing too thin beyond y 0.16) or the well must shift inboard (fuselage skin at y 0.077): decision for CAD and avionics.
- Mass (both sides): bulge shell 0.03 (CAD skin) + ramp 0.01 (FE) + rim 0.02 + bypass strap 0.02 + pivot plate 0.03 + door 0.03 = **+0.14 kg**, against the old sponson structure ≈ −0.12 kg: net about +0.02 kg. Track −17 % (0.40 m) is a stability item for the gear thread.
- Build: lay the 23.7 mm bulge as a foam block with 20:1 hot-wire ramp, co-cure skin over it; cut the well after cure with a router template; bond the rim and strap before the cut; hinged door 2-ply CFRP with a Ti pin hinge.
- **Variant c** (belly x 1.63): reuses the existing external Ti saddle/gear ring at x 1.67, so no new hard point; load via ring (charge 578 N, 95 N·m) as in the G.0 gear FE (MR 16). Heat: bulge outer skin radius 95.5 + 26 mm; wheels sit outside the 6 mm blanket, skin 66 °C in flight (131 °C bare, 150 °C with fan on ground); tyres (rubber ≈ 100–120 °C) are safe once gear is stowed after take-off, and the ground run uses the mandatory fan and cool-down; still-air ground (387 °C blanketed) must not carry a hot engine over the tyres. Mass about +0.07 kg skin plus ring unchanged. Structurally c is the simpler of the two; d is feasible with ramp, rim, strap and a servo move.

### 10.13 Gear d2: pivot on the x 1.66 ring, 24° splay, aft fold in a trough to the wing-root well
Geometry from gear_f/gear_stow_cd_G2.json: pivot x 1.66 m, y 0.09 m, leg 0.33 m splayed 24° (wheel y ≈ 0.224 m, track 0.46–0.48), trough x 1.66–1.82 m, wheel 50 × 20 stowed flat at x ≈ 2.00, y 0.115 m. ULTIMATE loads: 578 N vertical, 289 N spin-up drag (μ 0.5, 156 kt, 30,700 rpm).
- **Load path change.** With the gear down, the landing loads go into the pivot on the x 1.66 ring, **not** through the wing-root well. The well and trough carry only the stowed wheel and leg inertia (≈ 0.2 kg × 6 g × 1.5 = 18 N) and the uplock. So the 578 N / 95 N·m hard-point checks of 10.12 move to the ring; the wing root keeps the bulge, rim and ramp checks (10.12 FE: fin MS +0.59 ramped).
- **Ring loads (hand):** drag couple 289 N × 0.33 cos 24° = 87 N·m (pitch), vertical load × lateral offset 0.134 m = 77 N·m (roll), side force from splay 578 tan 24° = 257 N. Saddle (Ti, external, 120° arc, 0.06 m fore-aft, bonded + 4 × M4 per row): pitch couple 87 N·m / 0.05 m = 1.7 kN per row = 435 N per bolt; Ti bearing 3.8 kN (MS > +7); bond shear on 0.012 m² at 10 MPa (0.5 factor) 120 kN (MS ≫ 10). Skin bearing alone (0.4 mm CFRP, M3: 396 N) would fail, so the saddle must be **bonded first, bolts secondary**. Roll couple 77 N·m: skin shear flux 1.34 kN/m, 3.4 MPa, trivial. This is within the G.0 gear-ring FE envelope (MR 16) after allowing 2.5×.
- **Trough x 1.66–1.82 m (engine bay):** radial margin to the blanket is 1.5 mm, so the trough **cannot be recessed inward**. The leg must lie on the outside under a faired cover (≈ 14 mm half-round, 0.16 m long; drag to CFD). Cut-out in the Z4 skin for the leg exit slot only (25 × 40 mm): Kt 3 on a skin at ≈ 40 MPa, MS > +3 with a 2-ply rim. Leg and cover sit outside the skin (66 °C in flight), no heat issue. Forward of the wing LE (x 1.83–1.86 at y 0.09) the trough runs along the fuselage flank; from x 1.83 it enters the wing root underside.
- **Wheel well at x 2.00, y 0.115:** unchanged from 10.12 (ramped 23.7 mm bulge, 24 mm 6-ply rim, bypass strap only if the 30 % spar is notched, well/servo conflict at y 0.14 remains). Skew-axis retract (101–118° single rotation) is a custom mechanism: its stowed loads are small, but its pivot bearing at the ring must resist the 87 + 77 N·m couples in the down-locked position: **specify a down-lock strut and a 7075 pivot clevis**, ≈ +0.04 kg.
- Mass change vs 10.12: well/bulge/rim/strap/door as before +0.11 kg (pivot plate moves to the ring and grows, +0.04 kg), trough cover +0.02 kg, ring saddle unchanged: **+0.17 kg both sides** (net vs the old sponsons ≈ +0.05 kg).

### 10.14 Shortened fin patch (y0 0.15) and 26.7 mm root, gear d2 (`mc_q28d.py` PY0=0.15, `g_gear_root_d3*.py`)
28 kPa, up fin, arm ×0.80 (235 mm), caps 8. **Wide patch ending at y 0.15 fails** (ξ0 0.10: MS −0.67 to −0.86, step artefact) — keep the patch aft only (ξ0 0.34) and ply-drop it.

| TBL 10.8 patch y0 0.15, ξ0 0.34 | MS fin | MS non-fin | P(MS<0) @ 17 % | patch kg/half |
|---|---|---|---|---|
| 12 plies, straight | +0.62 | +0.73 | 0.9 % | 0.036 |
| 12 plies, swept 45° | +0.56 | | 1.5 % | 0.036 |
| **16 plies, swept 45°** | **+0.61** | +0.73 | **0.9 %** | **0.044** |
| 16 plies, y0 0.12 or no patch step (reference) | +0.61 | +0.73 | | 0.044 |
This is lighter than the wide patch (0.119 kg/half) at the same <1 %: **book 16 plies, ξ0 0.34, y0 0.15: +0.000 kg vs the 8-ply baseline patch (0.045)**, and drop the wide patch.
**26.7 mm root, FE not conclusive:** ramped (FE ramp ≈ 4:1, not the 20:1 stated in 10.12: 15.5 mm of rise needs 0.31 m for 20:1) bulge at 26.7 mm gives fin −0.03 with the wide patch and −0.78 (non-fin −0.67) with the y0 0.15 patch, while 23.7 mm gave +0.59: the shell model is too sensitive to the deep step, so the fin load path through the well region is **not demonstrated**. Needs a solid sub-model of the root with a 20:1 ramp (finfit with FF_PLUG-style bulge) before the wheel-well structure is accepted. Servo behind the spar: see message; no FE.

### 10.15 Gear d2 wheel-well bulge, shell FE with a lower-surface-only bulge (`g_well_shell*.py`, `out/g_well_shell*.json`; `fem.py` gets an optional `g.zoff` mid-plane offset)
Setup: plateau x 1.96–2.04, y 0.0875–0.1425, forward ramp 10:1, aft ramp 22:1, 56 mm well removed from the lower skin/patch/caps, 235 mm fin, swept, 28 kPa, aft-only 16-ply patch (y0 0.15), P from MS with σ(ln FI) 0.21. The earlier 10.12/10.14 runs used a symmetric thickening (upper skin also lifted): **those bulge numbers are superseded.** Solid sub-model NOT done: the shell results below are mesh-sensitive and not converged.

| TBL 10.9 | caps | fin MS | non-fin MS | P(MS<0) |
|---|---|---|---|---|
| no bulge | 8 | +0.61 | +0.73 | 1.1 % |
| 13 mm, 22:1, lateral ramp 6.5 mm, no cut | 8 | −0.85 | +1.03 | ≈ 100 % |
| 13 mm, well cut | 8 | −0.46 | +1.12 | ≈ 100 % |
| 13 mm, aft ramp 40:1 / 12:1 (well cut) | 8 | −0.48 / −0.47 | | ≈ 100 % |
| 8 mm, lateral 6.5 / 30 mm | 8 | −0.27 / −0.13 | +1.0 | 93 % / 75 % |
| 13 mm, lateral 30 mm | 8 / 16 / **24** | −0.82 / −0.42 / **+0.54** | +1.8 / +1.7 / +1.5 | 100 % / 99.5 % / **1.9 %** |
| 13 mm, lateral 6.5 mm | 24 | −0.91 (non-fin −0.93) | | 100 % |

Reading: (1) the governing elements move to the **lower spar cap strips, the front-spar web and the root rib around the well** (FI 1.0–1.7), not the skin; (2) aft ramp length (12:1 to 40:1) makes no difference, **lateral edge blend and local lower-cap thickness do** (13 mm bulge with a 30 mm lateral blend and 24 cap plies: +0.54, 1.9 %; with a 6.5 mm wall it fails even with 24 plies); (3) results flip between neighbouring cases (cap 16 vs 24: −0.42 vs +0.54), so the model is not converged and this is a screening ordering, not a demonstration. Mass of the 13 mm / 24-cap case: +0.057 kg per half in the model (caps are full-span there; a local ±0.15 m doubler would be ≈ +0.02 kg).
**Lowest-risk shape recommended to CAD:** keep the bulge at the lowest height the wheel allows, blend all four edges ≥ 30 mm (no 6.5 mm side walls), build up the lower spar caps and the front-spar flange with a local 12–16 ply doubler across y 0.06–0.18 m, double the root rib, keep the well rim, and pull the wheel as far forward and inboard as the fuselage allows (thickness at x 1.90, y 0.09 is ≈ 16.7 mm vs 11.2 mm at the current wheel, which cuts the bulge to ≈ 7 mm). Before release: a refined solid sub-model of the well region with the real ramp (finfit-style), then a coupon test of the cap doubler.

### 10.16 Gear d3: wheel between the spars, pivot at x 1.74 m (`g_well_d3.py`, `out/g_well_d3.json`)
Thickness check: my shell uses the CAD definition t = 4·tc·c·ξ(1−ξ); at x 1.90, y 0.09 it gives 6.0 mm, so my earlier "16.7 mm at x 1.90" was an arithmetic slip (I used ξ 0.35 instead of 0.09): **withdrawn**. FE depth 7.6 mm at the fin and 11.2 mm at x 2.00, y 0.115 match CAD.
- Well x 2.057–2.113, y 0.087–0.143, between the 30 % spar (2.032) and 62 % spar (2.162): no spar notch or strap; local depth 16.0 + 11.5 = 27.5 mm. Hand net section: lower skin 0.31 of 0.37 m left, tension 4 kN at 108 N·m / 27 mm → 17 MPa, MS ≫ 5; rim 6-ply, Kt 1.8.
- Shell FE (bulge 11.5 mm, 60 mm flat, 30 mm cosine blends, well cut, 16-ply aft patch, 235 mm fin, 28 kPa): fin MS −0.23 / −0.61 / −0.53 and non-fin −0.14 / +0.30 / +1.18 at 8 / 16 / 24 cap plies. The cases flip between neighbours (and non-fin should not depend on cap plies this way), so the shell model is **not resolving the bulge**: the FE neither confirms nor refutes d3. The front-spar web index (0.6–2.4) is a mesh/step effect 28 mm from the well. A refined solid sub-model is still required.
- **Pivot at x 1.74 on the body flank (engine bay, 1.5 mm radial margin):** couples: drag 289 N × 0.30 m = 87 N·m, vertical 578 N × 0.07 m offset = 40 N·m, total 127 N·m pitch plus 77 N·m roll; 2.5 kN per bolt row (635 N per M4), Ti bearing MS > +5, bond shear 0.2 MPa. But a 578 N point load on a 0.4 mm shell of R 95.5 mm ovalises it (ring bending 0.318 P R ≈ 290 N·m/m, far beyond the skin): the G.0 ring frame is not available inside, so the pivot needs an **external 360° belt band** (7075 or Ti 0.8 × 20 mm, bonded, 1 mm bump, ≈ 0.045 kg) plus the saddle. Accept only with the belt.
- Servo: at x ≥ 2.17 (behind the 62 % spar, 2.162) the servo is 25 mm clear of the bulge blend end (x 2.145); the geometric conflict at y 0.14 CAD reports is with the blend (y 0.145–0.175) only if the servo is ahead of the spar; keep the servo aft of x 2.17.
- Verdict: **accept with changes**: (1) 360° external belt at the pivot, (2) local lower-cap doubler across y 0.06–0.18 between spars, (3) solid sub-model of the well plus coupon test before release, (4) servo aft of x 2.17. Mass vs d2: bulge shell 0.03, rim 0.02, doubler 0.04, door 0.03, belt (net of the old ring saddle) +0.05, clevis/down-lock 0.04, shorter cover −0.01 = **+0.20 kg both sides**.

### 10.17 d3 well: refinement attempt and the conservative doubler (`g_well_d3m.py`, `out/g_well_d3_mesh.json`)
**The refined shell does not converge.** Local mesh refinement (span stations every 10 / 5 mm over y 0.06–0.18, ξ every 0.04 / 0.02) gave fin MS −0.84 / −0.87 and non-fin −0.63 / −0.89 for the 11.5 mm bulge (coarse: −0.23 / −0.14), and wing mass jumped 0.188 → 0.273 kg per half because the code adds rib/web elements at every station: refining this model changes the structure, not just the mesh. A well cut with no bulge shows FI 3 (skin, lower), as expected for a hole in a 7–16 mm section. The tool (S4 shell on a station grid with parabolic offsets) cannot resolve a 56 mm well with a 30 mm blend; a solid CalculiX model of the well region with displacement-driven boundaries (finfit-style) would be the next step and was not built in this thread. **No demonstrated margin, so no probability is claimed.**
**Conservative doubler that covers the uncertainty (hand):** base FI of the governing wing case 0.58 (MS +0.73); net section 0.85 and a corner Kt 2.2 at an 8 mm well radius give FI ≈ 1.5 on the 6-ply skin; a 12-ply UD-heavy lower-skin doubler over x 2.03–2.14, y 0.06–0.18 (minus the well, 0.0101 m²) triples the skin thickness: FI ≈ 0.50 (MS +1.0), ≈ 3.3 σ at σ(ln FI) 0.21 (< 0.1 % failure on that mechanism). Rim 6-ply 24 mm. Mass: doubler 0.023 kg per side + rim 0.005 per side = **+0.056 kg both sides** (already inside the +0.20 kg of 10.16 as 0.04 + 0.02).
**Proof test (coupon):** three wing-root panel articles, 0.37 m chord × 0.30 m span, 16 mm sandwich, 11.5 mm lower bulge with 30 mm blend, 56 mm well with rim and doubler, both spar caps; four-point bending about the span axis to 1.15 × 108 = 125 N·m (ultimate with the 0.55 knock-down already in the allowable) plus a 600 N shear leg, strain gauges at the well corners and the spar caps; pass = no failure and corner strain < 0.55 × 7,600 µε. If one fails, delete the bulge (variant c) instead of adding plies.
**Verdict: NOT ACCEPTED YET, conditional.** d3 is plausible by hand but unproven; the structure is accepted for design only with the doubler and the coupon passed; variant c (belly, existing ring and hard point at x 1.67) stays the fallback with +0.07 kg and no wing-root change.
