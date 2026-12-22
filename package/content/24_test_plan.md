---
id: testplan
num: 24
title: Test procedures and flight test plan
group: Program
status: draft
basis: F2
blurb: Bench tests, gear tests, thrust rig, GVT and the flight-test ladder, as collected from source threads. Gaps marked.
chapters: [test]
links: [test, propulsion, avionics]
---
::status The integrated ladder with go/no-go gates is section 24A (still Rev F.2). This section gathers the procedures the source threads have produced and marks the gaps. Subsections 24.1 to 24.3 are Rev F.2/E material (avionics, gear, GVT); <b>24.4 and 24.5 are updated for Rev G.2 rc2c</b> (afterburner gates A and B, nozzle Cv test), so the section keeps its basis banner until the bench, gear and GVT procedures are rerun.

## 24.1 Avionics bench tests

::md avi:avionics_f/BENCH_TESTS.md | avionics bench tests (PR #78)

## 24.2 Landing gear tests

::md pf:gear_f/TEST_PROCEDURES.md | gear test procedures (PR #81 thread, project files)

## 24.3 Ground vibration test

::md base:aeroelastics/GVT_PLAN.md | GVT plan (Rev E)

## 24.4 Thrust rig

The rig test procedure, thresholds and costs are in section 6.3 and in the rig report (propulsion/rig, PR #82; Rev E/F.2 basis, P1000). Its decision threshold, T/D reaching 1.00 at 7.9 % below deck net thrust or at a 695 °C EGT cap (Rev E drag at M1.1, 4 km), is a static acceptance test for the engine on the stand and is <b>not the Rev G.2 dash threshold</b> (M1.05 at 8 km, awaiting recomputation on the rc2c drag). The F.2 Phase B plenum is dropped from Rev G.0; see 24.5. The older thrust-rig test plan (propulsion/thrust_rig_test_plan.md, revision 2, Rev E, P1000) is the template for the static stand and the question list.

## 24.5 Engine de-risk gates (Rev G.2 rc2c procedures)

Rev G.2 rc2c has two engine tests ahead of the airframe build: gate A, the throttled-inlet afterburner bench for the 127 mm ABM-1 burner, and gate B, the stepped 6 % to 8 % rating test on a sacrificial P550 with the own controller. The numbered procedures below are the afterburner thread's build pack (customengine/abm/buildpack, R3.4, 2026-12-22, DRAFT) included from the source files; the reasoning, the decision tree and the cost-model odds are in section 20.2a and 20.2b. Differences from the earlier de-risk report (G.0, REPORT_P550_DERISK.md) are listed in 20.2b: the build pack governs.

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

The module and rig build instructions are 10_MODULE_BUILD.md and 20_RIG_BUILD.md of the same build pack (module build pack $32.6 k, $40.7 k with 25 % contingency; not yet in the cost bill, section 19). Gate order: the cost model's gate-order study finds the parallel order decides soonest and cheapest but the differences are small (19.4).

::open GAP: the gate A and gate B procedures are drafts; they need a test lead and a safety review of the burst shield, containment ring and hot plume before use. The criteria other than efficiency 0.72 are the afterburner thread's choices.
::open GAP: the Mach 0.9 light-off state (inlet 0.45 to 0.55 bar, 6 % rating on first, spark ignition, about 50 % fuel) is in the R3.5 addendum and in section 20.2b but not yet in the numbered Gate A stage 2 matrix included above.
::open GAP: instrumented-flight data plan (what is logged, how it updates the aero and thrust models).
