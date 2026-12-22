---
id: fuel_thermal
num: 15
title: Fuel system and thermal
group: Systems
status: draft
blurb: Tank packaging, fuel volume and CG, skin temperature, engine bay and avionics heating.
chapters: [fuel_thermal, mission]
links: [mass, propulsion, avionics]
reqs: [R8]
---
::key Tank fuel | {{fuel.tank}}
::status Fuel volume is a problem: the mission needs more fuel than the tank holds, and the fuel centroid and the shell bump needed to fit it move the CG and the drag. Rev F.2 grows the tank to about 5.2 to 5.5 kg with a small shell bump.

## 15.1 Theory

Usable tank volume follows from the bladder and shell geometry; the fuel mass for a given volume is <i>m = ρ<sub>f</sub> V<sub>usable</sub></i> with <i>ρ<sub>f</sub></i> ≈ 0.8 kg/L for Jet-A/kerosene blends with premixed oil. The CG shift as fuel burns is

$$ \Delta x_{cg} = \frac{m_f\,(x_f - x_{cg,0})}{m_0 - \Delta m_f}\ ,\qquad x_{cg} = \frac{m_0 x_{cg,0} - \Delta m_f\,x_f}{m_0 - \Delta m_f} $$

so the static margin and landing CG depend on where the fuel sits. Skin temperature in supersonic flight follows from adiabatic-wall (recovery) temperature,

$$ T_{aw} = T_0\left(1 + r\,\frac{\gamma-1}{2}M^2\right), \qquad r \approx \sqrt[3]{Pr} \ (\text{turbulent}) $$

[@AnderECS]: at M1.1 and 3 km the recovery temperature is about 40 °C above ambient, which is why the avionics and FPV unit have thermal limits to check.

::fig base:fuel_thermal/figs/fig1_1_packaging.png | [Rev E] Fuel packaging in the fuselage. | fuel_thermal/ (stale)
::fig base:fuel_thermal/figs/fig2_1_cg_sm.png | [Rev E] CG and static margin against fuel state. | fuel_thermal/ (stale)
::fig base:fuel_thermal/figs/fig3_1_skin_temp.png | [Rev E] Skin temperature against Mach and altitude. | fuel_thermal/ (stale)
::fig base:mission/figs/fig2_fuel_phases.png | [Rev E] Fuel by flight phase. | mission/ (stale)
::fig base:mission/figs/fig6_montecarlo.png | [Rev E] Mission Monte-Carlo. | mission/ (stale)
::fig base:mission/figs/fig5_sensitivity.png | [Rev E] Mission sensitivity. | mission/ (stale)
::gen mass.fuel | MTOW against fuel load. | analysis/revF_mc_sens.json

::open Fuel volume against the mission need; the Rev F.2 tank change and shell bump drag.
::open Fuel density and oil premix confirmation with the vendor.
