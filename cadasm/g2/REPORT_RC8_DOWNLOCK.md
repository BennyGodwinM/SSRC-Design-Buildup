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

## 7. Actuator and unlock (revised 2027-01-01 after the CAD lanyard finding, PR 156/158)
**PR 154 first version was wrong here.** It assumed a 5 mm lanyard stroke. CAD (`REPORT_RC8_BRACE4.md` sec 3) found the straight cord from the servo horn to the elbow changes length by 175 mm over the stroke; my check (`unlock_take.py`) gives 168 mm from that horn point and **134 mm from any point on the pivot axis**, because the elbow moves relative to the leg once it folds. **No fixed point on the body or on the leg gives a constant cord length; only a point on the anchor hinge does (link 1 is 171.8 mm long), and only the relative motion of the two links at the elbow is independent of the swing.** So the unlock has to act between the two links at the elbow, or at the anchor hinge.

**What the unlock really has to do.** At the lock the elbow is 2 mm over centre. Going from lock to folded (and back) means crossing straight, which needs the links to shorten elastically by up to 0.038 mm (h squared times (1/L1 + 1/L2) / 2). That is an energy barrier, not a friction load. Peak transverse force at E and the elbow-hinge moment (dh/dtheta 52.4 mm/rad) depend on the stiffness of the A-N load path, which is not known (pedestal and anchor pad stiffness not computed, PR 149 sec 2): **1 kN/mm: 0.6 N, 0.03 N m; 3 kN/mm: 1.7 N, 0.09 N m; links alone 6.4 kN/mm: 3.6 N, 0.19 N m** (`unlock_take.py`). The elbow turns 4.4 degrees to go from 2 mm on one side to 2 mm on the other.

| Option | Take-up | Force | Verdict |
|---|---|---|---|
| 1. Cord from the servo horn + spring take-up spool (CAD option a) | 168 mm, spool holds 2 to 3 N on the elbow all stroke | low at the servo | Works on paper, but depends on the assumed servo position, cord crosses the open slot and the links at f 0.25 to 0.75 (only f 0 checked in CAD), +0.003 kg pair. Spare |
| 2. Cord through a point near the retract axis (CAD option c) | 134 mm (measured) | | **Rejected:** does not fix the length change |
| 3. Spring-loaded kick driven by the first degrees of retract travel | | | Needs a drive link geometry that is not drawn; the retract drive is a separate item. The dwell it needs is the servo dwell of option 6 |
| 4. Kicker on link 1 at the anchor (length constant) | 0 | 0.45 to 0.96 N m at the anchor hinge = 45 to 96 N on a 10 mm horn | Works, but the fairing is 45 mm wide and 17 mm deep at A and link 1 leaves it within 17 mm of A (sI > 0 beyond s 20 mm): no room for a cam and a horn of that size. Spare |
| 5. Dedicated micro servo on the brace | 0 | same as 6 | A 9 g-class servo (about +0.009 kg per leg, ASSUMED) stalls below the 0.3 to 0.5 N m needed. Rejected |
| **6. Sleeved (Bowden) cable acting across the elbow hinge** | **at most 2 r = 12 to 20 mm at the hinge, taken by a small spring at the servo end** | 0.3 to 0.5 N m at the servo | **Chosen** |

**Chosen design (option 6).** A 2.5 mm OD PTFE-lined sleeve is clamped along link 1 from the body side of the anchor to a fitting on link 1 next to the elbow; the 1.0 mm cable (ASSUMED rated at least 500 N, Dyneema or 1 x 19 steel) leaves the sleeve and ends on a tab on link 2, radius r = 10 mm from the elbow pin on the +e side. Pulling the cable pulls the tab against the sleeve end, so the force is **internal to the brace**: the servo end of the sleeve and the cable end carry equal and opposite loads, the brace feels no net force, and the swing of the links does not change the cable length relative to the sleeve. Cable length change at the hinge is only the chord between the two points on the hinge (at most 2 r = 20 mm at r 10 mm) and is taken by a 25 mm light tension spring at the servo end (about 1 N, cable never goes slack). The sleeve is fixed to the body 15 mm from A and then makes one 15 mm radius loop over A to the clamp on link 1 (link 1 turns 128 degrees about A: `kicker.py` shows the angle is monotonic); the loop is a bench item.
- **Lock on extension:** a torsion detent spring on the elbow pin, 0.25 N m toward the lock side within 6 degrees of straight (1.3 times the worst elastic barrier, 0.19 N m), zero beyond. A plain torsion spring cannot do it: its torque is zero at straight where the barrier peaks.
- **Unlock moment:** detent 0.25 + barrier 0.03 to 0.19 + friction 0.02 = **0.30 to 0.46 N m** at the elbow. Cable tension at the tab 30 to 46 N (7 to 10 lbf); capstan through the loops (mu 0.12, 3 rad, ASSUMED) x 1.4 = 42 to 64 N at the servo. **Servo horn radius 8 mm: 0.34 to 0.51 N m, 30 to 50 % of the X10 (1.03 to 1.13 N m, PR 149 sec 5).** Pull stroke at the tab 0.8 mm for the crossing plus about 2 mm for sleeve and cable stretch, so **3 mm at the servo pin = 21 degrees of horn**, over-travel harmless (after crossing the links fold freely). Proof of the first-order force: none; it rests on the stiffness of the A-N path, so **bench item 1 is to measure that stiffness, then set the detent spring**.
- **Sequence:** retract = horn pin 1 pulls the cable through 21 degrees (unlock), the drive link then picks up the leg (lost motion of at least 25 degrees in the drive; the drive link is not drawn, so this is a **requirement on the drive design**). Extend = the drive pushes the leg to its hard stop, the detent snaps the elbow to the lock side, the switch on the elbow stop reports down-and-locked. **No switch, no landing: go around.** Retract torque ASSUMED 2.5 N m (1.5 aero with the leg clip, 1.0 gravity, inertia, friction) against 4.1 to 4.5 N m at the down end: MS about +0.6. The drive is ahead of the lock, so it does not carry the 1.46 kN. Up-lock unchanged (servo holding + drive toggle); the folded brace (24 deg) is held by the same detent on the fold side (0.05 N m).
- **Geometry for CAD:** hinge axes as sec 1; sleeve clamp on link 1 at s 15 mm from A (A at 1845.8, 81.0, -44.9 mm) and at the elbow fitting 12 mm from E on the link 1 side; tab 10 mm from the elbow pin axis on link 2, +e side, 8 x 3 x 1.5 mm; loop 15 mm radius over A; sleeve run from A to the servo housing (1700.0, 90.8, -39.7 mm, assumed) 147 mm, fixed to the body. Detent: 0.8 mm music wire torsion spring, 6 mm OD, on the elbow pin beside the fork (0.0008 kg). The CAD horn disc r 12 x 1.5 becomes r 8, cord BRC-402 becomes the cable, the spool is not needed.
- **Mass per leg:** sleeve 190 mm 0.0006, cable 0.0003, 3 clamps 0.0005, take-up spring 0.0003, tab 0.0001, detent spring 0.0008 = **0.0026 kg** against 0.004 booked for lanyard, crank and stop (CAD horn + tab + stop 0.0021 is in the part set; with the cable parts the total is about 0.0047): **net +0.0007 per leg, +0.0014 kg pair**, within the rounding of the 23.294 kg CAD bill. The spool (+0.003) drops out.

## 8. Failure modes
| Failure | Effect | Mitigation |
|---|---|---|
| Detent spring does not snap the elbow over centre (jam, weak spring, ice in the sleeve) | Gear collapses on touchdown | Switch + go-around; extend at 400 ft with time to retry; two springs in parallel |
| Detent spring breaks | Elbow held by load only (compression pushes it deeper over centre), can lift off under 3 g vibration | Two springs; switch drops out and warns |
| Unlock cable or sleeve breaks or jams | Gear stays down, dash lost (not a landing hazard) | 500 N cable, sleeve loop check; abort mission, land gear down |
| Servo or drive fails before unlock | Same | Same |
| Rod end or pin failure | Leg folds | MS +2.15 and +0.76; fatigue check in bench test |
| Anchor pad debond (peel 719 N in spin-up) | Brace anchor releases | Structure gate, sec 4 |
| Elbow head touches shell at stow | Rub or pin bind | Sec 6 |

## 9. Bench test (first leg, with PR 149 proof 1.4)
Proof (289, 0, 578) N at the tyre point: brace gauge 1.46 kN +-15 %, no unlock, permanent set at the axle under 0.25 mm (0.01 in). Then (-289, 0, 578) N: 1.02 kN tension, holds. First measure the A-N load-path stiffness (pull the elbow sideways at the lock with a force gauge, record force against offset; sets the detent spring). Then unlock moment with the leg under 2.5 N m retract torque: 0.30 to 0.46 N m expected. Then 500 extend and retract cycles, lock on every extend, down-lock switch false-make rate zero.

## 10. Not done
No change to CAD parts, bill, drawings or the part set. Sleeve, cable, detent spring, clevis, collar and anchor pad are not drawn; sleeve loop over A and the 0.3 to 0.5 N m unlock are first-order. Anchor pad not sized. Rod-end fatigue, ball wear and temperature (the hot-liner side) not checked. The bracket case (147 N m) is not a listed PR 149 load case; I show it, I do not require it.
