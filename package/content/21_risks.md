---
id: risks
num: 21
title: Risk register and open issues
group: Program
status: draft
basis: G
blurb: Twenty-one scored risks with likelihood, consequence, mitigation, owner and evidence, including the two de-risk gates, the dash probability and the mass probability of Rev G; a 5x5 risk matrix and the theory behind the scoring.
chapters: [risks]
links: [test, cost, performance, sixdof]
---
::key Risks scored 15 or higher | R01, R02, R03, R06, R08, R13, R16, R19, R20 (L x C of 15 to 25)
::key MTOW against rule (Rev G.1) | {{mass.total}} bill against {{fuel.cap_rule}}; margin after growth {{mass.margin}}; P(MTOW ≤ 25 kg) {{mass.p_le25}} (basis F)
::key P(dash) M1.05 at 8 km, none / mid / full Reynolds loss | {{gd.bill.none}} / {{gd.bill.mid}} / {{gd.bill.full}}
::key Joint P(mass ≤ 25 kg and dash), booked | {{gj.bill.none}} / {{gj.bill.mid}} / {{gj.bill.full}} (none / mid / full)
::status The register is re-scored for Rev G (single P550 with reheat and a 6 % rating). Nine risks are red. Two of them are new and are the two de-risk gates of section 20: <b>gate A</b> (afterburner bench, R19) and <b>gate B</b> (engine rating test, R20). The mass probability (R01) stays red: the booked bill is {{mass.total}} but P(MTOW ≤ 25 kg) is {{mass.p_le25}} on the reconciled basis F. The dash probability (R03) is {{gd.bill.mid}} at mid Reynolds loss, but it rests on a reheat gain and a rating that have never run on hardware. Mass and dash multiply to a booked joint of {{gj.bill.mid}} (mid), {{gj.bill.none}} to {{gj.bill.full}} across the Reynolds range; the cost model separately books {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} for a stop at gate A and {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} for flying the Boom attempt with two airframes (ASSUMED gate odds, no mass rule). The register is a judgement document: likelihoods that come from a model are marked, the rest are assessed and should be reviewed by the project owner.

## 21.1 Theory: risk as likelihood times consequence

A risk is an uncertain event with a probability <i>P</i> and a consequence <i>C</i>; its size is the expected loss

$$ R = P\times C, \qquad \text{programme exposure} = \sum_e P_e\,C_e $$

summed over independent events <i>e</i>. In a quantitative model <i>C</i> is dollars, weeks or kilograms (the cost model in section 19 does this for gates, crashes and rework); at design stage most risks cannot be quantified, so aerospace practice scores both axes on ordinal scales of 1 to 5 and multiplies them, as in the risk matrices of [@MILSTD882E] and the NASA handbook [@NASASEH]. The ordinal product is a ranking aid, not a measurement: it can invert true ordering and gives the same score to a rare disaster and a frequent nuisance [@Cox2008]. This register therefore keeps the two axes visible and ranks by score only within bands. Severity of failure effects is traced bottom-up with failure mode and effects analysis [@MILSTD1629A] in the six-DOF failure runs (section 16).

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
A test reduces a risk by narrowing the distribution of the uncertain quantity. In Rev G the uncertain quantities are the <b>reheat gain realised</b> (modelled triangular 0.75, 0.92, 1.08 of the cycle gain) and the <b>rating realised</b> (thrust ×1.0 to ×1.12). The dash probability at Mach 1.05 and 8 km is then P(T/D ≥ 1) = {{gd.bill.none}} / {{gd.bill.mid}} / {{gd.bill.full}} for no / mid / full compressor Reynolds-index loss (engine_survey/out/revG_mc.json), and it is the product of two probabilities that can each be measured: the bench measures the first and the rating test the second. If <i>g</i> is the realised gain scale (1.0 = model) and <i>r</i> the realised rating, the dash probability is a monotone function of both,

$$ P_{dash}(g, r) = P\bigl(T/D(g, r, \theta) \ge 1\bigr), \qquad \theta = \text{(drag, installation, Reynolds loss)}, $$

and a measurement that fixes <i>g</i> or <i>r</i> moves the probability toward 0 or 1 depending on where the measurement lands. The P550 de-risk report (customengine/p550, REPORT_P550_DERISK.md, hand-typed) tabulates the joint at Mach 1.05 and 9 km against <i>g</i> and <i>r</i> using its own mass distribution (P(MTOW ≤ 25 kg) of 88 %, which is <b>not</b> the reconciled basis F; see the conflict in 21.4):

| Reheat gain scale (burner efficiency / 0.80) | no rating | +4 % | +6 % |
|---|---:|---:|---:|
| 0.6 | 2 % | 25 % | 47 % |
| 0.8 | 14 % | 55 % | 76 % |
| 1.0 | 38 % | 79 % | 85 % |
| 1.2 | 63 % | 86 % | 88 % |

The thresholds that follow are gate A (go at gain scale 0.9 or more, which is burner efficiency 0.72 or more; amber 0.64 to 0.72; stop below 0.64) and gate B (full 6 % rating go; 4 % fallback; none stops the COTS route). The shape of the table, not the absolute level, is the evidence here: each 0.1 of gain scale is worth about 14 points of joint at no rating, and the rating is worth 40 to 50 points at the low end. These two measurements are the highest-value tests per dollar in the program (section 20).

<b>Rev F.2 comparison.</b> The F.2 propulsion thread modelled the dry P1000 T/D at the dash as lognormal with median {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.dry_median|x|2}} and log-sigma {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.sigma_ln_dry|x|3}}, so P(T/D ≥ 1) = Φ(ln m / σ) was {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.dry_P_TD_ge_1|pct|0}} for the dry engine and {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_P_TD_ge_1|pct|0}} for a reheat alternative at a mass cost of {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_penalty_kg|kg|1}}. Rev G chose the reheat route and moved the dash to 8 to 9 km, so the mass of the fix is now carried in the bill and the risk is transferred to the two gates.

## 21.2 Register

| ID | Risk | L | C | Score | Evidence (from data unless stated) | Mitigation | Owner |
|---|---|---|---|---|---|---|---|
| R01 | MTOW above the 25.0 kg Boom rule (mass probability) | 5 | 5 | 25 | Rev G.1 bill {{mass.total}}, margin after growth {{mass.margin}}; basis F P50 {{mass.mc_p50}}, P(at most 25.0 kg) {{mass.p_le25}} (retired basis A: {{mb.A.p_le25}}); G.0 bill {{g0.mass.total}}, P {{g0.mass.p_le25}}; F.2 reference {{f2.mass.total}} | Lever tracker (section 11B), weigh parts on receipt, M5 module if burner efficiency allows; rule waiver only by project owner | Mass thread, project owner |
| R02 | Mission fuel exceeds tank | 4 | 4 | 16 | Six-DOF burn {{j:sixdof:analysis/sixdof/fuel_study.json#baseline 4 km, 12 s dash.fuel_burn_kg|kg|2}} (12 s dash at 4 km, F.1/F.2 six-DOF), tank {{fuel.tank}}; 7.08 L needed against a 4.74 L annulus (REV_G1.md, hand-typed) | Shell bump or swell GP1, shorter dash, close-in racetrack fuel | Mission, six-DOF, mass |
| R03 | Dash probability: P(T/D ≥ 1) at M1.05, 8 km rests on unmeasured reheat gain and rating | 3 | 5 | 15 | P(dash) {{gd.bill.none}} / {{gd.bill.mid}} / {{gd.bill.full}} (none / mid / full Reynolds loss); {{g.pdash.1p05.h9}} at 9 km; model only, no hardware; the cost model's base dash chance is 0.76 (hand-off) | Gates A and B (R19, R20), then thrust rig and drag calibration; Reynolds-index loss measured on the bench | Propulsion |
| R04 | Drag above CFD (pod, fairing, gear bays, P550 body) | 3 | 4 | 12 | Drag ±12 % moves T/D at M1.1, 4 km between {{j:base:analysis/revG1_mc_sens.json#sens_td.0.lo|x|2}} and {{j:base:analysis/revG1_mc_sens.json#sens_td.0.hi|x|2}}; no CFD of the P550 body; any external item above 20 N costs about 5 points of joint (11B) | CFD of pod and blisters, flight drag calibration | Aero, CFD |
| R05 | Liftoff speed, rotation authority | 4 | 3 | 12 | Six-DOF liftoff {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.1|kt|0}} vs 112 kt gear figure (F.1 six-DOF, awaiting rerun) | Larger canard, mains forward, tail bumper | Gear, S&C |
| R06 | Landing roll and flare | 4 | 4 | 16 | Chain approach {{land.vapp}}; no-chute roll {{gear.roll}} (gear PR #81, F.2 gear); 71 % of landings inside limits (F.1 six-DOF) | 0.4 m² chute, flare retune, wind-drift correction | Gear, six-DOF |
| R07 | SAS plant moment mismatch (canard Cmδ, 8× low) | 3 | 4 | 12 | Six-DOF hand-off item 5 (F.1) | Reconcile with CFD, rerun margins | SAS, six-DOF |
| R08 | Failure departure, no FDI | 3 | 5 | 15 | 6 of 19 injected failures depart (F.1 six-DOF) | Redundant rate sensing, fault monitor, failure-case redesign | SAS, avionics |
| R09 | Dutch-roll damping at the dash | 3 | 3 | 9 | Open-loop ζ {{j:sixdof:analysis/sixdof/linear_modes.json#9.dr.zeta|x|2}}; closed-loop 0.14 to 0.19 (F.1 six-DOF; dash is now M1.05 at 8 to 9 km, awaiting rerun) | Yaw gain schedule (Kr off above M0.4), bigger fin | SAS |
| R10 | Flutter, GVT not run | 2 | 5 | 10 | Chain minimum ratio {{flutter.min}} against criterion 1.15 (ASSUMED), no DLM on the Rev G wing | DLM rerun on Rev G, GVT, flight envelope expansion | Aeroelastics |
| R11 | Hot section and reheat duct heat avionics and structure | 3 | 3 | 9 | DJI unit rated 40 °C, skin 52 °C in the F.2 dash; reheat liner target below 1,250 K, shell below 700 K on the bench (DERISK report) | Heat path, thermal bench test BT-09, liner thermocouples on the bench | Avionics, thermal |
| R12 | Structure proof-test failure | 2 | 4 | 8 | Cost model P {{j:cost:cost/out/results.json#events.p_proof.p|pct|0}} | Coupons, FEA rerun at Rev G gauges | Structures |
| R13 | No airspace route for supersonic flight (and a 9 km range approval) | 4 | 5 | 20 | Cost hand-off: route unknown; lead 12 to 60 weeks modelled; the {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} P(attempt flown) assumes it is granted | Early agreement with a hosting range; Boom 30-day notice | Project owner |
| R14 | Crew hours drive the schedule | 4 | 3 | 12 | Rank correlation of finish date with hours {{j:cost:cost/out/results.json#options.G-F.spearman.0.rho_end|x|2}} (G-F) | Plan at 20 h/week; order the second airframe after gate A | Cost, project owner |
| R15 | Cost basis mostly assumed | 3 | 3 | 9 | About 10 % of the G.0 bill by value sourced, 61 % ASSUMED (hand-off); P550 price $14 k ASSUMED | Replace CLASS and ASSUMED rows with quotes | Cost |
| R16 | Airframe or engine loss in test | 4 | 4 | 16 | Cost model (G.0 campaign): mean airframe losses per G-F campaign {{j:cost:cost/out/results.json#options.G-F.losses_mean|x|1}}, Boom attempt flown in {{j:cost:cost/out/results.json#options.G-F.p_success|pct|0}} of runs, engine destroyed given an airframe loss {{j:cost:cost/out/results.json#events.p_engloss.p|pct|0}}, reheat module lost {{j:cost:cost/out/results.json#events.p_abloss.p|pct|0}} | Two airframe sets, spare engine decision, build review, stage gates in section 24A | Test, manufacturing |
| R17 | CAD and models one revision behind | 4 | 2 | 8 | CAD is Rev F.1 (section 17); cost is Rev G.0; mass chain is Rev G.1 | Regenerate CAD at the Rev G freeze; rerun cost after any params change | CAD, cost |
| R18 | Source files disagree | 3 | 2 | 6 | status page conflicts (eval mass, dash mass, params name; the de-risk report's 88 % mass probability against basis F) | Owners rerun and rename | Package owner |
| R19 | **Gate A fails: afterburner bench shows burner efficiency below 0.64 (stop) or 0.64 to 0.72 (amber)** | 3 | 5 | 15 | Cost model books stop {{j:cost:cost/out/results.json#events.g_stop.p|pct|0}} and amber {{j:cost:cost/out/results.json#events.g_amber.p|pct|0}} (ASSUMED); the reheat gain is modelled at 0.75 to 1.08 of the cycle value and never measured; stop below gain scale 0.8 means the joint falls under 76 % even with the full rating (DERISK) | Burner bench on the throttled-inlet stand before any airframe is built; airframe tasks wait for gate A; M6 liner as baseline | Propulsion, test |
| R20 | **Gate B fails: 6 % rating not realised (4 % or none)** | 4 | 4 | 16 | Cost model books 4 % at {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}} (dash chance ×0.93) and none at {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}} (×0.45); burst margin of the P550 wheel unknown (titanium about 1.26, aluminium about 1.10 at +6 %, ASSUMED screen in the DERISK report); a 28 kPa dynamic-pressure cap | Stepped rating test on the sacrificial P550 behind a burst shield; weigh and identify the wheel; cap at 4 % if aluminium; fall back to M1.03 | Propulsion, test |
| R21 | Own engine controller will not run the P550 sensors and pump | 3 | 4 | 12 | Cost model {{j:cost:cost/out/results.json#events.p_ctrl.p|pct|0}} (ASSUMED); the stock controller is locked | Controller bench spin-up on the first sacrificial engine (months 6 to 9 in the DERISK plan); rework delay {{j:cost:cost/out/results.json#dist.d_ctrl.lo|x|0}} to {{j:cost:cost/out/results.json#dist.d_ctrl.hi|x|0}} weeks | Avionics, propulsion |

The scores are assessed. The evidence column quotes a model value where one exists. Likelihoods for R04, R05, R07, R08, R09, R11, R18 and the gate risks R19 to R21 are judgement (R19 to R21 come from ASSUMED cost-model gate odds) from the simulation and review findings, not computed probabilities. Owners are workstreams, not named people.

::gen prog.risk_matrix | 5 x 5 risk matrix of the register in 21.2. | register in 21.2; scales in 21.1
::gen prog.risk_rank | Risks ranked by score. | register in 21.2

## 21.3 Reading the register

**Mass and dash multiply.** R01 and R03 are independent-looking but jointly decide whether the vehicle is both legal and capable. On the booked numbers the joint is {{gj.bill.none}} / {{gj.bill.mid}} / {{gj.bill.full}} (none / mid / full Reynolds loss, independence assumed, docs/revG/MASS_BASIS.md); it rises to {{gj.fins.mid}} (mid) with the firm structure input and the down fins out and to {{gj.m5.mid}} if the short M5 module is proven, which is why gate A is also a mass gate. The retired basis A gave {{gjA.bill.mid}} (mid) and should not be quoted.

**Gates before airframes.** R19 and R20 are the two tests that decide whether the Rev G route is real. Both are cheap compared with an airframe (the cost model books the burner bench and the sacrificial P550 in the Afterburner and Propulsion groups, section 19), and both can end the program or shrink the dash capability. The cost plan therefore makes the airframe build wait for gate A and the integration wait for gate B. A stop at gate A costs about ${{j:cost:cost/out/results.json#options.G-F.cost.p10|int|0}} (the P10 of the cost distribution) against a P50 of ${{j:cost:cost/out/results.json#options.G-F.cost.p50|int|0}} for the campaign.

**Rule and fuel are coupled.** R01 and R02 pull in opposite directions: the six-DOF mission needs 5.4 to 6.0 kg of fuel against a {{fuel.tank}} tank (docs/revG/MASS_BASIS.md), and each extra 0.5 kg of fuel adds 0.5 kg to a vehicle whose margin after growth is {{mass.margin}} (a negative value is a shortfall). The tank-cut rows of 11B.7 are not credible levers until the racetrack fuel lands.

**Rig and range first.** R13 drives the whole programme and has no design fix: the airspace agreement decides whether a Boom attempt is possible at all, and a 9 km dash needs its own approval. It is an early task (T08).

**Failure departure** (R08) is a design gap, not a margin. The simulation shows that a dead pitch gyro produces a departure; the requirement is redundant sensing or a fail-safe, not a better gain.

## 21.4 Status of the open-issue tracker

The package collects every `::open` item in every section on the status page; the lead and the section owners should close items there rather than here.

::open Conflict: the de-risk report (customengine/p550, REPORT_P550_DERISK.md) quotes a joint of 85 % at 9 km on its own mass distribution (MTOW P50 23.67 kg, P(≤ 25 kg) 88 %), while the reconciled basis F gives P50 {{mass.mc_p50}} and P(≤ 25 kg) {{mass.p_le25}} on the G.1 bill (booked joint {{gj.bill.mid}}). The gate thresholds are the same; the absolute joint levels are not comparable. The cost model's own dash chance of 0.76 (hand-off) is a third number against {{gd.bill.mid}} (mid) in section 11B.
::open The register is the first Rev G scoring; likelihoods marked as judgement should be reviewed by the project owner and the workstream leads, and re-scored after gate A, gate B and the first subsonic flights. Items R04, R05, R07, R08, R09 and R11 still cite F.1/F.2 six-DOF and CFD results and are awaiting rerun on Rev G.
::open Probabilities from the cost model (gates, proof test, GVT, per-flight loss and repeat rates, engine loss) are judgement values taken from the cost hand-off; they are not statistics, and the campaign model has no common-cause failure and does not sample the 25 kg rule, so P(attempt flown) ({{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} modal, {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} with rate uncertainty, two airframes) is an upper bound.
::open R16 was re-scored from likelihood 3 to 4 in Rev F.2 because the campaign simulation expects more than one airframe loss per campaign; it stays at 4 for Rev G.0 and should be revisited after the first flights.
::open The Rev E flight-test risk chapter (chapter_risks.json) predates Rev F.2 and Rev G and is not merged into this register.
