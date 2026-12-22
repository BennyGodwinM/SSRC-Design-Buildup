---
id: testplan
num: 24
title: Test procedures and flight test plan
group: Program
status: draft
basis: F2
blurb: Bench tests, gear tests, thrust rig, GVT and the flight-test ladder, as collected from source threads, plus the rc7 gate additions (BT-03 SAS bandwidth gate, engine weigh on receipt, wheel-well coupon, wheel spin test, drag rerun). Gaps marked.
chapters: [test]
links: [test, propulsion, avionics]
---
::status The integrated ladder with go/no-go gates is section 24A (still Rev F.2). This section gathers the procedures the source threads have produced and marks the gaps. Subsections 24.1 to 24.3 are Rev F.2/E material (avionics, gear, GVT); <b>24.4 to 24.6 are updated for Rev G.2 rc7</b> (afterburner gates A and B, nozzle Cv test, and the rc7 gates in 24.6), so the section keeps its basis banner until the bench, gear and GVT procedures are rerun.

## 24.1 Avionics bench tests

::md avi:avionics_f/BENCH_TESTS.md | avionics bench tests (PR #78)

## 24.2 Landing gear tests

::md pf:gear_f/TEST_PROCEDURES.md | gear test procedures (PR #81 thread, project files)

## 24.3 Ground vibration test

::md base:aeroelastics/GVT_PLAN.md | GVT plan (Rev E)

## 24.4 Thrust rig

The rig test procedure, thresholds and costs are in section 6.3 and in the rig report (propulsion/rig, PR #82; Rev E/F.2 basis, P1000). Its decision threshold, T/D reaching 1.00 at 7.9 % below deck net thrust or at a 695 °C EGT cap (Rev E drag at M1.1, 4 km), is a static acceptance test for the engine on the stand and is <b>not the Rev G.2 dash threshold</b> (M1.05 at 8 km, awaiting recomputation on the rc7 drag, booked {{rc5.drag8}} at 8 km). The F.2 Phase B plenum is dropped from Rev G.0; see 24.5. The older thrust-rig test plan (propulsion/thrust_rig_test_plan.md, revision 2, Rev E, P1000) is the template for the static stand and the question list.

## 24.5 Engine de-risk gates (Rev G.2 build-pack procedures, rc7 plan)

Rev G.2 rc7 keeps two engine tests ahead of the airframe build: gate A, the throttled-inlet afterburner bench for the 127 mm ABM-1 burner, and gate B, the stepped 6 % to 8 % rating test on a sacrificial P550 with the own controller. The numbered procedures below are the afterburner thread's build pack (customengine/abm/buildpack, R3.4, 2026-12-22, DRAFT) included from the source files; the reasoning, the decision tree and the cost-model odds are in section 20.2a and 20.2b. Differences from the earlier de-risk report (G.0, REPORT_P550_DERISK.md) are listed in 20.2b: the build pack governs.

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

The module and rig build instructions are 10_MODULE_BUILD.md and 20_RIG_BUILD.md of the same build pack (module build pack $32.6 k, $40.7 k with 25 % contingency; only partly in the rc7 cost bill, section 19). Gate order: the cost model's gate-order study finds the parallel order decides soonest and cheapest but the differences are small (19.4).

## 24.6 Gates added at rc7 (procedures to be written)

These are the checks that the rc7 mass, CG and structure findings added to the ladder. They are listed as gates with their pass criterion; the procedure text for each is a gap (marked) except where an existing procedure above applies.

| Gate | Check | Pass criterion | Source | Risk |
|---|---|---|---|---|
| BT-03 | SAS bandwidth gate: servo bandwidth bench (24.1, BT-03: chirp 0.5 to 30 Hz, 1 deg at the surface, panel inertia) | -3 dB at or above 60 rad/s (9.5 Hz) with phase lag under 45 deg at 10 Hz, target 150 rad/s (BENCH_TESTS.md); the six-DOF landing runs must be shown to assume no more; landing CG range then set from the result | PR #95 addenda, REV_G2_RC7.md update 23:15Z (landing CG 1.573 to 1.594 m is 0.03 to 0.05 m aft of the neutral point 1.544 to 1.556 m) | R25 |
| Engine weigh | Weigh the P550 with ECU, pump, solenoids, filter, spark and EGT probe on receipt | at or below 5.00 kg booked (datasheet GH 4.90 kg + 0.10 kg); the GL variant is 5.305 kg and lowers P(MTOW ≤ 25 kg) by about 10 points | REV_G2_RC7.md (G23 row P01) | R26 |
| BT-06 | Weigh the harness (REV_G2_RC7.md calls this BT-06 weigh; BENCH_TESTS.md lists BT-06 as pack energy, so the harness weigh is not yet a written procedure: source conflict) | at or below the booked harness mass | REV_G2_RC7.md (R7 harness stays) | R01 |
| Wheel-well coupon | Three-coupon test of the wheel-well root doubler; rib move y 0.12 to 0.15 m | doubler at or below the booked 0.075 kg; 0.049 kg is the conditional structure result | REV_G2_RC7.md update 23:15Z item 5 | R28 |
| Wheel spin | Wheel spin test to 36,800 rpm (cost task T38, X11) | no failure at 36,800 rpm; rated 28,300 rpm for the 50 x 20 mm wheel in the CG_TRAVEL d study | cost HANDOFF rc6; CG_TRAVEL.md | R28 |
| Aft skin | FE check of the aft metal skin at Ti 0.30 mm / IN625 0.25 mm and thermocouples on the gate A bench | skin temperature at or below the screening value (about 300 K in flight, 590 K bare-petal quasi-steady); CAD re-gauged | REV_G2_RC7.md (aft skin section) | R27 |
| Drag rerun | Jet-on dash drag at M1.05, 8 km on the CAD skin with the +18.4 mm ABM-1 tail growth and gear d3b (analysis, drag-cut CFD) | k at or below 1.1 keeps P(dash) at {{rc5.dash.k11.a.mid}}; at k 1.24 it is {{rc5.dash.k124.a.mid}} | REV_G2_RC7.md update 23:15Z item 1 | R04 |
| Weigh-in | Weigh the finished aircraft with CG (T41, T41b) | MTOW at or below 25.0 kg with the 0.45 kg landing reserve after approach | cost task T41b | R01 |

::open GAP: procedure text for BT-03 with the loop closed, the engine weigh, the wheel-well coupon and the wheel spin test is not written; the six-DOF runs that set the BT-03 pass value are not in the package.
::open GAP: the aft skin FE check and the CAD re-gauge (Z5, Z6, delete FUS-401 to 403) are CAD and structure actions, not tests.

::open GAP: the gate A and gate B procedures are drafts; they need a test lead and a safety review of the burst shield, containment ring and hot plume before use. The criteria other than efficiency 0.72 are the afterburner thread's choices.
::open GAP: the Mach 0.9 light-off state (inlet 0.45 to 0.55 bar, 6 % rating on first, spark ignition, about 50 % fuel) is in the R3.5 addendum and in section 20.2b but not yet in the numbered Gate A stage 2 matrix included above.
::open GAP: instrumented-flight data plan (what is logged, how it updates the aero and thrust models).
