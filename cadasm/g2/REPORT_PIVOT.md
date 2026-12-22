# Round 2 item 1: gear pivot vs engine casing (SSRC-1 Rev G.2 rc6, G2E)
Scripts: geard3_pivot.py (sweep), geard3_cas.py (solid interference vs casing + 4.1 mm blanket revolve), geard3_kin/parts/geard3 now take G3_XP, G3_YP, G3_SO, G3_RAKE, G3_DIR, G3_BCOVER.

## Finding
The part set and the CFD OML use different skins. Radius of the CAD skin (skin_G2_long.json with the fuller ABM-1 tail, ctx.r_oml) minus the CFD OML (study2 long, geard3 Rb): x 1.5 +5.7, 1.6 +6.9, 1.7 +7.2, 1.8 +4.9, 2.2 -10.9, 2.4 -22.6 mm. The pivot was placed on the CFD skin (r 89.5 mm at x 1.74), only 2.4 mm outside the blanket (87.1 mm), so every strut and bonded part overlapped the casing; flat boxes (saddle, doubler) on a curved skin made it worse. On the CAD skin the gap at x 1.74 is 9.5 mm.

## Sweep (x pivot 1.66-1.78, y 0.06-0.10, standoff 0-12 mm; kinematics + leg/strut clearance)
x 1.66 and 1.70 need a longer leg (leg 428 / 388 mm vs 348; axle height would change: drop 400 / 355 mm vs 304) because the wheel stows at x 2.085, so they are not drop-in. x 1.74 is the shortest pivot-to-wheel distance that keeps the 0.07 m rake. Casing clearance at x 1.74 y 0.082: standoff 0 gives 1.0 mm, 8 mm gives 8.8 mm, 12 mm 12.8 mm. Moving the pivot outboard to y 0.100 gives 8.2 mm clearance at zero standoff but sticks a pylon into the airstream and raises the hub fold to 22.2 deg. Full table: out/oml3d/gear_d3/pivot_sweep.json.

## Chosen: pivot x 1.74 m, standoff 8 mm (P = 1.7400, 0.0893, -0.0390 m)
- Axle extended x 1.670, y 0.235, z -0.3467 m (track 0.47 m); wheel stowed x 2.085, y 0.115 (error 0 mm).
- Leg 347.9 mm; drop 308 mm (+4 mm vs d3: slightly more ground clearance); hub fold 19.3 deg (was 21.2); skew-axis 113.1 deg; swept clearance to body 16.9 mm (was 11.3; need >= 3).
- Interference of all 17 MG parts (extended pose) with casing + blanket: 10.3 cm3 for d3 -> 0.00 cm3.
- Saddle MG-110 is a formed Ti hat with an 8 mm pedestal, curved shell on the CAD skin (+0.004 kg per side); doubler MG-114 and slot door MG-109 are curved shells on the skin. Retract-drive housing MG-105 now sits tangent on the skin outside it, a blister of about 14 mm over 40 x 36 mm inside the 17.7 mm leg cover; its inner face is 2.8 mm clear of the CAD skin. Strut MG-106 grazes the skin by 0.5 mm at its start (it passes through the slot).
- CFD OML: gear_d3b = d3 with the leg cover 17.7 mm deep (was 14.0); exposed frontal area unchanged (21.19 cm2 pair), wetted area up slightly. Cover mass +0.01 kg pair estimate (not yet rebooked). Hand to the drag-cut CFD.
- Mass: +0.008 kg pair (saddle hats) + about 0.01 kg cover. Gear+chute stays inside the owner planning mass 1.81 kg.

## For the owners
Gear thread: check the standoff pedestal and the housing blister (about 14 mm outside the skin, x 1.68-1.72). Structure thread: the 578 N point load now enters through an 8 mm pedestal on the Ti saddle with the 360 deg belt band at x 1.74 unchanged; bending of the hat needs a check. Open and NOT mine: the CFD OML and the CAD skin disagree by up to 22 mm aft; CFD should rerun on the CAD skin or the part-set skin should be re-derived from study2.
