---
id: overview
num: 1
title: Overview and honest status
group: Overview
status: draft
blurb: What SSRC-1 Rev F.2 is, the headline numbers, and what does not yet close.
links: [requirements, mass, performance]
---
::key MTOW bill | {{mass.total}}
::key T/D M1.1, 4 km | {{td.h4.m1p1}}
::key Approach speed | {{app.kt}}
::key Wing area | {{geom.wing_area}}
::status The Rev F.2 design (bill {{mass.total}}, 60.7 lb) meets the Mach 1.1 dash point on thrust with a thin margin and fails four other requirements: MTOW against the 55 lb rule, mission fuel against the tank, takeoff speed, and landing roll. The 55 lb (25 kg) rule is not met: the realistic weight after the savings list is about 58 lb, and the engine survey (section 11.7) shows no lighter COTS engine closes the dash. Benny kept all requirements, so this package states the honest weight. It is a design that has not closed, with a defined list of what to change.

## 1.1 The aircraft

SSRC-1 is a single-turbojet canard-delta radio-controlled aircraft for the Boom supersonic prize. Rev F.2 has a 2.5 m fuselage, a delta wing of {{geom.wing_area}}, a canard of {{geom.canard}}, tip fins, a JetCat P1000-PRO engine in the aft body, a belly pod for avionics and FPV, and retractable tricycle gear. It dashes at Mach 1.1 at 3 to 5 km (9,800 to 16,400 ft).

::fig base:package/assets/photos/bell_x1_e52-0670.jpg | Reference photo: the Bell X-1 (aircraft 6063), the first aeroplane to fly supersonic; the SSRC-1 is a much smaller unmanned vehicle chasing the same Mach number. | Credit: NASA (AFRC photo E52-0670), public domain, https://images.nasa.gov/details/E52-0670

## 1.2 What closes and what does not

1. **Dash thrust.** T/D at M1.1 is {{td.h3.m1p1}}, {{td.h4.m1p1}} and {{td.h5.m1p1}} at 3, 4 and 5 km (M1.2: {{td.h3.m1p2}}, {{td.h4.m1p2}}, {{td.h5.m1p2}}). Thin; the coordinator's Monte-Carlo gives only about a 37 % chance of T/D at or above 1 for the dry engine until the thrust rig narrows the thrust uncertainty.
2. **Mass.** {{mass.total}} against {{fuel.cap_rule}}; probability of meeting the rule {{mass.p_le25}} (section 11).
3. **Fuel.** The tank holds {{fuel.tank}}; the six-DOF mission needs 5.4 to 5.9 kg (section 16).
4. **Takeoff and landing.** Approach {{app.kt}}; no-chute roll {{gear.roll}}; six-DOF liftoff near 160 to 170 kt (section 13).
5. **Gust and failure cases.** The nonlinear simulation departs in several failure cases (section 8, 16).

## 1.3 How this package is built

Every number comes from workstream outputs via a fact register (appendix C of the report); a figure or table that cannot be regenerated is a defect. Chapters from workstreams whose text predates Rev F are appended with a visible STALE flag and listed on the status page. A new revision (Rev F.2) is a regeneration: update the workstream outputs, run <code>python3 package/build.py --fetch --all</code>, and read the stale list.

::open Rev F.2 (larger canard toward 0.068 m², a 0.4 m² drag chute, fuel to about 5.2 to 5.5 kg, new gear stations) is in work; this package must be regenerated when it freezes.
