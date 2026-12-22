# gear_d2: wing-root main gear on the G.2 long skin (CAD thread, 2026-12-22)
Files: out/oml3d/gear_d2/ (STL+STEP, README, gear_d2_info.json, gear_d2_kin.json, gear_d2_interf.json, gear_d2_fig1.png); scripts geard2.py (shape), geard2_kin.py (kinematics), geard2_fig.py. Copy in /mnt/project-files/cadasm/g2/oml3d/gear_d2/. Datum as `long`: x aft from the nose, y right, z up. SI with US in parentheses for key figures. ASSUMED items are flagged.

## 1. Outer shape (CFD body)
Per side one ruled ellipse loft: 14 mm (0.55 in) half-round leg cover x 1.62-1.82 m (0.20 m, plateau starts at the actuator, ramp 5:1 from x 1.55) on the body side outside the skin; blend to the root bulge; bulge 13 mm (0.51 in) below the wing lower surface (local root 26.7 mm, was 23.7: +3 mm for the 3 mm vertical clearance), 68 mm wide, plateau x 1.955-2.035 over a 56 mm well (x 1.967-2.023, wheel centred x 1.995), aft ramp 22:1 to x 2.26. Nose pocket plateau lengthened to x 0.765 m (loft volume 500 vs 448 cm3).
| | gear_d2 | G.0 sponsons |
|---|---|---|
| frontal area (pair) | 13.9 cm2 (2.15 in2) bulge-limited (was 10.7 before the 3 mm clearance); cover 3.1 each | 64 cm2 |
| wetted per side | 0.032 m2 | 0.093 |
| skin mass pair (0.65 kg/m2) | 0.044 kg | 0.122 kg |
| fuel volume taken | nose pocket lengthening only, about 0.026 L (half the extra loft volume lies inside the skin); cover and bulge are outside the tank | |
Interference (OCC, one side): cover/bulge overlaps BODY_OML 76 cm3 and WING_R 95 cm3 by construction (ellipse half inside the skin or wing); no contact with the up-fin. Engine-bay blanket is not touched because the leg is outside the skin.

## 2. Kinematics (geard2_kin.py), pivot P = (1.66, 0.090, -0.030) m on the body side at the gear ring
Extended: pivot-to-axle length 0.345 m (13.6 in), splay 25 deg, axle (1.67, 0.235, -0.342), track 0.47 m (18.5 in). Stowed: wheel 50 x 20 mm flat at (2.000, 0.115, -0.006), edge x 2.025 vs spar 2.032.
- Rigid leg+wheel cannot do it: the leg-to-axle angle is 65.1 deg in both states, so a flat wheel forces the leg 24.9 deg out of the wheel plane, a 0.143 m rise at the 0.342 m stowed length against about 0.04-0.05 m available. A telescoping leg would have to collapse to under 0.10 m.
- Solution B: one skew-axis rotation of the leg about a line through P, direction (0.53, -0.48, -0.70) (57.8, 61.4, 45.7 deg to x, y, z), angle **104.7 deg** (inside the 101-118 deg window), roll included, then a hub knuckle of **20.9 deg** about an axis through the axle centre along the leg-to-axle plane normal (fold plane misalignment 0.4 deg). Stowed wheel lands within 3.3 mm of the target.
- Gear thread's 12 deg knuckle with pivot lowered to z -0.08 and leg 0.30 m does not reproduce: at z -0.08 the pivot sits at y 0.051, the splay grows to 38 deg and the stowed wheel reaches only x 1.94, forward of the root where the wing is 2 mm thick. Fold angle vs pivot height (wheel held at x 2.000): z -0.030 21.1 deg, -0.045 19.7, -0.060 18.8, -0.080 19.3. So the knuckle is 19-21 deg whichever pivot; the pivot stays on the side (outer shape unchanged).
- Swept path (41 steps of the swing, 12 leg points + 24 rim points x 2 faces): minimum clearance to the body OML 2.0 mm; the wheel enters the well from below; the leg crosses the skin only through the 25 x 40 mm exit slot at the pivot. Down-lock strut needs a pocket on the cover side (not modelled).
- Retract unit envelope (ASSUMED, custom): 36 x 22 x 12 mm rotary actuator in the cover just ahead of the ring, x 1.625-1.661; the cover interior is about 24 x 12 mm so the plateau must start at x 1.62 (cover 0.20 m long, not 0.16): not applied to the STL yet. Doors: well door 62 x 62 mm in the bulge underside, slot door 25 x 40 mm.

## 3. Oleo and nose leg
16 x 1.5 mm tube. Stroke for the 2.13 m/s sink: 91 mm (n=4); 2.7 m/s option 151 mm (231 mm tubes) from gear_f/gear_sink27_G2.json. Stowed distance 0.342 m vs 0.345 m extended: oleo stays extended while stowed (3 mm slack). Nose leg +60 mm: pocket plateau to x 0.765 m done; leg fold and pocket depth (14.6 mm) not re-derived.

## 4. Mass (pair, kg)
skins cover+bulge 0.042 (old sponsons 0.122, -0.080); doors 0.016 (well 0.006 each, slot 0.002 each, 1.6 kg/m2); knuckle 0.050 (gear thread); custom skew unit + down-lock clevis 0.04 (booked); half-round cover 0.012 (gear thread); structure total +0.17 (structure thread). Net gear+chute per gear thread 1.99 kg.

## 5. Open
Structure items (23.7 mm root, 20:1 ramp, 6-ply rim, spar notch, servo at y 0.14 vs well y 0.09-0.14, up-fin patch inner end y 0.10 vs well): not resolved here, outer shape keeps the well at y 0.0875-0.1425. Move the buried elevon servo outboard to y >= 0.16 only if the wing thickness allows; it does not (thin outboard), so propose the servo moves inboard-aft behind the spar and the up-fin patch inner end to y 0.15. Drawings not produced (CAD part set on G.2 not started); fig1 is a sketch.

## 6. Update 21:20Z (coordinator requests)
- Plateau now starts at x 1.62 m; STL regenerated. Frontal 13.9 cm2 pair (+3.2 vs first release), skin 0.044 kg pair. Mechanism solids (MG-101..110, ASSUMED sizes, STEP in mech/, extended and stowed assemblies), gear_d2_parts.csv (10 parts, 0.293 kg per side ASSUMED, includes items booked elsewhere), drawing sheet D-G2-GEAR-01.pdf (GA + parts table + kinematic data).
- Clearance, nominal at the stowed pose: wheel rim to well 3.0 mm each side (56 mm well), wheel to door vertical 3.05 mm, wheel edge to 30% spar 12 mm, leg tube to cover wall 5.3 mm, swept minimum to the body OML 11.8 mm over the swing (the earlier 2.0 mm was the leg centreline at the pivot, which lies on the skin by design inside the cover; leg points within 30% of the leg from the pivot are now excluded and covered by the cover-wall figure). Tolerance stack (leg bend 0.5, pivot play 0.2, layup 1, body flex 1-2, tyre growth 1-4) is not closed by 3 mm against a worst-case tyre growth of 4 mm: needs the brake tap and first-article test below.
- Knuckle per gear thread: 6 mm pin, cam link travel about 11 mm, over-centre latch with limit switch; mass +0.052 kg pair.
- Sequencing note for avionics: automatic brake tap to stop the wheel before gear-up (wheel spin-down before the retract command); gear-up only after wheel-speed below threshold.
- First-article acceptance (drawing note): jig fit of leg and wheel with a swept-envelope check against the as-built well and cover; spun-up tyre test (rpm to 36,800 for growth) in the stowed pose; 50 retraction cycles at 589 N vertical + 235 N side.
- Not done: COTS register merge (rows are in gear_d2_parts.csv, cadasm/cots_register.csv is not in this branch), full part drawings per part, left-hand mirror STEP.
- 21:25Z: LH mirror STEP in mech/LH/, per-part sheets D-G2-GEAR-02_parts.pdf (MG-101..110 incl. doors; views from the principal axes, assumed sizes), COTS register copy cadasm/g2/cots_register_G2_geard2.csv (G.0 register + 20 gear_d2 rows R/L; the old G.0 gear fairing rows are still in it and must be dropped by the CAD owner when the part set is built).

## 7. Dimensioned sheets and sizing (21:35Z, geard2_draw.py)
D-G2-GEAR-02_parts.pdf: 10 sheets MG-101..110 with dimensions, tolerances, materials, fits, fasteners, sizing check, notes; D-G2-GEAR-03_assembly.pdf: assembly, rigging, acceptance. Sizing (ultimate 578 N vertical, 289 N drag, 257 N side; gear_d2_sizing.json): the booked 16 x 1.5 oleo tube FAILS the combined pitch+roll bending case at the pivot (130 N.m, 574 MPa vs 7075-T6 Ftu 524: MS -0.09), so MG-101 is now 18 x 1.5 (439 MPa, MS +0.19; +0.5 mm cover clearance cost, cover wall to tube 4.3 mm); rod Ti 12 x 1.5 tube (MS +0.78); knuckle pin 6 mm (tau 11 MPa, MS >> 10); axle 8 mm (MS +7); down-lock strut 8 x 1 (buckling MS +1.16); saddle Ti 1.0 mm 50 x 70 (MS +16.9 bearing). Door is a 1.6 mm sandwich (a 0.6 mm laminate fails the 28 kPa plate bending). Calculated mass per side 0.280 kg (pair 0.56 kg) for the 10 parts, includes items booked elsewhere (skew unit, clevis, saddle, doors); gear thread must recheck the book. All sizes ASSUMED until bench tests; allowables are rounded handbook minima.
