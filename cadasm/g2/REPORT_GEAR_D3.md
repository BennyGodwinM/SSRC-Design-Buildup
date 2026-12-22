# gear_d3 wing-root main gear: parts, sheets, changes (job a)
Scripts: `geard3_kin.py` (kinematics), `geard3.py` (OML), `geard3_parts.py` (solids, parts CSV, COTS rows, LH mirrors, GA sheet), `geard3_draw.py` (dimensioned sheets MG-101..116, assembly sequence), `geard3_fig.py`. Outputs: out/oml3d/gear_d3/ (mech/*.step, LH/, D-G2-GEAR-01/02/03 PDFs, gear_d3_parts.csv, gear_d3_sizing.json, gear_d3_masses.json, BAND_X174.step/stl), cadasm/g2/cots_register_G2_geard3.csv (replaces the d2 register copy).

## Geometry (kinematics reproduced)
Pivot (1.740, 0.082, -0.036) m; leg 0.348 m raked forward 0.07 m, axle stays x 1.67 m, track 0.47 m; skew axis 111.2 deg (dir 0.43, -0.54, -0.72); hub knuckle 21.2 deg; stowed wheel 50 x 20 flat at (2.085, 0.115); swept min clearance to the body 11.3 mm; exposed frontal of the two fairings 19.8 cm2 (d2 13.9).

## Changes built in (gear review 21:44Z, structure 10.16)
| Item | Part | Mass |
|---|---|---|
| Down-lock hard stop as well as the over-centre toggle | MG-113 (4340 block) | +0.005 kg/side |
| Bushing pair spacing >= 0.12 m, PTFE-bronze liners (0.135 m in the 0.18 m tube), breakout test | MG-116 | 0.006 kg/side |
| Bond doubler at the x 1.74 pivot (58 N.m + 578 N) | MG-114 | +0.010 kg/side |
| Leg fairing mandatory (4.6 -> 1.9 N.m at 150 kt), X10 Pro through the 4:1 toggle, 8.4 V if the bus allows | MG-112, MG-105 note | unchanged |
| Clearances: >= 3 mm vertical each side, 3 mm fore-aft, 4 mm to spars, brake-stop before retract | sheet notes + assembly step | - |
| Tube 18 x 1.5 kept (16 x 1.5 fails at the 134 N.m bound, MS -0.11; 18 x 1.5 MS +0.16 at 134, +0.55 at 100 N.m) | MG-101 | 0.0415 kg |
| 360-degree external belt band 0.8 x 20 mm at x 1.74 | MG-115 | +0.045 kg per airframe |
Mechanism totals: 0.381 kg per side excl. band from the drawing sheets (parts table nominal 0.393; d2 0.360), pair 0.762 + band 0.045 = 0.807 kg (parametric parts only; wheels, fairings, doors and servos are included in the per-side lines; the gear thread's 1.66 kg gear+chute is the booked figure).

## Belt band answers
- Frontal area: ring 2 pi r t = 4.5 cm2 (r 89.5 mm, t 0.8) if bolted on proud; about 0 if flush.
- Flush in a joggle: yes in principle. The 0.4 mm shell is moulded with a 20 mm wide, 0.8 mm deep groove with 4 mm ramps (11 deg), the laminate follows the step; the band is bonded in the groove (DP460 0.2 mm) so its outer face is flush. Needs a moulded-in groove on the fuselage tool at x 1.74: the shell is deeper than its own thickness so the joggle is formed in the laminate, not cut. Band mass: 7075 0.025 kg, Ti-6Al-4V 0.040 kg (with adhesive 0.045 booked).
- Added to the OML set as BAND_X174 (not yet merged into the full assembly STEP; that is part of job b).

## Checks
Elevon servo: with the bulge blend ending at x 2.145 and the servo at x >= 2.17 (to 2.23) the x gap is 25 mm, so the y 0.14 m servo does not meet the bulge (bulge y 0.055-0.175). Verify in the full interference run (job b). Vertical stack at the wheel: wing 16.1 + bulge 11.5 - 2 x 0.4 skin - 0.6 door = 26.2 mm inside vs wheel 20 mm + 2 x 3 mm = 26.0 mm: passes by 0.2 mm, so keep the door and skin thicknesses as drawn (door sandwich 1.6 mm is mounted flush under the bulge skin line; tyre growth must be checked: reject tyres that grow more than the margin).
Toe criterion (<1 mm bending deflection): not closed here. The 18 x 1.5 tube alone gives a lateral tip stiffness of about 13.6 N/mm (3EI/L^3, 7075, L 0.348 m, no rod), so a 1 mm toe limit allows about 14 N lateral at the axle before the rod and bushings are credited. The load case for the 1 mm limit is not stated in the relay; the gear thread must give it.
Open: wheel well bulge not yet demonstrated by the structure sub-model (shape kept parametric: b_bulge, blends in geard3.P); servo torque 4.1 vs 4 N.m is a bench-test item; all sizes ASSUMED.
