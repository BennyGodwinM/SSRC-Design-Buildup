# Round 2 item 1: gear pivot vs engine casing (SSRC-1 Rev G.2 rc6, G2E)
Scripts: geard3_pivot.py (sweep), geard3_cas.py (solid interference vs casing + 4.1 mm blanket revolve), geard3_kin/parts/geard3 now take G3_XP, G3_YP, G3_SO, G3_RAKE, G3_DIR, G3_BCOVER.

## Finding
(Corrected 23:20Z: the first version claimed the CFD skin and the part-set skin differ by 7-22 mm. That was WRONG: I had read a stale geom/ssrc_master.json (Rev G.0). With the master regenerated for SSRC_REV=G2E the part-set skin is skin_G2_long.json = the study2 long skin used for CFD. There is no skin mismatch.)
The pivot sat on the skin (r 89.5 mm at x 1.74) with only 1.9 mm to the blanket outer radius (87.6 mm), so the strut, saddle, doubler and drive housing overlapped the casing + blanket by 10.6 cm3; flat boxes on the curved skin made it worse. NOTE the real G.2 tail issue is separate: the ABM-1 tail growth (+18 mm) is not in skin_G2_long.json.

## Sweep (x pivot 1.66-1.78, y 0.06-0.10, standoff 0-12 mm; kinematics + leg/strut clearance)
x 1.66 and 1.70 need a longer leg (leg 428 / 388 mm vs 348; axle height would change: drop 400 / 355 mm vs 304) because the wheel stows at x 2.085, so they are not drop-in. x 1.74 is the shortest pivot-to-wheel distance that keeps the 0.07 m rake. Casing clearance at x 1.74 y 0.082: standoff 0 gives 1.0 mm, 8 mm gives 8.8 mm, 12 mm 12.8 mm. Moving the pivot outboard to y 0.100 gives 8.2 mm clearance at zero standoff but sticks a pylon into the airstream and raises the hub fold to 22.2 deg. Full table: out/oml3d/gear_d3/pivot_sweep.json.

## Chosen: pivot x 1.74 m, standoff 8 mm (P = 1.7400, 0.0893, -0.0390 m)
- Axle extended x 1.670, y 0.235, z -0.3467 m (track 0.47 m); wheel stowed x 2.085, y 0.115 (error 0 mm).
- Leg 347.9 mm; drop 308 mm (+4 mm vs d3: slightly more ground clearance); hub fold 19.3 deg (was 21.2); skew-axis 113.1 deg; swept clearance to body 16.9 mm (was 11.3; need >= 3).
- Interference of all 17 MG parts (extended pose) with casing + blanket: 10.6 cm3 for d3 -> 0.00 cm3.
- Saddle MG-110 is a formed Ti hat with an 8 mm pedestal, curved shell on the CAD skin (+0.004 kg per side); doubler MG-114 and slot door MG-109 are curved shells on the skin. Retract-drive housing MG-105 now sits tangent on the skin outside it, a blister of about 14 mm over 40 x 36 mm inside the 17.7 mm leg cover; its inner face is 2.8 mm clear of the CAD skin. Strut MG-106 grazes the skin by 0.5 mm at its start (it passes through the slot).
- CFD OML: gear_d3b = d3 with the leg cover 17.7 mm deep (same skin) (was 14.0); exposed frontal area unchanged (21.19 cm2 pair), wetted area up slightly. Cover mass +0.01 kg pair estimate (not yet rebooked). Hand to the drag-cut CFD.
- Mass: +0.008 kg pair (saddle hats) + about 0.01 kg cover. Gear+chute stays inside the owner planning mass 1.81 kg.

## For the owners
Gear thread: check the standoff pedestal and the housing blister (about 14 mm outside the skin, x 1.68-1.72). Structure thread: the 578 N point load now enters through an 8 mm pedestal on the Ti saddle with the 360 deg belt band at x 1.74 unchanged; bending of the hat needs a check. Retract: no CFD/CAD skin disagreement exists (see Finding). Saddle MG-110 and doubler MG-114 footprints are now 100 x 80 mm per the structure well FE report.
