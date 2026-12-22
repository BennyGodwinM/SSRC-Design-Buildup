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
