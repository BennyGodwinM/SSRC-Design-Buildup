---
id: risks
num: 21
title: Risk register and open issues
group: Program
status: draft
basis: F2
blurb: Eighteen scored risks with likelihood, consequence, mitigation, owner and evidence, a 5x5 risk matrix, and the theory behind the scoring.
chapters: [risks]
links: [test, cost, performance, sixdof]
---
::key Risks scored 15 or higher | R01, R02, R03, R06, R08, R13 (L x C of 15 to 25)
::key MTOW against rule | {{f2.mass.total}} against 55.1 lb (25.0 kg)
::key P(T/D at M1.1 above 1), dry prior | {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.dry_P_TD_ge_1|pct|0}}
::status Six risks are red. The first, R01, is a certainty on current data: the Rev F.2 bill is {{f2.mass.total}} and the Monte-Carlo gives {{f2.mass.p_le25}} probability of 25.0 kg or less, so the 55 lb rule is not met without a rule waiver, a launch-method change or about 2.3 kg of additional cuts. The other red items are fuel against tank, thrust, landing, failure departure without FDI and the supersonic airspace route. The register is a judgement document: likelihoods that come from a model are marked, the rest are assessed and should be reviewed by the project owner.

## 21.1 Theory: risk as likelihood times consequence

A risk is an uncertain event with a probability <i>P</i> and a consequence <i>C</i>; its size is the expected loss

$$ R = P\times C, \qquad \text{programme exposure} = \sum_e P_e\,C_e $$

summed over independent events <i>e</i>. In a quantitative model <i>C</i> is dollars, weeks or kilograms (the cost model in section 19 does this for crashes and rework); at design stage most risks cannot be quantified, so aerospace practice scores both axes on ordinal scales of 1 to 5 and multiplies them, as in the risk matrices of [@MILSTD882E] and the NASA handbook [@NASASEH]. The ordinal product is a ranking aid, not a measurement: it can invert true ordering and gives the same score to a rare disaster and a frequent nuisance [@Cox2008]. This register therefore keeps the two axes visible and ranks by score only within bands. Severity of failure effects is traced bottom-up with failure mode and effects analysis [@MILSTD1629A] in the six-DOF failure runs (section 16).

### Scales

| Score | Likelihood (over the programme to the Boom attempt) | Consequence |
|---|---|---|
| 1 | Rare, under 5 % | Minor: no schedule or rule effect |
| 2 | Unlikely, 5 to 20 % | Moderate: weeks of delay or a few percent cost |
| 3 | Possible, 20 to 40 % | Serious: months of delay or a capability shortfall |
| 4 | Likely, 40 to 70 % | Severe: redesign, or a main goal at risk |
| 5 | Near-certain, over 70 % | Loss of aircraft or engine, rule disqualification or programme stop |

Bands: red 15 and above, amber 8 to 14, teal below 8. Where a model supplies a probability the likelihood is read from it (for example the cost model has {{j:cost:cost/out/results.json#events.p_proof.p|pct|0}} for a proof-test failure and {{j:cost:cost/out/results.json#events.p_gvt.p|pct|0}} for a GVT finding).

### Reducing risk with a test
A test reduces a risk by narrowing the distribution of the uncertain quantity. For thrust, the propulsion thread models the dry-engine T/D at the dash as lognormal with median {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.dry_median|x|2}} and log-sigma {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.sigma_ln_dry|x|3}}, so the chance that T/D reaches 1 is

$$ P(T/D \ge 1) = \Phi\!\left(\frac{\ln m}{\sigma}\right) = \Phi\!\left(\frac{\ln 0.97}{0.092}\right) \approx {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.dry_P_TD_ge_1|pct|0}} $$

A rig run that cuts σ to a few percent moves this probability to near 0 or near 1 depending on where the measured median lands, which is what makes the thrust rig the highest-value test per dollar (section 20). The reheat alternative has median {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_median|x|2}} and passes with probability {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_P_TD_ge_1|pct|0}}, at a mass cost of {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_penalty_kg|kg|1}}, which worsens R01. The mass of the fix is the risk transfer.

## 21.2 Register

| ID | Risk | L | C | Score | Evidence (from data unless stated) | Mitigation | Owner |
|---|---|---|---|---|---|---|---|
| R01 | MTOW above the 25.0 kg Boom rule | 5 | 5 | 25 | Bill {{f2.mass.total}}; P(at most 25.0 kg) {{f2.mass.p_le25}}; MC P50 {{f2.mass.mc_p50}} | Lever ladder (section 11), launch-method decision, rule waiver only by project owner | Mass thread, project owner |
| R02 | Mission fuel exceeds tank | 4 | 4 | 16 | Six-DOF burn {{j:sixdof:analysis/sixdof/fuel_study.json#baseline 4 km, 12 s dash.fuel_burn_kg|kg|2}} (12 s dash at 4 km), tank {{f2.fuel.tank}}; 5 km needs {{j:sixdof:analysis/sixdof/fuel_study.json#5 km, 12 s dash.fuel_burn_kg|kg|2}} | Tank to 5.4 kg, cut idle time on the return, shorter dash | Mission, six-DOF, mass |
| R03 | Thrust below deck, EGT cap | 4 | 4 | 16 | P(T/D at least 1) {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.dry_P_TD_ge_1|pct|0}} dry prior; EGT cap removes 85 N | Thrust rig Phase A, then reheat option | Propulsion |
| R04 | Drag above CFD (pod, fairing, gear bays) | 3 | 4 | 12 | Drag ±12 % moves T/D by 0.28; pod and bays missing from table | CFD of pod and blisters, flight drag calibration | Aero, CFD |
| R05 | Liftoff speed, rotation authority | 4 | 3 | 12 | Six-DOF liftoff {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.1|kt|0}} vs 112 kt gear figure | Larger canard, mains forward, tail bumper | Gear, S&C |
| R06 | Landing roll and flare | 4 | 4 | 16 | Approach {{f2.land.vapp}}; no-chute roll {{gear.roll}}; 71 % of landings inside limits | 0.4 m² chute, flare retune, wind-drift correction | Gear, six-DOF |
| R07 | SAS plant moment mismatch (canard Cmδ, 8× low) | 3 | 4 | 12 | Six-DOF hand-off item 5 | Reconcile with CFD, rerun margins | SAS, six-DOF |
| R08 | Failure departure, no FDI | 3 | 5 | 15 | 6 of 19 injected failures depart | Redundant rate sensing, fault monitor, failure-case redesign | SAS, avionics |
| R09 | Dutch-roll damping at the dash | 3 | 3 | 9 | Open-loop ζ {{j:sixdof:analysis/sixdof/linear_modes.json#9.dr.zeta|x|2}}; closed-loop 0.14 to 0.19 | Yaw gain schedule (Kr off above M0.4), bigger fin | SAS |
| R10 | Flutter, GVT not run | 2 | 5 | 10 | Minimum model ratio {{f2.flutter.min}} against criterion 1.15 (ASSUMED); DLM at Rev E | DLM rerun at F.2, GVT, flight envelope expansion | Aeroelastics |
| R11 | Hot section heats avionics | 3 | 3 | 9 | DJI unit rated 40 °C, skin 52 °C in the dash | Heat path or thermal bench test BT-09 | Avionics, thermal |
| R12 | Structure proof-test failure | 2 | 4 | 8 | Cost model P {{j:cost:cost/out/results.json#events.p_proof.p|pct|0}} | Coupons, FEA rerun at F.2 gauges | Structures |
| R13 | No airspace route for supersonic flight at 4 to 5 km | 4 | 5 | 20 | Cost hand-off: route unknown; lead 12 to 60 weeks modelled; the {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} P(attempt flown) assumes it is granted | Early agreement with a hosting range; Boom 30-day notice | Project owner |
| R14 | Crew hours drive the schedule | 4 | 3 | 12 | Rank correlation of finish date with hours {{j:cost:cost/out/results.json#options.D-F.spearman.0.rho_end|x|2}} | Plan at 20 h/week, shortening scenarios | Cost, project owner |
| R15 | Cost basis mostly assumed | 3 | 3 | 9 | 13 % of the core bill by value sourced, 49 % ASSUMED (F.2 hand-off) | Replace CLASS and ASSUMED rows with quotes | Cost |
| R16 | Airframe or engine loss in test | 4 | 4 | 16 | Cost model (F.2 campaign): mean airframe losses per D-F campaign {{j:cost:cost/out/results.json#options.D-F.losses_mean|x|1}}, Boom attempt flown in {{j:cost:cost/out/results.json#options.D-F.p_success|pct|0}} of runs, engine destroyed given an airframe loss {{j:cost:cost/out/results.json#events.p_engloss.p|pct|0}}, reheat module lost {{j:cost:cost/out/results.json#events.p_abloss.p|pct|0}} | Two airframe sets (baseline), spare engine decision, build review, stage gates in section 24A | Test, manufacturing |
| R17 | CAD and models one revision behind | 4 | 2 | 8 | CAD is Rev F.1 (section 17); the cost model is Rev F.2 | Regenerate CAD at the F.2 freeze; rerun cost after any params change | CAD, cost |
| R18 | Source files disagree | 3 | 2 | 6 | status page conflicts (eval mass, dash mass, params name) | Owners rerun and rename | Package owner |

The scores are assessed. The evidence column quotes a model value where one exists. Likelihoods for R04, R05, R07, R08, R09, R11 and R18 are judgement from the simulation and review findings, not computed probabilities. Owners are workstreams, not named people.

::gen prog.risk_matrix | 5 x 5 risk matrix of the register in 21.2. | register in 21.2; scales in 21.1
::gen prog.risk_rank | Risks ranked by score. | register in 21.2

## 21.3 Reading the register

**Rule and fuel are coupled.** R01 and R02 pull in opposite directions: the six-DOF mission needs 5.0 to 5.4 kg of fuel, and each extra 0.5 kg of fuel adds 0.5 kg to a vehicle that already misses the rule by {{f2.mass.margin}} after the growth allowance (the figure is the margin, so a negative value is a shortfall). The fuel-case table in section 11 shows MTOW rising with the tank. Neither can be closed alone.

**Rig and range first.** R03 and R13 both drive the whole programme and neither has a design fix: the rig narrows thrust uncertainty before airframe money is spent, and the airspace agreement decides whether a Boom attempt is possible at all. Both are early tasks in the plan (T21 and T08).

**Failure departure** (R08) is a design gap, not a margin. The simulation shows that a dead pitch gyro produces a departure; the requirement is redundant sensing or a fail-safe, not a better gain.

## 21.4 Status of the open-issue tracker

The package collects every `::open` item in every section on the status page; the lead and the section owners should close items there rather than here. The conflicts listed on the status page at the time of writing are the eval mass against the F.2 bill, the dash-mass check, and the params name field (R18).

::open The register is the first quantified version; likelihoods marked as judgement should be reviewed by the project owner and the workstream leads, and the register re-scored after the thrust rig and the first subsonic flights.
::open Probabilities from the cost model (proof test, GVT, per-flight loss and repeat rates, engine loss) are themselves judgement values taken from the cost hand-off; they are not statistics, and the campaign model has no common-cause failure, so P(attempt flown) ({{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} modal, {{j:cost:cost/out/results.json#options.D-F.p_success|pct|0}} with rate uncertainty, two airframes) is an upper bound.
::open R16 was re-scored from likelihood 3 to 4 because the Rev F.2 campaign simulation expects more than one airframe loss per campaign; the score is judgement and should be revisited after the first flights.
::open The Rev E flight-test risk chapter (chapter_risks.json) predates the Rev F.2 changes and is not merged into this register.
