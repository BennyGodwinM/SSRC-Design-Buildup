---
id: testplan
num: 24
title: Test procedures and flight test plan
group: Program
status: draft
basis: F2
blurb: Bench tests, gear tests, thrust rig, GVT and the flight-test ladder, as collected from source threads, plus the gates added at rc7 (BT-03 SAS bandwidth, engine weigh on receipt, wheel spin test) and rc8 (830 N lateral proof, 1.0 kN lug pull, joint stiffness, 3-coupon well test, landing reflex check, dead-stick and flameout-abort validation, fairing clearance fit check). Gaps marked.
chapters: [test]
links: [test, propulsion, avionics]
---
::status The integrated ladder with go/no-go gates is section 24A (still Rev F.2). This section gathers the procedures the source threads have produced and marks the gaps. Subsections 24.1 to 24.3 are Rev F.2/E material (avionics, gear, GVT); <b>24.4 to 24.6 are updated for Rev G.2 rc8</b> (afterburner gates A and B, nozzle Cv test, and the rc7 and rc8 gates in 24.6), so the section keeps its basis banner until the bench, gear and GVT procedures are rerun. The gear procedure in 24.2 is the gear thread's Rev F.2 text (oval leg, 18 mm bar); the rc8 leg is a 16 x 1.5 mm round tube with a 10 mm Ti rod under the d3h6 fairing, and its proofs are the rc8 rows of 24.6. The low-speed CFD is final and the landing reflex check in 24.6 now has a pass value.

## 24.1 Avionics bench tests

::md avi:avionics_f/BENCH_TESTS.md | avionics bench tests (PR #78)

## 24.2 Landing gear tests

::md pf:gear_f/TEST_PROCEDURES.md | gear test procedures (PR #81 thread, project files)

## 24.3 Ground vibration test

::md base:aeroelastics/GVT_PLAN.md | GVT plan (Rev E)

## 24.4 Thrust rig

The rig test procedure, thresholds and costs are in section 6.3 and in the rig report (propulsion/rig, PR #82; Rev E/F.2 basis, P1000). Its decision threshold, T/D reaching 1.00 at 7.9 % below deck net thrust or at a 695 °C EGT cap (Rev E drag at M1.1, 4 km), is a static acceptance test for the engine on the stand and is <b>not the Rev G.2 dash threshold</b> (M1.05 at 8 km, re-derived on the rc8 drag: booked {{rc5.drag8}} at 8 km plus the +{{rc8.gear_drag_book}} fairing and the +10 N tail; the six-DOF dash is flat to +40 N of extra drag). The F.2 Phase B plenum is dropped from Rev G.0; see 24.5. The older thrust-rig test plan (propulsion/thrust_rig_test_plan.md, revision 2, Rev E, P1000) is the template for the static stand and the question list.

## 24.5 Engine de-risk gates (Rev G.2 build-pack procedures, rc8 plan)

Rev G.2 rc8 keeps rc7's two engine tests ahead of the airframe build: gate A, the throttled-inlet afterburner bench for the 127 mm ABM-1 burner, and gate B, the stepped 6 % to 8 % rating test on a sacrificial P550 with the own controller. The numbered procedures below are the afterburner thread's build pack (customengine/abm/buildpack, R3.4, 2026-12-22, DRAFT) included from the source files; the reasoning, the decision tree and the cost-model odds are in section 20.2a and 20.2b. Differences from the earlier de-risk report (G.0, REPORT_P550_DERISK.md) are listed in 20.2b: the build pack governs.

### 24.5.1 Gate A: burner test procedure

::md pf:customengine/abm/buildpack/30_GATE_A.md | ABM build pack, 30 Gate A (R3.4)

### 24.5.2 Gate B: rating test procedure

::md pf:customengine/abm/buildpack/40_GATE_B.md | ABM build pack, 40 Gate B (R3.4)

### 24.5.3 Own engine controller

::md pf:customengine/abm/buildpack/50_CONTROLLER.md | ABM build pack, 50 controller (R3.4)

### 24.5.4 Nozzle Cv cold-flow test (the part gate A cannot prove)

::md pf:customengine/abm/buildpack/70_NOZZLE_CV_TEST.md | ABM build pack, 70 nozzle Cv test (R3.4)

### 24.5.5 Rig and module build

::fig pf:customengine/abm/buildpack/figR1_rig.png | Throttled-inlet burner rig (build pack figure R1). | customengine/abm/buildpack (PR #92)
::fig pf:customengine/abm/buildpack/figC1_sequence.png | Reheat arm, light-off and nozzle-release sequence. | customengine/abm/buildpack (PR #92)
::fig pf:customengine/abm/buildpack/figG2_details.png | G.2 module details: liner, gutter, nozzle petals and mounts. | customengine/abm/buildpack (PR #92)

The module and rig build instructions are 10_MODULE_BUILD.md and 20_RIG_BUILD.md of the same build pack (module build pack $32.6 k, $40.7 k with 25 % contingency; only partly in the cost bill, section 19). Gate order: the cost model's gate-order study finds the parallel order decides soonest and cheapest but the differences are small (19.4).

## 24.6 Gates added at rc7 and rc8 (procedures to be written)

These are the checks that the rc7 mass, CG and structure findings and the rc8 wing-root gear, six-DOF and flight-code findings added to the ladder. They are listed as gates with their pass criterion; the procedure text for each is a gap (marked) except where an existing procedure above applies. Pass values marked ASSUMED are the owner thread's thresholds, not derived requirements.

### 24.6.1 Gear and fairing proofs (rc8)

Source: structure_rc8/REV_G2_RC8_WINGROOT_STRUCTURE.md (PR #124, sections 7 and 9), gear_f (PR #123) and cadasm/g2/part_set_rc8 REPORT_RC8_PART_SET.md (draft PR 138). Leg: 7075-T6 round tube 16 x 1.5 mm, 10 mm Ti-6Al-4V rod, strut MG-106, pedestal MG-110 (50 x 50 x 8 mm) with R3 lug bosses on 4 mm pins, pivot axis 7 mm over the skin. None of these tests has run.

| Gate | Check | Pass criterion | Source | Risk |
|---|---|---|---|---|
| Lateral proof | Leg and strut MG-106 loaded laterally at the axle to the 830 N side-load reaction (about 830 N transverse at the strut, about 1.2 kN axial at 45 deg ASSUMED) | no yield, slip or permanent set; strut stays below its buckling load (Pcr 3.76 kN, 8 x 1 mm strut); hard stop MG-113 and latch MG-107 hold | PR #124 section 7 | R30 |
| Lug pull | Pedestal R3 lug boss on its 4 mm pin pulled to 1.0 kN | no net-section, bearing or edge failure at 1.0 kN (calculated net-section margin +2.3 at the 696 N ultimate pivot resultant; edge distance 0.75 D, hole position and radius held to ±0.1 mm) | PR #124 section 9 | R30 |
| Joint stiffness | Axle stiffness measured on the assembled leg, knuckle, pivot and strut joints | above 40 N/mm (47 to 52 N/mm calculated against 32 N/mm required; play and joint compliance are not in the model, ASSUMED) | PR #124 section 7.3 | R30 |
| 3-coupon well test | Three coupons of the wheel-well root and saddle (this replaces the rc7 wheel-well coupon row); includes the saddle corner that FE treats as singular | doubler at or below the booked 0.075 kg (0.049 kg is the conditional structure result, with the rib move y 0.12 to 0.15 m); no core crush or skin failure at the saddle corner; saddle band 10:1 ramp checked | PR #124, REV_G2_RC7.md update 23:15Z item 5 | R28, R30 |
| First-article leg proof | Tube plus rod to 100 N m in both planes; seal breakout and 50 cycles with side load; oval-tube buckling test T19 only if an oval leg returns | no yield at 100 N m; seal breakout and side-load cycling inside the gear thread's limits (values in PR #124 section 7, not copied here) | PR #124 sections 6 and 7 | R30 |
| Fairing fit check | Fit the stowed hardware inside the first d3h6 shell article and measure the clearance to the shell inner surface | at least 1.0 mm for every part (CAD values: housing 0.35, pedestal 0.58, wheel 0.89, MG-106 0.93, tube 1.06 mm); MG-106 relief of 0.5 mm cut; tube not below the OML in the stowed pose; saddle and band proud height recorded for the CFD | PR 138 report | R31 |
| Wear strip | Stowed-path wear strip (0.2 mm PTFE or Kapton, 20 mm wide, x 1.74 to 2.05 m) and uplock preload | no rattle at 28 kPa, no chafe through after the retract cycles of the gear test (ASSUMED criterion) | PR #124 section 9 | R30 |

### 24.6.2 Flight-code validation (rc8)

Source: avionics_f/G2_RC8_SAS_REQUIREMENTS.md (PR #134) and sixdof_g/REPORT_RC8_SIXDOF.md (PR #132). All thresholds are ASSUMED until the bench and six-DOF validation are run.

| Gate | Check | Pass criterion | Source | Risk |
|---|---|---|---|---|
| Landing reflex check (R5) | Six-DOF regression of the flight-code reflex (48 draws, 140 kt concept, minimal flare and chute, light turbulence only) with the final low-speed fairing CFD increments (alpha 6 deg dCL {{rc8.dCL_ls}}, dCm +{{rc8.dCm_ls}}; alpha 10 deg −0.0308 / +0.0195), a HIL saturation-priority check, servo and hinge load at 8 deg symmetric TED, a landing-CG check; wheel-down increment from CFD | 40 of 48 or better inside limits and sink P90 at most 1.4 m/s (simulated 41 of 48 and 1.08 m/s with a 5 deg reflex; 28 of 48 and 3.80 m/s without; 35 of 48 and 1.40 m/s with no fairing) | REPORT_RC8_SIXDOF.md section 8, REV_G2_RC8_LANDING_RECOVERY.md (PR #145), G2_RC8_SAS_REQUIREMENTS.md R5 | R06, R25 |
| Flameout abort | Rig flameout injection (cut gutter fuel at Mach 0.95 and 1.05 inlet conditions) to measure detection delay; HIL replay of the 8 draws with the abort-to-idle rule, then 24 draws; retune the final lateral guidance | 8 of 8 land (already seen in simulation, 1 of 8 without the rule); touchdown offset at most 12 m on all draws (18 m on 3 of 8 today) | PR #134 R2 | R29 |
| Dead-stick pattern | Six-DOF rerun of the 8 draws with the new pattern at the same failure time (2 s into the dash), then 24 draws; sweep failure time (dash, climb, return, 1.5 and 4 km out), windmill drag ±30 %, wind to 10 m/s with light and moderate turbulence, high-key and low-key entries; alpha under 10 deg and speed above 68 m/s along the whole path; then HIL on the flight computer and a flight dead-stick on a subsonic surrogate | 20 of 24 or better land within 12 m of the centerline with sink under 2 m/s (today 0 of 8) | PR #134 R3 | R29 |
| Reheat light-off and expiry | Light-off at Mach 0.95 (Mach 0.90 as fallback) with spark at about 50 % fuel; abort the dash when the 20 s limit expires without Mach 1.02 | six-DOF at +85 N: 18 of 24 hold and land at light-off Mach 0.95 against 9 of 24 at Mach 0.975; expiry abort should recover the two low-thrust draws | PR #134 R1, REPORT_RC8_SIXDOF.md | R03 |
| Engine-out injection (bench) | Unplug the RPM sensor at the controller with the flight computer connected; time the detection; fail while the nozzle is moving | detection within 0.5 s (ASSUMED) with a second-source confirmation | PR #134 R3 | R29 |

### 24.6.3 Gates added at rc7 (still open)

| Gate | Check | Pass criterion | Source | Risk |
|---|---|---|---|---|
| BT-03 | SAS bandwidth gate: servo bandwidth bench (24.1, BT-03: chirp 0.5 to 30 Hz, 1 deg at the surface, panel inertia) | -3 dB at or above 60 rad/s (9.5 Hz) with phase lag under 45 deg at 10 Hz, target 150 rad/s (BENCH_TESTS.md); the six-DOF landing runs must be shown to assume no more; landing CG range then set from the result | PR #95 addenda, REV_G2_RC7.md update 23:15Z (landing CG 1.573 to 1.594 m is 0.03 to 0.05 m aft of the neutral point 1.544 to 1.556 m) | R25 |
| Engine weigh | Weigh the P550 with ECU, pump, solenoids, filter, spark and EGT probe on receipt | at or below 5.00 kg booked (datasheet GH 4.90 kg + 0.10 kg); the GL variant is 5.305 kg (+0.305 kg, unbooked at rc8) and lowers P(MTOW ≤ 25 kg) by about 10 points on the rc7 basis | REV_G2_RC7.md (G23 row P01) | R26 |
| MR1 duct leak | Duct skim leak coupon | no leak; a failure books +0.11 kg | REV_G2_RC8_GEAR.md | R32 |
| BT-06 | Weigh the harness (REV_G2_RC7.md calls this BT-06 weigh; BENCH_TESTS.md lists BT-06 as pack energy, so the harness weigh is not yet a written procedure: source conflict) | at or below the booked harness mass | REV_G2_RC7.md (R7 harness stays) | R01 |
| Wheel spin | Wheel spin test to 36,800 rpm (cost task T38, X11) | no failure at 36,800 rpm; rated 28,300 rpm for the 50 x 20 mm wheel in the CG_TRAVEL d study | cost HANDOFF rc6; CG_TRAVEL.md | R28 |
| Aft skin | FE check of the aft metal skin at Ti 0.30 mm / IN625 0.25 mm and thermocouples on the gate A bench | skin temperature at or below the screening value (about 300 K in flight, 590 K bare-petal quasi-steady); CAD re-gauged | REV_G2_RC7.md (aft skin section) | R27 |
| Drag rerun | Jet-on dash drag at M1.05, 8 km on the CAD skin with the +18.4 mm ABM tail growth and the d3h6 fairing (analysis, drag-cut CFD; net-body d3h6 and the saddle and band included) | gear fairing at or below the booked +{{rc8.gear_drag_book}} (CFD +{{rc8.gear_drag_cfd}} on the true skin); the dash stays flat to +40 N of extra drag | cfd/dragcut/HANDOFF.md (PR #128), REPORT_RC8_SIXDOF.md | R04 |
| Weigh-in | Weigh the finished aircraft with CG (T41, T41b) | MTOW at or below 25.0 kg with the 0.45 kg landing reserve after approach | cost task T41b | R01 |

::open GAP: procedure text for the 830 N lateral proof, the 1.0 kN lug pull, the stiffness measurement and the 3-coupon well test is not written (fixtures, instrumentation, load rates); the gear thread's TEST_PROCEDURES.md in 24.2 predates the rc8 leg. The cost run (PR #136) carries about 550 added person-hours for the fairing development, the revised leg and the proof tests; which cost task holds each proof was not checked.
::open GAP: the landing reflex pass value (40 of 48, P90 sink 1.4 m/s) is the PR #145 regression target, not a measured flight result; the dead-stick pass criterion (20 of 24) is the avionics thread's choice.
::open GAP: procedure text for BT-03 with the loop closed, the engine weigh, the duct leak coupon and the wheel spin test is not written; the six-DOF runs that set the BT-03 pass value are not in the package.
::open GAP: the aft skin FE check and the CAD re-gauge (Z5, Z6, delete FUS-401 to 403) are CAD and structure actions, not tests.

::open GAP: the gate A and gate B procedures are drafts; they need a test lead and a safety review of the burst shield, containment ring and hot plume before use. The criteria other than efficiency 0.72 are the afterburner thread's choices.
::open GAP: the Mach 0.9 light-off state (inlet 0.45 to 0.55 bar, 6 % rating on first, spark ignition, about 50 % fuel) is in the R3.5 addendum and in section 20.2b but not yet in the numbered Gate A stage 2 matrix included above.
::open GAP: instrumented-flight data plan (what is logged, how it updates the aero and thrust models).
