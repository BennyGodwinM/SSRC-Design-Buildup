---
id: fuel_thermal
num: 15
title: Fuel system and thermal
group: Systems
status: draft
basis: F2
blurb: Fuel flow and mission fuel, tank volume closure, CG shift, aerodynamic heating and the engine bay, with the volume conflict between workstreams shown.
chapters: [fuel_thermal, mission]
links: [mass, propulsion, avionics]
reqs: [R8]
---
::key Tank fuel in the F.2 bill | {{f2.fuel.tank}}
::key Best landed mission burn, six-DOF (source: propulsion/weight markdown) | 5.39 kg
::key Volume needed for the bill fuel, F.2 closure | {{j:base:analysis/revF2_closure.json#volume.required_L_with_3pct_ullage|x|2}} L
::key MTOW at 5.9 kg fuel (F.2 sensitivity) | {{j:base:analysis/revF2_mc_sens.json#fuel_cases.3.mtow_kg|kg|2}}
::status The bill carries {{f2.fuel.tank}} of fuel. The six-DOF mission and the propulsion thread both need more: the mission phases sum to about 5.6 kg and the propulsion thread recommends a 5.5 kg liquid load with a reserve. Every extra 0.5 kg of fuel is 0.5 kg of MTOW, on an aircraft that is already over the 55 lb rule ({{f2.mass.total}} bill). The tank volume also disagrees between workstreams: the F.2 closure says the annulus holds {{j:base:analysis/revF2_closure.json#volume.annulus_L_wall_3mm|x|1}} L at a 3 mm wall, the propulsion thread says {{j:prop:propulsion/weight/out/weight.json#tank.inputs.annulus_0.3_to_1.3_wall3mm_L|x|1}} L on the F.1 fuselage. That conflict has to be resolved with CAD before the fuel number is final.

## 15.1 Theory: fuel flow, mission fuel and tank volume

Fuel flow is thrust times thrust-specific fuel consumption, or equivalently air flow times the fuel-air ratio of section 6.1:

$$ \dot m_f = \mathrm{TSFC}\cdot F = f\,\dot m_a, \qquad m_f = \int_0^{t_f}\dot m_f\,dt $$

The vendor figures (hand-typed from `propulsion/weight` markdown section 2, JetCat documents [@JetCatTech2023; @JetCatDS; @JetCat2024]) are an idle flow of 550 mL/min and a maximum of 2,900 mL/min (2024 table) or 3,200 mL/min (data sheet V1.2). At 0.80 kg/L the idle flow is 550 × 0.80 / 60 = 7.3 g/s, and the data-sheet maximum is 42.7 g/s, consistent with the deck's 0.0416 kg/s at static thrust and its SFC of 0.136 kg/N/h. A turbojet holds rpm at idle, so idle fuel flow falls with the face pressure and the square root of temperature:

$$ \dot m_{f,idle}(h) \approx \dot m_{f,idle,SL}\;\frac{\delta_{t2}}{\sqrt{\theta_{t2}}} $$

(scaling assumed by the propulsion thread, to be measured on the rig). Over the descent and approach segments of the six-DOF profile this makes the idle fuel {{j:prop:propulsion/weight/out/weight.json#idle.scaled_kg|x|2}} kg instead of {{j:prop:propulsion/weight/out/weight.json#idle.const_kg|x|2}} kg at the constant sea-level flow, a saving of {{j:prop:propulsion/weight/out/weight.json#idle.saving_kg|x|2}} kg, from {{j:prop:propulsion/weight/out/weight.json#idle.idle_time_s|x|0}} s of idle.

Tank volume. The liquid to be carried is the fuel plus premixed oil (3 to 5 % per the 2024 table, mass carried in the same tank), and the tank needs ullage for thermal expansion and for the bladder:

$$ V_{tank} = \frac{m_f\,(1+x_{oil})}{\rho_f\,(1-u)}, \qquad \rho_f \approx 0.80\ \mathrm{kg/L}, \quad u \approx 0.03 $$

The volume the airframe can supply is the annular space between the duct (outer diameter <i>D<sub>d</sub></i>) and the skin (inner diameter <i>D<sub>s</sub></i>) over the usable length <i>L</i>, less the bag wall and the shell on each side:

$$ V_{ann} \approx \frac{\pi}{4}\left[(D_s-2t_w)^2 - D_d^2\right] L\,\eta_{pack} $$

The squared wall term is why the usable volume is so sensitive to wall thickness: a few millimetres of bag and shell take a large share of the 10 mm gap (the avionics pod must also share it, section 14).

## 15.2 Mission fuel

The six-DOF baseline (4 km, 12 s dash, the propulsion thread's phase split from `analysis/sixdof/fuel_study.json`) is:

| Phase | Burn |
|---|---|
| Ground start and 30 s idle | {{j:prop:propulsion/weight/out/weight.json#burn_phases.0.kg|kg|2}} |
| Rotate to climb out | {{j:prop:propulsion/weight/out/weight.json#burn_phases.1.kg|kg|2}} |
| Climb to 3,960 m and accelerate to M1.0+ | {{j:prop:propulsion/weight/out/weight.json#burn_phases.2.kg|kg|2}} |
| Dash, 12 s | {{j:prop:propulsion/weight/out/weight.json#burn_phases.3.kg|kg|2}} |
| Decel | {{j:prop:propulsion/weight/out/weight.json#burn_phases.4.kg|kg|2}} |
| Return and descent, idle and part power | {{j:prop:propulsion/weight/out/weight.json#burn_phases.5.kg|kg|2}} |
| Final approach | {{j:prop:propulsion/weight/out/weight.json#burn_phases.6.kg|kg|2}} |
| Flare and rollout | {{j:prop:propulsion/weight/out/weight.json#burn_phases.7.kg|kg|2}} |

::gen prop.fuel_burn | Cumulative mission fuel by phase against the F.2 bill fuel (dashed). | propulsion/weight/out/weight.json (PR #82) and analysis/revF2_closure.json

The phases sum to about 5.6 kg. The propulsion thread takes the best landed burn from the six-DOF study (5.39 kg, hand-typed from its markdown), subtracts the altitude-idle saving, adds a 0.10 kg reserve and 4 % oil, and gets a 5.5 kg liquid load (5.3 kg fuel plus 0.2 kg oil); a 60 s idle reserve lifts it to about 5.96 kg. Against that, the bill has {{f2.fuel.tank}}. The mass consequence is direct (analysis/revF2_mc_sens.json, MTOW with the fuel load changed and nothing else):

| Fuel load | 4.5 kg | 5.0 kg | 5.4 kg | 5.9 kg |
|---|---|---|---|---|
| MTOW | {{j:base:analysis/revF2_mc_sens.json#fuel_cases.0.mtow_kg|kg|2}} | {{j:base:analysis/revF2_mc_sens.json#fuel_cases.1.mtow_kg|kg|2}} | {{j:base:analysis/revF2_mc_sens.json#fuel_cases.2.mtow_kg|kg|2}} | {{j:base:analysis/revF2_mc_sens.json#fuel_cases.3.mtow_kg|kg|2}} |

::gen mass.fuel | MTOW against fuel load. | analysis/revF2_mc_sens.json
::gen prop.fuel_tornado | One-at-a-time sensitivity of mission fuel. Ending the glide with the engine off (an air restart is needed) is the largest single lever; idle time and idle flow come next. | propulsion/weight/out/weight.json sens_fuel (PR #82)

Idle time is the lever: 60 s less saves about 0.4 kg, and shutting the engine down for the glide and airstarting for landing saves about 0.75 kg, but it needs an airstart envelope (the vendor lists air restart with no limits, 25 s after previous operation) and a go-around plan (propulsion thread risk H).

## 15.3 Tank volume closure

::gen prop.tank | Left: usable volume of the F.1 annulus and of shell-bump options (PR #82) against the 4.5 kg and 5.5 kg loads. Right: the Rev F.2 closure annulus volume against bag wall thickness, with the PR #82 annulus point for comparison. | propulsion/weight/out/weight.json, analysis/revF2_closure.json

The propulsion thread's options on the F.1 fuselage (hand-typed from its markdown section 3): the annulus over 0.3 to 1.3 m with a 3 mm wall holds 4.18 L, which is not enough for even the 4.5 kg bill load (6.0 L); a +2 mm shell bump gives 5.43 L, +4 mm 6.71 L, +6 mm 8.01 L, and +5.3 mm closes the 5.5 kg load at a cost of about 10.5 N of drag and 0.013 in T/D (drag per millimetre of bump scaled from the fuel-thermal workstream, an estimate). Other options are weaker: a diffuser half-angle change costs 1.2 % duct recovery, a wing tank adds only about 0.9 kg and a longer fuselage adds almost nothing because the duct fills the body.

The F.2 closure (`analysis/revF2_closure.json`) states a different geometry. It needs {{j:base:analysis/revF2_closure.json#volume.required_L|x|2}} L for the {{f2.fuel.tank}} fuel without ullage ({{j:base:analysis/revF2_closure.json#volume.required_L_with_3pct_ullage|x|2}} L with 3 % ullage) and finds the annulus holds {{j:base:analysis/revF2_closure.json#volume.annulus_L_wall_0mm|x|1}} L with no wall, {{j:base:analysis/revF2_closure.json#volume.annulus_L_wall_3mm|x|1}} L at 3 mm and {{j:base:analysis/revF2_closure.json#volume.annulus_L_wall_6mm|x|1}} L at 6 mm. Its note says the fuel need is not yet verified against a mission fuel calculation. Read against section 15.2, it is not: the need is 5.5 kg, not 5.2.

::open Source conflict on tank volume. The F.2 closure gives {{j:base:analysis/revF2_closure.json#volume.annulus_L_wall_3mm|x|1}} L at a 3 mm wall; PR #82 gives {{j:prop:propulsion/weight/out/weight.json#tank.inputs.annulus_0.3_to_1.3_wall3mm_L|x|1}} L at the same wall on the F.1 fuselage with the engine face at 1.45 m (in Rev E.3 the bag reached 1.6 m). The two use different annulus lengths or duct diameters. CAD must say which is current, with the avionics pod volume ({{j:avi:avionics_f/out/packaging.json#V_install|x|0}} cm³) taken out of the annulus.
::open The F.2 bill fuel ({{f2.fuel.tank}}) is below the six-DOF need (about 5.6 kg) and the propulsion recommendation (5.5 kg liquid). Closing it adds 0.3 to 0.7 kg to MTOW or needs the shutdown-glide or short-pattern levers.
::open Fuel density and oil premix (3 to 5 %, whether the vendor flow figures include the oil) need vendor confirmation; the rig is to measure idle flow, a part-power SFC curve, start fuel and whether quoted flows include oil.

## 15.4 Centre of gravity with burn-off

The fuel is a movable mass. If the fuel centroid is at <i>x<sub>f</sub></i> and the full-fuel CG at <i>x<sub>cg,0</sub></i> with mass <i>m<sub>0</sub></i>, then after burning <i>Δm</i> the CG is

$$ x_{cg} = \frac{m_0 x_{cg,0} - \Delta m\,x_f}{m_0-\Delta m}, \qquad \Delta x_{cg} = \frac{\Delta m\,(x_{cg,0}-x_f)}{m_0-\Delta m} $$

so the CG moves aft if the fuel is forward of the CG, and the static margin at landing is set by the empty-fuel CG. The F.2 closure's baseline (labelled Rev E.1 geometry) gives {{j:base:analysis/revF2_closure.json#results.0.x_cg_full|m|3}} at full fuel and {{j:base:analysis/revF2_closure.json#results.0.x_cg_dash|m|3}} at the dash, a shift of {{j:base:analysis/revF2_closure.json#results.0.x_cg_dash|x|3}} − {{j:base:analysis/revF2_closure.json#results.0.x_cg_full|x|3}} m. The tank is therefore a stability item as well as a mass item; the fuel centroid is an input to the stability analysis in section 8.

::fig base:fuel_thermal/figs/fig1_1_packaging.png | [Rev E] Fuel packaging in the fuselage. | fuel_thermal/ (stale)
::fig base:fuel_thermal/figs/fig2_1_cg_sm.png | [Rev E] CG and static margin against fuel state. | fuel_thermal/ (stale)

## 15.5 Aerodynamic heating and the engine bay

Skin temperature in supersonic flight follows from the adiabatic-wall (recovery) temperature

$$ T_{aw} = T_0\left(1+r\,\frac{\gamma-1}{2}M^2\right), \qquad r \approx \mathrm{Pr}^{1/3}\approx 0.89\ \text{(turbulent)} $$

[@AnderECS; @Schlichting]. With the ISA temperature at 3 km (268.7 K, −4.5 °C), the recovery temperature at M1.1 is 268.7 × (1 + 0.89 × 0.2 × 1.21) = 326 K, which is 53 °C, 58 K above the ambient temperature. At 4 km the same Mach gives 45 °C and at 5 km 37 °C (derived here from ISA, not from a workstream file). The earlier text of this section said "40 °C above ambient"; the computed figure is 58 K above ambient at 3 km, and the absolute temperature is the number that matters for the DJI unit's 40 °C rating [@DJIO4]. Real skin temperatures are lower than <i>T<sub>aw</sub></i> because the skin conducts and radiates and the flight is short; a transient wall calculation is needed to claim less.

::gen prop.skin | Recovery temperature against Mach at three altitudes with the DJI O4 upper limit (40 °C, vendor) and the 52 °C dash skin temperature quoted in the avionics report. | ISA and the recovery-temperature relation above

Engine bay. The engine casing, nozzle and shroud radiate to the skin. In the dash-only reheat option the modelled outer titanium skin reaches {{j:prop:propulsion/reheat/out/thermal.json#with_ceramic.hist.20.skin|x|0}} K at 20 s with the 3 mm ceramic board, and the IN625 shell {{j:prop:propulsion/reheat/out/thermal.json#with_ceramic.hist.20.IN625|x|0}} K, which is why the liner is limited to 20 s per light-up; the aerogel limit is 923 K (hand-typed from the reheat markdown). On the dry engine the rig package limits the Ti shroud wall to 600 °F and IN625 to 1,000 °F (rig markdown section 6, test D2). Heat to the fuel bag is a separate path: jet fuel is heated by the engine-bay wall, so the bag wall and the 10 mm net gap to the duct are part of the tank design. The temperature of the fuel and the vapour pressure at the dash (the engine relief valve is set at 0.4 bar tank pressure per the JetCat data) are not yet analysed.

::fig prop:propulsion/weight/figs/fig_w2_tornado_fuel.png | Propulsion thread tornado of mission fuel. | propulsion/weight (PR #82)
::fig prop:propulsion/weight/figs/fig_w4_tank.png | Propulsion thread tank volume options. | propulsion/weight (PR #82)
::fig base:fuel_thermal/figs/fig3_1_skin_temp.png | [Rev E] Skin temperature against Mach and altitude. | fuel_thermal/ (stale)
::fig base:mission/figs/fig2_fuel_phases.png | [Rev E] Fuel by flight phase. | mission/ (stale)
::fig base:mission/figs/fig6_montecarlo.png | [Rev E] Mission Monte-Carlo. | mission/ (stale)

::open Skin and engine-bay temperatures need a transient thermal run on the F.2 geometry; the DJI unit's 40 °C rating is below the adiabatic-wall estimate at the dash (see section 14).
