---
id: testplan
num: 24
title: Test procedures and flight test plan
group: Program
status: draft
blurb: Bench tests, gear tests, thrust rig, GVT and the flight-test ladder, as collected from source threads. Gaps marked.
chapters: [test]
links: [test, propulsion, avionics]
---
::status A consolidated Rev F flight-test plan with go/no-go gates is not yet written. This section gathers the procedures the source threads have produced and marks the gaps.

## 24.1 Avionics bench tests

::md avi:avionics_f/BENCH_TESTS.md | avionics bench tests (PR #78)

## 24.2 Landing gear tests

::md pf:gear_f/TEST_PROCEDURES.md | gear test procedures (PR #81 thread, project files)

## 24.3 Ground vibration test

::md base:aeroelastics/GVT_PLAN.md | GVT plan (Rev E)

## 24.4 Thrust rig

The rig test procedure, thresholds and costs are in section 6.3 and in the rig report (propulsion/rig, PR #82). The decision thresholds: T/D reaches 1.00 at 7.9 % below deck net thrust or at a 695 °C EGT cap.

::open GAP: integrated flight-test ladder (taxi, rotation, climb, dash, recovery) with gates tied to the sensitivities of section 12, plus range and airspace approval.
::open GAP: instrumented-flight data plan (what is logged, how it updates the aero and thrust models).
