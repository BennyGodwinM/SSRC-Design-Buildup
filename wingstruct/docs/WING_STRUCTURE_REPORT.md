# SSRC-1 Rev E delta wing structure and FEA

`REV E` `DRAFT` 2026-12-18

## 8.W.1 Scope and inputs

This chapter designs the structure of the Rev E canard-delta main wing: load cases, composite layup, spars, ribs, elevon and its hinges, and the wing-to-fuselage attachment. It is built from one source: aerodynamic geometry is read from `params/ssrc1_revE.json` (through `ssrc.reve`), structural choices from `wingstruct/params_ws.json`. The same geometry class (`wingstruct/geometry.py`) drives the CalculiX shell model (`fem.py`), the CadQuery STEP assembly (`cad.py`) and the FreeCAD macro. Change a parameter, rerun `python3 -m wingstruct.analysis --sweep && python3 -m wingstruct.figures && python3 -m wingstruct.build_docs`, and every number, figure and table below regenerates.

Wing planform (Rev E): area 2.69 ft2 (0.250 m2), span 24.9 in (0.632 m), root chord 28.3 in (0.719 m), tip chord 2.83 in (72 mm), taper 0.10, t/c 4 % (parabolic biconvex), leading-edge sweep 63.9 deg, trailing edge unswept. The fuselage (engine bay, radius about 4.4 in) buries the inboard 4.72 in (120 mm) of each half-wing, so the exposed panel is 0.576 ft2 (0.0535 m2) per side and is clamped at the body side. Aircraft weight at design mass 61.5 lb (27.91 kg).

![FIG 1.1](figs/fig1_layout.png)

**FIG 1.1** Structural layout. Front spar at 30 % chord, slot-front rear spar at 62 % chord, pivot beam and bearing line at 75 % chord, ribs at the root, three bearing stations and the tip. The balanced pivoting panel (38 % chord, outboard 80 % span) sits behind the 62 % spar and its nose rotates inside the slot.

## 8.W.2 Load cases

Limit load factors +6 g and -3 g (ASSUMED, carried from the Rev E FEA set), ultimate factor 1.5 (the project convention in `export_fea.py`, after FAR 23.303). The wing carries 0.80 of the total lift (ASSUMED; the Rev E 3-D CFD at M1.1 has the body carrying 56 % of lift, so this is conservative at supersonic speed) and 45 % of that half-wing load sits on the exposed panel, the rest is carried by the body. Spanwise loading is 75 % chord-proportional plus 25 % elliptic (a low-aspect-ratio delta loads close to uniform pressure; pure Schrenk would put tip pressure about 3 times higher and is a sensitivity, not the design case). Chordwise pressure uses thin-airfoil loading with the centre of pressure at 30 % chord subsonic and Ackeret flat-plate loading at 48-50 % supersonic.

![FIG 2.1](figs/fig2_vn.png)

**FIG 2.1** V-n diagram at sea level. The +6 g maneuver limit is reached above about 195 kt; the Pratt gust line peaks near 4.6 g close to Mach 1 and stays under the 6 g limit.

Elevon loads use Ackeret theory, dCp = 4 delta / beta, with a 0.5 effectiveness knock-down (ASSUMED) for end effects. At sea level Mach 1.1 an 8 degree deflection would create 23 N-m of hinge moment per elevon, which no RC servo delivers. The structure is therefore designed to a hinge moment cap of 4.5 N-m (limit, gain-scheduled deflection) and to the servo stall torque of 6 N-m (ASSUMED, high-torque quarter-scale servo class). Rev E needs less than 2 degrees for trim at 3 g, so the cap costs no authority at Mach 1.1.

| Case | n (g) | Mach | q psf (Pa) | Exposed panel force lbf (N), limit | Elevon force lbf (N) | Hinge moment lbf-in (N-m) | Description |
|---|---|---|---|---|---|---|---|
| LC1 +6g M0.29 SL (corner) | 6.00 | 0.29 | 125 (5,965) | 67 (296) | - | - | Subsonic maneuver corner; CP at 30 % local chord |
| LC2 +6g M1.1 SL, panel at servo-limited deflection | 6.00 | 1.10 | 1792 (85,822) | 67 (296) | 49.1 (218) | 21 (2.4) | Supersonic pull-up, panel deflection scheduled to the DA 26 peak torque; Ackeret CP 48 % chord |
| LC3 -3g M0.50 SL | -3.00 | 0.50 | 370 (17,732) | -33 (-148) | -18.8 (-84) | -8 (-0.9) | Negative maneuver; reversed pressure, panel -5 deg |
| LC4 dive M1.3 SL gust, panel servo-limited | 4.59 | 1.30 | 2506 (120,000) | 51 (227) | 49.1 (218) | 21 (2.4) | Dive-speed gust: delta-n from Pratt/Ackeret, q = qmax (SL M1.3) |
| LC5 servo stall hinge moment, 1g | 1.00 | 1.10 | 1792 (85,822) | 11 (49) | 104.3 (464) | 44 (5.0) | Hinge/servo sizing: servo stalls against the surface (DA 26 peak 5 N.m), 1 g wing load |
| LC8 roll: panel +5 deg, n=3, M1.1 4 km (52 kPa) | 3.00 | 1.10 | 1090 (52,209) | 33 (148) | 83.2 (370) | 35 (4.0) | Full +-5 deg roll command at the test condition (needs a servo bigger than DA 26, see report) |

**TBL 2.1** Load cases. LC6 (landing inertia, 3 g on the wing mass) and LC7 (tip strike, 0.5 W up and 0.125 W aft at the tip) are ground cases and are run separately.

## 8.W.3 Materials and layup

Skins are T700-class carbon/epoxy prepreg, 0.005 in (0.125 mm) plies, over a Rohacell 71 IG-F foam core. Normalized fibre-direction properties come from the Toray T700S data sheet: 0-degree tension 415 ksi (2,860 MPa), compression 210 ksi (1,450 MPa), modulus 19 Msi (134 GPa), 90-degree tension 12 ksi (81 MPa), in-plane shear 20 ksi (136 MPa). Transverse and shear moduli, and the compression/shear design values, are ASSUMED typical values. All CFRP strengths carry a 0.55 knock-down for B-basis, environment and hand-layup quality. These are lot-average data, not allowables, and need coupon tests before any flight decision. Foam: density 4.7 lb/ft3 (75 kg/m3), shear modulus 4.2 ksi (29 MPa), shear strength 188 psi (1.3 MPa), compression strength 217 psi (1.5 MPa).

Laminate stiffness is computed by classical laminate theory (`laminate.py`): Q-bar transformation per ply, A-matrix, membrane-equivalent engineering constants used in the FE model. Failure is first-ply: max-stress for fibre failure and a Hashin-type quadratic for matrix and shear, evaluated in every distinct ply angle from the FE surface stresses, with the knock-down applied. Margin of safety MS = 1/FI - 1.

| Laminate | Plies (0 = span) | Thickness in (mm) | E1 Msi (GPa) | E2 Msi (GPa) | G12 Msi (GPa) | Areal weight psf (kg/m2) |
|---|---|---|---|---|---|---|
| skin | [45, -45, 0, 0, -45, 45] | 0.0295 (0.75) | 8.1 (56) | 3.4 (24) | 3.6 (25) | 0.238 (1.16) |
| cap | [45, -45, 0, 0, -45, 45, 0, 0, 0, 0] | 0.0492 (1.25) | 12.7 (88) | 2.8 (20) | 2.4 (17) | 0.397 (1.94) |
| patch | [45, -45, 0, 0, -45, 45, 0, 0, 0, 0, 0, 0, 0, 0] | 0.0689 (1.75) | 14.7 (101) | 2.4 (17) | 1.9 (13) | 0.556 (2.71) |
| web_r | [45, -45, 0, 0, 0, 0, 0, 0, -45, 45] | 0.0492 (1.25) | 12.7 (88) | 2.8 (20) | 2.4 (17) | 0.397 (1.94) |
| web_p | [45, -45, 0, 0, 0, 0, 0, 0, -45, 45] | 0.0492 (1.25) | 12.7 (88) | 2.8 (20) | 2.4 (17) | 0.397 (1.94) |
| web | [45, -45, 0, 0, -45, 45] | 0.0295 (0.75) | 8.1 (56) | 3.4 (24) | 3.6 (25) | 0.238 (1.16) |
| rib | [45, -45, 0, 0, 0, 0, -45, 45] | 0.0394 (1.00) | 11.0 (76) | 3.1 (22) | 2.8 (20) | 0.317 (1.55) |
| elev | [45, -45, 0, 0, -45, 45] | 0.0295 (0.75) | 8.1 (56) | 3.4 (24) | 3.6 (25) | 0.238 (1.16) |
| elev_rib | [45, -45, 0, 0, -45, 45] | 0.0295 (0.75) | 8.1 (56) | 3.4 (24) | 3.6 (25) | 0.238 (1.16) |

**TBL 3.1** Laminates. Skin: 6 plies, [45/-45/0/0/-45/45]; the doublet-lattice analysis in PR 46 gives a flutter margin of 2.1 for 6 plies against a 1.53 requirement with the tip fins on, so strength sets the skin (the Martin screen reads 0.96 and is conservative). Local reinforcement: tip-fin root patch (below) and spar-cap bands; caps add four 0-degree plies in the cell bands adjacent to each spar (about 6 % of local chord on each side). Panel skin and panel ribs use 6 plies; rear spar and pivot beam use 10-ply webs and the root-to-tip ribs 8 plies.

## 8.W.4 Structural arrangement

- **Skins**: 0.029 in (0.75 mm) CFRP on foam, upper and lower. 0-degree plies run spanwise to carry bending.
- **Spar caps**: local 10-ply skin bands beside the front (30 %c) and slot-front rear (62 %c) spar lines.
- **Spars**: front spar 6-ply web [45/-45/0/0/-45/45] 0.030 in (0.75 mm); rear spar (62 %c) and pivot beam (75 %c) 10-ply webs 1.25 mm. Front-spar web depth is 0.63 in (16 mm) at the root and tapers to 0.10 in (2.4 mm) at the tip (the 4 % section is thin; this is the main reason the wing is stiffness-limited rather than strength-limited).
- **Ribs**: 4-ply 0.020 in (0.5 mm) CFRP webs at the root (full chord, bonded to the root fitting), at the three hinge stations (box only) and at the tip.
- **Foam core**: Rohacell 71 IG-F fills the box and the leading edge; it also stabilises the skins against wrinkling and carries local pressure to the ribs.
- **Balanced pivoting panel** (replaces the hinged elevon, Rev E.3): 38 % chord, from 4.72 in to 12.08 in span (120-307 mm), 0.200 ft2 (0.0186 m2) per side, foam-core CFRP closed box pivoting about a spanwise axis at 75 % wing chord (34 % of panel chord, nose in the slot), two panels per side (inboard y 0.12-0.214 m, outboard 0.228-0.307 m, 15 mm slot at y = 0.221 m for the tip-fin root), 2 pin bearings per panel on the pivot beam at y = 5.2, 8.0, 9.4, 11.6 in. One servo per panel drives it through a horn near the panel centre. Hinge moment = normal force x arm x mean chord, arm 0.10 c nominal plus 0.07 c centre-of-pressure uncertainty. The exposed panel is only 0.0186 m2 per side because the body covers the inboard 0.12 m.
- **Wing-fuselage attachment**: each panel ends in a root rib bonded to a CFRP/7075 root fitting and bolted to two fuselage frames: bending couple through two rows of 6 M3 bolts in the upper and lower skin doublers, vertical shear through two M3 pins at the spar lines. The engine is 9.2 in (0.234 m) in diameter and passes between the frames, so the wing does not cross the engine bay: the two panels are independent cantilevers, with no carry-through spar. The roughly 0.22 lb of frame reinforcement is an estimate for the fuselage thread to confirm.

![FIG 3.1](figs/fig3_fields.png)

**FIG 3.1/3.2** Upper-skin deflection and first-ply failure index in LC2 (+6 g, Mach 1.1, elevon at the hinge cap), at ultimate. The elevon is excluded from the failure map (see Sec. 8.W.5).

## 8.W.5 Finite-element model

CalculiX 2.21 (`ccx`), 589 nodes and 548 elements. Skins, spar webs and ribs are 4-node shell elements (S4; S3 at the sharp edges) with membrane-equivalent orthotropic properties from the laminate; the foam is not meshed, its mass is lumped on the skin nodes (55 % fill, ASSUMED) plus bond/paint 0.1 kg/m2 (ASSUMED). Upper and lower skins sit on the biconvex surface, so the box depth is real. The root rib is fully clamped. The elevon is a separate set of shells hinged to the wing along the lower hinge line (x and z tied at every station, y tied at the middle) and driven through three springs in series with the servo rotational stiffness (300 N-m/rad, ASSUMED). Pressure is applied as nodal forces on both skins (half and half) and scaled so the integrated force equals 1.5 times the limit load of each case.

Post-processing rotates surface stresses to each element's laminate axes and evaluates the first-ply failure index per ply angle. Spar and rib sliver elements below 0.12 in (3 mm) of web height are excluded (they are foam- and bond-governed).

**What the FE model does not credibly resolve: the elevon.** Shell stresses in the elevon were 3-6 times the failure index in every load case, including cases where the elevon carries no load. A decoupled elevon-only run (wing frozen, hinge line pinned) showed the cause: hinge-line support reactions alternate by plus or minus 500 N (112 lbf) between adjacent nodes while the net is 38 N, so the shell-plus-point-support model is ill-conditioned at the hinge and the TE slivers. The elevon is therefore checked analytically (chordwise cantilever strip, foam shear, torsion box at the horn, Table 5.2), and the coupled model keeps it for stiffness, servo reaction and modes only. A solid-element hinge-bracket and horn model is an open item.

## 8.W.6 Results

| Load case (ultimate = 1.5 x limit) | Min MS | Governing member | Tip dz in (mm) | Elevon TE dz in (mm) | Root shear lbf (N) | Root bending lbf-in (N-m) |
|---|---|---|---|---|---|---|
| LC1 +6g M0.29 SL (corner) | +4.43 | patch_l | 0.034 (0.87) | 0.019 (0.48) | 96 (427) | 740 (83.6) |
| LC2 +6g M1.1 SL, panel at servo-limited deflection | +1.49 | patch_l | 0.106 (2.69) | 0.113 (2.86) | 171 (758) | 1300 (146.9) |
| LC3 -3g M0.50 SL | +5.17 | patch_u | -0.039 (-0.98) | -0.037 (-0.95) | 76 (339) | 581 (65.7) |
| LC4 dive M1.3 SL gust, panel servo-limited | +1.83 | patch_l | 0.095 (2.42) | 0.105 (2.66) | 148 (658) | 1125 (127.1) |
| LC5 servo stall hinge moment, 1g | +1.33 | patch_l | 0.129 (3.27) | 0.162 (4.11) | 173 (768) | 1298 (146.6) |
| LC8 roll: panel +5 deg, n=3, M1.1 4 km (52 kPa) | +1.38 | patch_l | 0.120 (3.06) | 0.143 (3.64) | 173 (770) | 1309 (147.9) |
| LC6 landing inertia 3g | +199.00 | patch_u | -0.001 (-0.02) | -0.001 (-0.02) | 2 (11) | 18 (2.0) |
| LC7 tip strike (0.5W up, 0.25W*0.5 aft) | +3.85 | skin_l | 0.074 (1.89) | 0.017 (0.44) | 23 (103) | 288 (32.5) |
| FIN+LC2 +6g M1.1 SL, panel at servo-limited deflection | +0.17 | patch_u | -0.015 (-0.37) | 0.088 (2.23) | 167 (744) | 107 (12.1) |
| FIN+LC3 -3g M0.50 SL | +0.35 | patch_l | 0.081 (2.07) | -0.013 (-0.32) | 73 (325) | 612 (69.2) |
| FIN+LC8 roll: panel +5 deg, n=3, M1.1 4 km (52 kPa) | +0.17 | patch_u | -0.000 (-0.00) | 0.119 (3.01) | 170 (757) | 116 (13.1) |

**TBL 5.1** Static results at ultimate load. Minimum margin over all wing members across load cases 1-5 and 7 is **+0.17**. The governing member is the lower spar-cap band in the supersonic cases. Tip deflection never exceeds 0.04 in (1 mm); wing strength is not the sizing driver.

| Check | Allowable | Applied | MS | Basis |
|---|---|---|---|---|
| Skin wrinkling (Hoff-Mautner 0.5 coeff.) | 38.5 ksi (265 MPa) | 10.2 ksi (70 MPa) | +2.78 | ultimate; foam 75 kg/m3 |
| Foam core shear (Rohacell 71 IG-F) | 0.2 ksi (1 MPa) | 0.0 ksi (0 MPa) | +6.56 | V_ult/(depth*box width at root), static strength not fatigue |
| Spar web shear buckling (root, h=14.3 mm) | 66.7 ksi (460 MPa) | 1.4 ksi (10 MPa) | +45.93 | ks pi^2 D/b^2, D knocked down 0.6 (ASSUMED) |
| Root bolts M3 single shear (6/row, load/bolt 1371 N) | 985 lbf (4383 N) | 308 lbf (1371 N) | +2.20 | A286-class, root skin-doubler rows |
| Root bolt bearing in CFRP skin+doubler | 396 lbf (1763 N) | 308 lbf (1371 N) | +0.29 | 450 MPa quasi-iso bearing (ASSUMED) x knock-down 0.55; e/D>=3 |
| Root shear pins (2x M3, double shear) | 1970 lbf (8765 N) | 108 lbf (482 N) | +17.20 | V_ult/2 x1.25 |
| Pivot pin 2 mm double shear (middle bearing, R=435 N ult) | 876 lbf (3896 N) | 98 lbf (435 N) | +7.95 | N_ult x 0.625 on 3 bearings |
| Pivot lug bearing in CFRP (2 mm pin, 2.0 mm lug) | 223 lbf (990 N) | 98 lbf (435 N) | +1.28 | 450 MPa bearing ASSUMED x kd 0.55 |
| Servo pushrod 3 mm (peak 5 N.m x SF, horn arm 57 mm) | 397 lbf (1767 N) | 37 lbf (163 N) | +9.81 | yield screen, 250 MPa ASSUMED |
| Tip-fin root bolts in tension (4 M3 per slot edge, Mx=131 N.m over 14 mm) | 1192 lbf (5301 N) | 528 lbf (2347 N) | +1.26 | 0.75 Ftu thread factor on stress area; 4 M3 per edge in a 2 mm 7075 angle bonded to the double rib |
| Tip-fin root bolts in shear (Fy=1386 N over 8 bolts) | 985 lbf (4383 N) | 39 lbf (173 N) | +24.30 | Fsu A286 |
| Panel spanwise bending between bearings (ls=43 mm, depth 8.5 mm, N_ult 696 N) | 38.5 ksi (265 MPa) | 0.2 ksi (1 MPa) | +240.51 | w ls^2/10 continuous beam; allowable min(wrinkling, 0.5 Xt kd) |
| Panel chordwise strip (longer side of pivot, 71 mm, p_ult 49.4 kPa) | 38.5 ksi (265 MPa) | 2.8 ksi (19 MPa) | +12.61 | cantilever from pivot beam |
| Panel foam core shear | 0.2 ksi (1 MPa) | 0.1 ksi (0 MPa) | +2.15 | V/depth |
| Panel torsion box at horn (A=394 mm2, T=3.8 N.m one side) | 7.2 ksi (50 MPa) | 0.9 ksi (6 MPa) | +6.81 | Bredt-Batho, half the stall torque each side |

**TBL 5.2** Hand checks. Minimum hand-check margin +0.29 (elevon foam core shear).

![FIG 5.1](figs/fig5_margins.png)

**FIG 5.1** All margins of safety.

Root attachment loads from the FE reactions at ultimate (worst case LC2): shear 171 lbf (758 N), bending moment 1300 lbf-in (147 N-m) reacted by an axial couple of about 1479 lbf (6581 N) between the upper and lower skin bolt rows, and torque 721 lbf-in about the root mid-chord.

## 8.W.7 Modes and flutter screen

| Mode | Frequency Hz | Character |
|---|---|---|
| 1 | 166 | Pivoting panel rotation on the servo spring (300 N-m/rad, ASSUMED) |
| 2 | 170 | Wing first bending with panel (170 Hz with servo 100x stiffer) |
| 3 | 223 | Wing second bending / first torsion coupled |
| 4 | 376 | Higher bending-torsion with outboard elevon |

**TBL 6.1** Natural frequencies, root clamped.

![FIG 6.1](figs/fig6_modes.png)

**FIG 6.1** Mode shapes. Wing first bending is 170 Hz, well above the 82-111 Hz of the Rev C/D fin, so flutter is unlikely to start with the wing. The servo-limited elevon mode at 166 Hz sits below it; the servo spring is an assumed value, and control-surface free-play would lower this mode and is the usual flutter trigger. The Rev E aeroelastics thread (PR #24, REPORT.md 3.6) finds no elevon flutter or reversal with the 0.5 degree datasheet servo backlash when the hinge arm is 0.5 cf or the surface is mass-balanced; with an aero-balanced hinge (arm 0.3 cf) the elevon needs about 44 g of lead per panel. The 0.1 degree figure used in an earlier draft was a placeholder and is superseded.

NACA TN 4197 (Martin 1958) screen, the same method as `flutter.py`: V_f/a = sqrt(G_E / (1.337 AR^3 (lam+1) P / (2 (AR+2) (t/c)^3))), with G_E = 0.8 x (8/3) G t_s / h from the skin shear modulus 24.5 GPa, skin 0.039 in and mean thickness h = 0.57 in. Wing AR 1.6, taper 0.1, t/c 0.04, requirement Mf at least 1.15 MD (MIL-A-8870C style) at the project flutter design speeds (Mach 1.2 sea level, Mach 1.3 at 3 km).

| Condition | Flutter Mach Mf | Design Mach MD | Ratio Mf/MD | Requirement 1.15 |
|---|---|---|---|---|
| sea level | 1.15 | 1.2 | 0.962 | FAIL |
| 3 km | 1.39 | 1.3 | 1.068 | FAIL |

**TBL 6.2** Flutter screen. NACA TN 4197 (Martin) screen with 0.8 knock-down; wing treated as torsion-box sandwich of mean chord/thickness, so it ignores the large body-embedded root and delta sweep. Unsteady flutter analysis + GVT still required.

## 8.W.8 Layup trade

| Skin layup | Two panels lb (kg) | Min MS (FE) | Flutter ratio, SL M1.2 | Wing 1B Hz | Tip dz LC1 in (mm) |
|---|---|---|---|---|---|
| 5 plies [45,-45,0,-45,45] | 1.108 (0.503) | +0.13 | 0.947 | 186 | 0.035 (0.89) |
| 6 plies [45,-45,0,0,-45,45] | 1.168 (0.530) | +0.17 | 0.962 | 186 | 0.034 (0.87) |
| 8 plies (baseline) | 1.288 (0.584) | +0.27 | 0.991 | 186 | 0.033 (0.83) |
| 10 plies | 1.407 (0.638) | +0.37 | 1.019 | 186 | 0.031 (0.79) |

**TBL 7.1** Skin layup trade (all other members fixed). The 5- and 6-ply skins fail the first-ply index in the supersonic cases or the 1.15 flutter margin at sea level; 8 plies is the lightest layup that passes both. Going to 10 plies adds 0.14 lb (0.065 kg) for 3 points of flutter margin. Flutter, not strength, picks the skin.

![FIG 4.1](figs/fig4_trade.png)

## 8.W.9 Mass

| Item | lb (kg) |
|---|---|
| Two exposed panels: skins, caps, webs, ribs, elevons, foam, bond/paint | 1.168 (0.530) |
| Root bolts and nuts (24) | 0.159 (0.072) |
| CFRP root doublers | 0.664 (0.301) |
| Elevon hinge hardware | 0.079 (0.036) |
| Horn and pushrod | 0.132 (0.060) |
| Hinge pins | 0.066 (0.030) |
| Root frame reinforcement (7075, ESTIMATE, fuselage thread to confirm) | 0.485 (0.220) |
| **Total wing structure** | 2.754 (1.249) |
| Rev E budget, wing line | 2.478 (1.124) |
| Margin to wing budget | -0.276 (-0.125) |

**TBL 8.1** Mass roll-up. The 6-ply-skin wing structure including hardware is 2.75 lb (1.25 kg), 0.28 lb (0.125 kg) OVER the wing line of the Rev E budget (2.48 lb); the separate 0.33 lb elevon actuator line is untouched, and the 0.088 kg mass-balance lead (avionics PR #39) is not counted here. The excess over the budget line comes from the second bearing and horn per panel, the tip-fin fitting and doublers (0.06 kg per wing) and the thinner skin. Dropping four +-45 plies (doublet-lattice, PR 46) saved 0.054 kg against the 12-ply layup. Foam fill, doubler size and the frame estimate are the soft numbers.

## 8.W.9b Tip-fin pair attachment (PR 40, params/tipfins.json)

The Rev E.3 tip fins (variant b of PR 40: up and down, 70 % span, y = 0.2214 m) replace the centre fin. The fin attach is only the 40-62 % chord of the box (0.073 m, x = 2.489-2.563 m); the box's rear spar line is extended through the fin root and a double rib sits at each slot edge (y = 0.214 and 0.228 m). The aft part of the fin passes through a 15 mm slot in the pivoting panel (2.1 mm clearance each side). Ultimate fin loads per wing (up + down): Fy 1386 N, Mx -131 N-m (reverse sign for the opposite side force), Fx 72 N, Fz -14 N. The FE applies them as a minimum-norm statically equivalent force set on the slot-edge nodes, superposed on LC2 (+6 g, Mach 1.1), LC3 (-3 g) and LC8 (roll). Fin and fitting masses (0.349 kg + 0.060 kg per wing) are in the modal model. Results are in TBL 5.1 as the FIN+ cases.

**Result.** Without the fin load the minimum margin is about +1.4. With the fin load and the local fitting (below) the margins are +0.17 in the roll case (FIN+LC8), +0.17 in FIN+LC2 and +0.35 in FIN+LC3, all on the patch. Before the fitting, FIN+LC8 was -0.01 on the upper skin beside the slot.

**Local fitting.** A patch of eight extra 0-degree plies (14 plies total, +1.0 mm) covers the box from the wing root to y = 0.25 m and 10-62 % chord on both skins: the fin's Mx is carried as wing bending over the whole inboard span, so the reinforcement has to reach the root, not just the fin station. A search over layups found that a 6-ply skin with this patch is the lightest tried that keeps every margin above +0.15 (for the first tip-fin variant; variant b concentrates the load on 0.073 m of chord and needs the 8-ply patch (+0.17; 6 extra plies gave +0.09). 8-ply skin with a 4-ply patch: -0.20; 6-ply with a 4-ply patch: -0.59; 5-ply with an 8-ply patch: -0.41; 10-ply full skin with a 4-ply patch at y = 0.19-0.25 m: +0.22). The root doubler grows from 1.5 to 1.625 mm to keep the root bolt bearing check above +0.15. The fin root is bolted through a 2 mm 7075 angle on each double rib with four M3 bolts per slot edge (eight per wing); the Mx couple becomes bolt tension across the 14 mm slot (about 2.3 kN per bolt at ultimate, margin +1.26) and Fy becomes bolt shear (margin +24). Wing-side mass of the fitting, bolts and patch plies is 0.060 kg per wing for the fitting hardware and doubler plus the patch plies counted in the panel mass. Elements within 0.03 m of the fin station are excluded from the FIN+ margins because single-node load introduction is not credible there; the bolt checks cover that zone.

**One servo per side?** A single servo driving both panels through a link would have to cross the slot, and the fin root fills the slot chord from the leading edge to the trailing edge (2.1 mm clearance each side). The panels' common pivot axis at 75 % chord runs through the fin root, so a torque tube or link has no path unless it goes around the fin outside the wing. A servo per panel is kept: four servos per aircraft (two per wing).

## 8.W.10 Limitations and open items

1. **Elevon shell stresses not credible** (Sec. 8.W.5); panel strength is analytic. Next: solid-element hinge bracket and horn with the actual hardware.
2. **Hot section.** The engine bay is hot (EGT model 842 C against the 750 C data sheet) and the wing roots are adjacent. No thermal analysis or CFRP/epoxy glass-transition check is included. The root fittings and the first 0.2 in of root skin need a heat shield or high-Tg resin; the propulsion thread owns the tail-cone temperatures.
3. **Buckling.** Skins are foam-supported, so wrinkling is checked analytically (Hoff-Mautner); no linear-buckling FE run was made because the unsupported-shell model would be unrealistically conservative.
4. **Aerodynamic loads are analytic** (Ackeret/thin-airfoil with a chord-weighted span load), not CFD pressures. The Rev E 3-D CFD at alpha = 3 degrees should supply a surface-pressure map to replace the spanwise assumption.
5. **No fatigue, creep, moisture or impact** assessment; 0.55 knock-down only.
6. **Aeroelastic effects are screened, not computed.** The Martin screen ignores sweep and the buried root. A doublet-lattice or CFD-coupled flutter run and a GVT are required; free-play per PR #24 (0.5 degree acceptable with a 0.5 cf hinge arm or mass balance).
7. **Attachment**: bolt rows, doublers and the 0.22 lb frame reinforcement are sized from FE reactions with a 1.25 non-uniformity factor (ASSUMED); the fuselage frame itself belongs to the fuselage workstream.
8. **Assumed inputs** listed here for review: +6/-3 g, 0.80 wing lift share, 0.55 knock-down, servo stall 6 N-m / cap 4.5 N-m / 300 N-m/rad, foam fill 55 %, doubler 1.5 mm, and all T700 transverse and shear properties.
9. FreeCAD macro is untested (no FreeCAD binary in the container). The STEP files were generated with CadQuery and loaded back for volume and bounding-box checks only.

## 8.W.11 Interfaces for other workstreams

- Fuselage thread: root frame loads above, two frames at x = 86 and 100 in; engine bay heat at the wing root.
- Rev E integration: wing structure mass 1.249 kg (budget line 1.124 kg), CG at about x = 2.36 m, first bending 170 Hz.
- Control systems: panel hinge moment at +-5 deg, M1.1, 4 km (52 kPa) is about 4.3 N-m nominal and 7.3 N-m with the +0.07 c CP shift, above the 5.0 N-m DA 26 peak (so DA 26 holds about 3 deg at that condition); the structure is checked to the 5 N-m stall, free-play 0.5 degree acceptable per PR #24 (mass-balance if hinge arm is 0.3 cf); the structure holds a rotational stiffness of 300 N-m/rad at the horn.
- Aero: loads here use CLmax 1.0 and the wing-share 0.80; please supply wing surface pressure at alpha = 3 degrees.


## Sources

- **Toray T700S**: Toray Composite Materials America, T700S Standard Modulus Carbon Fiber data sheet (4.22.2025): fibre and normalized composite properties. https://www.toraycma.com/wp-content/uploads/T700S-Data-Sheet-4.22.2025.pdf
- **Rohacell IG-F**: Evonik ROHACELL IG / IG-F mechanical properties table (71 IG-F: 75 kg/m3, G 29 MPa, shear 1.3 MPa, compression 1.5 MPa). https://www.rockwestcomposites.com/media/downloads/ROHACELL-IG-IG-F-mechanical-properties-EN.pdf
- **Martin 1958**: Martin, D.J., Summary of Flutter Experiences as a Guide to the Preliminary Design of Lifting Surfaces on Missiles, NACA TN 4197, 1958 (used via ssrc/flutter.py). 
- **Ackeret**: Liepmann and Roshko, Elements of Gasdynamics, Wiley 1957, linearized supersonic airfoil theory (Ackeret): delta Cp = 4 alpha / beta. 
- **Schrenk**: Schrenk, O., A Simple Approximation Method for Obtaining the Spanwise Lift Distribution, NACA TM 948, 1940. 
- **Pratt**: FAR 23.333 and 23.341 (gust load factor, Pratt alleviation). 
- **Hoff-Mautner**: Hoff, N.J. and Mautner, S.E., Buckling of Sandwich-Type Panels, J. Aeronautical Sciences 12(3), 1945 (wrinkling coefficient 0.5 conservative). 
- **Hashin**: Hashin, Z., Failure Criteria for Unidirectional Fiber Composites, J. Applied Mechanics 47, 1980. 
- **Jones**: Jones, R.M., Mechanics of Composite Materials, 2nd ed., Taylor and Francis 1999 (classical laminate theory). 
- **CalculiX**: Dhondt, G., CalculiX CrunchiX User's Manual 2.21 (S4/S3 shells, *EQUATION, *SPRING, *FREQUENCY). http://www.calculix.de
- **MIL-A-8870C**: MIL-A-8870C, Airplane Strength and Rigidity Vibration, Flutter and Divergence (15 % speed margin). 
