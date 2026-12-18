# SSRC-1 Rev E delta wing structure and FEA

`REV E` `DRAFT` 2026-12-18

## 8.W.1 Scope and inputs

This chapter designs the structure of the Rev E canard-delta main wing: load cases, composite layup, spars, ribs, elevon and its hinges, and the wing-to-fuselage attachment. It is built from one source: aerodynamic geometry is read from `params/ssrc1_revE.json` (through `ssrc.reve`), structural choices from `wingstruct/params_ws.json`. The same geometry class (`wingstruct/geometry.py`) drives the CalculiX shell model (`fem.py`), the CadQuery STEP assembly (`cad.py`) and the FreeCAD macro. Change a parameter, rerun `python3 -m wingstruct.analysis --sweep && python3 -m wingstruct.figures && python3 -m wingstruct.build_docs`, and every number, figure and table below regenerates.

Wing planform (Rev E): area 2.69 ft2 (0.250 m2), span 24.9 in (0.632 m), root chord 28.3 in (0.719 m), tip chord 2.83 in (72 mm), taper 0.10, t/c 4 % (parabolic biconvex), leading-edge sweep 63.9 deg, trailing edge unswept. The fuselage (engine bay, radius about 4.3 in) buries the inboard 4.72 in (120 mm) of each half-wing, so the exposed panel is 0.576 ft2 (0.0535 m2) per side and is clamped at the body side. Aircraft weight at design mass 54.2 lb (24.60 kg).

![FIG 1.1](figs/fig1_layout.png)

**FIG 1.1** Structural layout. Front spar at 30 % chord, rear spar and elevon hinge line at 75 % chord, ribs at the root, three hinge stations and the tip.

## 8.W.2 Load cases

Limit load factors +6 g and -3 g (ASSUMED, carried from the Rev E FEA set), ultimate factor 1.5 (the project convention in `export_fea.py`, after FAR 23.303). The wing carries 0.80 of the total lift (ASSUMED; the Rev E 3-D CFD at M1.1 has the body carrying 56 % of lift, so this is conservative at supersonic speed) and 45 % of that half-wing load sits on the exposed panel, the rest is carried by the body. Spanwise loading is 75 % chord-proportional plus 25 % elliptic (a low-aspect-ratio delta loads close to uniform pressure; pure Schrenk would put tip pressure about 3 times higher and is a sensitivity, not the design case). Chordwise pressure uses thin-airfoil loading with the centre of pressure at 30 % chord subsonic and Ackeret flat-plate loading at 48-50 % supersonic.

![FIG 2.1](figs/fig2_vn.png)

**FIG 2.1** V-n diagram at sea level. The +6 g maneuver limit is reached above about 195 kt; the Pratt gust line peaks near 5.1 g close to Mach 1 and stays under the 6 g limit.

Elevon loads use Ackeret theory, dCp = 4 delta / beta, with a 0.5 effectiveness knock-down (ASSUMED) for end effects. At sea level Mach 1.1 an 8 degree deflection would create 23 N-m of hinge moment per elevon, which no RC servo delivers. The structure is therefore designed to a hinge moment cap of 4.5 N-m (limit, gain-scheduled deflection) and to the servo stall torque of 6 N-m (ASSUMED, high-torque quarter-scale servo class). Rev E needs less than 2 degrees for trim at 3 g, so the cap costs no authority at Mach 1.1.

| Case | n (g) | Mach | q psf (Pa) | Exposed panel force lbf (N), limit | Elevon force lbf (N) | Hinge moment lbf-in (N-m) | Description |
|---|---|---|---|---|---|---|---|
| LC1 +6g M0.29 SL (corner) | 6.00 | 0.29 | 125 (5,965) | 59 (261) | - | - | Subsonic maneuver corner; CP at 30 % local chord |
| LC2 +6g M1.1 SL, elevon (hinge-capped) | 6.00 | 1.10 | 1792 (85,822) | 59 (261) | 27.1 (121) | 40 (4.5) | Supersonic pull-up with elevon at the scheduled deflection limit; Ackeret CP 48 % chord |
| LC3 -3g M0.50 SL | -3.00 | 0.50 | 370 (17,732) | -29 (-131) | -4.8 (-21) | -7 (-0.8) | Negative maneuver; reversed pressure |
| LC4 dive M1.3 SL gust, elevon (hinge-capped) | 5.06 | 1.30 | 2506 (120,000) | 49 (220) | 27.1 (121) | 40 (4.5) | Dive-speed gust: delta-n from Pratt/Ackeret, q = qmax (SL M1.3) |
| LC5 servo stall hinge moment, 1g | 1.00 | 1.10 | 1792 (85,822) | 10 (44) | 36.2 (161) | 53 (6.0) | Hinge/servo sizing: servo stalls against the surface (6 N.m), 1 g wing load |

**TBL 2.1** Load cases. LC6 (landing inertia, 3 g on the wing mass) and LC7 (tip strike, 0.5 W up and 0.125 W aft at the tip) are ground cases and are run separately.

## 8.W.3 Materials and layup

Skins are T700-class carbon/epoxy prepreg, 0.005 in (0.125 mm) plies, over a Rohacell 71 IG-F foam core. Normalized fibre-direction properties come from the Toray T700S data sheet: 0-degree tension 415 ksi (2,860 MPa), compression 210 ksi (1,450 MPa), modulus 19 Msi (134 GPa), 90-degree tension 12 ksi (81 MPa), in-plane shear 20 ksi (136 MPa). Transverse and shear moduli, and the compression/shear design values, are ASSUMED typical values. All CFRP strengths carry a 0.55 knock-down for B-basis, environment and hand-layup quality. These are lot-average data, not allowables, and need coupon tests before any flight decision. Foam: density 4.7 lb/ft3 (75 kg/m3), shear modulus 4.2 ksi (29 MPa), shear strength 188 psi (1.3 MPa), compression strength 217 psi (1.5 MPa).

Laminate stiffness is computed by classical laminate theory (`laminate.py`): Q-bar transformation per ply, A-matrix, membrane-equivalent engineering constants used in the FE model. Failure is first-ply: max-stress for fibre failure and a Hashin-type quadratic for matrix and shear, evaluated in every distinct ply angle from the FE surface stresses, with the knock-down applied. Margin of safety MS = 1/FI - 1.

| Laminate | Plies (0 = span) | Thickness in (mm) | E1 Msi (GPa) | E2 Msi (GPa) | G12 Msi (GPa) | Areal weight psf (kg/m2) |
|---|---|---|---|---|---|---|
| skin | [45, -45, 0, 0, 0, 0, -45, 45] | 0.0394 (1.00) | 11.0 (76) | 3.1 (22) | 2.8 (20) | 0.317 (1.55) |
| cap | [45, -45, 0, 0, 0, 0, -45, 45, 0, 0] | 0.0492 (1.25) | 12.7 (88) | 2.8 (20) | 2.4 (17) | 0.397 (1.94) |
| web | [45, -45, 0, 0, -45, 45] | 0.0295 (0.75) | 8.1 (56) | 3.4 (24) | 3.6 (25) | 0.238 (1.16) |
| rib | [45, -45, -45, 45] | 0.0197 (0.50) | 2.3 (16) | 2.3 (16) | 5.0 (35) | 0.159 (0.78) |
| elev | [45, -45, 0, 0, -45, 45] | 0.0295 (0.75) | 8.1 (56) | 3.4 (24) | 3.6 (25) | 0.238 (1.16) |
| elev_rib | [45, -45, 0, 0, -45, 45] | 0.0295 (0.75) | 8.1 (56) | 3.4 (24) | 3.6 (25) | 0.238 (1.16) |

**TBL 3.1** Laminates. Skin: 8 plies, [45/-45/0/0/0/0/-45/45]; caps add two 0-degree plies in the cell bands adjacent to each spar (about 6 % of local chord on each side). Elevon skin and elevon ribs use 6 plies.

## 8.W.4 Structural arrangement

- **Skins**: 0.039 in (1.00 mm) CFRP on foam, upper and lower. 0-degree plies run spanwise to carry bending.
- **Spar caps**: local 10-ply skin bands beside the front (30 %c) and rear (75 %c) spar lines.
- **Spars**: 6-ply web [45/-45/0/0/-45/45] 0.030 in (0.75 mm). Front-spar web depth is 0.63 in (16 mm) at the root and tapers to 0.10 in (2.4 mm) at the tip (the 4 % section is thin; this is the main reason the wing is stiffness-limited rather than strength-limited).
- **Ribs**: 4-ply 0.020 in (0.5 mm) CFRP webs at the root (full chord, bonded to the root fitting), at the three hinge stations (box only) and at the tip.
- **Foam core**: Rohacell 71 IG-F fills the box and the leading edge; it also stabilises the skins against wrinkling and carries local pressure to the ribs.
- **Elevon**: 25 % chord, from 4.98 in to 11.20 in span (126-285 mm), 0.127 ft2 (0.0118 m2) per side, foam-core CFRP closed box, continuous tape/piano-type hinge along the lower surface at the hinge line, 3 pinned brackets at y = 5.5, 8.1, 10.7 in. One servo drives the surface through a horn at the middle bracket.
- **Wing-fuselage attachment**: each panel ends in a root rib bonded to a CFRP/7075 root fitting and bolted to two fuselage frames: bending couple through two rows of 6 M3 bolts in the upper and lower skin doublers, vertical shear through two M3 pins at the spar lines. The engine is 9.2 in (0.234 m) in diameter and passes between the frames, so the wing does not cross the engine bay: the two panels are independent cantilevers, with no carry-through spar. The roughly 0.22 lb of frame reinforcement is an estimate for the fuselage thread to confirm.

![FIG 3.1](figs/fig3_fields.png)

**FIG 3.1/3.2** Upper-skin deflection and first-ply failure index in LC2 (+6 g, Mach 1.1, elevon at the hinge cap), at ultimate. The elevon is excluded from the failure map (see Sec. 8.W.5).

## 8.W.5 Finite-element model

CalculiX 2.21 (`ccx`), 441 nodes and 428 elements. Skins, spar webs and ribs are 4-node shell elements (S4; S3 at the sharp edges) with membrane-equivalent orthotropic properties from the laminate; the foam is not meshed, its mass is lumped on the skin nodes (55 % fill, ASSUMED) plus bond/paint 0.1 kg/m2 (ASSUMED). Upper and lower skins sit on the biconvex surface, so the box depth is real. The root rib is fully clamped. The elevon is a separate set of shells hinged to the wing along the lower hinge line (x and z tied at every station, y tied at the middle) and driven through three springs in series with the servo rotational stiffness (300 N-m/rad, ASSUMED). Pressure is applied as nodal forces on both skins (half and half) and scaled so the integrated force equals 1.5 times the limit load of each case.

Post-processing rotates surface stresses to each element's laminate axes and evaluates the first-ply failure index per ply angle. Spar and rib sliver elements below 0.12 in (3 mm) of web height are excluded (they are foam- and bond-governed).

**What the FE model does not credibly resolve: the elevon.** Shell stresses in the elevon were 3-6 times the failure index in every load case, including cases where the elevon carries no load. A decoupled elevon-only run (wing frozen, hinge line pinned) showed the cause: hinge-line support reactions alternate by plus or minus 500 N (112 lbf) between adjacent nodes while the net is 38 N, so the shell-plus-point-support model is ill-conditioned at the hinge and the TE slivers. The elevon is therefore checked analytically (chordwise cantilever strip, foam shear, torsion box at the horn, Table 5.2), and the coupled model keeps it for stiffness, servo reaction and modes only. A solid-element hinge-bracket and horn model is an open item.

## 8.W.6 Results

| Load case (ultimate = 1.5 x limit) | Min MS | Governing member | Tip dz in (mm) | Elevon TE dz in (mm) | Root shear lbf (N) | Root bending lbf-in (N-m) |
|---|---|---|---|---|---|---|
| LC1 +6g M0.29 SL (corner) | +5.71 | cap_l | 0.017 (0.42) | 0.016 (0.41) | 86 (382) | 659 (74.5) |
| LC2 +6g M1.1 SL, elevon (hinge-capped) | +1.80 | cap_l | 0.039 (0.98) | 0.096 (2.44) | 126 (562) | 965 (109.0) |
| LC3 -3g M0.50 SL | +8.62 | cap_u | -0.011 (-0.28) | -0.019 (-0.48) | 50 (222) | 383 (43.3) |
| LC4 dive M1.3 SL gust, elevon (hinge-capped) | +2.03 | cap_l | 0.035 (0.90) | 0.093 (2.35) | 113 (502) | 861 (97.3) |
| LC5 servo stall hinge moment, 1g | +2.76 | cap_l | 0.024 (0.61) | 0.089 (2.27) | 69 (305) | 516 (58.3) |
| LC6 landing inertia 3g | +199.00 | cap_u | -0.000 (-0.01) | -0.001 (-0.02) | 2 (9) | 15 (1.7) |
| LC7 tip strike (0.5W up, 0.25W*0.5 aft) | +2.64 | spar_r | 0.040 (1.01) | 0.008 (0.20) | 20 (90) | 253 (28.6) |

**TBL 5.1** Static results at ultimate load. Minimum margin over all wing members across load cases 1-5 and 7 is **+1.80**. The governing member is the lower spar-cap band in the supersonic cases. Tip deflection never exceeds 0.04 in (1 mm); wing strength is not the sizing driver.

| Check | Allowable | Applied | MS | Basis |
|---|---|---|---|---|
| Skin wrinkling (Hoff-Mautner 0.5 coeff.) | 42.6 ksi (294 MPa) | 4.8 ksi (33 MPa) | +7.92 | ultimate; foam 75 kg/m3 |
| Foam core shear (Rohacell 71 IG-F) | 0.2 ksi (1 MPa) | 0.0 ksi (0 MPa) | +9.35 | V_ult/(depth*box width at root), static strength not fatigue |
| Spar web shear buckling (root, h=14.3 mm) | 66.7 ksi (460 MPa) | 2.2 ksi (15 MPa) | +29.46 | ks pi^2 D/b^2, D knocked down 0.6 (ASSUMED) |
| Root bolts M3 single shear (6/row, load/bolt 537 N) | 985 lbf (4383 N) | 121 lbf (537 N) | +7.17 | A286-class, root skin-doubler rows |
| Root bolt bearing in CFRP skin+doubler | 417 lbf (1856 N) | 121 lbf (537 N) | +2.46 | 450 MPa quasi-iso bearing (ASSUMED) x knock-down 0.55; e/D>=3 |
| Root shear pins (2x M3, double shear) | 1970 lbf (8765 N) | 79 lbf (352 N) | +23.93 | V_ult/2 x1.25 |
| Elevon hinge pin 2 mm double shear (middle hinge, R=151 N) | 876 lbf (3896 N) | 34 lbf (151 N) | +24.82 | continuous-beam 0.625 N on 3 hinges |
| Hinge-bracket bearing in CFRP (2 mm pin, 1.0 mm lug) | 111 lbf (495 N) | 34 lbf (151 N) | +2.28 | lug t=1.0 mm ASSUMED |
| Servo pushrod 3 mm (tension/compression) | 397 lbf (1767 N) | 54 lbf (240 N) | +6.38 | Euler/yield screen, 250 MPa ASSUMED; horn arm 38 mm |
| Elevon skin chordwise bending (strip c_e=115 mm, depth 7.8 mm, p_ult 32.5 kPa) | 42.6 ksi (294 MPa) | 5.3 ksi (37 MPa) | +6.97 | cantilever strip from hinge; allowable = min(wrinkling, 0.5 Xt kd) |
| Elevon foam core shear | 0.2 ksi (1 MPa) | 0.1 ksi (0 MPa) | +1.71 | V/depth |
| Elevon torsion box at servo horn (A=222 mm2, T=4.5 N.m one side) | 7.2 ksi (50 MPa) | 2.0 ksi (14 MPa) | +2.65 | Bredt-Batho, half the stall torque each side |

**TBL 5.2** Hand checks. Minimum hand-check margin +1.71 (elevon foam core shear).

![FIG 5.1](figs/fig5_margins.png)

**FIG 5.1** All margins of safety.

Root attachment loads from the FE reactions at ultimate (worst case LC2): shear 126 lbf (562 N), bending moment 965 lbf-in (109 N-m) reacted by an axial couple of about 579 lbf (2576 N) between the upper and lower skin bolt rows, and torque 474 lbf-in about the root mid-chord.

## 8.W.7 Modes and flutter screen

| Mode | Frequency Hz | Character |
|---|---|---|
| 1 | 209 | Elevon rotation on the servo spring (300 N-m/rad, ASSUMED) |
| 2 | 291 | Wing first bending with tip/elevon (283 Hz with servo 100x stiffer) |
| 3 | 594 | Wing second bending / first torsion coupled |
| 4 | 958 | Higher bending-torsion with outboard elevon |

**TBL 6.1** Natural frequencies, root clamped.

![FIG 6.1](figs/fig6_modes.png)

**FIG 6.1** Mode shapes. Wing first bending is 291 Hz, well above the 82-111 Hz of the Rev C/D fin, so flutter is unlikely to start with the wing. The servo-limited elevon mode at 209 Hz sits below it; the servo spring is an assumed value, and control-surface free-play would lower this mode and is the usual flutter trigger. The Rev E aeroelastics thread (PR #24, REPORT.md 3.6) finds no elevon flutter or reversal with the 0.5 degree datasheet servo backlash when the hinge arm is 0.5 cf or the surface is mass-balanced; with an aero-balanced hinge (arm 0.3 cf) the elevon needs about 44 g of lead per panel. The 0.1 degree figure used in an earlier draft was a placeholder and is superseded.

NACA TN 4197 (Martin 1958) screen, the same method as `flutter.py`: V_f/a = sqrt(G_E / (1.337 AR^3 (lam+1) P / (2 (AR+2) (t/c)^3))), with G_E = 0.8 x (8/3) G t_s / h from the skin shear modulus 19.5 GPa, skin 0.039 in and mean thickness h = 0.57 in. Wing AR 1.6, taper 0.1, t/c 0.04, requirement Mf at least 1.15 MD (MIL-A-8870C style) at the project flutter design speeds (Mach 1.2 sea level, Mach 1.3 at 3 km).

| Condition | Flutter Mach Mf | Design Mach MD | Ratio Mf/MD | Requirement 1.15 |
|---|---|---|---|---|
| sea level | 1.41 | 1.2 | 1.175 | pass |
| 3 km | 1.70 | 1.3 | 1.304 | pass |

**TBL 6.2** Flutter screen. NACA TN 4197 (Martin) screen with 0.8 knock-down; wing treated as torsion-box sandwich of mean chord/thickness, so it ignores the large body-embedded root and delta sweep. Unsteady flutter analysis + GVT still required.

## 8.W.8 Layup trade

| Skin layup | Two panels lb (kg) | Min MS (FE) | Flutter ratio, SL M1.2 | Wing 1B Hz | Tip dz LC1 in (mm) |
|---|---|---|---|---|---|
| 5 plies [45,-45,0,-45,45] | 0.708 (0.321) | -0.29 | 1.123 | 307 | 0.021 (0.53) |
| 6 plies [45,-45,0,0,-45,45] | 0.780 (0.354) | +0.81 | 1.141 | 298 | 0.019 (0.49) |
| 8 plies (baseline) | 0.923 (0.419) | +1.80 | 1.175 | 291 | 0.017 (0.42) |
| 10 plies | 1.066 (0.483) | +1.87 | 1.209 | 283 | 0.015 (0.38) |

**TBL 7.1** Skin layup trade (all other members fixed). The 5- and 6-ply skins fail the first-ply index in the supersonic cases or the 1.15 flutter margin at sea level; 8 plies is the lightest layup that passes both. Going to 10 plies adds 0.14 lb (0.065 kg) for 3 points of flutter margin. Flutter, not strength, picks the skin.

![FIG 4.1](figs/fig4_trade.png)

## 8.W.9 Mass

| Item | lb (kg) |
|---|---|
| Two exposed panels: skins, caps, webs, ribs, elevons, foam, bond/paint | 0.923 (0.419) |
| Root bolts and nuts (24) | 0.159 (0.072) |
| CFRP root doublers | 0.369 (0.167) |
| Elevon hinge hardware | 0.053 (0.024) |
| Horn and pushrod | 0.132 (0.060) |
| Hinge pins | 0.088 (0.040) |
| Root frame reinforcement (7075, ESTIMATE, fuselage thread to confirm) | 0.485 (0.220) |
| **Total wing structure** | 2.209 (1.002) |
| Rev E budget, wing line | 2.478 (1.124) |
| Margin to wing budget | 0.269 (0.122) |

**TBL 8.1** Mass roll-up. The 8-ply wing structure including hardware is 2.21 lb (1.00 kg), 0.27 lb (0.12 kg) under the wing line of the Rev E budget (2.48 lb); the separate 0.33 lb elevon actuator line is untouched. The Rev E canard-delta is at 24.85 kg against 24.9 kg, so this margin is worth keeping and giving to the integration thread. Foam fill, doubler size and the frame estimate are the soft numbers.

## 8.W.10 Limitations and open items

1. **Elevon shell stresses not credible** (Sec. 8.W.5); elevon strength is analytic. Next: solid-element hinge bracket and horn with the actual hardware.
2. **Hot section.** The engine bay is hot (EGT model 842 C against the 750 C data sheet) and the wing roots are adjacent. No thermal analysis or CFRP/epoxy glass-transition check is included. The root fittings and the first 0.2 in of root skin need a heat shield or high-Tg resin; the propulsion thread owns the tail-cone temperatures.
3. **Buckling.** Skins are foam-supported, so wrinkling is checked analytically (Hoff-Mautner); no linear-buckling FE run was made because the unsupported-shell model would be unrealistically conservative.
4. **Aerodynamic loads are analytic** (Ackeret/thin-airfoil with a chord-weighted span load), not CFD pressures. The Rev E 3-D CFD at alpha = 3 degrees should supply a surface-pressure map to replace the spanwise assumption.
5. **No fatigue, creep, moisture or impact** assessment; 0.55 knock-down only.
6. **Aeroelastic effects are screened, not computed.** The Martin screen ignores sweep and the buried root. A doublet-lattice or CFD-coupled flutter run and a GVT are required; free-play per PR #24 (0.5 degree acceptable with a 0.5 cf hinge arm or mass balance).
7. **Attachment**: bolt rows, doublers and the 0.22 lb frame reinforcement are sized from FE reactions with a 1.25 non-uniformity factor (ASSUMED); the fuselage frame itself belongs to the fuselage workstream.
8. **Assumed inputs** listed here for review: +6/-3 g, 0.80 wing lift share, 0.55 knock-down, servo stall 6 N-m / cap 4.5 N-m / 300 N-m/rad, foam fill 55 %, doubler 1.5 mm, and all T700 transverse and shear properties.
9. FreeCAD macro is untested (no FreeCAD binary in the container). The STEP files were generated with CadQuery and loaded back for volume and bounding-box checks only.

## 8.W.11 Interfaces for other workstreams

- Fuselage thread: root frame loads above, two frames at x = 90 and 104 in; engine bay heat at the wing root.
- Rev E integration: wing structure mass 1.002 kg (budget line 1.124 kg), CG at about x = 2.36 m, first bending 291 Hz.
- Control systems: elevon servo must deliver 6 N-m stall, hinge-moment cap 4.5 N-m, free-play 0.5 degree acceptable per PR #24 (mass-balance if hinge arm is 0.3 cf); the structure holds a rotational stiffness of 300 N-m/rad at the horn.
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
