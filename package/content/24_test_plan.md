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
::status The integrated ladder with go/no-go gates is section 24A. This section gathers the procedures the source threads have produced and marks the gaps.

## 24.1 Avionics bench tests

::md avi:avionics_f/BENCH_TESTS.md | avionics bench tests (PR #78)

## 24.2 Landing gear tests

::md pf:gear_f/TEST_PROCEDURES.md | gear test procedures (PR #81 thread, project files)

## 24.3 Ground vibration test

::md base:aeroelastics/GVT_PLAN.md | GVT plan (Rev E)

## 24.4 Thrust rig

The rig test procedure, thresholds and costs are in section 6.3 and in the rig report (propulsion/rig, PR #82). The decision thresholds: T/D reaches 1.00 at 7.9 % below deck net thrust or at a 695 °C EGT cap (Rev E drag at M1.1, 4 km; awaiting rerun for the Rev G dash). The F.2 Phase B plenum is dropped in Rev G; see 24.5.

## 24.5 Engine de-risk gates (Rev G)

Rev G adds two engine tests ahead of the airframe build: gate A, the throttled-inlet afterburner bench, and gate B, the stepped 6 % rating test on a sacrificial P550 with the own controller. Instrumentation, test matrix, pass and stop criteria, burst-margin screen and fallbacks are in section 20.2a (source: customengine/p550 REPORT_P550_DERISK.md, draft Rev A). They are not yet written as numbered procedures like 24.1 to 24.4.

::open GAP: written procedures for gate A and gate B (the pass criteria in 20.2a come from the de-risk report and still need a test lead and a safety review of the burst shield and hot plume).
::open GAP: instrumented-flight data plan (what is logged, how it updates the aero and thrust models).
