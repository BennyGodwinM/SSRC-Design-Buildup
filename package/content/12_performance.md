---
id: performance
num: 12
title: Performance, thrust-to-drag and Monte-Carlo pass probability
group: Flight
status: draft
basis: F2
blurb: Excess thrust, T/D at M1.02 to 1.2, uncertainty and sensitivity. Dash works dry at 4 km; margins are thin.
links: [mass, gear]
reqs: [R3]
---
::key T/D at M1.1, 4 km | {{f2.td.h4.m1p1}}
::key Boom pass probability, 3 km | {{f2.mc.pboom3}}
::key Boom pass probability, 4 km | {{f2.mc.pboom4}}
::key Boom pass probability, 5 km | {{f2.mc.pboom5}}
::status The M1.1 dash closes on thrust only with a thin margin at 3 km (T/D {{f2.td.h3.m1p1}}) and moderate margin at 4 and 5 km ({{f2.td.h4.m1p1}}, {{f2.td.h5.m1p1}}). The M1.2 stretch point has nominal T/D of {{f2.td.h3.m1p2}}, {{f2.td.h4.m1p2}} and {{f2.td.h5.m1p2}} at 3, 4 and 5 km, inside the drag uncertainty, so it is not assured. The drag uncertainty alone moves T/D at M1.1 and 4 km from 1.02 to 1.30.

## 12.1 Governing relation

For steady level flight at constant Mach the aircraft can only hold the dash if the net thrust available <i>T</i> exceeds the total drag <i>D</i>. The sustained excess power or the available acceleration follows from

$$ \frac{dV}{dt} = \frac{g}{W}\left(T - D\right) $$

so the ratio T/D above one is a direct measure of how fast the vehicle can accelerate through transonic drag rise, and the margin above one is what remains to climb, turn or tolerate engine and drag uncertainty. A pass at the Boom speed needs a sustained Mach above 1.0 at the test altitude for the required dash [@BoomRules]. Rev F uses T/D of at least 1.0 at M1.1 as the design point and treats M1.02 as the minimum boom speed.

## 12.2 Drag buildup

Drag is the sum of zero-lift drag and lift-dependent drag. At supersonic Mach number the zero-lift drag splits into skin friction, wave drag from volume and from lift, base drag, and installation items (gear bay, avionics pod, fairing):

$$ C_D = C_{D,f} + C_{D,w} + C_{D,base} + C_{D,inst} + C_{D,i}, \qquad C_{D,i} = \frac{C_L^2}{\pi e A\!R} $$

Wave drag of the slender body follows the supersonic area rule: the drag of a body of revolution of length <i>l</i> with cross-section area distribution <i>S(x)</i> is, in slender-body theory,

$$ D_w = -\frac{\rho V^2}{4\pi}\int_0^l\!\!\int_0^l S''(x)\,S''(\xi)\,\ln|x-\xi|\,dx\,d\xi $$

[@Sears; @Haack]. The practical consequence is that the area distribution must be smooth: a fuselage with sharp area changes, like a bluff aft closure, adds several times the minimum wave drag. In the project history a truncated Fourier model of this integral under-predicted boat-tail drag by a factor of four; the CFD table, not the closed-form integral, is the authority in this package.

For lift-dependent drag at low aspect ratio the Jones slender-wing result gives the lift-curve slope <i>C<sub>Lα</sub> ≈ (π/2) A\!R</i> as an upper bound [@Jones], which is why the model is calibrated to CFD and VLM rather than trusted from theory alone.

## 12.3 Inputs and method

- Drag: body-fitted axisymmetric CFD of the aft body, 3-D CFD of the wing, canard and fins (OpenFOAM, rhoCentralFoam with a first-order scheme at M1.2 [@OpenFOAM]), plus increments for the tip fins, the avionics pod and the gear bays. Pod and bay drag from the gear and avionics workstreams are being added; see open items.
- Thrust: JetCat P1000-PRO deck with install loss 0.935 and the EGT limit, evaluated for altitude and Mach by the propulsion workstream [@JetCatP1000; @Mattingly].
- Mass: the dash mass {{f2.mass.dash}} from section 11 (bill minus the fuel burned to the dash).

Each T/D row is evaluated at altitude <i>h</i> and Mach <i>M</i> with density and speed of sound from the standard atmosphere. CFD drag replaces the model drag where a CFD value exists. The Monte-Carlo samples drag (±12 % CFD sigma), thrust (±6 % deck sigma), engine install loss and EGT cap, mass, and control deflection to trim.

::gen perf.td | T/D from the Rev F.2 drag (CFD where available) (solid) and the analytic model (dashed) against altitude. | analysis/revF2_perf.json
::gen perf.thrust_drag | Thrust (solid) and CFD drag (dashed) in lbf against Mach at four altitudes. | analysis/revF2_perf.json

| Altitude | M1.02 | M1.1 | M1.2 |
|---|---|---|---|
| 9.8 kft (3 km) | {{f2.td.h3.m1p02}} | {{f2.td.h3.m1p1}} | {{f2.td.h3.m1p2}} |
| 13.1 kft (4 km) | {{f2.td.h4.m1p02}} | {{f2.td.h4.m1p1}} | {{f2.td.h4.m1p2}} |
| 16.4 kft (5 km) | {{f2.td.h5.m1p02}} | {{f2.td.h5.m1p1}} | {{f2.td.h5.m1p2}} |
| 19.7 kft (6 km) | {{f2.td.h6.m1p02}} | {{f2.td.h6.m1p1}} | {{f2.td.h6.m1p2}} |

At M1.1 and 4 km the net thrust is {{f2.T.h4.m1p1}} against a CFD drag of {{f2.D.h4.m1p1}}.

## 12.4 Results with uncertainty

The Monte-Carlo pass probability asks how often the dynamic simulation reaches the boom Mach for the required time with the sampled thrust, drag and mass. With {{f2.mc.pboom3}} at 3 km, {{f2.mc.pboom4}} at 4 km and {{f2.mc.pboom5}} at 5 km the best test altitude is 4 to 5 km. The runs use a small sample (n = 40 per altitude) so the standard error on each probability is about 0.05 to 0.06; treat the three values as equal within noise.

| Altitude | P(T/D ≥ 1) at M1.02 |
|---|---|
| 3 km | {{f2.pr.h3.m1p02}} |
| 4 km | {{f2.pr.h4.m1p02}} |
| 5 km | {{f2.pr.h5.m1p02}} |

## 12.5 Sensitivity

::gen perf.tdsens | Sensitivity of T/D at M1.1 and 4 km to each driver. | analysis/revF_mc_sens.json

Drag uncertainty dominates: ±12 % in drag, the CFD sigma, moves T/D by 0.28, twice the thrust deck sigma. The EGT limit matters because the model exhaust gas temperature sits above the data-sheet cap at full thrust; capping at 695 °C removes 85 N. That makes the thrust rig test (section 6) the single most valuable measurement for this section.

## 12.6 Approach speed

Approach speed follows from the stall speed <i>V<sub>s</sub></i> at the trimmed maximum lift coefficient:

$$ V_s = \sqrt{\frac{2W}{\rho S C_{L,max}}}, \qquad V_{app} = 1.3\,V_s $$

[@Raymer]. With a trimmed <i>C<sub>L,max</sub></i> of {{f2.land.clmax}} (limited by canard authority, not by wing stall) the stall speed is {{f2.land.vs}} and the approach {{f2.land.vapp}}.

::gen perf.appsens | Sensitivity of approach speed to wing area, CLmax, landing mass and other drivers. | analysis/revF_mc_sens.json

::open Pod, fairing and gear-blister drag are not yet in the CFD table. The sensitivity run shows a 25 N pod-plus-fairing increment moves T/D by about 0.03; the gear bays add 54 N at M1.1, 3 km per the gear report.
::open Six-DOF says the mission needs 5.4 to 5.9 kg of fuel; the F.2 tank ({{f2.fuel.tank}}) is close to but may not reach the end of the profile.
::open Thrust rig test not yet run; EGT and thrust at the dash are deck predictions.
::open Two different probabilities appear in the project. {{f2.pr.h4.m1p1}} (P(T/D at or above 1) at M1.1, 4 km in analysis/revF2_perf.json) is the model-nominal thrust with CFD drag scatter. About 37 % for the dry engine is the pre-rig thrust uncertainty from the propulsion thread (PR #82, propulsion/weight/, engine uncertainty module), which puts a wide prior on the compressor model. Both are shown; the thrust rig is the stated way to narrow the second.
