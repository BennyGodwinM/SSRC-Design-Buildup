---
id: propulsion
num: 6
title: Propulsion, inlet and nozzle, thrust rig and reheat option
group: Propulsion
status: draft
basis: F2
blurb: JetCat P1000-PRO cycle theory, installed thrust and EGT limit, inlet recovery, nozzle, thrust uncertainty, rig thresholds, dash-only reheat option.
chapters: [propulsion, inlet_nozzle]
links: [performance, mass, fuel_thermal]
reqs: [R3, R5, R6]
---
::key Net thrust M1.1, 4 km | {{f2.T.h4.m1p1}}
::key CFD drag M1.1, 4 km | {{f2.D.h4.m1p1}}
::key T/D M1.1, 4 km (F.2 CFD drag, deck thrust) | {{f2.td.h4.m1p1}}
::key P(T/D ≥ 1) at M1.1, 4 km, pre-rig prior | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.1.P_TD_ge_1|pct|0}}
::key Engine and installation group in bill | {{f2.mass.engine}}
::status Thrust is the largest uncertainty after drag. The cycle model carries a turbine-exit total temperature {{j:prop:propulsion/deck/p1000_summary.json#calib.d_egt_K|x|0}} K above the probe reading the engine controller limits, and no one has measured that offset. At M1.1 the engine is outside the vendor envelope (M0.9). The deck says T/D {{f2.td.h4.m1p1}} at 4 km; the pre-rig Monte-Carlo says that thrust is a coin toss around the T/D = 1 line. The thrust rig has not been run, so every thrust number here is a prediction. The aircraft is also overweight against the 55 lb rule ({{f2.mass.total}} bill), so reheat (+2.7 kg) is a margin option, not a way to close mass.

## 6.1 Theory: the single-spool turbojet as a Brayton cycle

The JetCat P1000-PRO is a single-spool turbojet with a centrifugal compressor, annular combustor and axial turbine [@JetCatDS]. Using the station numbering of [@Mattingly]: 0 free stream, 2 compressor face, 3 compressor exit, 4 turbine inlet, 5 turbine exit, 9 nozzle exit. In flight the free stream is brought to rest in the inlet with a total-pressure recovery <i>η<sub>r</sub></i>:

$$ T_{t0} = T_0\left(1+\tfrac{\gamma-1}{2}M_0^2\right), \qquad p_{t2} = \eta_r\, p_0\left(1+\tfrac{\gamma-1}{2}M_0^2\right)^{\gamma/(\gamma-1)} $$

The ideal Brayton cycle has thermal efficiency <i>η<sub>th</sub> = 1 − π<sub>c</sub><sup>−(γ−1)/γ</sup></i>, set only by the compressor pressure ratio <i>π<sub>c</sub></i>. The real compressor adds entropy: for an adiabatic efficiency <i>η<sub>c</sub></i> the exit total temperature is

$$ T_{t3} = T_{t2}\left[1+\frac{\pi_c^{(\gamma_c-1)/\gamma_c}-1}{\eta_c}\right] $$

The combustor adds heat at nearly constant pressure (loss <i>π<sub>b</sub></i> about 0.95 to 0.97). With burner efficiency <i>η<sub>b</sub></i>, fuel heating value <i>h<sub>f</sub></i> and the fuel-air ratio <i>f</i>,

$$ f = \frac{c_{p,h}T_{t4}-c_{p,c}T_{t3}}{\eta_b h_f - c_{p,h}T_{t4}} $$

The turbine must drive the compressor and the accessories (shaft efficiency <i>η<sub>m</sub></i>), which fixes its exit temperature:

$$ c_{p,c}(T_{t3}-T_{t2}) = \eta_m (1+f)\,c_{p,h}(T_{t4}-T_{t5}) \quad\Rightarrow\quad T_{t5} = T_{t4} - \frac{c_{p,c}(T_{t3}-T_{t2})}{\eta_m(1+f)\,c_{p,h}} $$

and the turbine pressure ratio follows from <i>η<sub>t</sub></i>. The remaining pressure <i>p<sub>t5</sub></i> is expanded in the nozzle (section 6.3). The net thrust of the whole engine is

$$ F = \dot m_a\left[(1+f)V_9 - V_0\right] + (p_9-p_0)A_9, \qquad \mathrm{TSFC} = \frac{\dot m_f}{F} = \frac{f\,\dot m_a}{F} $$

[@Mattingly; @HillPeterson; @Saravanamuttoo]. The first term is gross thrust, the <i>V<sub>0</sub></i> term is ram drag. Because ram drag grows with speed while gross thrust grows only with <i>p<sub>t5</sub></i>, net thrust falls with Mach at subsonic speed and recovers only when the inlet ram pressure rise lifts the whole cycle (the minimum near M0.4 in the lapse figure below).

::gen prop.brayton | T-s diagram of the calibrated P1000-PRO cycle at the static point, from the deck calibration (η_c, η_t, T4, Tt5 and nozzle pressure ratio from the propulsion deck). Dashed lines are the isentropic compression and expansion for comparison. | propulsion/deck/p1000_summary.json, rig.json

## 6.2 Engine data and the calibrated deck

The engine is the JetCat P1000-PRO. Vendor data (hand-typed from `propulsion/SOURCES.md`): 1,100 N static thrust, 61,500 rpm, pressure ratio 4.0, mass flow 1.8 kg/s, EGT 480 to 750 °C, 11 kg with ECU, pumps, solenoids, filter and starter [@JetCatDS; @JetCatTech2023; @JetCat2024]. The vendor operating envelope is M0.9 and 10,000 m; the dash is at M1.02 to M1.2, outside it.

The propulsion thread's deck (`propulsion/p1000_deck.py`) is a station-by-station cycle calibrated to two vendor points: static thrust and EGT. The calibration returns a compressor efficiency of {{j:prop:propulsion/deck/p1000_summary.json#calib.eta_c|x|2}}, a turbine efficiency of {{j:prop:propulsion/deck/p1000_summary.json#calib.eta_t|x|2}} and a static turbine-inlet temperature of {{j:prop:propulsion/deck/p1000_summary.json#calib.T4_static_C|x|0}} °C. The model's turbine-exit total temperature at the static point is {{j:prop:propulsion/deck/p1000_summary.json#calib.Tt5_static_C|x|0}} °C, while the vendor controller limits a probe reading of 750 °C. The difference, {{j:prop:propulsion/deck/p1000_summary.json#calib.d_egt_K|x|0}} K, is the EGT offset; it is a fitted quantity, not a measurement. The deck is run for a family of 18 flow-exponent and efficiency cases at each flight point (the ensemble) and the baseline is the member that matches static thrust. Installed thrust is the deck value times an installation factor of {{j:prop:propulsion/deck/p1000_summary.json#calib.inst|x|3}} (inlet, duct and shroud losses).

## 6.3 Inlet, ram recovery and nozzle

Inlet total-pressure recovery for a pitot or external-compression inlet follows the military specification fit

$$ \eta_r = 1-0.075\,(M_0-1)^{1.35}\qquad (M_0>1) $$

[@MIL5008B; @Mattingly] (hand-typed from `propulsion/SOURCES.md` S6, whose primary source was not re-read). Recovery is within 1 % at M1.1 and 2.1 % lower at M1.4 than at M1.0. The recovery loss is small; the larger inlet and duct effects are subsonic diffuser loss, the 82 mm duct and spillage [@SeddonGoldsmith]. The corrected mass flow of the engine is <i>ṁ<sub>a</sub>√θ<sub>t2</sub>/δ<sub>t2</sub></i> = constant at fixed corrected speed, so the ram rise p<sub>t2</sub>/p<sub>0</sub> raises air flow and thrust almost in proportion, while the higher <i>T<sub>t2</sub></i> lowers corrected speed and, for a controller that holds EGT, caps thrust.

::gen prop.lapse | Left: bare net flight thrust (deck, lbf) against Mach at four altitudes, with the sea-level deck line. Right: inlet recovery and ram pressure ratio against Mach. | propulsion/deck/rig_predictions.json, p1000_deck_baseline.csv
::anim base:package/assets/anim/td_sweep.gif | Animation (data-driven): thrust and model drag across the dash band M 1.02 to 1.2 as altitude rises from 3 to 6 km; green is thrust surplus. Altitude between the four tabulated values is linearly interpolated. | analysis/revF2_perf.json rows via package/figs_gen/anim.py

The nozzle is choked whenever the nozzle pressure ratio exceeds the critical value <i>((γ+1)/2)<sup>γ/(γ−1)</sup></i>, about 1.85 for hot gas (γ = 1.33). The throat area then fixes the flow:

$$ \dot m = \frac{p_{t5}A_8}{\sqrt{T_{t5}}}\sqrt{\frac{\gamma}{R}}\left(\frac{2}{\gamma+1}\right)^{\frac{\gamma+1}{2(\gamma-1)}} $$

so for a fixed stock nozzle the choked area is the turbine-inlet area of the flow, and the exit stays sonic at static conditions. In flight the NPR rises with ram pressure: the exhaust is under-expanded and the plume is wider than the throat, with an ideal exit-to-throat area ratio of

$$ \frac{A_9}{A_8} = \frac{1}{M_9}\left[\frac{2}{\gamma+1}\left(1+\frac{\gamma-1}{2}M_9^2\right)\right]^{\frac{\gamma+1}{2(\gamma-1)}} $$

[@AndersonCF]. The rig workstream's deck-state throat is {{j:prop:propulsion/rig/out/rig.json#nozzle.d_star_m|m|3}} in diameter ({{j:prop:propulsion/rig/out/rig.json#nozzle.A_star_m2|m2|4}}), choked at NPR {{j:prop:propulsion/rig/out/rig.json#nozzle.NPR_static|x|2}} static. At M1.2 and 4 km the NPR is {{j:prop:propulsion/rig/out/rig.json#plume.6.NPR|x|2}}, the ideal plume diameter {{j:prop:propulsion/rig/out/rig.json#plume.6.d_plume_mm|x|0}} mm, and the jet-shroud inner diameter of 125 mm leaves a ratio of {{j:prop:propulsion/rig/out/rig.json#shroud.ID_over_plume|x|2}} to the widest plume. The tailpipe thrust effect (the shroud sees the jet) is {{j:prop:propulsion/rig/out/rig.json#tailpipe_thrust_N_per_pct|x|1}} N for each percent of pressure loss.

::fig prop:propulsion/rig/figs/fig5_plume_vs_shroud.png | Plume diameter against shroud inner diameter at the rig and flight conditions. | propulsion/rig (PR #82)

## 6.4 The EGT limit and what it costs

The controller trims fuel when the probe EGT reaches its limit, so a thrust deck must be run twice: once without a limit and once with the limit applied. The data sheet allows 750 °C continuous (900 °C for 3 s during start) and the 2024 table quotes 480 to 720 °C [@JetCatTech2023; @JetCat2024]. The two documents disagree and the Monte-Carlo samples both (720 °C with probability 0.4, 750 °C with 0.6; source: propulsion/weight markdown). At M1.1 and 4 km each kelvin of EGT cap is worth {{j:prop:propulsion/rig/out/rig.json#egt_sens_N_per_K_4km|x|1}} N (about 0.3 lbf) of net thrust. The F.2 sensitivity run caps the probe at 695 °C and loses 85 N there; the rig package shows that 695 °C is the cap at which T/D falls to exactly 1.00 at 4 km, with the Rev E drag.

::gen prop.egt | Left: net-thrust shortfall that takes T/D to 1.00 or 1.05 at M1.1. Right: the probe EGT cap that does the same. Both use the Rev E CFD drag in the rig package. | propulsion/rig/out/rig.json thresholds

## 6.5 Results at the dash points

| Altitude | Net thrust M1.1 | CFD drag M1.1 | T/D M1.02 | T/D M1.1 | T/D M1.2 |
|---|---|---|---|---|---|
| 9.8 kft (3 km) | {{f2.T.h3.m1p1}} | {{f2.D.h3.m1p1}} | {{f2.td.h3.m1p02}} | {{f2.td.h3.m1p1}} | {{f2.td.h3.m1p2}} |
| 13.1 kft (4 km) | {{f2.T.h4.m1p1}} | {{f2.D.h4.m1p1}} | {{f2.td.h4.m1p02}} | {{f2.td.h4.m1p1}} | {{f2.td.h4.m1p2}} |
| 16.4 kft (5 km) | {{f2.T.h5.m1p1}} | {{f2.D.h5.m1p1}} | {{f2.td.h5.m1p02}} | {{f2.td.h5.m1p1}} | {{f2.td.h5.m1p2}} |
| 19.7 kft (6 km) | {{f2.T.h6.m1p1}} | {{f2.D.h6.m1p1}} | {{f2.td.h6.m1p02}} | {{f2.td.h6.m1p1}} | {{f2.td.h6.m1p2}} |

Net thrust falls with altitude much more slowly than density, while drag falls with dynamic pressure and so with density: T/D therefore rises with altitude (this is why the best test altitude is 4 to 5 km in section 12). The F.2 thrust is installed and EGT-capped; the propulsion thread's bare deck thrust at M1.1 and 4 km is {{j:prop:propulsion/deck/rig_predictions.json#lim.4000_1.10.0|N|0}}, so the two lines differ by the installation and cap treatment.

## 6.6 Thrust uncertainty: Monte-Carlo and tornado

The propulsion thread samples 400 decks per condition from distributions it wrote down for the unmeasured parameters (source: propulsion/weight markdown, section 4): compressor flow exponent U(1.15, 1.6), compressor efficiency U(0.70, 0.78), static SFC U(0.131, 0.140) kg/N/h, probe EGT limit 720 or 750 °C, EGT offset N(0, 20) K, installation factor N(0.935, 0.025), unit-to-rated thrust N(0.975, 0.015) and CFD drag N(1, 0.06) [@Liljewall; @SobolSens]. The prior is deliberately wide, because nothing has been measured. The thrust model is the dominant uncertainty and the answer to "does the dash close" depends on it:

| Condition | Installed thrust P50 | T/D P10 | T/D P50 | T/D P90 | P(T/D ≥ 1) |
|---|---|---|---|---|---|
| M1.02, 9.8 kft | {{j:prop:propulsion/weight/out/weight.json#mc.3000_1.02.F_inst_P50|N|0}} | {{j:prop:propulsion/weight/out/weight.json#mc.3000_1.02.TD_P10|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.3000_1.02.TD_P50|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.3000_1.02.TD_P90|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.3000_1.02.P_TD_ge_1|pct|0}} |
| M1.02, 13.1 kft | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.02.F_inst_P50|N|0}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.02.TD_P10|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.02.TD_P50|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.02.TD_P90|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.02.P_TD_ge_1|pct|0}} |
| M1.1, 9.8 kft | {{j:prop:propulsion/weight/out/weight.json#mc.3000_1.1.F_inst_P50|N|0}} | {{j:prop:propulsion/weight/out/weight.json#mc.3000_1.1.TD_P10|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.3000_1.1.TD_P50|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.3000_1.1.TD_P90|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.3000_1.1.P_TD_ge_1|pct|0}} |
| M1.1, 13.1 kft | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.1.F_inst_P50|N|0}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.1.TD_P10|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.1.TD_P50|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.1.TD_P90|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.1.P_TD_ge_1|pct|0}} |
| M1.1, 16.4 kft | {{j:prop:propulsion/weight/out/weight.json#mc.5000_1.1.F_inst_P50|N|0}} | {{j:prop:propulsion/weight/out/weight.json#mc.5000_1.1.TD_P10|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.5000_1.1.TD_P50|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.5000_1.1.TD_P90|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.5000_1.1.P_TD_ge_1|pct|0}} |
| M1.2, 13.1 kft | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.2.F_inst_P50|N|0}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.2.TD_P10|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.2.TD_P50|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.2.TD_P90|x|2}} | {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.2.P_TD_ge_1|pct|0}} |

::gen prop.mc | Left: median T/D with P10 to P90 bars against altitude for M1.02, 1.1 and 1.2. Right: P(T/D ≥ 1). Rev E drag, wide pre-rig prior. | propulsion/weight/out/weight.json (PR #82)
::gen prop.tornado | One-at-a-time sensitivity of T/D at M1.1 and 4 km (propulsion thread; base is the deck with Rev E drag). | propulsion/weight/out/weight.json sens_TD

The compressor flow exponent dominates the one-at-a-time sensitivity (T/D falls from the base to {{j:prop:propulsion/weight/out/weight.json#sens_TD.rows.0.hi|x|2}} at 1.6), followed by CFD drag, the installation factor and the EGT terms. The sampled thrust is 8 to 14 % below the bare deterministic deck, because the baseline sits at the optimistic end of the flow-exponent prior and the EGT limit and unit scatter only subtract. The median T/D of about 0.96 at M1.1 and 4 km is therefore a statement of what is unknown, not a forecast; the rig collapses it.

::fig prop:propulsion/weight/figs/fig_w3_mc_td.png | The propulsion thread's own Monte-Carlo T/D distribution figure. | propulsion/weight (PR #82)

::open Two different probabilities appear. The F.2 table gives P(T/D ≥ 1) = {{f2.pr.h4.m1p1}} at M1.1 and 4 km (analysis/revF2_perf.json: model-nominal thrust with CFD drag scatter only); the propulsion Monte-Carlo gives {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.1.P_TD_ge_1|pct|0}} (wide thrust prior, Rev E drag). They measure different things; the rig is what separates them.
::open The rig and propulsion Monte-Carlo use the Rev E CFD drag ({{j:prop:propulsion/rig/out/rig.json#thresholds.1.D_cfd_N|N|0}} at M1.1, 4 km); the F.2 table uses {{f2.D.h4.m1p1}}. The numbers happen to match at that point, but the rig thresholds must be regenerated with the F.2 drag table when the CFD updates.

## 6.7 Thrust rig: prediction thresholds and go/no-go

The rig package sizes a linear-guide carriage reacting on two 500 lbf load cells in parallel, with a natural frequency of {{j:prop:propulsion/rig/out/rig.json#stand.f_n_Hz|x|0}} Hz, a friction share of {{j:prop:propulsion/rig/out/rig.json#stand.friction_frac|pct|2}} and a root-sum-square thrust uncertainty of {{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss|x|1}} N ({{j:prop:propulsion/rig/out/rig.json#thrust_uncert_N.rss_frac|pct|2}} of full scale). The jet hazard zone behind the stand is {{j:prop:propulsion/rig/out/rig.json#hazard.recommended_blast_zone_m|m|0}} for a jet speed of {{j:prop:propulsion/rig/out/rig.json#hazard.V_jet_ms|ms|0}}. Phase A (sea-level static, about ${{j:prop:propulsion/rig/out/costs.json#phaseA|x|0}}) calibrates thrust, EGT offset and fuel flow; Phase B (face conditions that simulate flight, rented air, about ${{j:prop:propulsion/rig/out/costs.json#phaseB_ex_B06|x|0}} excluding the 130 kW high-speed point at an assumed ${{j:prop:propulsion/rig/out/costs.json#B06|x|0}}) reproduces the B-points below.

| Point | Condition | Face total temperature | Predicted gross thrust | Probe EGT |
|---|---|---|---|---|
| B2 | M0.9, 13.1 kft | {{j:prop:propulsion/deck/rig_predictions.json#rig.0.Tt|x|0}} K | {{j:prop:propulsion/deck/rig_predictions.json#rig.0.F|N|0}} | {{j:prop:propulsion/deck/rig_predictions.json#rig.0.egt|x|0}} °C |
| B3 | M1.02, 16.4 kft | {{j:prop:propulsion/deck/rig_predictions.json#rig.1.Tt|x|0}} K | {{j:prop:propulsion/deck/rig_predictions.json#rig.1.F|N|0}} | {{j:prop:propulsion/deck/rig_predictions.json#rig.1.egt|x|0}} °C |
| B4 | M1.1, 16.4 kft | {{j:prop:propulsion/deck/rig_predictions.json#rig.2.Tt|x|0}} K | {{j:prop:propulsion/deck/rig_predictions.json#rig.2.F|N|0}} | {{j:prop:propulsion/deck/rig_predictions.json#rig.2.egt|x|0}} °C |
| B5 | M1.1, 13.1 kft | {{j:prop:propulsion/deck/rig_predictions.json#rig.3.Tt|x|0}} K | {{j:prop:propulsion/deck/rig_predictions.json#rig.3.F|N|0}} | {{j:prop:propulsion/deck/rig_predictions.json#rig.3.egt|x|0}} °C |
| B6 | M1.2, 13.1 kft | {{j:prop:propulsion/deck/rig_predictions.json#rig.4.Tt|x|0}} K | {{j:prop:propulsion/deck/rig_predictions.json#rig.4.F|N|0}} | {{j:prop:propulsion/deck/rig_predictions.json#rig.4.egt|x|0}} °C |
| B7 | M1.2, 9.8 kft | {{j:prop:propulsion/deck/rig_predictions.json#rig.5.Tt|x|0}} K | {{j:prop:propulsion/deck/rig_predictions.json#rig.5.F|N|0}} | {{j:prop:propulsion/deck/rig_predictions.json#rig.5.egt|x|0}} °C |

Each result is marked PASS (within 8 % thrust and 5 % flow), AMBER (8 to 12 %) or RED (above 12 %, or the controller trims rpm) (rule from propulsion/rig markdown section 6). Decisions that follow, from the threshold table in section 6.4: static thrust below 1,045 N (5 % under data sheet) means recalibrate the deck and rerun T/D; a gross-thrust shortfall beyond the tolerated percentage at the design altitude means raising the test altitude or a larger engine; a probe EGT limit that effectively sits under 695 °C at 13.1 kft means moving the dash above 16.4 kft or reducing drag; surge at B5 to B8 means a bleed or ramp inlet.

::fig prop:propulsion/rig/figs/fig1_stand_elevation.png | Thrust stand elevation with load cells and shroud. | propulsion/rig (PR #82)
::fig prop:propulsion/rig/figs/fig6_TD_thresholds.png | Decision thresholds: thrust shortfall and EGT cap against T/D. | propulsion/rig (PR #82)
::fig prop:propulsion/rig/figs/fig3_daq_schematic.png | Data acquisition schematic. | propulsion/rig (PR #82)

## 6.8 Dash-only afterburner (reheat) option

Heat addition downstream of the turbine raises the total temperature from <i>T<sub>t5</sub></i> to <i>T<sub>t7</sub></i>. If the nozzle throat opens in proportion so that the turbine still sees the same back pressure (<i>p<sub>t7</sub>A<sub>8</sub>/√T<sub>t7</sub></i> = constant mass flow), the exit velocity scales as <i>√T<sub>t7</sub></i> and the thrust ratio follows

$$ \frac{F_{ab}}{F_{dry}} \approx \sqrt{\frac{T_{t7}}{T_{t5}}}\ \frac{p_{t7}}{p_{t5}} \qquad \text{(gross thrust, nozzle opened to hold the turbine back pressure)} $$

Heat addition in a constant-area duct at Mach <i>M</i> follows Rayleigh flow, which relates the total temperature and total pressure to their values at thermal choking (<i>M</i> = 1):

$$ \frac{T_t}{T_t^*} = \frac{(\gamma+1)M^2\left[2+(\gamma-1)M^2\right]}{(1+\gamma M^2)^2}, \qquad \frac{p_t}{p_t^*} = \frac{\gamma+1}{1+\gamma M^2}\left[\frac{2}{\gamma+1}\left(1+\frac{\gamma-1}{2}M^2\right)\right]^{\gamma/(\gamma-1)} $$

The total-pressure ratio is the Rayleigh-flow loss plus a 6 % cold (friction and flameholder) loss [@Shapiro; @Mattingly]; at M1.1 and 13.1 kft and 1550 K the reheat thread gets p<sub>t7</sub>/p<sub>t5</sub> = {{j:prop:propulsion/reheat/out/reheat.json#cases.58.pt7_pt5|x|2}} at a duct Mach number of 0.35 at the flameholder. The extra fuel flow depends on burner efficiency <i>η<sub>b</sub></i> and the temperature rise. The reheat workstream models an 8-petal iris nozzle, a V-gutter flameholder and a 20 s heat-sink liner, with ceramic-board hot face and a 0.3 mm IN625 shell [@TJ90Reheat].

| Case: M1.1, 13.1 kft | Dry | T<sub>t7</sub> 1400 K | T<sub>t7</sub> 1550 K | T<sub>t7</sub> 1700 K |
|---|---|---|---|---|
| Net thrust (η<sub>b</sub> 0.8) | {{j:prop:propulsion/reheat/out/reheat.json#cases.55.F_dry|N|0}} | {{j:prop:propulsion/reheat/out/reheat.json#cases.55.F_wet|N|0}} | {{j:prop:propulsion/reheat/out/reheat.json#cases.58.F_wet|N|0}} | {{j:prop:propulsion/reheat/out/reheat.json#cases.61.F_wet|N|0}} |
| Thrust ratio | 1.00 | {{j:prop:propulsion/reheat/out/reheat.json#cases.55.ratio|x|2}} | {{j:prop:propulsion/reheat/out/reheat.json#cases.58.ratio|x|2}} | {{j:prop:propulsion/reheat/out/reheat.json#cases.61.ratio|x|2}} |
| T/D (Rev E drag) | {{j:prop:propulsion/reheat/out/reheat.json#cases.55.TD_dry|x|2}} | {{j:prop:propulsion/reheat/out/reheat.json#cases.55.TD_wet|x|2}} | {{j:prop:propulsion/reheat/out/reheat.json#cases.58.TD_wet|x|2}} | {{j:prop:propulsion/reheat/out/reheat.json#cases.61.TD_wet|x|2}} |
| Reheat fuel flow, kg/s | 0 | {{j:prop:propulsion/reheat/out/reheat.json#cases.55.mf_ab|x|3}} | {{j:prop:propulsion/reheat/out/reheat.json#cases.58.mf_ab|x|3}} | {{j:prop:propulsion/reheat/out/reheat.json#cases.61.mf_ab|x|3}} |

::gen prop.reheat | Left: wet T/D and thrust ratio against reheat temperature at M1.1 and 13.1 kft for three burner efficiencies. Right: module hardware mass stack plus 20 s of fuel. | propulsion/reheat/out/reheat.json, mass.json (PR #82)

Mass and cost, against the baseline: the module weighs {{j:prop:propulsion/reheat/out/mass.json#gross|kg|2}} gross and {{j:prop:propulsion/reheat/out/mass.json#net_vs_dry_shroud|kg|2}} net of the 0.50 kg dry shroud it replaces, plus {{j:prop:propulsion/reheat/out/mass.json#fuel_20s_kg|kg|2}} of fuel for 20 s, {{j:prop:propulsion/reheat/out/mass.json#total_with_fuel|kg|2}} in all; the parts list totals about $1,100 (source: propulsion/reheat markdown section 5). The F.2 Monte-Carlo puts P(T/D ≥ 1) at {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_P_TD_ge_1|pct|0}} with reheat against {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.dry_P_TD_ge_1|pct|0}} dry, for a {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_penalty_kg|kg|1}} mass penalty. Mass is already over the rule ({{f2.mass.total}} bill against 55 lb), so reheat buys dash margin and does not help the mass problem. Three numbers need the rig: burner efficiency, flameholder stability at a duct Mach number of 0.35 and liner life (reheat plan R0 to R6). The reheat thread treats a bare liner as non-viable (it reaches about 1,500 K in 10 s whatever its thickness); the ceramic hot face is what keeps the shell below its limit for 20 s.

::fig prop:propulsion/reheat/figs/fig_r1_ratio.png | Reheat thrust ratio against reheat temperature and efficiency. | propulsion/reheat (PR #82)
::fig prop:propulsion/reheat/figs/fig_r2_thermal.png | Liner wall transient for ceramic and bare shells. | propulsion/reheat (PR #82)
::fig prop:propulsion/reheat/figs/fig_r3_section.png | Reheat module section. | propulsion/reheat (PR #82)

## 6.9 Propulsion mass

The engine group is {{f2.mass.engine}} in the F.2 bill for an 11 kg engine that already includes ECU, pumps, solenoids, filter and starter (JetCat data sheet), so no accessory is double counted. The propulsion thread's bottom-up hot-section design is 1.19 kg against 1.80 kg of bill rows; the F.2 bill already carries the engine group at {{j:prop:propulsion/weight/out/weight.json#engine_group.new_group_kg|kg|2}} per that study. A weigh-on-receipt risk of 0.35 to 0.6 kg stays if the unit weighs 11.35 to 11.6 kg (2024 table). The fuel and tank are in section 15.

::fig prop:propulsion/weight/figs/fig_w1_tornado_td.png | Propulsion thread tornado of T/D. | propulsion/weight (PR #82)
::fig prop:propulsion/weight/figs/fig_w4_tank.png | Tank volume options against the mission need (see section 15). | propulsion/weight (PR #82)

::open Engine length 0.444 m (JetCat 2024 table) against 0.55 m modelled; engine exit and shroud geometry must be measured on the real engine (rig step A0).
::open The vendor envelope is M0.9; the dash is at M1.02 to M1.2. Inlet recovery, ECU behaviour at the higher face temperature and surge are untested (rig Q4, Q5, Q8).
::open Rev E inlet and nozzle chapter below is flagged stale until rerun on the Rev F pod and fuselage.
