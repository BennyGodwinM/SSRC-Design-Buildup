---
id: avionics
num: 14
title: Avionics, servos, power and FPV
group: Systems
status: draft
blurb: Flight computer, air data, servos, packs, DJI FPV with instrument overlay, bench tests.
chapters: [avionics]
links: [sas, mass]
reqs: [R5]
---
::key Avionics group in bill | {{j:base:analysis/revF_budget.json#groups.5.kg|kg|2}}
::status Net avionics mass fell about 0.54 kg against the Rev E.6 rows after COTS substitutions and the added FPV chain. Several savings (HV70-class servos, 21700 packs, DJI unit at skin temperature) are bench-test gated.

## 14.1 Architecture and theory

The architecture is a belly pod carrying the flight controller, GNSS pair, air-data node, receivers and packs, with servos at the canard and elevons. Servo selection is driven by the hinge moment and the loop bandwidth. The hinge moment on a control surface of area <i>S<sub>c</sub></i> and mean chord <i>c̄<sub>c</sub></i> is

$$ H = \tfrac{1}{2}\rho V^2 S_c\,\bar c_c\,C_h, \qquad C_h = C_{h\alpha}\alpha + C_{h\delta}\delta $$

[@Nelson], and the servo must deliver <i>H</i> at the required rate with margin for backlash and the actuator pole. At the dash dynamic pressure the surface loads dominate; at approach the rate limit does. Power is sized from the sum of servo, avionics, FPV and engine-start loads over the mission with a usable-energy margin of 1.07 on the packs.

## 14.2 COTS audit and FPV

The workstream replaced custom items with off-the-shelf parts wherever a part met the need: the air-data node is the one item without a COTS match. An FPV chain (DJI O4 Air Unit Pro on a dorsal fairing, MSP overlay with a ground instrument view) gives the pilot instruments in the video. The link budget gives about 4.7 km range with a 10 dB derate.

::fig avi:avionics_f/figs/fig1_levers.png | Avionics mass levers against the Rev E.6 rows. | avionics_f (PR #78)
::fig avi:avionics_f/figs/fig2_servos.png | Servo candidates against required torque and speed. | avionics_f (PR #78)
::fig avi:avionics_f/figs/fig3_instruments_demo.png | Ground instruments view demonstration. | avionics_f/ground/instruments.py (PR #78)
::fig base:avionics/out/fig1_architecture.png | [Rev E] System architecture. | avionics/out (stale: Rev E.6)

::open DJI unit is rated 40 °C against a 52 °C skin temperature in the dash: needs thermal test or a heat path.
::open Bench tests (BT-01 to BT-04 servos, BT-06 packs, BT-09 FPV thermal) must pass before the levers count.
