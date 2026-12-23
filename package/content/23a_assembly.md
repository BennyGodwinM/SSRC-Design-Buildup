---
id: assembly
num: 23A
title: Whole-aircraft assembly sequence, weigh-as-you-build and mass properties
group: Program
status: draft
basis: mixed
blurb: Step-by-step build order for a team of 3 in an amateur workshop, hold points, COTS versus made, and mass checkpoints, written for Rev G.2 rc8 (R-lite module, wing-root gear under the d3h6 teardrop fairing with proof gates before build, 4.90 kg fuel load, re-gauged aft skin, 2.57 m fuselage). The F.2 stage table is kept as the worked example of the checkpoint rule.
links: [build, manufacturing, mass, gear]
reqs: [R4]
---
::key Bill, Rev G.2 rc8 | {{rc5.bill_c01}} incl. C01 ({{g2c.c01}}); {{g2c.bill}} ex-C01; P50 MTOW {{g2c.pol.p50}} policy / {{g2c.aud.p50}} audited, P(<= 25 kg) {{g2c.pol.p_le25}} / {{g2c.aud.p_le25}}
::key Fuel load / reheat module / gear plus chute | {{g2c.tank}} / {{g2c.module}} / {{g2c.gear_chute}} (the gear and chute figure is the rc7 group booking; the rc8 gear lever G26 adds +0.025 kg to the bill, REV_G2_RC8_GEAR.md 16:00Z)
::key F.2 reference bill (history) | {{f2.mass.total}}
::status The assembly sequence (A1 to A10, holds H1 to H8, weigh-as-you-build, mass-properties methods) is written against the stage structure of the bill, not against released drawings. For Rev G.2 rc8 (SSRC_REV=G2H) the build differs from the F.2 text in 23A.0: the A3 module is the 127 mm dash afterburner (ABM, {{g2c.module}}, 20 s burn limit), the engine group is booked at 5.00 kg for the JetCat P550 and weighed on receipt (the GL version would add 0.305 kg), the fuel load is {{g2c.tank}}, the aft metal skin is Ti-6Al-4V 0.30 mm with an IN625 0.25 mm tail ring, the pod rim caps are deleted, the fuselage is 2.57 m, and the bill is {{rc5.bill_c01}} including C01. The main gear is the wing-root gear under the teardrop fairing gear_d3h6 (CAD PR 133; part set PR 138): a 1.4 mm sandwich shell bonded over the pivot saddle, a round 16 x 1.5 mm 7075-T6 leg, a 10 mm Ti-6Al-4V rod and a strut MG-106 that carries about 830 N laterally. **Three proofs gate the gear build: the three-coupon wheel-well test, the 830 N lateral leg proof, and the joint stiffness check (above 40 N/mm). None has been run.** **The stage mass table in 23A.6 is the Rev F.2 bill ({{f2.mass.total}}) and is kept as the worked example of the checkpoint rule; it is not a target for the rc8 airframe.** No per-stage rc8 cumulative targets exist yet (there is no per-group rc8 budget file; the rc8 bill is a lever-by-lever delta on rc6), so the rc8 totals above are the only G.2 numbers in this section. FINAL VALUES PENDING: low-speed fairing CFD and six-DOF flare retune (they can change the landing-related checks of A6 and A9, see 23A.0). Layups, moulds and cure cycles are in the structure build instructions; this section only references them.

## 23A.0 Rev G.2 rc8: assembly differences

Sources: docs/revG/REV_G2_RC8_GEAR.md (16:00Z rebooking, authoritative: bill 23.179 kg), structure_rc8/REV_G2_RC8_WINGROOT_STRUCTURE.md (PR #124), cadasm/g2/part_set_rc8/REPORT_RC8_PART_SET.md (PR 138), gear_f (PR #123), avionics_f/G2_RC8_SAS_REQUIREMENTS.md (PR #134). Everything else in 23A.1 to 23A.9 is the F.2 text and its numbers are history unless this table says otherwise.

| Stage | F.2 text below says | Rev G.2 rc8 |
|---|---|---|
| A2 Fuselage and aft skin | F.2 body | 2.57 m body on the CAD part-set skin (skin_G2_long.json, equal to the CFD OML) which does not contain the ABM tail growth (+18.4 mm radius for the 127 mm module; the S41 placeholder of 0.05 kg stands). Aft metal skin: **Ti-6Al-4V 0.30 mm over x 1.85 to 2.45 m plus IN625 0.25 mm over the last 0.12 m, 0.484 kg (1.07 lb)**; the CAD part set still draws 0.40 mm (1.024 kg) and must be re-gauged, else the bill is 0.54 kg low. Pod rim caps (FUS-401 to 403, 0.153 kg) deleted: layout L has no pod. A moulded 0.8 mm deep, 20 mm wide joggle at x 1.74 m takes the saddle band (the 1.2 mm band is mostly outside the teardrop, so its edges are ramped 10:1 with filler, +0.003 kg). Hatch panels FUS-202/203 sit on the pivot saddle region and are relocated or notched (part set, inherited from rc6) |
| A3 Engine and hot section | P1000, engine group 12.34 kg | one JetCat P550 (5.00 kg booked: datasheet 4.9 kg incl. ECU, pump, solenoids, filter, spark and EGT probe, +0.10 kg weighing tolerance; **weigh on receipt**, the GL version is 5.305 kg and is not booked) plus the 127 mm dash afterburner module booked at {{g2c.module}} (light-off at Mach 0.90 to 0.95, 20 s burn limit); the ABM tailpipe sleeve (4 mm fibre + 2 mm aerogel + 0.2 mm shield) replaces the stock 0.5 m tail pipe; weigh and fit-check the module with spark ignition and relight hardware. The ABM is envelope-only in the CAD part set, so the fit check on the real module is the first true check. The ECU and the ABM controller must export RPM, EGT, nozzle position and fuel flow to the flight computer (rc8 flight-code items R1 to R3, PR #134); bench-test that link before A10. The P550 first runs on the stand (gates A and B) |
| A4 Fuel and tank | 5.2 kg fuel, 6.7 L | fuel load {{g2c.tank}} (light-air P90 burn 4.31 kg + 0.45 reserve + 3 % unusable; rc8 six-DOF dash burn P50 / P90 4.03 / 4.40 kg); the tank volume is 6.87 L on the CAD skin, sized for 5.4 kg; reserve in a nose cell at x 0.30 m, burn aft first (the CG curve of 16.0.1 assumes it); tank and duct as one shell (MR1, -0.25 kg) is not drawn, and a leak coupon is open (+0.11 kg if it fails); verify by a measured fill |
| A5 Wing, canard, fins | wing 0.25 m², tip fins | wing {{g2.geom.wing_area}} with x_le 1.6745 m (no wing move: the CG window stays at the baseline); 235 mm straight fixed fins with the aft-only 16-ply patch, no rudders (yaw damping is by the elevons); down fins deleted; the outboard elevon servo does not fit the outboard panel as drawn (y 0.185 m, 1.9 mm bulge, rod through the fin slot): fit check before the wing is closed |
| A6 Gear and chute | forward gear at 1.72 m, 1.84 kg | **wing-root gear under the d3h6 fairing**; the pivot axis is 7 mm over the skin. Hardware: Ti saddle MG-110 with a 50 x 50 x 8 mm pedestal and 13 mm lugs (R3 lug bosses on 4 mm pins, hole position and radius held to ±0.1 mm), doubler MG-114 and the 360 degree band; leg tube 7075-T6 round 16 x 1.5 mm (13 mm bore, hard-anodised) with a 10 mm Ti-6Al-4V rod and gland insert; down-lock strut MG-106 with hard stop MG-113 (carries about 830 N lateral); custom skew-axis retract with KST X10 Pro and 4:1 toggle; 56 mm well cut-out in the lower root skin with the 12-ply doubler and 6-ply rim (MG-117) over x 2.03 to 2.14 m, y 0.06 to 0.18 m; a bonded 0.2 mm PTFE or Kapton wear strip 20 mm wide along the stowed tube path (x 1.74 to 2.05 m) and an uplock preload; sandwich fairing shell (1 ply + 1 mm Rohacell + 1 ply, 1.4 mm, 5 to 6 ribs per side every 0.2 m), forward segment x 1.28 to 1.9 m removable on four M2 nutplates, edge flange bonded with hot-rated film adhesive; chute pack 70 x 18 x 220 mm and a 1,000 lb riser with an aramid section near the exhaust. **Gates before the gear is built: the three root-panel coupons (0.37 x 0.30 m, four-point bending to 125 N m plus 600 N shear) pass; the leg and strut proof at 830 N lateral at the axle (and the 1.0 kN lug pull proof) passes; joint stiffness above 40 N/mm at the axle (47 to 52 N/mm calculated against 32 required) is confirmed. None is done.** Leg tests T5, T6 and T9, the first-article tube proof (100 N m, both planes) and the bench retract cycle precede install |
| A7 Avionics | F.2 set | G.2 firm set; layout L: boards in the annulus, cells in the dorsal spine (+0.066 kg in Y96); X10 elevon and chute-door servos; elevon servo clash checks. The pitch SAS is flight-critical, so BT-03 bandwidth and the servo back-drive test (open) are pass-or-stop items |
| A9 Weigh | against 27.52 kg | against the rc8 bill {{g2c.bill}} ex-C01, with the {{g2c.c01}} C01 contingency (3 % of dry) reserved for checkpoint overruns; the fuel is a load and is weighed separately. CG at the landing state must also be checked (see the pending flare retune below) |

**Gear assembly order** (CAD part set PR 138 sheets MG-101 to MG-119, structure PR #124): bond the band and the pivot doubler MG-114 on the cured shell; bond the well doubler MG-117 inside the lower skin; fit the saddle MG-110 with the pedestal and the pivot bushings MG-116 (spacing at least 0.12 m); install the leg tube, rod, gland, knuckle and wheel; fit the down-lock strut MG-106 with hard stop MG-113 and check toe and axle stiffness (step 6b); fit the drive MG-105; cycle with doors; only then fit the fairing shell over the stowed hardware.

**Fit checks to verify at assembly.** Stowed hardware to shell inner surface (rule: at least 1.0 mm; rc8 CAD values): tube 1.06, wheel 0.89, strut MG-106 0.93, pedestal 0.58, housing 0.35 mm; bushings 1.55 and hub, pawl, stop, rod and gland at least 3.3 mm. Four items are under the 1.0 mm rule. These are build-tolerance risks, not drag numbers: measure each on the real parts with feeler gauges before the shell is bonded. MG-106 needs a 0.5 mm relief at its pivot end (0.46 mm below the OML), and the 16 mm tube is tangent to the OML (0.03 mm above), so it has no margin. Saddle and band lie 0.3 to 1.5 mm outside the teardrop and no CFD has seen them (+2 N booked for the band ring), so keep the 10:1 ramps. Wheel clearances: at least 3 mm vertical each side and 3 mm fore-aft, 4 mm to the spars, brake stopped before retract; tyre growth over 0.2 mm each side beyond nominal is rejected. The swept clearance of the 16 mm tube at the 7 mm axis height must be rerun by the gear thread. Do not run the engine in still air with the gear stowed (skin 150 C on a fan-cooled ground run, PTFE and Al tube limits).

**Pending and not in this table.** The fairing lowers lift at low speed (interim CFD at 126 kt, alpha 6 deg: dCL -0.0305, dCm +0.0145; alpha 10 deg: -0.0363 and +0.0223). FINAL VALUES PENDING: low-speed fairing CFD and six-DOF flare retune. Interim six-DOF landing counts are 14/24 against 17/24 and P90 sink 2.78 against 1.06 m/s, so the landing CG and flare are re-checked at A9 once the retune is done. The CAD bill of the part set (23.209 kg, 213 interfering pairs of 895) still carries rc6 inputs elsewhere and is not reconciled; the rc8 bill above stays authoritative.

::fig pf:cadasm/g2/figs/fig5_growth.png | Optimised skin growth over the frozen master (uniform-equivalent 8.1 mm for the long skin) that gives the 6.87 L usable fuel volume (A2 and A4). | cadasm/g2/figs (CAD thread, Rev G.2)
::fig pf:gear_f/figs/fig5_chute_install.png | Chute canister and hardpoint installation (A6). Rev F figure: the G.2 pack is 70 x 18 x 220 mm and the hardpoint moves to x 1.26 m (gear_fairings_G2.json). | gear_f/figs (history, geometry changed)
::fig pf:gear_f/figs/fig4_main_install.png | Main gear installation on the wing-root frame (A6). Rev F figure; the rc8 mains pivot at the wing root on the saddle at x 1.74 m, fold aft and stow under the d3h6 fairing. | gear_f/figs (history, geometry changed)

## 23A.1 Purpose and rules of the build

This section sets the order in which the airframe is closed up, where the crew stops and inspects (hold points), what is bought and what is made, and when the airframe is weighed against the mass budget. It follows five standing requirements: retractable gear, amateur-workshop manufacture, COTS first, an afterburner as a later option, and FPV with an instrument view. Rule 3.1 of the contest sets the 25 kg (55.1 lb) maximum take-off mass including fuel and gear. The Rev F.2 bill (history) missed it by 2.5 kg before growth (-7.3 lb after growth), so the weigh-as-you-build log has a second purpose: it tells the team early whether the real parts are heavier or lighter than the estimate, so that mass-closure decisions rest on measured numbers.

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
- Weigh the engine group on the stand before installation. Compare to 12.34 kg (Rev F.2 bill engine and installation, P1000; for rc8 compare to the P550 row (5.00 kg, weigh on receipt) plus the module row {{g2c.module}}).

### A4 Fuel system (dry) and tank
- Build the fuel annulus or tank per the fuel thermal chapter. Proof leak test at 3 psi for 15 minutes with water, then dry with warm air. The F.1 annulus held 4.2 L (propulsion PR #82); the Rev F.2 mission needed 5.2 kg of fuel (about 6.7 L at 0.78 kg/L, density assumed); on rc8 the fuel load is {{g2c.tank}} (see 23A.0) and the shell bump must be verified by a measured fill.
- Install lines, filter, pump and the vent. Weigh the dry system (bill minus 5.2 kg fuel).
- **Hold H5a**: leak test passed and recorded; fuel selector and vent checked in all attitudes with the airframe tilted 45 degrees on the cradle.

### A5 Wing, canard, tip fins (H3)
- Bond or bolt per the joint drawings. Set incidence with the jig and digital level to 0.1 deg. Measure canard and wing symmetry by span-wise tape: left and right tip within 0.04 in.
- Check hinge free-play: canard servo horn at the flight ratio, dial indicator at the surface tip (BT-01); accept <= 0.5 deg at the surface, goal 0.3 deg. If it fails, fit DA 26 servos (+0.478 kg).
- **Hold H3**: incidence, dihedral and fin angle tolerance; wing root fastener torque; fin root joint stiffness check by hand deflection (reference value from GVT plan: 67 Hz installed minimum, section 10).

### A6 Retractable gear and chute (H4 part 1)
- Bench-test each leg before install: T5 single-leg drop and T6 200-cycle retract test (gear thread); do not install an unproven leg.
- Install mains and nose per gear thread geometry (F.2 values: mains 1.72 m behind the datum, nose 0.30 m, gear_f/cad_input.json; on rc8 the mains are the wing-root gear under the d3h6 fairing, assembled in the order of 23A.0, with the stations of 13.0.1). Measure and log leg angles in the down and up position.
- Install chute hardpoint, canister and release servo; do the T1 proof and T2 cycle test on the aircraft hardpoint (1.7 kN, 30 s hold).
- Weigh the gear group; compare with 1.84 kg (F.2) or, on rc8, with {{g2c.gear_chute}} for gear plus chute (rc7 group booking; the gear thread's all-in was about 1.81 kg, and the d3h6 shell package is 0.103 kg against 0.108 booked, Ti rod 0.055 kg against 0.026 booked); the fairing shell is weighed separately.

### A7 Avionics, servos, power, harness (H4 part 2)
- Install FPV camera and fairing (layout L has no pod; boards in the annulus, cells in the dorsal spine), receivers, packs, servos and harness per WIRING.md and PACKAGING.md (avionics PR #78).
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

## 23A.6a Rev G.1 stage masses (history; the rc8 bill totals are in the status block above)

The table above is the Rev F.2 bill. On Rev G.2 rc8 the total is {{g2c.bill}} ex-C01 ({{rc5.bill_c01}} including C01) with {{g2c.tank}} of fuel and a margin after policy growth of {{g2c.margin_pol}} against 25 kg; the F.2 bill was {{f2.mass.total}}. The group table below is from the G.1, G.0 and F.2 budget files and is history; it has no rc2c to rc8 column because no per-group budget file exists for those revisions. Stage masses by group, from the G.1 and G.0 bills (cumulative sums are to be re-derived when the bill is frozen; the checkpoint rule above is unchanged):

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

::open Awaiting rerun: the stage table, staircase figure (FIG 23.2) and the dry-mass tolerance bands above are F.2 numbers; the Rev G.2 rc8 staircase (stage-by-stage cumulative) is to be generated from the frozen bill and a per-group rc8 budget (the rc8 bill is a lever-by-lever delta on rc6, not a rebuilt group table).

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
2. COTS ratings: ER-150 rating versus the 20 kg landing mass (G.2; 22.9 kg was F.2) and 24.5 to 25.1 kg at takeoff; HV70 versus DA 26 (BT-01 to BT-05); COTS 25 mm main wheel and the 45 x 8 mm nose tyre load ratings are unpublished.
2a. Gear structure proofs (A6 gates, all open): three-coupon wheel-well test, 830 N lateral leg and strut proof, 1.0 kN lug pull proof, joint stiffness above 40 N/mm, first-article tube proof (100 N m), saddle band 10:1 ramp. The belly stowage fallback is dropped at rc8, so a failed proof means a gear redesign, not a switch. Hardware-to-shell clearances of 0.35 to 0.93 mm (four items) are a build-tolerance risk. CAD to re-gauge the aft skin (Ti 0.30 mm, IN625 0.25 mm) and delete FUS-401 to 403; inlet duct and tank as one shell (MR1) not drawn; outboard elevon servo fit; ABM is envelope-only in the part set. FINAL VALUES PENDING: low-speed fairing CFD and six-DOF flare retune (landing CG and flare check at A9).
3. Engine length (0.55 m versus 0.444 m) and mounting-pad geometry: measure at A1.
4. Mass against the 25 kg rule: the rc8 bill is {{rc5.bill_c01}} including C01 ({{g2c.bill}} ex-C01), P50 MTOW {{g2c.pol.p50}} and P(<= 25 kg) {{g2c.pol.p_le25}} on policy growth ({{g2c.aud.p_le25}} on audited growth); if the engine group is the GL version (+0.305 kg) P(<= 25 kg) falls by about 10 points; the build log gives the real number. The F.2 2.5 kg overshoot is history.
5. Cure schedules and layups: structure build instructions (not duplicated here).
6. All times and mass tolerances are proposals for Benny's review.
