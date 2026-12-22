---
id: sixdof
num: 16
title: Six-DOF flight simulation
group: Flight
status: draft
blurb: Nonlinear sim with SAS, mission fuel, takeoff, landing, failures and Monte-Carlo. Several results do not close.
links: [performance, gear, sas]
reqs: [R8, R9]
---
::status The simulation is still in progress. Its main findings contradict the thrust-only picture: the 4.5 kg tank cannot fly the full mission, liftoff is pitch-authority limited near 160 to 170 kt, and failure cases depart. The canard pitch moment used in the SAS plant is 8 times lower than the CFD value.

## 16.1 Equations of motion

The simulation integrates the rigid-body equations in body axes with quaternion attitude:

$$ m\left(\dot{\mathbf{v}} + \boldsymbol{\omega}\times\mathbf{v}\right) = \mathbf{F}_{aero} + \mathbf{F}_{thrust} + \mathbf{F}_{gear} + m\,\mathbf{g}, \qquad \mathbf{I}\dot{\boldsymbol{\omega}} + \boldsymbol{\omega}\times\mathbf{I}\boldsymbol{\omega} = \mathbf{M} $$

with aerodynamic coefficients interpolated from the CFD and VLM database as functions of Mach, angle of attack, sideslip and control deflections [@Nelson]. Engine thrust and fuel flow come from the deck, the gear contributes spring-damper and brake forces, and the SAS closes pitch, roll and yaw loops through rate-limited servos. The Monte-Carlo samples thrust, drag, gusts, CG and mass.

## 16.2 Results

::fig sixdof:sixdof/figs/mission.png | Mission time history. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/fuel.png | Fuel burned by phase against the tank. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/resp.png | Step responses. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/bode.png | Loop margins. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/pm.png | Phase margin across the envelope. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/fail.png | Failure cases. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/mc.png | Monte-Carlo outcomes. | sixdof/ (PR #80)

Key findings from the workstream hand-off: the best landed fuel burn is 5.39 kg (5.9 kg with reserve) against the 4.5 kg tank; the idle time on the return and approach (about 230 s) is the gap to the mission thread's estimate. Landing roll without a chute at 125 kt approach is about 2,400 ft, and slower approaches hit the alpha limiter or tail scrape. P(at least 5 s above M1.02) from the Monte-Carlo is 64 %, 75 % and 100 % at 3, 4 and 5 km (this differs from the 82, 92 and 92 % of section 12; the two use different dash definitions).

::open Newer six-DOF numbers on F.1 reported by the coordinator from PR #80: liftoff about 152 kt, mission fuel 5.0 to 5.5 kg, landing with a chute 374 to 513 ft. The hand-typed numbers above are from the earlier hand-off and will be replaced when the report is regenerated.
::open Reconcile the sim canard moment with the CFD value.
::open The Rev F.2 gear stations, drag chute and larger canard change takeoff and landing; rerun.
::open Failure cases depart; yaw term destabilises the loop above M0.4 and is off there.
