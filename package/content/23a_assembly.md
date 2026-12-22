---
id: assembly
num: 23A
title: Whole-aircraft assembly sequence, weigh-as-you-build and mass properties
group: Program
status: draft
basis: F2
blurb: Step-by-step build order for a team of 3 in an amateur workshop, hold points, COTS versus made, and mass checkpoints against the Rev F.2 bill.
links: [build, manufacturing, mass, gear]
reqs: [R4]
---
::status Rev F.2 baseline (bill 27.52 kg / 60.7 lb; dry bill with contingency 49.2 lb). Written against the stage structure of the bill, not against released drawings: part numbers and jig dimensions come from the CAD set when it lands. Layups, moulds and cure cycles are in the structure build instructions (thread "Finish structure checks and build instructions"); this section only references them.

## 23A.1 Purpose and rules of the build

This section sets the order in which the airframe is closed up, where the crew stops and inspects (hold points), what is bought and what is made, and when the airframe is weighed against the mass budget. It follows five standing requirements: retractable gear, amateur-workshop manufacture, COTS first, an afterburner as a later option, and FPV with an instrument view. Rule 3.1 of the contest sets the 25 kg (55.1 lb) maximum take-off mass including fuel and gear. The Rev F.2 bill misses it by 2.5 kg before growth (-7.3 lb after growth), so the weigh-as-you-build log has a second purpose: it tells the team early whether the real parts are heavier or lighter than the estimate, so that mass-closure decisions rest on measured numbers.

**Principles.** (1) Weigh every part on receipt and before and after finishing; log to 0.01 lb (5 g). (2) Build sub-assemblies on the bench, join them late, so a bad part is replaced before it is buried. (3) Hold points are signed by two of three crew members (builder plus inspector), and no work passes a hold with an open non-conformance. (4) Everything that carries flight load gets a proof or witness coupon before assembly. (5) Fastener torque, bond-line cure time and surface temperature are recorded on the traveller sheet that travels with each part.

## 23A.2 Team roles for three people

| Role | Duties | Hold-point authority |
|---|---|---|
| Lead builder | structure, joins, jigs, composites | signs H1, H2, H3, H5 as builder |
| Systems builder | engine bay, fuel, gear, chute, avionics, wiring | signs H4, H5, H8 as builder |
| Inspector and test lead | weights, tolerances, data log, bench tests, safety | signs every hold as inspector; owns the weight log and test data |

Roles rotate on the three-person inspections so that the builder never inspects their own work. At 20 hours a week per person (60 person-hours a week, cost thread) the estimated build time is in section 19; the sequence below is the work breakdown, not a schedule.

## 23A.3 Tooling and jigs

| Tool or jig | Purpose | Made or bought |
|---|---|---|
| Flat, stiff assembly table 8 ft x 3 ft (2.4 m x 0.9 m), levelled to 0.02 in/ft | datum for fuselage and wing joins | bought (steel or laminated MDF) plus shimming |
| Fuselage cradle with 4 adjustable saddles | holds shells and sets waterline | made (plywood and foam, CNC or jigsaw) |
| Wing incidence and dihedral jig with digital level | sets wing, canard and fin angles to 0.1 deg | made |
| Laser line and plumb bobs, 24 in digital calliper, 0 to 12 in dial indicator | alignment and gap measurement | bought |
| Torque screwdriver set (0.5 to 10 N m) and torque wrench (5 to 25 N m) | fasteners | bought |
| Hanging scale 0 to 110 lb, 0.01 lb resolution, and three platform scales 0 to 55 lb | weights and CG | bought; scales checked with certified 5 lb and 20 lb test weights |
| Trifilar pendulum frame and stopwatch or hall-sensor timer | moments of inertia | made (see 23A.7) |
| Vacuum bagging station, oven, thermocouple logger | prepreg and bonding, see structure thread | bought |
| Leak test rig for fuel tank (hand pump, 3 psi gauge) | fuel system proof | bought |
| Hot-section hardware jig (engine mounting mock-up) | fit check before engine is in the airframe | made |

**Calibration.** Every scale and torque tool is checked against a known mass or torque at the start of each build week. The log records the check.

## 23A.4 What is bought and what is made

Rule: buy off the shelf unless nothing fits. The COTS list below is the Rev F.2 bill; names are the sources' catalogue items.

| Item | Bought (COTS) | Made |
|---|---|---|
| Engine | JetCat P1000-PRO turbojet, 11.0 kg per datasheet V1.2 | shroud and hot section (IN625 0.3 mm, 0.5 m) |
| Servos | Volz DA 26 or HV70-class for canard, elevons (BT-01 to BT-05 decide) | control horns, linkages |
| Avionics | flight computer, GNSS pair, DJI O4 FPV, ELRS receivers, packs (2 x 3S 21700, 33 Wh) | pod, dorsal fairing, harness |
| Gear | JP Hobby ER-150 or ER-200 retracts with 90 mm oleos, brake wheels | mounts and doors |
| Recovery | 0.4 m² drag chute and canister | hardpoint, door |
| Airframe | prepreg, foam core, fasteners | all shells, ribs, spars, bulkheads, mount ring |

See section 18 and the structure build instructions for the material list. Reheat is not on the Rev F.2 baseline bill; the option adds 2.7 kg per PR #82 and is installed only after G9.

## 23A.5 Assembly sequence

::fig base:flighttest_f/figs/fig23_1_assembly_flow.png | FIG 23.1 Assembly flow with hold points H1 to H8 | flighttest_f/figs.py

Stages A1 to A9 track the weigh checkpoints in 23A.6. Each stage lists work, inspection and the hold.

### A1 Receive and weigh parts (day 1)
- Unpack every COTS item. Weigh each to 0.01 lb. Log against the bill row.
- Check engine serial, length and mounting pads against the vendor drawing. The CAD model has 0.55 m; the vendor table lists 0.444 m (open item P1). **Measure it now.** Photograph the casing and mount pads.
- Check retract unit rating against the 22.9 kg landing mass (the ER-150 is rated 20 kg; vendor confirm open).
- **Accept**: every item within +/-3 % of the bill or the datasheet. **Reject or flag**: any item over +5 %, then raise a mass flag to the mass thread.

### A2 Fuselage shells, bulkheads and mount ring (weeks 1 to 4)
- Lay up and cure shells per the structure build instructions. Trim to the mould mark and check outer mould line at 8 stations with a flexible batten.
- Fit bulkheads dry. Bond only after fit is approved.
- Weigh each shell, the ring, and the bulkheads. **Hold H1 (fit check)**: dry-fit fuselage halves and the mount ring on the cradle, check gaps <= 0.04 in (1 mm) and straightness: 1/16 in over 2 ft. **Hold H2 (fuselage join)**: bond halves; record bond-line temperature and cure time. Inspect joints by tap test.

### A3 Engine mount, engine and hot section
- Install the mount ring (0.6 mm Ti per S7; machine shop part). Torque mount bolts to the vendor value. Check mount pad contact with a thin feeler gauge.
- **Do not fly with a first-time engine installation.** The engine is first run on the thrust stand (G1). On the airframe the first run is the static run (H8).
- Install the engine in the bay with the shroud. Keep the tailpipe clear of composite by 25 mm minimum; measure it.
- Weigh the engine group on the stand before installation. Compare to 12.34 kg (bill engine and installation).

### A4 Fuel system (dry) and tank
- Build the fuel annulus or tank per the fuel thermal chapter. Proof leak test at 3 psi for 15 minutes with water, then dry with warm air. The F.1 annulus held 4.2 L (propulsion PR #82); the mission needs 5.2 kg of fuel (about 6.7 L at 0.78 kg/L, density assumed), so the 5 mm shell bump must be verified by a measured fill.
- Install lines, filter, pump and the vent. Weigh the dry system (bill minus 5.2 kg fuel).
- **Hold H5a**: leak test passed and recorded; fuel selector and vent checked in all attitudes with the airframe tilted 45 degrees on the cradle.

### A5 Wing, canard, tip fins (H3)
- Bond or bolt per the joint drawings. Set incidence with the jig and digital level to 0.1 deg. Measure canard and wing symmetry by span-wise tape: left and right tip within 0.04 in.
- Check hinge free-play: canard servo horn at the flight ratio, dial indicator at the surface tip (BT-01); accept <= 0.5 deg at the surface, goal 0.3 deg. If it fails, fit DA 26 servos (+0.478 kg).
- **Hold H3**: incidence, dihedral and fin angle tolerance; wing root fastener torque; fin root joint stiffness check by hand deflection (reference value from GVT plan: 67 Hz installed minimum, section 10).

### A6 Retractable gear and chute (H4 part 1)
- Bench-test each leg before install: T5 single-leg drop and T6 200-cycle retract test (gear thread); do not install an unproven leg.
- Install mains and nose per gear thread geometry (mains 1.72 m behind the datum, nose 0.30 m, F.2 values in gear_f/cad_input.json). Measure and log leg angles in the down and up position.
- Install chute hardpoint, canister and release servo; do the T1 proof and T2 cycle test on the aircraft hardpoint (1.7 kN, 30 s hold).
- Weigh the gear group; compare with 1.84 kg.

### A7 Avionics, servos, power, harness (H4 part 2)
- Install pod (belly), FPV camera and fairing, receivers, packs, servos and harness per WIRING.md and PACKAGING.md (avionics PR #78).
- Complete BT-01 to BT-10 on the installed components. Record current, temperature and latency in the test log.
- Weigh avionics group; compare with 2.00 kg.

### A8 Joints, patches, paint and other (H5)
- Finish patches and rim caps (N3 +0.12 kg). Apply finish per structure instructions. Fit hatches and fasteners; weigh paint added.
- **Hold H5**: system check, fuel leak test with full tank volume of water, gear cycle with doors, control surface check, chute servo, engine ECU communication, battery failover (BT-07). A full functional checklist is in section 24A (card C-0 and the H5 checklist).

### A9 Weigh, CG and inertia (H6)
See 23A.7. Dry weigh the aircraft, then measure the CG and inertias at the empty and the full fuel condition (water ballast for fuel is acceptable for inertia).

### A10 GVT, free-play and static engine run in the airframe (H7, H8)
GVT per section 24A.4.2 and the GVT plan (24 accelerometers; fin installed frequency >= 67 Hz). Free-play is measured and logged on every moving surface. Static engine run in the airframe (H8) with the chute canister inert and a crew exclusion zone: idle, 50 %, 90 %, full for 10 seconds each. Compare the thrust to the stand and look for hot-section heating, hatch distortion and vibration.

**Release to taxi (Gate G3)** needs H1 to H8, the mass and CG report and all BT and T results in section 24A.

## 23A.6 Weigh-as-you-build against the mass budget

::fig base:flighttest_f/figs/fig23_2_weigh_staircase.png | FIG 23.2 Cumulative bill mass by assembly stage against the dry budget | analysis/revF2_budget.json

The bill (analysis/revF2_budget.json) gives the group masses used for the stage totals. Total with fuel 5.2 kg is 27.52 kg; dry total 22.32 kg including 0.65 kg contingency. Fuel mass of 5.2 kg is added only at the first fuelled run.

| Stage | Work added | Cumulative bill mass, lb | Cumulative, kg |
|---|---|---:|---:|
| A1 Receive and weigh parts | 0.00 lb (0.00 kg) | 0.0 | 0.00 |
| A2 Fuselage shells and bulkheads | 4.15 lb (1.88 kg) | 4.1 | 1.88 |
| A3 Engine mount, engine, hot section | 27.20 lb (12.34 kg) | 31.3 | 14.22 |
| A4 Fuel system (dry) | 1.81 lb (0.82 kg) | 33.2 | 15.04 |
| A5 Wing, canard, tip fins | 4.34 lb (1.97 kg) | 37.5 | 17.01 |
| A6 Retractable gear and chute | 4.61 lb (2.09 kg) | 42.1 | 19.10 |
| A7 Avionics, servos, power, harness | 4.42 lb (2.00 kg) | 46.5 | 21.11 |
| A8 Joints, patches, paint, other | 1.25 lb (0.57 kg) | 47.8 | 21.67 |
| A9 Weigh, CG, inertia (dry) | 0.00 lb (0.00 kg) | 47.8 | 21.67 |

**Checkpoint rule.** After each stage the inspector computes (measured cumulative) - (bill cumulative). Colours of the status:
- **Green**: within +/-2 % of the cumulative bill. Continue.
- **Amber**: over by 2 to 5 %, or by more than 0.4 lb in one stage. Continue only after the team lists which later stage can recover it and raises a flag to the mass thread. The 0.65 kg contingency is reserved for this.
- **Red**: over by more than 5 %, or the contingency is spent before A8. Hold: re-plan with the mass thread (WEIGHT_TRACKER.md levers T1, T2, T3, N-series).

The tolerance covers measurement scatter too: the scales resolve 0.01 lb, and a single 22 lb airframe weighed on three platform scales has a repeatability of about 0.02 lb. The measurement error is much smaller than the +/-2 % band (0.43 lb at 21.7 kg).

**Why the dry mass matters.** At take-off the aircraft weighs the dry mass plus 5.2 kg fuel. One pound over budget is 1.6 percent of the 60.7 lb take-off weight, so thrust-to-weight and approach speed scale with it (section 12). The log feeds the performance model after each run.

## 23A.6a Rev G.1 stage masses (comparison, replaces the F.2 targets when Rev G is frozen)

The table above is the Rev F.2 bill. The active Rev G.1 baseline candidate (11B) has a total of {{mass.total}} with {{fuel.tank}} of fuel and a margin after the growth allowance of {{mass.margin}}; the F.2 bill was {{f2.mass.total}}. Stage masses by group, from the G.1 and G.0 bills (cumulative sums are to be re-derived when the bill is frozen; the checkpoint rule above is unchanged):

| Stage | Bill group | Rev F.2 | Rev G.0 | Rev G.1 |
|---|---|---:|---:|---:|
| A2 Fuselage shells and bulkheads | Fuselage structure | {{j:base:analysis/revF2_budget.json#groups.2.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.2.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.2.kg|kg|2}} |
| A3 Engine mount, engine, hot section | Engine and installation (P550 and M6 reheat module in G) | {{j:base:analysis/revF2_budget.json#groups.0.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.0.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.0.kg|kg|2}} |
| A4 Fuel system and tank | Fuel system and fuel (fuel included) | {{j:base:analysis/revF2_budget.json#groups.1.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.1.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.1.kg|kg|2}} |
| A5 Wing, canard, tip fins | Wing, canard, tip fins | {{j:base:analysis/revF2_budget.json#groups.3.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.3.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.3.kg|kg|2}} |
| A6 Retractable gear and chute | Landing gear | {{j:base:analysis/revF2_budget.json#groups.4.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.4.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.4.kg|kg|2}} |
| A6 chute | Recovery parachute | {{j:base:analysis/revF2_budget.json#groups.6.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.6.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.6.kg|kg|2}} |
| A7 Avionics, servos, power, harness | Avionics group | {{j:base:analysis/revF2_budget.json#groups.5.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.5.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.5.kg|kg|2}} |
| A8 Joints, patches, paint, other | Joints, contingency, other | {{j:base:analysis/revF2_budget.json#groups.7.kg|kg|2}} + {{j:base:analysis/revF2_budget.json#groups.9.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.7.kg|kg|2}} + {{j:base:analysis/revG_budget.json#groups.9.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.7.kg|kg|2}} + {{j:base:analysis/revG1_budget.json#groups.9.kg|kg|2}} |
| Contingency | held back for the checkpoint rule | {{j:base:analysis/revF2_budget.json#groups.8.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.8.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.8.kg|kg|2}} |

CG moves with the new geometry: the G.1 evaluation chain has x<sub>cg</sub> {{geom.xcg}} (F.2: {{f2.geom.xcg}}); the gear workstream quotes 1.434 m full fuel and 1.574 m light fuel on G.0 (hand-typed from the gear report), so the three-scale CG measurement at H6 must cover the full-to-light range and its reference stations move with the wing leading edge (1.6745 m on G.1, hand-typed from REV_G1.md). The pitch and yaw inertia targets of the trifilar test are not recomputed for Rev G.

Rev G assembly differences (from the subsystem sources, no new numbers): the A3 hot module (0.65 m reheat module, SS321 0.9 mm shell with a 2 mm aerogel blanket and titanium spar frames, section 9.13) is assembled and weighed with the engine; the main gear goes into external 5:1 blisters with doors (13.6); the avionics pod or swell and the nose-gear bay are fitted in A7 (14.9); the chute hardpoint moves to the cold x 1.85 m frame; the engine controller, reheat pump, igniters and nozzle actuator (14.8) are bench-tested before A10 (first bench spin-up).

::open Awaiting rerun: the stage table, staircase figure (FIG 23.2) and the dry-mass tolerance bands above are F.2 numbers; the Rev G.1 staircase (stage-by-stage cumulative) is to be generated from the frozen bill.

## 23A.7 Mass properties measurement

::fig base:flighttest_f/figs/fig23_3_massprops.png | FIG 23.3 CG by three scales, pitch and yaw inertia by trifilar pendulum, roll inertia by swing | standard practice

### CG (H6)
1. Place the aircraft level on three platform scales under nose and main legs (wheels on equal-height pads). Tare the pads. Read nose and main-leg loads in the gear-down condition at the empty (no fuel), 60 % fuel and full fuel states. Use water ballast poured into the tank for fuel states.
2. Measure the horizontal distance from the nose-wheel contact to each main wheel (b2, b3) with a tape and plumb bob; repeat twice.
3. Compute the longitudinal CG relative to the nose wheel: x = (R2 b2 + R3 b3) / W, where R are the scale readings and W the total. Lateral CG follows from the left-right split of the mains. Vertical CG: tilt the aircraft on the scales by a known angle (about 10 degrees) and compute from the change in reaction.
4. **Accept**: the longitudinal CG within +/-0.5 in of the model CG at each fuel state, and left-right offset below 0.2 in. The sizes follow the static-margin sensitivity (section 7): a 1 in CG shift moves the margin by about the same order as the SM floor; the exact SM per inch comes from section 7 and is not retyped here. Outside accept: ballast and reposition packs before the next hold.

### Pitch and yaw inertia (trifilar)
Hang the aircraft from three wires of equal length L at radius R. Rotate through a small angle (about 10 degrees) and time 20 swings (period T). Then I = m g R² T² / (4 π² L). Weigh the cradle plate separately and subtract its inertia (do the empty-plate run).

### Roll inertia (compound pendulum)
Hang the aircraft by a knife-edge from the wing-tip hardpoint or use a bifilar pair. Time 20 swings: I about the CG = m g d T² / (4 π²) - m d², where d is the pivot-to-CG distance.

**Procedure for confidence.** Measure the empty cradle first. Run each axis three times and accept scatter below 2 %. Compare with the bottom-up mass-property model (massprops thread), update it with the measured inertia, and rerun the SAS gain schedule (section 8) before G5.

## 23A.8 Inspection and hold-point summary

| Hold | When | What is checked | Pass |
|---|---|---|---|
| H1 | A2 dry fit | shell gaps, straightness, bulkhead fit | gap <= 0.04 in, straight within 1/16 in per 2 ft |
| H2 | A2 join | bond-line cure record, tap test | no voids, cure per traveller |
| H3 | A5 | wing, canard, fin incidence and symmetry, hinge free-play | 0.1 deg, 0.04 in, backlash <= 0.5 deg |
| H4 | A6 and A7 | gear proof, chute proof, avionics bench results | T1, T5, T6, BT-01 to BT-10 pass |
| H5 | A8 | fuel leak, systems, gear cycle, battery failover, wiring | full checklist C-0 clean |
| H6 | A9 | weights, CG, inertia | mass flags clear, CG within 0.5 in |
| H7 | A10 | GVT and free-play | fin f1 >= 67 Hz; surfaces within limits |
| H8 | A10 | static engine run in airframe | thrust within 5 % of stand, no overheat |

A non-conformance report (NCR) is filed for any fail; the airframe stays on hold until the NCR is closed by the inspector.

## 23A.9 Repeat builds and spares

After a loss, the airframe count and the rebuild time drive the campaign (section 24A.13). Keep a **spare structural kit** (shells, ring, fin set) and a **jig set** so the rebuild is a 10-week task rather than a new project. The campaign Monte-Carlo uses 10 weeks as the base and 5 or 20 as the sensitivity bounds.

## 23A.10 Open items

1. Part numbers and jig dimensions await the CAD drawing set.
2. COTS ratings: ER-150 rating versus 22.9 kg landing mass; HV70 versus DA 26 (BT-01 to BT-05).
3. Engine length (0.55 m versus 0.444 m) and mounting-pad geometry: measure at A1.
4. The 2.5 kg over the 25 kg rule is a mass-thread problem; the build log gives the real number.
5. Cure schedules and layups: structure build instructions (not duplicated here).
6. All times and mass tolerances are proposals for Benny's review.
