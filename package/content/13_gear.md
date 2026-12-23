---
id: gear
num: 13
title: Retractable landing gear, takeoff and landing
group: Flight
status: draft
blurb: Rev G.2 rc7 gear and chute (wing-root gear d3, aft-stowed mains, booked gear plus chute group), the 140 kt minimal-flare landing concept with chute at touchdown (light turbulence, wind up to 10 m/s, strip about 2,900 ft), six-DOF rc6 landing and takeoff results, gear-fairing and neutral-point findings, retract rating, brake and chute sizing and the test ladder. rc2c to rc5 gear (135 kt, 1.94 to 1.96 kg, forward and aft-fold blisters) and F.2, G.0, G.1 values are labelled history.
links: [mass, performance, avionics]
reqs: [R2, R5]
---
::key Gear plus chute in the bill, Rev G.2 rc7 (d3) | {{g2c.gear_chute}}
::key Gear group, history (F.2, G.0, G.1) | {{f2.gear.bill}}, {{g0.gear.bill}}, {{g1.gear.bill}}
::key Gear thread d3 all-in (not booked) | about 1.81 kg (1.75 to 1.85 kg), REV_G2_RC7.md R9 and LEVER_TRACKER.md
::key Landing concept, Rev G.2 rc6 and rc7 | 140 kt minimal flare, chute at touchdown, light turbulence, wind up to 10 m/s; touchdown 131 / 140 / 156 kt (P1 / P50 / P99)
::key Strip requirement (operating limit) | about 2,900 ft (REV_G2_RC6.md, LEVER_TRACKER.md 18:46Z); chute working: roll 613 to 835 ft
::key Gear design sink rate | 2.13 m/s (7.0 ft/s) kept; 16 x 1.5 oleo for 156 kt spin-up (+0.010 kg)
::status On Rev G.2 rc7 the gear plus chute group is booked at {{g2c.gear_chute}} (the gear thread's d3 all-in is about 1.81 kg; the difference is not booked, REV_G2_RC7.md R9). The mains are the wing-root design d3: pivot on the body flank at x 1.74 m, leg 0.348 m raked forward so the axle stays at x 1.67 m, track 0.47 m, and the wheel stows flat and aft between the spars at x 2.085 m under an 11.5 to 12.3 mm bulge (exposed frontal area 21.2 cm² for the pair). The landing concept is 140 kt touchdown with minimal flare and the chute out at touchdown, limited to light turbulence and wind up to 10 m/s, on a strip of about 2,900 ft (REV_G2_RC6.md). The six-DOF rc6 runs give 22 of 24 landings inside limits at CG 1.573, 1.581 and 1.594 m. The 135 kt design point, the 2,100 ft strip and the 1.94 to 1.96 kg gear of rc2c to rc5 are history. Gear and fairing drag at the dash is not yet in the CFD basis (gear_d3b case pending), and the wheel-well root is not proven until the three-coupon test passes.

## 13.0 Rev G.2 rc7: wing-root gear d3 and the 140 kt landing concept

Current baseline: Rev G.2 rc7 (SSRC_REV=G2G; REV_G2_RC7.md, REV_G2_RC6.md, LEVER_TRACKER.md; 2026-12-22). The bill is {{rc5.bill_c01}} including the C01 contingency ({{mass.total}} excluding C01), the fuel load is {{g2c.tank}} and the gear plus chute group is booked at **{{g2c.gear_chute}}**. Everything labelled rc2c, rc5, G.0, G.1 or F.2 below is history. The gear changed in four steps after rc2c.

| Step (rc, time UTC) | Change | Gear plus chute | Status |
|---|---|---|---|
| rc2c 12:00 | aft-fold external blisters, 135 kt design (13.0a) | 1.94 kg (REV_G2_RC2.md, history) | superseded |
| rc5 | same group re-booked in the rc5 bill | 1.96 kg (REV_G2_RC5.md, history) | superseded |
| rc6 hand-booking, 21:45Z | wing-root stowage d2 (custom skew-axis retract, KST X10 Pro, 2.13 m/s sink): gear thread 1.68 kg, planning keeps half of the 0.28 kg saving (G20, -0.14 kg) plus a 0.075 kg well doubler | 1.895 kg planning | carried into rc7 as the booking |
| rc6 landing decision, 18:46Z | keep the 2.13 m/s sink gear; book only the 16 x 1.5 oleo for 156 kt wheel spin-up (+0.010 kg); the 2.7 m/s option (+0.059 kg) is not booked | within 1.895 kg | decision |
| rc6 d3 review, 21:44Z to 21:58Z | d3: pivot on the flank at x 1.74 m, leg raked forward; gear thread 1.66 kg all-in, structure +0.20 kg both sides of which 0.05 kg overlaps, so about 1.81 kg (1.75 to 1.85 kg) | 1.81 kg expected | not booked; d3 +0.018 kg (saddle hats, leg cover) and the doubler is not coupon-proven |
| **rc7** | bill row G20 kept | **{{g2c.gear_chute}}** (1.897 kg in REV_G2_RC7.md) | -0.05 to -0.085 kg possible after the three-coupon test |

### 13.0.1 Wing-root gear d3: geometry (from the CAD reports)

Sources: cadasm/g2/REPORT_GEAR_D3.md (job a, 2026-12-22) and cadasm/g2/REPORT_PIVOT.md (round 2, rc6 G2E, corrected 23:20Z), gear_f/gear_d3_review_G2.json. The values below are the chosen pivot of REPORT_PIVOT.md; the first d3 numbers are in brackets.

| Quantity | d3 as chosen (first d3 in brackets) |
|---|---|
| Pivot (x, y, z) | 1.740, 0.0893, -0.0390 m (1.740, 0.082, -0.036 m): 8 mm standoff on a Ti saddle pedestal |
| Leg length, drop | 0.348 m (13.7 in); drop 308 mm (+4 mm) |
| Axle extended (x, y, z) | 1.670, 0.235, -0.3467 m; track 0.47 m (18.5 in) |
| Stowed wheel | 50 x 20 mm, flat, at x 2.085 m, y 0.115 m (between the spars) |
| Rake | leg raked forward 0.07 m (11.6 deg), leg-axis tilt 27 deg |
| Hub knuckle, skew axis | 19.3 deg (21.2 deg); 113.1 deg (111.2 deg) |
| Swept clearance to the body | 16.9 mm (11.3 mm); requirement at least 3 mm |
| Interference with casing plus 4.1 mm blanket | 0.00 cm³ (10.6 cm³ at the first pivot, 1.9 mm from the blanket) |
| Wheel-well bulge | 11.5 mm raised to 12.3 mm because the drawn door is a 1.6 mm sandwich (inside height 26.4 mm against 26.0 mm needed, 3.2 mm each side) |
| Exposed frontal area, pair | 21.2 cm² (3.3 in²) (19.8 cm² before the well doubler; d2 13.9 cm²; the earlier external fairings 64 cm²) |

The pivot sweep (x 1.66 to 1.78 m, y 0.06 to 0.10 m, standoff 0 to 12 mm; REPORT_PIVOT.md) shows why x 1.74 m: x 1.66 and 1.70 m need a longer leg (428 and 388 mm) and change the axle height; x 1.74 m is the shortest pivot-to-wheel distance that keeps the 0.07 m rake; at x 1.74 m and y 0.082 m the casing clearance is 1.0 mm at zero standoff, 8.8 mm at 8 mm and 12.8 mm at 12 mm; moving the pivot outboard to y 0.100 m gives 8.2 mm clearance but puts a pylon in the airstream and raises the hub fold to 22.2 deg.

::fig pf:cadasm/g2/figs/fig3_area.png | Rev G.2 net cross-section area curve with the original main-gear sponsons (red, x 1.1 to 1.8 m). This is the external-blister layout that the wing-root gear replaces; the low-speed CFD (13.0.5) shows the same sponsons moved the neutral point forward 0.17 to 0.29 m. | cadasm/g2/figs (CAD thread, Rev G.2)

### 13.0.2 Why the leg is raked: loads and the retract drive

The leg load and the retract torque follow from the rake. With the drag D acting at the axle, the normal load N at the contact and the pivot offset, the moment about the pivot in the stow sense is

$$ \tau \;=\; -\,0.33\,D \;+\; (\text{offset})\,N, $$

with 0.33 m the leg arm (formula as written in gear_d3_review_G2.json; D = 289 N and N = 578 N are ASSUMED ultimate loads). The trailing d2 leg (offset +0.10 m) gave -153 N m; the raked d3 leg (offset -0.07 m) gives **-54.9 N m**, and the down-lock strut load falls from 1,740 N (d2) to 625 N in the stow sense and 455 N in the unstow sense at D = 0. The sign flips below D = 0.21 N (a purely vertical impact), so the lock needs a hard stop for the +40 N m unstow moment as well as the over-centre toggle (strut 8 x 1 mm, buckling load 3,762 N, adequate). The hard stop MG-113 is +0.005 kg per side.

The air torque on the leg during retraction scales with the sine squared of the leg angle to the flow, which the forward rake raises to 0.96 (0.71 for d2): at 150 kt it is 4.6 N m bare and 1.9 N m with the leg fairing, which is therefore mandatory (MG-112). Through the 4:1 toggle the KST X10 Pro servo needs 0.56 N m (5.7 kg-cm) against 10.5 kg-cm at 7.4 V, a stall margin of 1.84 (0.92 at 50 % derate; 8.4 V if the bus allows). The bare leg would need 13.8 kg-cm and fails. Servo torque 4.1 N m against a 4 N m requirement at the knuckle is a bench-test item, not a result.

**Leg bending and toe.** Tube bending at 578 N ultimate: 58 N m in pitch and 82 N m in roll, SRSS 100 N m. The review gives a margin of safety of +0.52 for the 18 x 1.5 mm tube and +0.16 for 16 x 1.5 mm at 100 N m. REPORT_GEAR_D3.md uses a 134 N m bound and finds 16 x 1.5 mm fails there (MS -0.11) and 18 x 1.5 mm passes (MS +0.16, +0.55 at 100 N m), so the 18 x 1.5 mm tube is kept in the mechanism mass (0.0415 kg per leg). Lateral tip stiffness of the tube alone is 3EI/L³ = 13.6 N/mm (7075, L 0.348 m), which would allow only 14 N before a 1 mm toe change; the toe criterion applies at a service load of 32 N per main (not the 258 N ultimate), so the down-lock strut MG-106 must carry a lateral component and the axle needs at least 32 N/mm. The hand estimate is about 60 N/mm (12 mm Ti rod 71 N/mm governs, before pivot, bushing and saddle compliance, ASSUMED), margin of safety about +0.9: not demonstrated, to be shown by FE or a pull test. Oleo stiction: at 27 deg axis tilt the side component is 0.45 of the lateral load (0.45 N per N), friction 40 to 77 N against 100 N static gas load, so the gear acts stiff below about 0.5 m/s sink; the fix is bushing spacing at least 0.12 m with PTFE-bronze liners (MG-116, 0.006 kg per side) and a breakout test.

**Mechanism mass.** 0.409 kg per side (REPORT_GEAR_D3.md, updated 21:58Z): oleo tube 0.0415, rod 0.050, knuckle 0.023, wheel and brake 0.065, retract drive 0.045, down-lock strut 0.022, latch 0.012, well door 0.0072, slot door 0.0023, Ti saddle 0.0175, oleo internals 0.055, leg fairing 0.020, hard stop 0.005, pivot doubler 0.010, bushings 0.006, well doubler and rim 0.028. It excludes the 360 degree belt band at x 1.74 m (0.045 kg per airframe, 7075 0.025 kg or Ti 0.040 kg plus adhesive, flush in a moulded 0.8 mm deep joggle), the nose gear and the chute. If structure books the well doubler (10.17, +0.056 kg for both sides), subtract 0.028 kg per side. These are parametric part masses; the booked figure stays the gear thread's number.

### 13.0.3 The wheel well, the coupon gate and the fallback

The weak point of d3 is structural, not kinematic. The wheel needs a 56 mm cut-out in the lower wing-root skin (hole radius 28 mm, wheel radius 25 mm). The structure thread's shell FE does not converge on the well, so **no failure probability is claimed** (BUILD_STRUCTURE.md 10.15 to 10.17, LEVER_TRACKER.md). The accepted cover is a 12-ply UD-heavy lower-skin doubler (about 1.7 mm) over x 2.03 to 2.14 m and y 0.06 to 0.18 m with a 6-ply 24 mm rim, +0.056 kg both sides (hand failure index about 0.50), placed inside the skin so the outer surface is unchanged. The booked doubler is 0.075 kg, which leaves 0.026 kg slack when the structure result is 0.049 kg conditional on moving the rib from y 0.12 to 0.15 m (REV_G2_RC7.md update 23:15Z). The gate: three root-panel coupons (0.37 x 0.30 m), four-point bending to 125 N m plus 600 N shear (sheet notes of MG-117). The fallback is variant c (belly stowage on the existing ring and hard point, +0.07 kg, no wing change), which keeps the track and station but needs the most custom mechanism (splay 38 deg, stroke 0.19 m at 2.7 m/s sink; gear_stow_cd_G2.json).

### 13.0.4 Stability and ground geometry with d3

gear_stow_cd_G2.json (screening, rc5 CG 1.507 m full and 1.582 m landing, nose leg +60 mm, H 0.35 m) reads the wing-root stowage with the axle at x 1.67 m as: nose load fraction 13.3 % at full tank and 7.1 % at landing weight, tip-back 16.0 deg, scrape 19.9 deg (body) and 16.3 deg (fin), turnover 62.1 deg at track 0.48 m against the 63 deg limit (a track of at least 0.46 m is needed; d3 is 0.47 m). The landing nose fraction of 7.1 % is under the usual 8 to 20 % band quoted in 13.2: a flag for the nose-wheel steering and braking margin, not yet analysed against the d3 axle. The wheel is a 50 x 20 mm part spinning at 26,500, 27,500 and 30,700 rpm at 135, 140 and 156 kt (test speed 36,800 rpm, bearing DN about 370,000 at 30,700 rpm); the brake rotor is 0.031 kg per wheel, a 36 x 4 mm steel disc inside the 50 mm rim.

### 13.0.5 Gear fairings, the neutral point and the dash drag

**Neutral point (PR #95 addenda, cfd/lowspeed/REPORT.md, medium mesh about 250,000 cells, 126 kt, free air, canard 0, secant between alpha 8 and 12 deg).** The core model (body, wing, canard, fins) has x_np = 1.544 m. The long OML with the original main-gear sponsons (95 x 40 mm) has 1.382 m, i.e. the sponsons alone moved the neutral point forward 0.17 m, because about +0.13 lift acts on the fairing region at x 1.1 to 1.6 m and about -0.09 on the inboard wing and body at x 1.8 to 2.3 m (alpha 12 deg). The finding that matters for gear design: stowage variants b (under and behind the wing, 1.551 m), c (belly bulge, 1.541 m) and d (wing-root bulge, 1.556 m) are within 0.003 to 0.013 m of the core, and gear_d2 gives 1.548 m, within the 0.01 m interval scatter. REV_G2_RC7.md quotes **core 1.544 m and d3 1.556 m**; the CFD scatter between intervals is about ±0.03 m, so a landing CG margin below 0.03 m is not resolved by this method. Hand-typed from those addenda, not from a JSON in this package.

| Variant (PR #95, Addendum 2 and 3) | x_np, alpha 8 to 12 deg | Shift from core |
|---|---|---|
| core (body, wing, canard, fins) | 1.544 m | 0 |
| long, original sponsons 95 x 40 mm | 1.382 m | -0.162 m |
| a: low-profile 60 x 26 mm | 1.463 m | -0.081 m |
| b: under and behind the wing | 1.551 m | +0.007 m |
| c: centreline belly bulge | 1.541 m | -0.003 m |
| d: wing-root bulge | 1.556 m | +0.012 m |
| gear_d2 (13 mm bulge) | 1.548 m | +0.004 m |
| gear_d3 (REV_G2_RC7.md) | 1.556 m | +0.012 m |

**Dash drag.** The gear is not in the CFD drag basis. The drag-cut CFD thread (cfd_dragcut/RESULTS.md and HANDOFF.md, M1.05, 8 km, q 27.47 kPa, Euler pressure drag, about 255,000 cells) ran the baseline and fin, thickness and plume variants only; the gear_d3 and gear_d3b cases were queued (HANDOFF.md 22:50Z) and no gear result is in the results folder, so no gear drag credit or penalty is booked (REV_G2_RC6.md: d2 dash drag placeholder 0 N). The frontal-area ratio (21.2 cm² for d3 against 64 cm² for the external fairings) suggests a credit, but a screening number is a lower bound (13.6). gear_d3b is d3 with the 17.7 mm leg cover on the same skin (the exposed frontal area is unchanged, wetted area up slightly), prepared as the CFD OML. The booked 409 N with the +10 N tail carried (REV_G2_RC7.md) has no gear term from CFD.

### 13.0.6 The 140 kt landing concept (rc6 and rc7)

The earlier plan to land near 120 kt failed in six-DOF because of lift margin: the 120 kt approach needs alpha of 10 to 12 deg against a 14 deg limiter, and the hard landings came from there (LEVER_TRACKER.md 18:36Z). The rc6 concept is a **72 m/s (140 kt) approach with minimal flare, the chute out at touchdown, brakes applied with or after the chute**, flown only in light turbulence with wind up to 10 m/s. Touchdown speed is 131, 140 and 156 kt at P1, P50 and P99 (gear_sink27_G2.json), 133 to 153 kt in the six-DOF 24-run set, and the six-DOF sink is P90 2.1 and P99 up to 2.7 m/s in the first runs and P99 1.8 m/s in the tuned set (LEVER_TRACKER.md). The 2.13 m/s gear sink rate (7.0 ft/s) is kept; it covers sink P99 1.8 m/s with an 18 % margin, and the 2.7 m/s option (+0.059 kg, 151 mm stroke, 231 mm tubes) would not make moderate turbulence landable because the failures there are lateral offset (no rudder), not sink.

Energy and roll with the chute at touchdown (gear_sink27_G2.json, landing mass 19.6 kg = 23.85 bill - 4.75 tank + 0.45, a rc5 basis; chute CdA 0.31 m², chute deployed 0.5 to 1.0 s after touchdown, brakes 0.5 to 1.5 s; the force, friction and tyre ratings are ASSUMED in the file):

| Touchdown speed | Roll with chute | Brake energy | Rotor mass | Roll, chute failed |
|---|---|---|---|---|
| 135 kt | {{j:pf:gear_f/gear_sink27_G2.json#landing.135.chute_roll_ft.0|x|0}} to {{j:pf:gear_f/gear_sink27_G2.json#landing.135.chute_roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_sink27_G2.json#landing.135.E_kJ|x|1}} kJ | {{j:pf:gear_f/gear_sink27_G2.json#landing.135.rotor_kg|x|3}} kg | {{j:pf:gear_f/gear_sink27_G2.json#landing.135.overrun_ft.0|x|0}} to {{j:pf:gear_f/gear_sink27_G2.json#landing.135.overrun_ft.1|x|0}} ft |
| 140 kt (P50) | {{j:pf:gear_f/gear_sink27_G2.json#landing.140.chute_roll_ft.0|x|0}} to {{j:pf:gear_f/gear_sink27_G2.json#landing.140.chute_roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_sink27_G2.json#landing.140.E_kJ|x|1}} kJ | {{j:pf:gear_f/gear_sink27_G2.json#landing.140.rotor_kg|x|3}} kg | {{j:pf:gear_f/gear_sink27_G2.json#landing.140.overrun_ft.0|x|0}} to {{j:pf:gear_f/gear_sink27_G2.json#landing.140.overrun_ft.1|x|0}} ft |
| 156 kt (P99) | {{j:pf:gear_f/gear_sink27_G2.json#landing.156.chute_roll_ft.0|x|0}} to {{j:pf:gear_f/gear_sink27_G2.json#landing.156.chute_roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_sink27_G2.json#landing.156.E_kJ|x|1}} kJ | {{j:pf:gear_f/gear_sink27_G2.json#landing.156.rotor_kg|x|3}} kg | {{j:pf:gear_f/gear_sink27_G2.json#landing.156.overrun_ft.0|x|0}} to {{j:pf:gear_f/gear_sink27_G2.json#landing.156.overrun_ft.1|x|0}} ft |

At 156 kt with no chute at all the roll is {{j:pf:gear_f/gear_sink27_G2.json#landing.156.no_chute_roll_ft.0|x|0}} to {{j:pf:gear_f/gear_sink27_G2.json#landing.156.no_chute_roll_ft.1|x|0}} ft and the brake energy {{j:pf:gear_f/gear_sink27_G2.json#landing.156.no_chute_E_kJ|x|1}} kJ. The chute load peaks at 789 to 2,011 N at 135 kt and 1,075 to 2,742 N at 156 kt, so the 1,000 lb (4.45 kN) Spectra riser has a factor of 1.6 at 156 kt; the canopy and riser are to be tested to 160 kt deployment. **Strip: about 2,900 ft** is the operating limit carried in REV_G2_RC6.md and LEVER_TRACKER.md (the file's own words: about 2,200 ft at 140 kt and 2,900 ft at 156 kt with the chute failed, 800 ft with the chute working). The 2,100 ft of rc2c is history.

**Six-DOF rc6 landing runs** (branch claude/project-thread-l8rgy8, analysis/sixdof/revg_landing_rc6_*.json; counts and percentiles computed here from the run lists): with 0.45 kg of fuel left at touchdown, 24 runs each at CG 1.573, 1.581 and 1.594 m in light turbulence: 22 of 24 inside limits at each CG, touchdown P50 138 to 140 kt, P90 143 to 146 kt, sink P50 0.76 to 0.81 m/s, roll-out P50 462 to 465 ft and P90 583 to 591 ft. With zero fuel left (0.45 kg reserve gone) only 10 of 24 pass at the base CG and 8 of 24 with a 12 deg limiter, so the reserve must remain after approach. Full results are in section 16.0.

### 13.0.7 What is open on the gear at rc7

1. Wheel-well root: three-coupon proof test (GATE) and a converged shell model; fallback variant c.
2. Dash drag of the d3 blisters and leg cover on the CAD skin (gear_d3b CFD).
3. Retract kinematics are a custom skew-axis unit (the stock ER 85 deg unit cannot give the 101 to 118 deg single-axis rotation that flat stow needs; gear_stow_cd_G2.json), actuator 0.08 kg per side ASSUMED, bench build and test pending.
4. Nose gear with the +60 mm leg and the 7 % landing nose-load fraction.
5. Unlatched-knuckle failure mode and free-fall extension after a dead-stick event.
6. Moderate-turbulence landing (5 of 11) is limited by lateral offset, not by the gear.

## 13.0a Rev G.2 rc2c (history): what changed

The Rev G.2 rc2c baseline (SSRC_REV=G2C; one P550 plus the 127 mm dash afterburner, wing 0.20 m², fuselage 2.57 m) changed the gear in five steps, all recorded in docs/revG/REV_G2F_PREP.md and REV_G2_RC2.md (both Rev G.2, 2026-12-22):

| Step (time, UTC) | Change | Booked gear plus chute |
|---|---|---|
| G.2F 11:00 | O1 flat-stow concept, gear plus chute 1.85 kg (G14, -0.10 kg) | 1.85 kg |
| 11:20 | kinematics study: forward-fold mains with a 2:1 reduction stage (+0.12 kg), stowed wheel in the stop zone | 1.97 kg |
| 11:50 | six-DOF on G.2: touchdown 143 kt P50, 154 kt P99 (12 deg alpha limiter), liftoff 119 kt P50 (the gear thread's 141 kt is not supported) | 1.97 kg |
| 11:55 | retraction at 185 kt or more: **aft-fold mains** with faired struts and an over-centre spring assist; wheels leave the stop zone (0.33 L of fuel volume restored, 11 mm CG shift gone) | 1.97 kg |
| rc2c 12:00 | **135 kt touchdown design** (coordinator 11:55Z): gear plus chute re-booked | **1.94 kg** (rc2c, history) |

What the numbers meant at rc2c (history): the gear and chute were 1.94 kg in the rc2c bill. The rc7 booking is {{g2c.gear_chute}} (13.0). The main-fairing drag stays a 15 N placeholder (32 cm² per pair with a COTS wheel; a 21 cm² and 10 N case needs a custom 14 mm wheel and brake, source gear_kinematics_G2.json and REV_G2F_PREP.md 11:10Z). Earlier gear numbers in this section for 117 kt, 141 kt and the forward fold are history and are marked so where they appear. Source files: gear_speeds_G2.json, gear_kinematics_G2.json, gear_main_options_G2.json, gear_er150_case_G2.json, gear_fairings_G2.json (all under gear_f/, Rev G.2).

::fig pf:gear_f/figs/fig1_layout.png | Gear layout and stations in side view (the figure is Rev E.6 and F; the Rev G.2 mains are further aft-folding but the stations are close: pivot x 1.585 m, 11 mm CG shift removed). | gear_f/figs (Rev E.6/F, history)

## 13.1 Requirement and rule reading

Retractable gear is a hard requirement from the project owner (R2). The Boom rule text as read by the gear workstream allows wheeled or belly landing, and requires that the aircraft take off and stop under its own control and power on the ground, with nothing jettisoned [@BoomRules]. A retractable wheeled gear that stays on the aircraft complies under every reading. The text came through a summarizing fetch and is not verified against the raw page.

## 13.2 Geometry: where the wheels go, Rev G

For a tricycle gear, the nose-gear load share and the tip-back angle follow from the CG and the wheel stations. With the main gear at <i>x<sub>m</sub></i>, the nose gear at <i>x<sub>n</sub></i> and the CG at <i>x<sub>cg</sub></i>, the static nose load fraction is

$$ \frac{N_n}{W} = \frac{x_m - x_{cg}}{x_m - x_n} $$

and the main-gear load is the remainder [@Currey; @Raymer]. Typical practice puts 8 to 20 % of the weight on the nose gear. The CG moves with the fuel burn, so the fraction is evaluated across the CG range. The tip-back angle is the angle from the main axle to the CG measured against the ground line when the tail would scrape.

<b>Stations (Rev G.0 CAD input, still the reference for the stations; Rev G.2 changes are below).</b> Read from the gear workstream's CAD input (<code>cad_input.json</code>): mains at x = {{j:gear:gear_f/cad_input.json#main.x|m|2}} with an axle half-track of {{j:gear:gear_f/cad_input.json#main.y_axle|m|2}}, pivots at y = {{j:gear:gear_f/cad_input.json#main.pivot_y|m|2}}, a ride height H of {{j:gear:gear_f/cad_input.json#H|m|2}}, a strut of {{j:gear:gear_f/cad_input.json#main.strut_extended_len|m|2}} and a stroke of {{j:gear:gear_f/cad_input.json#main.stroke|m|2}}; nose gear at x = {{j:gear:gear_f/cad_input.json#nose.x|m|2}} with a 50 mm wheel. The G.0 CAD file has the nose bay at x 0.08 to 0.38 m, clear of the avionics pod; the later fairing study moves the nose gear to x = {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.x_deployed_wheel|m|2}} in a pod-integrated bay (option N2, 13.6). The G.0 CG is 1.434 m with full fuel and 1.574 m at light fuel, so the nose load fraction runs from {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.nose_load_fraction.0|pct|1}} to {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.nose_load_fraction.1|pct|1}}.

<b>Rev G.2 rc2c (history; the rc7 geometry is d3 in 13.0.1).</b> gear_main_options_G2.json (option O1, the flat-stow concept of that time) keeps the half-track at 0.24 m, tip-back 17.3°, nose load 8 to 18 %, scrape 14.9° at the fin tip (18.7° body) and turnover 60°; the G.2 mains pivot at x 1.585 m on the wing-root frame and the stowed wheel sits at x 1.255 m (11:20Z study; at 11:55Z the aft-fold design took the wheels out of the stop zone, so the pivot and stow figures are to be re-read from the next CAD set). Hand-typed from the gear report section 13 (Rev G.0, labelled, no JSON): tip-back 17.3° at light fuel at light fuel, scrape 14.9° with a 14° limit (H of 0.30 to 0.32 m fails it), turnover 60°, and a nose blister 0.06 m wide that sits on a body of radius 41 to 62 mm. History: the Rev F.2 stations were a nose gear at {{gear.xn}}, mains at {{gear.xm}}, half-track {{gear.ym}}, height {{gear.H}}, nose load {{gear.nose_min}} to {{gear.nose_max}}, tip-back {{gear.tipback}} and scrape {{gear.ts_body}}. The mains moved forward from the Rev F value to x 1.67 m because the wing leading edge moved forward to 1.6745 m (hand-typed from REV_G1.md); the Rev F tip-back figure is not comparable because the Rev F CG and the light-fuel case were different.

::gen avi.pkg | Side view of the Rev G.0 gear and packaging options: body radius, ventral pod A' (gear section 35 mm deep, avionics section 26 mm), swell B', main-gear fairings and nose-gear location. The vertical axis is stretched. | avionics_f/G0_package_dims.json and gear_f/gear_fairings_G0.json (PRs #78, #81)
::fig gear:gear_f/figs/fig1_layout.png | Rev E.6 and F gear layout and stations in side view (the Rev G.0 stations are in the figure above and the table in 13.6). | gear_f/src/geom_f.py (PR #81)
::anim base:package/assets/anim/gear_retract.gif | Animation (illustrative kinematics): nose gear folds forward, mains swing inward. Station positions, height and half-track come from the gear workstream; the stow paths are assumed, since vendor retract kinematics are not in the repository. | analysis/gear/geometry.json via package/figs_gen/anim.py

## 13.3 Selection: COTS first, and the Rev G mix

The gear workstream compared an all-COTS JP Hobby ER-200 set, three ER-150 retract units with COTS brake wheels and custom CFRP legs, and an all-custom design [@JPHobby]. On Rev G the question became the rating (gear_er150_case_G2.json, Rev G.2): the ER-150 is rated for 20 kg per unit, the landing mass is 20 kg (1.00 of the rating) and MTOW 24.5 to 25.1 kg on the takeoff roll is 1.23 to 1.26 of it; the vendor's own ER-150 F-16 set is rated 12 kg and the rating basis (factor, dynamic or static) is not published. The G.2 decision is to book the mixed set (mains ER-200, nose ER-150) at 1.85 kg gear plus chute with all-ER-150 as a tracked 0.18 kg opportunity gated by a new test T9 (static 1.5 x 4 g = 589 N per leg, drop from 0.28 m, 50 retract cycles under 1.25 x airload). Rev G.0 numbers follow; the ER-200 (30 kg) is at 0.83 of rating at MTOW (hand-typed from the report). Required stroke at 2.13 m/s and 4 g is still 91 mm and does not depend on mass, so the 90 mm custom oleo stays.

| Retract unit choice (hand-typed, gear report section 13) | Gear kg lo / nom / hi | Chute kg | Net nominal | Net P50 (P10 to P90) |
|---|---|---:|---:|---|
| all ER-150 (3 × 144 g) | 1.24 / 1.55 / 2.00 | 0.22 | 1.77 | 1.84 (1.76 to 1.92) |
| mixed: mains ER-200, nose ER-150 | 1.42 / 1.73 / 2.18 | 0.22 | 1.95 | 2.02 (1.94 to 2.10) |
| all ER-200 (3 × 234 g) | 1.51 / 1.82 / 2.27 | 0.22 | 2.04 | 2.11 (2.03 to 2.19) |

The report recommends the mixed set (every unit has a vendor rating at or above its load); the all-ER-150 set is 0.18 kg lighter and becomes the answer if JP Hobby confirms in writing that the 20 kg rating covers a 25 kg takeoff and 4 g landings. The mass in the bills: gear {{f2.gear.bill}} (F.2, history), {{g0.gear.bill}} (G.0, history), {{g1.gear.bill}} (G.1, history; 1.73 kg for gear and 0.22 kg for the chute, hand-typed from REV_G1.md) 1.94 kg on Rev G.2 rc2c (history; 1.85 kg before the aft-fold and 135 kt decisions, 1.97 kg with forward-fold mains; the 1.93 kg of 128 kt touchdown design was the lower alternative, from REV_G2F_PREP.md 11:55Z) and **{{g2c.gear_chute}} on Rev G.2 rc7** (13.0). The mixed ER-200 and ER-150 mix is itself superseded on d3 by the custom skew-axis retract with a KST X10 Pro servo per leg (13.0.2); the table below is the COTS comparison of the earlier concepts. Gated upsides not booked: all-ER-150 (-0.18 kg), a 0.25 m² chute (-0.036 kg net, +41 to +49 ft of roll, gear_er150_case_G2.json) and the 50 mm JP wheel (net 1.76 kg, rating unpublished).

::fig pf:gear_f/figs/fig2_mass.png | Gear mass for each concept with the low and high bounds (Rev F set; the Rev G mix is in the table above). | gear_f/src/mass_f.py (PR #81)

## 13.4 Landing: energy, roll and the chute

Landing roll without a parachute follows from the touchdown energy. With brakes on from touchdown the deceleration includes aerodynamic drag, rolling resistance and braking:

$$ a = -\frac{1}{m}\left[\tfrac{1}{2}\rho V^2 S\,C_{D} + \mu\,(W - L)\right], \qquad s = \int \frac{V\,dV}{a} $$

and the energy the brakes absorb is the kinetic energy at touchdown less the energy dissipated by aerodynamic drag over the roll [@Currey]. <b>Rev G.2 landing cases.</b> The six-DOF run on G.2 (0.20 m², 24.9 kg; REV_G2F_PREP.md 11:50Z) gave a touchdown of 143 kt P50 and 154 kt P99 with the 12 deg alpha limiter, against the 117 kt the Rev G.0 gear was sized for (landing energy x1.49); a 14 deg limiter may give about 128 kt (still being tested). The gear thread therefore re-ran its landing model at four design speeds (gear_speeds_G2.json, Rev G.2; 20 kg landing mass, wing 0.20 m², chute CdA 0.31 m², brake friction 0.35 and 0.25, chute delay 0.5 and 1.5 s):

| Touchdown design | Roll with chute | Brake energy (max) | Roll, no chute | Roll, chute failed (overrun) | Rotor mass |
|---|---|---|---|---|---|
| 117 kt | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.117.roll_ft.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.117.roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.117.E_kJ|x|1}} kJ | {{j:pf:gear_f/gear_speeds_G2.json#landing.no_chute.117.roll_ft.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.no_chute.117.roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_failure_overrun_ft.117.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_failure_overrun_ft.117.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.117.rotor_kg|x|3}} kg |
| 128 kt | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.128.roll_ft.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.128.roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.128.E_kJ|x|1}} kJ | {{j:pf:gear_f/gear_speeds_G2.json#landing.no_chute.128.roll_ft.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.no_chute.128.roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_failure_overrun_ft.128.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_failure_overrun_ft.128.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.128.rotor_kg|x|3}} kg |
| 143 kt | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.143.roll_ft.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.143.roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.143.E_kJ|x|1}} kJ | {{j:pf:gear_f/gear_speeds_G2.json#landing.no_chute.143.roll_ft.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.no_chute.143.roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_failure_overrun_ft.143.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_failure_overrun_ft.143.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.143.rotor_kg|x|3}} kg |
| 154 kt | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.154.roll_ft.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.154.roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.154.E_kJ|x|1}} kJ | {{j:pf:gear_f/gear_speeds_G2.json#landing.no_chute.154.roll_ft.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.no_chute.154.roll_ft.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_failure_overrun_ft.154.0|x|0}} to {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_failure_overrun_ft.154.1|x|0}} ft | {{j:pf:gear_f/gear_speeds_G2.json#landing.chute_CdA_0.31.154.rotor_kg|x|3}} kg |

<b>Rev G.2 rc2c design point: 135 kt (history; superseded at rc6 by the 140 kt minimal-flare concept and the strip of about 2,900 ft, 13.0.6)</b> (coordinator decision 11:55Z, REV_G2_RC2.md rc2c), between the 128 and 143 kt rows: roll-out with the chute 694 to 745 ft, and a strip of **about 2,100 ft with a failed chute** (the chute-failed overrun at 135 kt interpolates between the 1,729 to 1,910 ft and 2,336 to 2,511 ft rows above; the 2,100 ft figure is the coordinator's, not a separate JSON value). The gear accepts touchdown up to 154 kt with a 16 x 1.5 oleo. The failure case is a test-site requirement, not a design case for the brakes: the strip is carried in the flight-test plan (24A.8) and the range checklist. The riser is a 1,000 lb (4.45 kN) Spectra line, which covers the 2.7 kN ultimate at 154 kt (the Rev G.0 400 lb kit riser passed by +0.2 only and is superseded). Gear_er150_case_G2.json also covers the chute pack: a 70 x 18 x 220 mm envelope with 0.218 L usable fits a ring-slot or Iris-class canopy with 1.6 to 2.4 x volume margin, and the riser passes about 0.18 to 0.2 m above the nozzle lip between the up fins (use an aramid section within 0.15 m of the exhaust, Spectra softens near 150 C). Chute pitch: at 117 kt the chute force of 688 N gives a nose-up moment of 47 Nm about the main contact against 19 Nm restoring at light fuel, and with a dorsal hardpoint and no brakes the nose-wheel margin is only 2 % of weight, so the brakes are applied before or with the chute.

<b>History.</b> The Rev G.0 numbers (117 kt, roll with chute 603 to 657 ft, 1,238 to 1,589 ft without, strip about 1,987 ft with the chute failed, 400 lb riser) and the Rev F.2 numbers ({{gear.vtd}} touchdown, {{gear.roll}} no-chute roll, {{gear.ebrake}} brake energy at {{gear.decel}} g peak, F.1 basis) are retained only for comparison; the 117 kt row above is the same case. The chain's own landing block ({{land.vs}} stall, {{land.vapp}} approach, {{land.vtd}} touchdown) ignores the alpha-limiter floor and is not used for gear loads.

::fig pf:gear_f/figs/fig3_td.png | Takeoff and landing speed trade for the gear station choice (Rev F data, history). | gear_f/src/rotation_f.py, param_f.py
::fig base:package/assets/photos/shuttle_dragchute_ec94-42853.jpg | Reference photo: a drag parachute deployed during a high-speed landing roll (Space Shuttle Atlantis, STS-66), the same device class as the SSRC-1 chute. | Credit: NASA (AFRC photo EC94-42853-2), public domain, https://images.nasa.gov/details/EC94-42853-2
::fig pf:gear_f/figs/fig5_chute_install.png | Chute canister and hardpoint installation (dorsal canister x 2.05 to 2.30 m, hardpoint rated 3 kN; the G.1 open row moves the hardpoint to the cold x 1.85 m frame). | gear_f/figs (PR #81)

## 13.5 Takeoff: rotation authority

The aircraft rotates when the pitching moment from the canard, acting on the arm to the main gear, overcomes the weight moment about the mains. Treating the main gear as the pivot,

$$ V_{rot}^2 \propto \frac{W\,(x_m - x_{cg})}{\tfrac{1}{2}\rho\,S_c\,C_{L\delta}\,\delta_{max}\,(x_{cg} - x_c)} $$

so the rotation speed grows with the arm from the CG to the main gear and falls with canard area, deflection and arm. Moving the mains forward to cut the arm is limited by the tip-back angle at the light-fuel CG. <b>Rev G.2.</b> The six-DOF on G.2 (0.20 m², canard 0.068 m², 24.9 kg; REV_G2F_PREP.md 11:50Z, six-DOF 10:38Z) gives liftoff 119 kt P50 and 127 kt P90, roll 318 to 359 ft and no tail strikes. A wing-loading scaling from F.2 had given about 126 kt and the gear thread's 141 kt (E.6 canard calibration, Rev G.0) is not supported by the six-DOF; it is history. The gear retracts on climb-out and the six-DOF puts retraction complete at 170 to 185 kt at 35 % throttle (about 216 kt at full throttle), which is why the mains fold aft (air-assisted retraction, extension to a 150 kt gear-down limit). The Rev G.0 statement of rotation at about 117 kt and liftoff at about 141 kt used the E.6 canard calibration, the same one whose six-DOF moment was 8 times lower than the CFD value, and is superseded. For the low-speed canard authority behind these numbers see 5.12 (canard 0.068 m² gives 2.7 x the authority of 0.045 m² and both saturate past about 10 deg). Liftoff is the dynamic-pressure peak on the ground: the 28 kPa cap (11B, 9.13) does not apply to takeoff and landing, which are far below it.

## 13.6 Fairings, packaging and the P550 vehicle

<b>Rev G.2 rc2c fairing status (history; rc7 uses the wing-root bulge of 13.0.1 and the neutral-point result of 13.0.5).</b> gear_main_options_G2.json (Rev G.2) rejects wheels inside the body (O3: stop-zone gap 8.6 mm, wing-root gap 10.8 mm at y 0.14 m) and recommends O1, a flat-stow 85 deg unit whose leg swings aft about a lateral axis while the wheel stays against the side wall (the 85 deg is the leg swing angle, not a wheel twist, gear_er150_case_G2.json); fairing 75 mm wide and 18 mm proud, 0.68 m long, 5:1 ramps, frontal area 21 cm² per pair with a custom 14 mm wheel or about 32 cm² with a COTS 25 mm wheel (booked). The rc2c fairing spans x 1.205 to 1.815 m and its drag is a **15 N placeholder** (REV_G2F_PREP.md 11:55Z), not a CFD result. Aft-fold air loads (gear_kinematics_G2.json, assumed Cd 0.5 faired, leg 0.33 m): extension of a faired aft-fold main is opposed only below about 158 kt with the 1.18 Nm unit, with a margin of 1.8 x at 117 kt and 1.27 x at 141 kt; the nose gear stays aft-folding in a ventral pocket at x 0.45 to 0.725 m and a COTS 45 x 8 mm nose wheel (option N-c) would remove its blister (tyre load rating unpublished, drop test required). The blister table that follows is the Rev G.0 study.

The mains cannot go inside the body (engine casing r 0.0893 m plus a 4 mm wall in a body of r 0.1008 m leaves 7.5 mm), the wing root (16 mm thick at y 0.12 m, the wheel needs 27 mm) or the tip fins (3 % thick). Each main therefore sits in an external ogive-ramped blister (<code>gear_fairings_G0.json</code>):

| Main fairing, each side | Value |
|---|---|
| x start, plateau, end | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.x_start|m|3}}, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.x_plateau_start|m|3}} to {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.x_plateau_end|m|3}}, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.x_end|m|3}} |
| Length | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.length|m|3}} |
| Width, depth below the body | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.width|m|3}}, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.depth_below_body_surface|m|3}} |
| Ramps (fore, aft) | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.ramp_fore_to_depth|x|1}}:1, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.ramp_aft_to_depth|x|1}}:1 |
| Wheel deployed centre (x, y, z) | {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.wheel_deployed_center.x|x|3}}, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.wheel_deployed_center.y|x|3}}, {{j:gear:gear_f/gear_fairings_G0.json#main_fairing_each_side.wheel_deployed_center.z|x|3}} m |
| Wing leading edge at y 0.14 m | x 1.96 m; the aft ramp ends at 1.910 m |

The ramp trade is the central result. Longer ramps lower the screening drag, but the curve flattens at 5:1, so the study chose 5:1 (751 mm) at about {{j:gear:gear_f/gear_fairings_G0.json#alternatives.L82_ramp_1p3_to_6.L82 mains, leg folded forward, ramp 5.0:1.D3_N_screening|x|0}} N each against {{j:gear:gear_f/gear_fairings_G0.json#alternatives.L82_ramp_1p3_to_6.L82 mains, leg folded forward, ramp 1.3:1.D3_N_screening|x|0}} N for 1.3:1. The doors are heavier: {{j:gear:gear_f/gear_fairings_G0.json#door_mass_kg.new_5to1|kg|2}} against the previously booked {{j:gear:gear_f/gear_fairings_G0.json#door_mass_kg.previous_booking_basis|kg|2}}, a change of {{j:gear:gear_f/gear_fairings_G0.json#door_mass_kg.delta|kg|2}} (the "gear fairings +0.10 kg" open row of REV_G1.md, not in the bill). The source warns that the screening model (Sears-Haack plus flat plate) does not capture bluntness and gave about +34 N where earlier CFD gave about +1,700 N for a 1.3:1 ramp: treat all drag in this table as a lower bound.

::fig pf:gear_f/figs/fig4_main_install.png | Main gear installation on the wing-root frame (Rev F figure; the G.2 aft-fold geometry changes the leg but keeps the frame concept). | gear_f/figs (history)
::gen avi.fair | Main-gear blister: screening drag (red, lower bound) and door mass (blue) against ramp ratio. | gear_f/gear_fairings_G0.json (PR #81, commit 34b45a9)

<b>Nose gear.</b> A separate nose blister cannot have a 5:1 fore ramp because the nose is only 0.04 to 0.06 m in radius there. The recommended option N2 folds the leg aft into the avionics ventral pod: wheel deployed at x = {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.x_deployed_wheel|m|2}}, stowed at x = {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.wheel_stowed_center_x|m|2}}, bulge over x = 0.425 to 0.705 m, and the pod needs {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.pod_local_depth_needed_m|m|3}} of local depth where it now has {{j:gear:gear_f/gear_fairings_G0.json#nose_gear_recommended.pod_depth_now_m|m|3}}. The avionics thread's answer (section 14.8) is that pod A cannot share that bulge, so avionics move aft of the gear zone in pod A' (x 0.215 to 1.176 m) or the swell option B' takes both. Either way the nose-gear packaging and the pod decision are one open item shared with avionics.

::open Source conflict, resolved at rc6: touchdown speed. The gear thread used 117 kt (G.0), the chain gives {{land.vtd}} (unconstrained CLmax), the six-DOF on G.2 gave 143 kt P50 and 154 kt P99 (12 deg limiter) and rc2c designed for 135 kt. rc6 adopts the 140 kt minimal-flare concept (touchdown 131 / 140 / 156 kt at P1 / P50 / P99); the 14 deg limiter route to about 120 kt failed on lift margin.
::open Source conflict, main tube: REPORT_GEAR_D3.md keeps 18 x 1.5 mm (16 x 1.5 mm fails at its 134 N m bound, MS -0.11) while the rc6 gear decision of 18:46Z books a 16 x 1.5 oleo (+0.010 kg) for spin-up and gear_d3_review_G2.json passes 16 x 1.5 at 100 N m (MS +0.16). The bound (100 or 134 N m) must be fixed by the structure thread.
::open Source conflict, mass: gear thread d3 all-in about 1.81 kg (1.75 to 1.85) against the booked {{g2c.gear_chute}} (1.897 kg); the 0.085 kg difference is deliberate slack until the coupon test, not an error (REV_G2_RC7.md R9). REPORT_GEAR_D3.md quotes a parametric 0.762 kg pair plus 0.045 kg band (0.807 kg), which is parts only.
::open Strip: about 2,900 ft with the chute failed at the 156 kt P99 case is an operating limit not yet confirmed with any test site; light turbulence and wind up to 10 m/s only (moderate turbulence 5 of 11, lateral offset).
::open Fairing CFD: the wing-root bulge d3 and d3b leg cover at the dash and the nose pocket have not been run (cfd_dragcut gear_d3 and gear_d3b queued, no result in the results folder); no gear drag is booked from CFD. The paragraph is kept from G.0: all fairing drag is a screening lower bound. The previous bay drag figure (54 N at M1.1, 3 km) is a Rev F number. 3-D Euler CFD of the clean airframe is in 5.11: because the old chain under-predicted drag by x1.87 on the transonic increment, a 'screening' number for a blister is probably low by a larger factor, and the 15 N placeholder carries no CFD basis.
::open Rotation authority: the G.2 six-DOF gives liftoff 119 kt P50; the E.6 canard calibration factor of 8 against CFD is superseded by the low-speed CFD (5.12) but the six-DOF canard moment is not yet re-run on it. Retraction margin was 1.2 at 176 kt on the forward-fold design; the aft-fold kinematics check (REV_G2F_PREP.md 11:55Z) is pending, and extension must also work after a dead-stick event.
::open Retraction rating (history, ER-150 route): confirm in writing that the JP ER-150 20 kg rating covers a 25 kg takeoff and 4 g landings (else ER-200, about +0.15 kg); on d3 the retract is a custom skew-axis unit, so the open item is its bench test (torque 4.1 against 4 N m, 50 cycles under 1.25 x airload), and the JP magnetic brake energy rating (dyno or ground run).
::open Chute: a 1,000 lb riser (4.45 kN) covers the 2.7 kN peak at 156 kt (rc6, factor 1.6); the hardpoint is dorsal at x 1.26 m in gear_fairings_G2.json against x 1.85 m cold frame in earlier text, to be reconciled with structures. Chute CdA 0.31 m² (G.2 roll numbers) differs from the 0.40 m² of the T3 acceptance below. (The rc2c figure of about 2,100 ft is history; the rc6 strip is about 2,900 ft.)
::open Mount FEA of the wing-root frame is analytic only (bearing margin +1.7 on an assumed allowable); the Rev G frames at the hot module are titanium (section 9.13).

## 13.7 Test ladder

The gear and chute procedures are in the gear thread's <code>TEST_PROCEDURES.md</code> (draft; every limit is a proposal for review; written on F.1 inputs of 22.9 kg and 112 kt, not reissued for the Rev G.2 20 kg and 135 kt design; gear_er150_case_G2.json adds test T9, the ER-150 leg qualification: static 1.5 x 4 g = 589 N per leg with lateral and aft loads, drop of 12.5 kg per leg from 0.28 m with the real oleo then 10 cycles, 50 retract cycles under 1.25 x airload, and a bench retract and extend under a 3,220 Pa wind load). They are included in full in section 24 (test plan): T1 chute proof and static pull (1.7 kN hold, 30 s), T2 canister cycle (50/50 in 0.3 s), T3 truck tow test at 25, 40 and 55 mph (accept CdA at least 0.40 m² within 10 %, opening shock factor at most 1.7), T4 high-speed deployment on the aircraft at 60, 80 and 100 kt, T5 single-leg drop (limit 2.13 m/s, peak at most 450 N and stroke at most 85 mm), T6 200 retract cycles, T7 brake dynamometer (25 kJ equivalent, rotor below 850 K) and T8 landing sequence. On rc7 add the d3 gate tests: the three-coupon wheel-well proof (four-point bending to 125 N m plus 600 N shear), a toe stiffness pull test (at least 32 N/mm at the axle), oleo breakout with PTFE-bronze liners and the retract bench cycle under wind load; and the chute deploy test to 160 kt. The chute CdA required by the T3 acceptance (0.40 m²) differs from the 0.31 m² used in the Rev G.0 roll numbers; one of the two must be updated.

::fig pf:gear_f/figs/fig6_tow_test.png | Chute tow test set-up (T3). | gear_f/figs (PR #81)
::fig pf:gear_f/figs/fig7_drop_rig.png | Single-leg drop rig (T5). | gear_f/figs (PR #81)

