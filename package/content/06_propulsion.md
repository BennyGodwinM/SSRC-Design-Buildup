---
id: propulsion
num: 6
title: Propulsion, inlet and nozzle, thrust rig and reheat option
group: Propulsion
status: draft
blurb: JetCat P1000-PRO deck, installed thrust and EGT limit, inlet and duct, thrust rig plan, dash-only afterburner option.
chapters: [propulsion, inlet_nozzle]
links: [performance, mass]
reqs: [R3, R5, R6]
---
::key Net thrust M1.1, 4 km | {{T.h4.m1p1}}
::key CFD drag M1.1, 4 km | {{D.h4.m1p1}}
::key P(T/D ≥ 1) at M1.02, 4 km | {{pr.h4.m1p02}}
::status Thrust is the largest single uncertainty after drag. The model exhaust gas temperature at full thrust is above the data-sheet cap, and capping it removes about 85 N. The thrust rig test has not been run, so the deck thrust is a prediction.

## 6.1 Theory: installed thrust of a single-spool turbojet

Net thrust of a jet engine with fully expanded nozzle is

$$ T = \dot m_a\left[(1+f)V_e - V_0\right] + (p_e - p_0)A_e $$

with <i>V<sub>0</sub></i> the flight speed, <i>V<sub>e</sub></i> the exit speed, <i>f</i> the fuel-air ratio, and <i>p<sub>e</sub></i> and <i>A<sub>e</sub></i> the exit pressure and area [@Mattingly]. Thrust falls with flight speed through ram drag (the <i>V<sub>0</sub></i> term), and rises with inlet ram pressure recovery. The installed thrust is the uninstalled deck thrust multiplied by an installation factor that accounts for inlet pressure recovery, duct loss and nozzle loss; Rev F uses 0.935 and tests 0.90 in the sensitivity.

Inlet total-pressure recovery against Mach for a pitot or external-compression inlet follows the military specification form

$$ \eta_r = 1 - 0.075\,(M_0 - 1)^{1.35} \qquad (M_0 > 1) $$

[@Mattingly], so recovery drops by about 3 % at M1.5 but is within 1 % at the M1.1 design point. The inlet and duct design is in the workstream results below.

## 6.2 Engine and constraints

The engine is the JetCat P1000-PRO, 11.0 kg data-sheet mass [@JetCatP1000]. The bill includes oil premixed in the fuel and shares the engine battery with avionics. The deck models thrust to about ±6 % (1 σ), which is the figure used in the sensitivity of section 12.

::gen perf.thrust_drag | Thrust and CFD drag against Mach at four altitudes (same data as section 12). | analysis/revF_perf.json

## 6.3 Thrust rig and installation

The rig workstream designs a test stand with two load cells in parallel (about 162 Hz, 0.16 % uncertainty), a 0.5 m heat-resistant shroud to protect the aft tube, and thresholds for go and no-go: T/D reaches 1.00 at 7.9 % below deck net thrust or at a 695 °C probe EGT cap (1.4 N per kelvin of cap). The coordinator target is that the rig narrows P(T/D ≥ 1) from the present 37 % dry.

::fig prop:propulsion/rig/figs/fig1_stand_elevation.png | Thrust stand elevation with load cells and shroud. | propulsion/rig (PR #82)
::fig prop:propulsion/rig/figs/fig5_plume_vs_shroud.png | Plume against shroud inner diameter. | propulsion/rig (PR #82)
::fig prop:propulsion/rig/figs/fig6_TD_thresholds.png | Decision thresholds: thrust and EGT cap against T/D. | propulsion/rig (PR #82)

## 6.4 Weight, fuel and Monte-Carlo (propulsion workstream)

The propulsion weight and fuel study samples engine mass, fuel flow, hot-section mass and thrust. Its tornado and Monte-Carlo figures are reproduced here.

::fig prop:propulsion/weight/figs/fig_w1_tornado_td.png | Sensitivity of T/D to propulsion inputs. | propulsion/weight (PR #82)
::fig prop:propulsion/weight/figs/fig_w3_mc_td.png | Monte-Carlo distribution of T/D. | propulsion/weight (PR #82)
::fig prop:propulsion/weight/figs/fig_w2_tornado_fuel.png | Sensitivity of mission fuel. | propulsion/weight (PR #82)

## 6.5 Afterburner (reheat) option

Reheat adds fuel downstream of the turbine. For a fixed nozzle exit area the thrust ratio rises with the ratio of afterburner exit temperature to turbine exit temperature, approximately

$$ \frac{T_{ab}}{T_{dry}} \approx \sqrt{\frac{T_{t,ab}}{T_{t,dry}}} $$

[@Mattingly], so a 1.4× total-temperature rise buys about 1.18× thrust before nozzle-area scheduling. The workstream designs a dash-only reheat module that can be built in an amateur workshop and carries it as an option (about +2.7 kg, T/D 1.41 in the mass thread's accounting). It is not in the baseline mass.

::fig prop:propulsion/reheat/figs/fig_r1_ratio.png | Reheat thrust ratio against temperature ratio. | propulsion/reheat (PR #82)
::fig prop:propulsion/reheat/figs/fig_r3_section.png | Reheat module section. | propulsion/reheat (PR #82)

::open Engine length 0.444 m (vendor table) against 0.55 m modelled.
::open Engine exit and shroud geometry must be measured on the real engine (rig step A0).
::open The workstream chapter below is the Rev E.5 inlet and nozzle work and is flagged stale until rerun on the Rev F.1 pod and fuselage.
