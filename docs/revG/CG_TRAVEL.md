# G.2 CG travel without ballast (13:30Z) — interim, NOT rebooked
CG from the rc4 mass table (G2C, 23.96 kg incl. contingency, tank 4.95 kg at centroid x 0.935 m); landing = 0.45 kg left (0.30 reserve + 0.15 unusable). Six-DOF trim window (their numbers): CG 1.50-1.60 m, neutral point about 1.54 m (low-speed CFD, medium mesh, free air, interim). The chain stability model gives a neutral point about 0.29 m further aft (1.83 m at M0.3), so it cannot be used for the absolute window; its derivative with wing position is usable (wing +0.06 m gives NP +0.056 m).

## Finding: the reheat module is booked at x = 2.60 m (beyond the 2.57 m tail)
Row P08 (revf.py, Rev F placeholder, ASSUMED) has the 2.96 kg module at x 2.60 m. The module is 0.72 m long behind the engine (tail gap 0.72 m), so spans about x 1.85-2.57 and its centroid is about 2.2-2.3 m (nozzle and flame holder aft). Using 2.25 m moves the CG 0.043 m forward at full and 0.053 m forward at landing. This one correction is most of the gap, and it is a booking error in my own table, not a design change.

| Option (cumulative where marked +) | Full CG | Landing CG | Travel |
|---|---|---|---|
| As booked (module at 2.60) | 1.496 | 1.626 | 0.130 |
| Module at its real centroid 2.25 | 1.453 | 1.573 | 0.120 |
| + reserve fuel in the nose cell (x 0.30) | 1.453 | 1.558 | 0.105 |
| + tank centroid aft to 1.05 | 1.477 | 1.573 | 0.096 |
| + 0.75 kg ballast at x 0.3 (the six-DOF fix) | 1.418 | 1.526 | 0.108 |
| + engine and module forward 0.07 m | 1.429 | 1.543 | 0.114 |
| + 0.7 kg avionics from x 0.45 to 0.15 | 1.444 | 1.562 | 0.118 |
| No module move: reserve nose + tank 1.05 + avionics | 1.511 | 1.601 | 0.089 |
| No module move: 0.75 kg ballast | 1.460 | 1.577 | 0.117 |

## Reading
- Fuel sequencing and tank shape reduce travel (not position): emptying the aft cells first and keeping the reserve in the nose cell gives -0.015 m at landing, free in mass. Moving the tank centroid aft from 0.935 to 1.05 m (a fuller aft annulus, x 0.9-1.28 m has only about a third of the volume, so 1.0-1.05 is the practical limit) reduces travel by 0.01 m and raises the full CG 0.024 m.
- Travel cannot be cut below about 0.09 m without moving mass; the window is 0.10 m, so the CG must be placed accurately; the lever that places it is the fuel centroid (full CG) and the module/engine/avionics position (empty CG).
- With the module at its real position the landing CG is 1.56-1.57 m, inside the window with the sequencing change, but the full CG falls to 1.45-1.48, below the 1.50 lower limit (canard saturated at takeoff rotation). Then aft ballast-free options are: tank centroid aft (+0.024 m), wing position, or accept the module at 2.4 m. Net: the window can be met with no ballast if the module is 2.25-2.40 m, the reserve is in the nose and the tank centroid is 1.0-1.05 m; ballast is not needed.
- Wing aft by 0.06 m moves NP about +0.056 m (chain derivative), equivalent to moving the whole window aft; it costs nose-gear load margin (axle limit +0.03 to +0.085 m), puts the rear spar frame deeper in the hot bay, and changes the fin arm. Keep as second lever.
- Costs: module position change 0 kg; nose-cell reserve plumbing (a separate 0.10 L sump with a pickup) about +0.02 kg; tank reshaping 0 to +0.03 kg; avionics move needs harness length (+0.02 kg) and nose space (nose gear at 0.30 m); engine forward 0.07 m is +14 N tail drag (rejected earlier).

## Check needed
Module mass distribution (liner, flame holder, nozzle, controller, pump) from the afterburner thread; real x of each; the engine x (1.642 is the casing centre at the master station); the six-DOF CG window re-derived with the corrected CG and the fine-mesh neutral point. I have not rebooked P08's x.

## 13:40Z: reply to the six-DOF target (full 1.49-1.50, landing 1.54-1.55, travel <= 0.06 m, floor 1.48 m)
Fixed mass cannot change travel. Travel = F_burn x (x_landing - x_fuel_centroid) / M_full, so only the fuel centroid and the burn change it; moving batteries, avionics or the chute aft or forward slides both ends together. For 0.06 m travel with landing CG 1.55 m the fuel centroid must be at 1.23 m (F_burn 4.5 kg, M 24 kg): the tank annulus ends at x 1.21-1.28 m (the engine casing starts at about 1.4 m), so the centroid is at most about 1.0-1.05 m and the floor is travel 0.08 m with the reserve in the nose cell. Wing aft moves NP and the whole window together (window width unchanged), so it does not close a width problem; it only slides it.
Layout that gets close (module at 2.25 m, tank centroid 1.05 m, reserve 0.45 kg in the nose cell, 0.7 kg avionics 0.45 -> 0.15 m): full CG 1.466 m, landing 1.547 m, travel 0.081 m. Landing meets the 1.55 m target; full tank is 0.014 m below the 1.48 m floor.
Closing the last 0.015-0.03 m: the canard. From the six-DOF trim figures (+14.8 deg at 1.45, +10.0 at 1.48, -2.8 at 1.56) the canard needs 1.6 deg per cm of CG. A canard 1.3x area (0.090 m2) brings the floor to 1.46 m and 1.64x (0.112 m2) to 1.44 m (deflection scales with 1/area, saturation 10 deg kept); cost +0.08 / +0.15 kg (3.5 kg/m2), canard pressure drag +2 / +5 N (8 N at 0.068 m2), the bigger canard also moves the NP forward by an unknown amount (landing limit tighter), a larger servo load, and ground-effect and fine-mesh numbers can change it. A longer travel does not help (CFD: the canard saturates near 10 deg). Draw the layout from: tank centroid 1.0-1.05 m (needs the aft annulus filled first, 0.00-0.03 kg), nose reserve sump +0.02 kg, avionics forward +0.02 kg harness, canard 0.090-0.112 m2 (+0.08-0.15 kg). Total mass +0.12 to +0.22 kg, drag +2 to +5 N, versus 0.75 kg ballast (+0.75 kg).

## 13:50Z: module rebooked at x 2.16 m (G18, rc5 prep); layout proposal
Component data (customengine/abm/CG_ITEMS.md): module net 2.956 kg at 2.16 m. G18 sets P08 x = 2.16 (mass 2.96 as booked). Bill CG now full 1.441 m, landing (0.45 kg left) 1.558 m, travel 0.117 m.
| Layout | Full CG | Landing CG | Travel |
|---|---|---|---|
| Booked (G18) | 1.441 | 1.558 | 0.117 |
| + reserve in nose sump + tank centroid 1.05 m | 1.464 | 1.543 | 0.078 |
| + avionics 0.7 kg forward 0.45 -> 0.15 m | 1.456 | 1.532 | 0.076 |
| (reserve + tank 1.05) + 0.5 kg battery pack moved aft 0.45 -> 0.90 m | about 1.473 | about 1.554 | 0.078 |
| Target (six-DOF) | 1.49-1.50 | 1.54-1.55 | <= 0.06 |
Proposal: nose reserve sump, aft-first tank (centroid 1.0-1.05 m), battery pack (0.5 kg) behind the nose gear bay at x 0.9 m instead of 0.45 m, avionics where they are: full 1.47, landing 1.55, travel 0.078. The 0.06 m target is not reachable (the fuel centroid would have to be 1.23 m). Remaining gap to the 1.48 m floor is 0.01 m: canard 0.079 m2 (x1.16, +0.04 kg, +1 N) by the 1.6 deg per cm slope. Mass cost of the layout: sump +0.02, harness +0.02, canard +0.04 = +0.08 kg, which is NOT booked. Needs: battery position vs nose-gear stowage and the CG-in-nose-gear-load check; fuel tank aft-first plumbing; NP shift with the larger canard.

## 15:40Z REWORK on the revised target (six-DOF 15:15Z): full >= 1.48 (1.49-1.50 wanted), landing 1.55-1.58 (aim 1.57-1.58), canard 0.068 m2 unchanged
The aft end is stability-limited, the canard is linear and unsaturated nose-down. Window 0.08-0.10 m vs travel floor 0.078 m: slide the whole range aft. From the booked 1.441 / 1.558 m (G18), a fixed-mass moment of about +0.6 kg.m is needed after the nose sump and the tank centroid at 1.05 m (which give 1.464 / 1.543 m).
| Option | Full | Landing | Travel | Mass cost | Notes |
|---|---|---|---|---|---|
| A0 nose sump + aft-first tank (centroid 1.05) | 1.464 | 1.543 | 0.078 | +0.02 | |
| A1 + battery packs and ECU pack (0.70 kg) 0.45 -> 1.15 m | 1.485 | 1.568 | 0.083 | +0.04 | harness, insulation |
| A2 + small avionics (Y96, Y97, DC-DC, PDB, RX, FTB, 0.14 kg) to 1.15 m | 1.487 | 1.571 | 0.084 | +0.04 | |
| B engine, module, firewall, chute aft 0.07 m (fuselage 2.64 m), with A0 | 1.487 | 1.570 | 0.084 | +0.04 to +0.07 | |
| B' B + tank annulus extended aft by 0.07 m (centroid 1.085) | 1.494 | 1.570 | 0.076 | +0.05 to +0.08 | |
| B 0.13 m (fuselage 2.70 m, the carried shaping option) with A0 | 1.507 | 1.595 | 0.088 | +0.07 to +0.10 | landing too far aft |
Recommendation: B' (or B). Moving the engine and module aft 0.07 m is a tail lengthening of 0.07 m (fuselage 2.64 m), the same measure as the carried 2.70 m shaping option at 54% of its length; it needs no battery relocation, keeps the avionics in the pod, and costs +0.05 to +0.08 kg (skin and frames +0.05, duct liner +0.01, sump 0.02) with drag about neutral (friction +4-5 N at 8 km (65 N/m), against the shaping credit of -5 to -7 N scaled from the 2.7 m plug's -10 to -14 N Euler number; not booked). It gives full 1.49, landing 1.57, travel 0.076-0.084. Fallback A2: packs and small avionics aft to x 1.15 m behind the tank bulkhead (+0.04 kg harness and insulation), but it takes 0.3-0.6 L of annulus volume (tank margin is 0.43 L at 6.87 L CAD vs 6.44 L needed) and puts Li packs 0.25 m from the engine face (casing hot): needs a thermal check.
Moves that do NOT help: wing station (wing + root frames + gear ring about 1.9 kg: +0.005 m CG per 0.06 m), chute (already at 2.42 m), batteries forward (the earlier proposal, reversed now).
Check items: nose-gear load fraction with mains axle at 1.67 m: 13% at full and 7% at landing CG 1.57 (was 8% at 1.558); with 7% the steering margin is thin, verify with gear thread; module/engine move against the CAD rear spar frame x 2.09 m and the chute hardpoint x 1.85 m; six-DOF takeoff runs at 1.49 m and the landing runs at 1.57-1.58 m. Not booked.

## 15:50Z: gear thread on B' (CG 1.494 / 1.570 m)
Mains axle stays at x 1.67 m (nose load 14.4% full, 8.2% landing, as already accepted; tipback 18.1 deg); leg height 0.33 -> 0.35 m for tail scrape with the 2.64 m body (+0.01 kg, add to B' cost: +0.06 to +0.09 kg); fairing and fold unchanged; steering by differential brake first, nose wheel second. OPEN RISK: takeoff rotation with the weak canard and a 0.176 m arm from CG to mains may need far more than 117 kt (rough scaling about 175 kt, unsimulated); six-DOF runs rotation at CG 1.49 m first. B' is the planned layout for rc5, NOT booked until that result is in; fixes if rotation fails: elevon assist, ground incidence, axle position, canard (the 0.079 m2 option returns).

## 16:00Z: rc5 planned layout = B' + nose leg +60 mm (not booked)
Six-DOF takeoff at CG 1.49 m with the canard limited by stall (about 16 deg local incidence, ASSUMED, low-speed CFD to verify): liftoff 128/132/133 kt (P50/P90/P99) as is; nose leg +60 mm 118/121/123 kt; +30 mm 122/125/127; axle 1.652 m 124/126/129; canard x1.16 124/125/127. Gear thread: nose leg +60 mm with mains height 0.35 m: gear plus chute 1.96 kg (+0.02 on 1.94, includes the +0.01 for leg height), nose pocket aft edge 0.725 -> 0.765 m (0.04 L tank volume), bay drag +0.3 N, nose load 13.3% full / 7.1% landing, tail strike margins unchanged (16.7 / 16.3 deg), nose wheel bearing spin test to 32,000 rpm; up to +100 mm possible (0.07 L). B' total mass cost: body +0.05 to +0.08, sump 0.02, gear +0.02 = +0.09 to +0.12 kg, drag about neutral.

## 17:40Z rc6: static margin against the fine-mesh neutral point (PR #95, G.0 geometry, NOT corrected to G.2)
Fine-mesh low-speed NP x 1.49-1.57 m (0 to +0.05 m aft of the medium mesh 1.54; drifts aft with alpha and further aft in ground effect). rc5 CG (B' layout, bill): full 1.507 m, landing 1.582 m.
| Condition | CG | Margin NP-CG at NP 1.49 / 1.54 / 1.57 |
|---|---|---|
| Takeoff/rotation (full) | 1.507 | -0.017 / +0.033 / +0.063 m |
| Dash (about 40% fuel burned, estimate CG 1.53-1.55) | ~1.54 | -0.05 / 0.00 / +0.03 m |
| Landing (0.45 kg left) | 1.582 | -0.092 / -0.042 / -0.012 m |
Reading: landing CG is aft of the neutral point for every fine-mesh value, including the most aft one; takeoff is neutral to slightly stable; dash is about neutral. A 0.03 m margin is inside the mesh uncertainty (0.05 m medium-to-fine drift alone). G.2 has the 0.20 m2 wing and the 2.64 m body; the G.0 NP is not rebuilt for G.2 (chain NP is 0.29 m aft of CFD, derivative only: wing +0.06 m gives NP +0.056 m), so the margins are G.0 numbers with unknown G.2 offset. Dash CG is an estimate from the fuel burn curve, not recomputed.
Conclusion: the 1.55-1.58 m landing CG target does NOT give a positive static margin. The airframe flies relaxed-stability at landing and near-neutral at dash, so the SAS (pitch rate + alpha feedback, canard authority within +/-10-15 deg) is flight-critical, not a convenience. Fixes in order: (1) keep reserve 0.45 kg in the nose sump and burn aft-first (-0.015 m at landing, free); (2) accept a landing CG of about 1.55 m (window floor), which still sits 0.06 to 0.02 m aft of NP 1.49-1.54; (3) wing aft 0.06 m moves NP +0.056 m but also moves the CG +0.005 m, the only lever that buys margin, at nose-gear load cost; (4) bigger canard (0.115 m2) moves NP forward to 1.41 m, i.e. wrong way. Not booked; needs six-DOF landing with SAS gains and a G.2 CFD NP.

## 18:15Z six-DOF landing vs CG (realistic servo, 3-sample delay, noise, ground-effect tables; 24 runs each)
Inside limits 15 / 14 / 14 of 24 at landing CG 1.52 / 1.55 / 1.58 m: no pass-rate cliff in this range. By turbulence at every CG: none 6/7, light 6/6, moderate 2-3/11 (hard landings, sink 5-9 m/s, nose-flat). Touchdown about 120 kt P50, 131-136 kt P99. Landing CG is therefore chosen on trim and stability grounds once the G.2 NP is settled. OPEN RISK carried in rc6: moderate turbulence is not landable with the present flare law (fallback: calm-day limit; six-DOF diagnosing a landing concept). Six-DOF reheat flow 22.9 g/s at 8 km is 6-18% above the afterburner thread's 19.4 g/s (about -0.05 kg mission fuel); tank figures unchanged. Loop margins with a degraded sensor not done.

## 18:25Z rc6: own G.2 neutral-point estimate and recovery options (hand model, NOT CFD, NOT booked)
Method: NP = sum(CLa_i S_i x_i) / sum(CLa_i S_i) with the slender-body (Munk) body term: lift 2 alpha S_base at the base, moment 2 alpha (L S_base - V). Wing CLa 2.0/rad x 0.20 m2 at AC 1.675 + 0.35..0.43 = 2.03-2.10 m; canard 2.2 x 0.068 at 0.554 + 0.10; body volume 0.0551 m3 (G.2 core OML), fairings+spine+pocket 0.0072 m3 (closed-end bodies, moment -2 V alpha). No wing downwash on the canard, no carry-over.
| Case | NP (m) |
|---|---|
| G.0-size body (V about 0.035 m3) | 1.55 |
| G.2 core OML | 1.48-1.53 |
| G.2 + fairings/spine/pocket | 1.46-1.51 |
Reading: the Munk term reproduces the G.0 1.50-1.55 and a forward shift of 0.07-0.10 m for the larger body (coordinator's 0.08 m check agrees) but gives G.2 about 1.46-1.51 m, i.e. 0.1-0.2 m aft of the CFD 1.29-1.38. The model has no wing-body carry-over or wing downwash on the canard, so treat it as a +/-0.1 m cross-check only. Stability basis stays OPEN until the core-only run.
Options to recover dNP = L_i (x_i - NP)/(sum L = 0.57 m2/rad), ranked (mass, dash drag at M1.05 8 km, rotation):
1. Aft horizontal area / strakes at x about 2.4 m: +0.04 m2 gives about +0.10 m NP; mass +0.14 kg (3.5 kg/m2), drag about +8-10 N (friction + thickness wave; tracker credit for T7 is -16 N), rotation: negative; trim lift forces a bigger canard deflection, so needs the six-DOF check. Cheapest per metre of NP.
2. Free-floating (or locked at speed) canard: removes its destabilising moment at low speed: canard CL slope drops, NP aft by about +0.1 m or more; mass +0.05-0.1 kg (mechanism, servo already there), drag 0, rotation: loses the pitch control that makes liftoff 116 kt; needs gate on floating dynamics.
3. Canard 0.068 -> 0.045 m2: NP about +0.08 m, mass -0.05 kg, drag -3 N, but six-DOF showed 2.7x less authority; liftoff rises to about 139 kt (F.3). Reject for rotation.
4. Wing aft 0.06 m: hand model +0.04 m, CFD so far +0.014 m; also +0.005 m CG and nose-gear load cost; mass about 0; weak.
5. Larger wing: wing 0.20 -> 0.25 m2 at same station adds about +0.03 m and +0.4-0.6 kg: bad.
6. Forward CG (tank/avionics): travel is fixed at about 0.08 m and the window floor is 1.48 m (canard saturation), so only about 0.02 m available; mass about +0.02-0.04 kg.
7. Relaxed stability with SAS: free in mass; margin would be -0.1 to -0.3 m (-20 to -60% of cbar 0.4835) against -0.0 to -0.09 m flown so far (six-DOF 14-15/24 landings). Time-to-double and servo rate/delay (3-sample) limits not computed; six-DOF must run the NP shift.
Conclusion: 1 then 2 are the only levers that move NP 0.1 m without breaking the mass closure (+0.14 to +0.2 kg, +8-10 N); everything else is too small or costs rotation. Per 0.1 kg mean growth about 4-5 joint points; 10 N drag is about 4 points at the dash, so option 1 costs about 5-8 joint points for 0.1 m of margin.

## 19:15Z rc6: what each G.2 blister is for and what removing or reshaping it takes (sources: cadasm/g2/REPORT_G2_PACKAGING.md, gear_f/gear_fairings_G0.json; aft-surface option 1 ON HOLD)
Low-speed CFD (19:07Z): the core (body, wing, canard, fins) has NP 1.57 / 1.54 m (my hand estimate 1.48-1.53 was right for the core); the blisters take it to 1.29-1.38 m with CL nearly unchanged (a moment with no lift: a couple). A slender-body check of the blister volumes (0.0072 m3, closed-end lofts) gives dCm/dalpha about 0.12 per rad, about 7x smaller than the CFD's +0.13 at alpha 8, so the mechanism is local flow (lift on the forward lofts balanced aft, or separation), not volume; shape matters. Isolation runs (fairings vs spine+pocket) are due.
| Blister | Why it exists | Volume / location | What removal or reshaping takes | Cost |
|---|---|---|---|---|
| Main-gear fairings (x 1.159-1.910, y 92-188, z -66..+14 mm; 0.75 m long, 5:1 ramps, 95 mm wide, 40 mm deep, 3.3 L each) | Stow the 75-90 mm main wheel flat (axis vertical); there is no body volume at x 1.4-1.7 (engine casing + 8 mm wall, duct, tank annulus ends 1.35 m) and the wing is 14 mm deep at y 0.14 (7.6 mm at the fin), so a 25 mm wheel cannot go in the wing | Wheel stows at x 1.40, y 0.14, z -0.045; deployed 1.67 / 0.24 / -0.289; wing LE at y 0.14 is x 1.96, so the aft ramp ends 1.91 | Options: (a) shorter ramps (needs CFD: G.0 1.3:1 blunt ramps gave +1,700 N); (b) fairings further aft: wheel and pivot move to x 1.67+, but the plateau still runs x 1.36-1.71 and the wing LE is at 1.96 (only 0.05 m room); (c) smaller wheel (50 mm x 20 mm, spin 28,300 rpm tyre test) shortens the plateau 0.1 m; (d) lower into the body by thinning the engine-bay skin to casing + 8 mm (already done); (e) fold the legs inboard into a single ventral keel (cannot: engine casing). Reshape, not delete: sweep/align the lofts with the local flow, fillet into the wing LE root | CFD runs; gear and fairing mass change about 0 to +0.02 kg; tyre qualification for (c) |
| Dorsal spine (x 202-1137 mm, 44 mm wide, 195 cm3) | Houses the Li cells (0.39 L, 36 cm3 protrude) and the canard servos (6 cm3 protrude) | Cells moved dorsal because the boards took the lateral sectors | NEARLY FREE to remove: 42 cm3 must go inside the skin; the tank has 0.43 L margin (6.87 vs 6.44 L) so cells/servos can be buried by giving up 0.04 L of fuel volume (about 0.03 kg) or a 0.1 mm skin growth over 1 m; recut the cell line (6+4 cells) around the boards | about 0 kg, tank margin -0.04 L; re-run the interference check |
| Nose-gear pocket (x 377-798 mm, 14.6 mm ventral, 447 cm3, 0.27 L tank loss) | Stows the 50 x 25 mm nose wheel; the leg folds aft into the avionics pod | pod depth now 24 mm, 35 mm needed | Reshape with a 5:1 fore ramp or lengthen the pocket; move the nose leg 0.1-0.2 m aft (body radius 0.07 -> 0.08 m, nose load fraction 8-19% window must be re-checked); smaller wheel 40 mm | +0.00-0.02 kg; gear thread to re-check kinematics |
Order of attack: (1) bury the spine (about free); (2) wait for the isolation run, then reshape the part that carries the couple; (3) only then, if NP is still short, the aft area (+0.14 kg, +8-10 N) or the floating canard. Removing blisters also cuts dash drag (CFD gear fairings are the largest external after the up fins).

## 19:38Z isolation result (low-speed CFD, three meshes)
The two main-gear fairings alone cause the whole forward NP shift (core + fairings: CL/Cm 0.253/0.378 at alpha 8, 0.440/0.632 at alpha 12, same as the full model); spine and nose pocket have no NP effect, so burying the spine is a drag item only (supersedes step 1 of the order of attack above). The fairings add a near-pure couple. CAD thread asked for 3-4 alternative main-gear stowage shapes (low-profile blend with the 50 x 20 mm wheel, under-and-behind the wing LE, belly stowage); low-speed CFD runs the NP on each. rc6 status: DO NOT FREEZE until a fairing shape with acceptable NP exists. Main-gear fairing = top open design item; aft surface (+0.14 kg, +8-10 N) stays the fallback. Recovery needed so far: 0.15-0.25 m of NP versus the core (1.54-1.57 m).

## 21:10Z rc6: main-gear stowage variant d planned (NP data: low-speed CFD addendum 2; CAD: oml3d/GEAR_VARIANTS.md, PR #96)
NP (medium mesh): d wing-root lower bulge 1.556 m, b under/behind wing 1.551, c belly 1.541, a low-profile side 1.463, core 1.544, present fairings 1.38. Mechanism: side lofts lift ahead of the wing and cost inboard wing lift behind them. d: 50 x 20 mm wheel, y 0.115 m, axle x 2.00 m, 5.3 cm2 frontal each, track 0.40 m, 23 mm local wing root + spar notch, skin 0.028 kg; nose load 34% (axle 0.5-0.6 m behind CG).
CG with d (hand rebook, NOT run in the chain): main group (legs, shocks, wheels, brakes, actuators, bay 0.136, ring 0.228) about 1.23 kg moves 1.67 -> 2.00 m: full +0.017 m, landing +0.021 m: from rc5 1.507/1.582 to 1.524/1.603 m. Dropping B' (engine/module/tail +0.07 m, which moved the window aft by 0.030/0.027 m) gives about 1.494/1.576 m, travel 0.082 m, tail 2.50 m (-0.05 to -0.08 kg, tail drag +10 N placeholder returns; not booked).
Static margin vs NP 1.556 (range 1.49-1.57):
| Layout | Takeoff (full) | Dash (~40% burned) | Landing |
|---|---|---|---|
| d with B' (1.524 / ~1.55 / 1.603) | +0.03 (-0.03..+0.05) | +0.01 (-0.06..+0.02) | -0.05 (-0.11..-0.03) |
| d without B' (1.494 / ~1.52 / 1.576) | +0.06 (0.00..+0.08) | +0.04 (-0.03..+0.05) | -0.02 (-0.09..0.00) |
Landing CG target now: 1.55-1.58 m, take the no-B' layout (1.576): neutral to slightly unstable (-0.09..0.00) at landing, which the six-DOF landing results at 1.52-1.58 m already flew (14-15 of 24, no cliff). The aft surface is NOT needed for the NP if d holds; it stays the fallback if CFD on d with the wing-root bulge and the real 50x20 wheel shows a lower NP. B' was only introduced to slide the window aft against NP 1.54-1.57; with d it overshoots at landing.
OPEN RISKS of d (new): (1) rotation: moment to lift the nose is W x arm = 24.9 kg x 9.81 x 0.50 m = 122 N m (was 42 N m at arm 0.176 m, 2.9x); canard (arm about 1.35 m) needs about 90 N: at CL 0.5-0.8 (saturates past 10 deg) that is 106-134 kt for 0.068 m2, against liftoff 116-119 kt; six-DOF must run rotation with the axle at 2.00 m (elevons and canard together). (2) nose load 34% vs the 8-19% window (nose leg, steering, dynamic touchdown loads at 140 kt). (3) track 0.40 m (-17%), tip-over and crosswind. (4) 23 mm wing root + spar notch, wheel 50 x 20 mm rated for 156 kt (28,300 rpm). Mass: skin 0.028 kg vs current 0.136 kg fairings/doors, smaller wheels: possible -0.1 to -0.2 kg, offset by wing root and spar notch; not booked. Dash drag of d and c from the drag-cut thread pending.

## 21:15Z CORRECTION to the d rebook above (coordinator): 2.00 m is the STOWED wheel station; the extended axle stays at the pivot, about 1.67-1.70 m (main leg 0.35 m, pivot in the wing root, folds aft). d stays UNBOOKED until the gear thread confirms the extended axle, retraction path and pivot, and structure confirms the hard point and spar notch. The axle-at-2.00 rotation case is NOT sent to six-DOF unless the gear thread says an aft-folding leg cannot be done; risks 1 and 2 (rotation 2.9x, nose load 34%) are withdrawn conditionally on that confirmation (they stand if the extended axle ends at 2.0 m).
Rebook both ways (hand, NOT a chain run):
- Gear DOWN (takeoff, landing): wheels, brakes, legs, actuators stay at about 1.67-1.70 m, so the CG equals rc5's: with B' 1.507 / 1.582 m, without B' about 1.477 / 1.555 m (B' removal -0.030 / -0.027 m). Only the fairing skin mass changes (not booked).
- Gear UP (dash, climb): wheels, brakes, legs and shocks (about 0.60 kg of the 1.23 kg group; actuators 0.23 and ring 0.23 stay) move to about 2.0 m: CG +0.008 m (0.60 x 0.33 / 23.85). Dash CG about 1.548 m with B', about 1.526 m without B' (dash estimate 1.54 / 1.518 at 40% burned).
Static margin vs NP 1.556 m (1.49-1.57):
| Layout | Takeoff (gear down) | Dash (gear up) | Landing (gear down) |
|---|---|---|---|
| d with B' | +0.05 (-0.02..+0.06) | +0.01 (-0.06..+0.02) | -0.03 (-0.09..-0.01) |
| d without B' | +0.08 (0.01..+0.09) | +0.03 (-0.04..+0.04) | 0.00 (-0.07..+0.02) |
Without B' the landing CG is 1.555 m (inside the 1.55-1.58 target) and neutral, the full CG 1.477 m is 0.003 m under the 1.48 m floor (canard saturation at rotation); keep B' or move 0.5 kg fuel/avionics aft 0.05 m to hold the floor: decide after the six-DOF landing and rotation runs at 1.48-1.50 m. Aft surface not needed if d holds.
