# Rev G.2 rc8: main gear down-lock choice (thread "Design main gear down-lock", 2027-01-01)
US customary first, SI in parentheses. Stacked on PR 152 (folding brace, `REPORT_RC8_BRACE.md`). The d3h6 outer shape, body OML and CFD inputs are untouched. ASSUMED = no source. Code: `cadasm/g2/rc8/lock/` (`ball_range.py`, `loads.py`, `reactions.py`, `brace2.py`, `brace_verify2.py`); data `ball_range.json`, `loads.json`, `reactions.json`, `brace_verify_rodend_heads.log`.

## 1. Answer
**Keep the PR 152 folding brace as the down-lock. It does not need custom large-range ball joints and it needs no fairing change.** PR 152 called it blocking because the link direction swings 128 to 133 degrees at each end, which no ball joint takes. But the swing is almost planar. Measured on the PR 152 design (21 poses, f 0 to 1):

| Joint | Link swing | One hinge axis (unit vector) | Out-of-plane left for the rod end | Rod end allows |
|---|---|---|---|---|
| Anchor A (body frame) | 128.4 deg | (-0.052, 0.869, 0.492) | **3.0 deg** | 14 deg (RBC SM4) |
| Collar N (leg frame) | 133.0 deg | (0.476, 0.877, 0.064) | **2.4 deg** | 14 deg |
| Elbow E (link 1 frame) | fold 177.8 to 24.1 deg | (0.167, -0.850, 0.499) | **10.2 deg** | 14 deg |

So each end is an ordinary clevis hinge (pin along the listed axis) carrying a COTS spherical rod end that soaks up the last few degrees. A bare ball would need a 64 to 67 degree half-cone (`ball_range.json`). Published rod ends: RBC Schaublin SM3 15 deg, 4.2 kN static radial, 5 g, head 12 mm; **SM4 14 deg, 5.3 kN (1,190 lbf), 9 g, head 14 mm**, M4 x 0.7; SM5 13 deg, 6.5 kN, 12 g ([SM3](https://productinfo.rbcbearings.com/item/all-categories-schaublin-rod-ends/-bearing-series-sm-smg-male-4-piece-metal-to-metal/sm3), [SM4](https://productinfo.rbcbearings.com/item/all-categories-schaublin-rod-ends/-bearing-series-sm-smg-male-4-piece-metal-to-metal/sm4), [SM5](https://productinfo.rbcbearings.com/item/all-categories-schaublin-rod-ends/-bearing-series-sm-smg-male-4-piece-metal-to-metal/sm5)); Aurora MM-4 16 deg, 2,158 lbf ([Timken](https://cad.timken.com/en-us/printitem/al-industrial-rod-ends-spherical-bearings-rod-ends/-mb-series-male-rod-ends-general-purpose-precision/mm-4)). **The elbow uses 73 % of the SM4 range**: that is the weak point (see sec 6).

**Three things PR 152 missed, all from this thread's check:**
1. **The lock load is larger than 64.5 N m.** PR 152 used the side-load vector only. About the skew axis the PR 149 cases give (`loads.json`, + = toward stow): V+drag (289, 0, 578) N **97.3 N m (861 in-lbf)**; V+side out 64.5; spin-up drag (-289, 0, 578) **-68.0** (over-extension); V+side in -35.2; V+side+drag (bracket, not a listed case) 147.2. The lock must hold **both directions**. Design value 97.3 N m.
2. **The pivot pin sees more than the 696 N used for the lugs.** With the brace reacting the axis moment, leg equilibrium gives pin reactions of 842 to 1,799 N (`reactions.json`).
3. **The anchor pad pulls out of the skin in the over-extension case** (sec 4).

## 2. Concepts compared
| # | Concept | Result | Verdict |
|---|---|---|---|
| A | Spatial brace, bare ball joints | Needs 64 to 67 deg half-cone; best COTS 13 to 16 deg | Out |
| **A2** | **PR 152 brace, clevis hinge + COTS rod end at each of three joints** | 3.0 / 2.4 / 10.2 deg out-of-plane against 14 deg; no fairing change; brace force 1.46 kN (329 lbf) | **Chosen** |
| B | Planar brace, plain pins (PR 152 search) | 3 to 8 mm short, needs 5 to 8 mm more fairing (CFD, your call) | Not needed now |
| C | Sector or pin lock at the pivot | Arm limited to the hub radius: the tube top is 15 mm over the skin, the axis 7 mm over it, so a dog sits within about 8 mm (0.31 in) of the axis. 112 N m (fitting factor 1.15) / 0.008 m = **14 kN (3,150 lbf), 8 times the brace load**, and it puts the whole axis moment into the 50 x 50 mm pedestal and the saddle as a 112 N m torque (they are sized for 578 N and the lug couples, PR 124 / 149). A hook on the tube at s 40 mm needs about 6 to 8 mm beside the tube; the cover is 17.7 mm over a 16 mm tube | Out (needs a fairing change and a new structure) |
| D | Self-locking worm drive at the pivot | Same 14 kN tooth load at an 8 mm radius; a worm wheel cannot be that small. COTS electric retract (JP ER-200) is 0.234 kg per leg against 0.045 for MG-105 and is a linear in-plane actuator, not a skew-axis one (gear thread PR 81, `gear_f/`) | Out |

## 3. Brace loads and margins (ultimate, fitting factor 1.15, from `reactions.py`)
Brace arm about the skew axis 2.62 in (66.5 mm); link 1 171.8 mm, link 2 75.5 mm, tube 8 x 1 7075-T6, E = 71.7 GPa (ASSUMED handbook value).
| Case | Brace force | Sense | Pin reaction | Anchor: normal / tangent |
|---|---|---|---|---|
| V+drag | 1,463 N (329 lbf) | compression | 919 N | 1,029 N into skin / 1,039 N |
| V+side out | 970 N | compression | 842 N | 682 in / 689 |
| V+side in | 529 N | tension | 1,114 N | 372 out / 376 |
| Spin-up drag | 1,022 N | tension | 1,419 N | **719 N out (peel)** / 726 |
| Bracket V+side+drag | 2,212 N (497 lbf) | compression | 1,799 N | 1,556 in / 1,572 |
- **Link 1 buckling:** Euler Pcr 3,289 N (739 lbf) (pinned, I = 137 mm4). V+D x 1.15 = 1,683 N: **MS +0.95**. Bracket case 2,544 N: **MS +0.29**. Link 2 Pcr 17.1 kN.
- **Rod end SM4, 5.3 kN static radial:** MS +2.15 (V+D), +1.08 (bracket). Published static rating only; fatigue and ball wear are not assessed.
- **Clevis pin 4 mm 17-4PH H1025 (Ftu 1,070 MPa, ASSUMED as PR 149), double shear, fork span 10 mm:** shear 67 MPa; bending 435 MPa x 1.4 form factor = 609 MPa: **MS +0.76** (V+D), +0.16 (bracket). **An M3 rod end (3 mm pin) fails in bending (1,347 MPa): use SM4 at all three joints.**
- **Elbow stop (over-centre 2.0 mm):** about 56 N at V+D. In tension the links go straight and carry the load without the stop.

## 4. Anchor pad: new gate for structure
The load enters the fuselage shell at A (x 1.847 m, 110 mm aft of the pivot): 1,039 N into the skin and 1,039 N tangential at V+D, and **719 N of peel out of the skin in the over-extension case**. The pedestal saddle (100 x 80 x 1.5 mm Ti) is checked for 578 N. The CAD estimate of a 40 x 40 x 1 mm pad (+0.012 kg) was sized for 970 N and is **not** adequate as it stands: it needs a saddle-class pad (or through bolts) and a structure check, and coupon B's pedestal load set must use the brace-case pin reaction (up to 1.8 kN, 2.6 times the 696 N resultant in PR 149 sec 3). I did not size it. The lug check (PR 149 sec 1.3a, 5.5 kN couple) is unchanged because the axis moment is now carried by the brace, not the pin.

## 5. Mass (per leg, vs the 0.040 kg booked for MG-106 and the 23.199 kg working bill)
| Item | kg |
|---|---|
| Links 8 x 1 (PR 152) | 0.0153 |
| 3 x RBC SM4 rod ends | 0.0270 |
| 3 threaded plugs + bond (ASSUMED) | 0.0036 |
| 3 x 4 mm pins | 0.0044 |
| Anchor clevis, collar clamp, elbow fork (ASSUMED) | 0.0090 |
| Bistable spring, stop, unlock lanyard (ASSUMED) | 0.0040 |
| **Brace subtotal** | **0.0633** |
| Anchor pad (CAD estimate, structure to size) | 0.0120 |
| **Total** | **0.0753**, i.e. **+0.035 per leg, +0.070 kg (+0.154 lb) pair** vs booked |
Working bill 23.199 kg goes to **23.269 kg (51.30 lb)** if booked. With the normal fit used before (sigma 1.15 / 0.96 kg) P(<=25 kg) is about 73 / 91 %, 2 and 1 points below 23.199. **PR 152's +0.019 kg (0.007 + 0.012) used two ends at 0.012 kg total and is too low;** three SM4 ends alone weigh 0.027. The MG-107 pawl (0.012 kg) loses its job to the elbow stop: up to -0.012 kg pair unbooked upside if the limit switch stays. Rebooking is the owner's job; I changed no bill file.

## 6. Open geometry issue: the elbow head
With rod-end solids instead of PR 152's r5 x 10 mm bosses (elbow head as r7 x 12 mm, `brace_verify_rodend_heads.log`): f 0 to 0.95 clear of all fixed and leg hardware (0 mm3 touch); **stowed (f 1): 0.18 mm3 touches fixed hardware, 55 mm3 lies within 1 mm, 37 mm3 is outside the inner shell** (it was 0.39 mm3 within 1 mm with r5). That is a sliver, about 0.3 to 0.5 mm. A re-search (`brace2.py`: head margin, at most 8 deg out-of-plane at the ends and 9 deg at the elbow, 1.7 kN limit) did **not** reach a zero-violation design in 4 seeds (best cost 1.6, small clearance shortfalls), so the PR 152 geometry stays the reference. Ways to close it, in order: (i) CAD re-search with real rod-end solids and a lower-profile elbow (flattened eye on link 1 with the spherical part on link 2 only); (ii) SM3-class head at the elbow only with a 4 mm pin in a bushing; (iii) a local roof lift of 0.5 mm to 1 mm over x 2.00 to 2.03 m, y 0.07 to 0.08 m: a CFD shape change and **your decision**, not needed unless (i) and (ii) fail.

## 7. Actuator and sequence (first-order, not drawn)
- **Drive unchanged:** MG-105 (KST X10 Pro, crank + link, 4:1 at the down end) retracts the leg. Retract torque ASSUMED 2.5 N m (1.5 aero with the leg clip, 1.0 gravity, inertia, friction) against 4.1 to 4.5 N m available at the down end (servo 1.03 to 1.13 N m, PR 149 sec 5): MS about +0.6. The drive is ahead of the lock, not behind it, so it does not carry the 1.46 kN.
- **Unlock:** a lost-motion lanyard from the servo crank to the elbow, stroke 5 mm (elbow 2 mm over centre each side), crank radius 12 mm. Force about 15 N (10 N bistable spring ASSUMED + 1.2 N from the brace load at 38 N + 3 N friction) = 0.18 N m, 17 % of the servo. Crank turns about 25 degrees to flip the elbow, then picks up the leg. **Bench item:** measure unlock force with the leg under the 2.5 N m retract load.
- **Extend:** the drive pushes the leg to the hard stop; the brace goes over centre on the last 2 mm; the existing limit switch on the elbow stop gives down-and-locked. No switch, no landing: go around.
- **Up-lock:** unchanged (servo holding + drive toggle). The folded brace (24 deg, 107 mm) is held by the bistable spring so it cannot rattle.

## 8. Failure modes
| Failure | Effect | Mitigation |
|---|---|---|
| Elbow does not go over centre (jam, late servo) | Gear collapses on touchdown | Switch + go-around; extend at 400 ft with time to retry |
| Bistable spring breaks | Elbow held by load only (compression pushes it deeper over centre), can lift off under 3 g vibration | Two springs; switch drops out and warns |
| Rod end or pin failure | Leg folds | MS +2.15 and +0.76; fatigue check in bench test |
| Anchor pad debond (peel 719 N in spin-up) | Brace anchor releases | Structure gate, sec 4 |
| Elbow head touches shell at stow | Rub or pin bind | Sec 6 |

## 9. Bench test (first leg, with PR 149 proof 1.4)
Proof (289, 0, 578) N at the tyre point: brace gauge 1.46 kN +-15 %, no unlock, permanent set at the axle under 0.25 mm (0.01 in). Then (-289, 0, 578) N: 1.02 kN tension, holds. Then 500 extend and retract cycles, unlock force under 25 N, down-lock switch false-make rate zero.

## 10. Not done
No change to CAD parts, bill, drawings or the part set. Unlock lanyard, spring, clevis, collar and anchor pad are not drawn. Anchor pad not sized. Rod-end fatigue, ball wear and temperature (the hot-liner side) not checked. The bracket case (147 N m) is not a listed PR 149 load case; I show it, I do not require it.
