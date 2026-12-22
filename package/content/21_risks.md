---
id: risks
num: 21
title: Risk register and open issues
group: Program
status: draft
blurb: Rev G.2 rc2c risk register, a ranked top ten (likelihood x impact) that the executive page mirrors, twenty-four scored risks with mitigation, owner and evidence, the two de-risk gates, the dash and mass probabilities, a 5x5 matrix and the theory behind the scoring.
chapters: [risks]
links: [test, cost, performance, sixdof]
---
::key MTOW against rule (rc2c) | {{mass.total}} bill ex-C01 against {{fuel.cap_rule}}; margin after policy growth {{mass.margin}}; P(MTOW ≤ 25 kg) {{mass.p_le25}} policy growth, {{g2c.aud.p_le25}} audited
::key P(dash) M1.05 at 8 km, mid Reynolds loss | {{g2c.dash.a.h8.mid}} with the 6 % rating, {{g2c.dash.b.h8.mid}} with R-lite (none / full Reynolds, R-lite: {{g2c.dash.b.h8.none}} / {{g2c.dash.b.h8.full}})
::key Joint P(mass ≤ 25 kg and dash), mid Reynolds | 6 % rating {{g2c.joint.a.h8.mid.pol}} policy / {{g2c.joint.a.h8.mid.aud}} audited; R-lite {{g2c.joint.b.h8.mid.pol}} / {{g2c.joint.b.h8.mid.aud}} (with flame 0.85, wall 0.99, efficiency 0.92)
::key Risks scored 15 or higher (rc2c) | R01, R03, R04, R13 (20); R06, R16, R20 (16); R08, R19 (15)
::key Top ten by L x C | R01 mass, R03 dash, R04 drag recovery, R13 airspace, R06 landing, R16 test losses, R20 rating, R08 departure, R19 gate A, R02 fuel (ranked in 21.2)
::status The register is re-scored for <b>Rev G.2 rc2c</b> (one P550 with the R-lite ABM-1 module, dash M1.05 at 8 km, 2.57 m fuselage, 0.20 m&sup2; wing). Nine risks are red. The mass probability stays red: the bill is {{mass.total}} but P(MTOW ≤ 25 kg) is {{mass.p_le25}} on policy growth ({{g2c.aud.p_le25}} on audited growth, see REV_G2F_PREP.md). The dash probability is {{g2c.dash.a.h8.mid}} (6 % rating) or {{g2c.dash.b.h8.mid}} (R-lite) at mid Reynolds loss, and it moved down a long way when the CFD-calibrated drag replaced the older chain drag: drag recovery is now the decisive unproven lever (risk R04). Mass and dash multiply to a joint of {{g2c.joint.b.h8.mid.pol}} to {{g2c.joint.b.h8.mid.aud}} (R-lite) or {{g2c.joint.a.h8.mid.pol}} to {{g2c.joint.a.h8.mid.aud}} (6 % rating). The two de-risk gates of section 20 are R19 (afterburner bench, now including the Mach 0.9 light-off) and R20 (rating test, 6 % and 8 %). The cost model separately books {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} for a stop at gate A and {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} for flying the Boom attempt with two airframes; those use ASSUMED gate B odds and a dash chance (0.83) that predates the CFD, and no mass rule. Several evidence cells still quote the Rev F.1/F.2 six-DOF and are marked. The register is a judgement document: likelihoods that come from a model are marked, the rest are assessed and should be reviewed by the project owner.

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
A test reduces a risk by narrowing the distribution of the uncertain quantity. In Rev G the uncertain quantities are the <b>reheat gain realised</b> (modelled triangular 0.75, 0.92, 1.08 of the cycle gain in the G.0 Monte-Carlo) and the <b>rating realised</b> (thrust ×1.0 to ×1.12). On Rev G.2 rc2c the dash probability at Mach 1.05 and 8 km is P(T/D ≥ 1) = {{g2c.dash.a.h8.none}} / {{g2c.dash.a.h8.mid}} / {{g2c.dash.a.h8.full}} with the 6 % rating and {{g2c.dash.b.h8.none}} / {{g2c.dash.b.h8.mid}} / {{g2c.dash.b.h8.full}} with R-lite, for no / mid / full compressor Reynolds-index loss (revG2/out/rc2.json), and it is the product of probabilities that can each be measured: the bench measures the burner, the rating test the rating. If <i>g</i> is the realised gain scale (1.0 = model) and <i>r</i> the realised rating, the dash probability is a monotone function of both,

$$ P_{dash}(g, r) = P\bigl(T/D(g, r, \theta) \ge 1\bigr), \qquad \theta = \text{(drag, installation, Reynolds loss)}, $$

and a measurement that fixes <i>g</i> or <i>r</i> moves the probability toward 0 or 1 depending on where the measurement lands. The G.0 P550 de-risk report (customengine/p550, REPORT_P550_DERISK.md, hand-typed; <b>Rev G.0 reference, not rc2c</b>) tabulates the joint at Mach 1.05 and 9 km against <i>g</i> and <i>r</i> using its own mass distribution (P(MTOW ≤ 25 kg) of 88 %, which is <b>not</b> the rc2c basis; see the conflict in 21.4):

| Reheat gain scale (burner efficiency / 0.80) | no rating | +4 % | +6 % |
|---|---:|---:|---:|
| 0.6 | 2 % | 25 % | 47 % |
| 0.8 | 14 % | 55 % | 76 % |
| 1.0 | 38 % | 79 % | 85 % |
| 1.2 | 63 % | 86 % | 88 % |

The thresholds that follow are gate A (go at burner efficiency 0.72 or more, equal to gain scale 0.9; amber 0.64 to 0.72; stop below 0.64; the build pack adds blow-out, light-off, screech, pressure-loss, wall and wet/dry rows) and gate B (6 % rating go, 8 % for the dash seconds for R-lite; 4 % fallback; none stops the COTS route). The shape of the table, not the absolute level, is the evidence here: each 0.1 of gain scale is worth about 14 points of joint at no rating, and the rating is worth 40 to 50 points at the low end. These two measurements are the highest-value tests per dollar in the program (section 20).

<b>Rev F.2 reference.</b> The F.2 propulsion thread modelled the dry P1000 T/D at the dash as lognormal with median {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.dry_median|x|2}} and log-sigma {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.sigma_ln_dry|x|3}}, so P(T/D ≥ 1) = Φ(ln m / σ) was {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.dry_P_TD_ge_1|pct|0}} for the dry engine and {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_P_TD_ge_1|pct|0}} for a reheat alternative at a mass cost of {{j:base:analysis/revF2_mc_sens.json#dash_dry_vs_reheat.reheat_penalty_kg|kg|1}}. Rev G chose the reheat route and moved the dash to 8 km, so the mass of the fix is now carried in the bill and the risk is transferred to the two gates.

## 21.2 Register

### Ranked top ten for Rev G.2 rc2c (likelihood × impact)

Scored on the scales of 21.1; all L and C values are assessed (judgement), with the evidence in the full register below. The executive status page mirrors this ranking. Ties are ordered by consequence, then likelihood.

| Rank | ID | Risk | L | C | Score | One-line evidence (rc2c unless marked) |
|---|---|---|---|---|---|---|
| 1 | R01 | MTOW above the 25.0 kg rule | 4 | 5 | 20 | bill {{mass.total}}, P50 {{mass.mc_p50}}, P(≤ 25 kg) {{mass.p_le25}} policy / {{g2c.aud.p_le25}} audited |
| 2 | R03 | Dash not achieved: P(T/D ≥ 1) at M1.05, 8 km | 4 | 5 | 20 | {{g2c.dash.a.h8.mid}} (6 % rating) / {{g2c.dash.b.h8.mid}} (R-lite), mid Reynolds; model only |
| 3 | R04 | Drag above the break-even: CFD-calibrated drag {{g2c.D8}} at 8 km (k {{g2c.k}} against break-even about 1.25); recovery levers undemonstrated | 4 | 5 | 20 | shaping, fin sweep and thickness credit booked at 0 N; externals about +45 N |
| 4 | R13 | No airspace route for a supersonic attempt (and an 8 km range approval) | 4 | 5 | 20 | cost hand-off: route unknown; cost model assumes it is granted |
| 5 | R20 | Gate B: 6 % or 8 % rating not cleared (burst margin, EGT, wheel unknown) | 4 | 4 | 16 | burst margin at 8 %: Ti 1.23, Al 1.08, hot Inconel 1.04; cost model books 4 % {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}}, none {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}} (ASSUMED) |
| 6 | R06 | Landing energy and roll: touchdown 143 kt P50 at the 12 degree limiter against the 135 kt design; failed-chute strip about 2,100 ft | 4 | 4 | 16 | six-DOF G.2 (REV_G2F_PREP 11:50Z), rc2c entry |
| 7 | R16 | Airframe or engine loss in test | 4 | 4 | 16 | mean {{j:cost:cost/out/results.json#options.G-F.losses_mean|x|1}} airframe losses per G-F campaign (cost model, ASSUMED rates) |
| 8 | R08 | Failure departure, no fault detection | 3 | 5 | 15 | 6 of 19 injected failures depart (F.1 six-DOF, awaiting G.2 rerun) |
| 9 | R19 | Gate A: burner efficiency, flame holding (including light-off at Mach 0.9) or wall fails | 3 | 5 | 15 | cost model stop {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} (analysed priors); flame hold 0.83 to 0.87 at M0.9 against 0.94 at the dash |
| 10 | R02 | Mission fuel exceeds tank (k-dependent) | 3 | 4 | 12 | tank {{g2c.tank}} extrapolated from k 1.22 runs; 3 of 24 six-DOF runs did not land (earlier tank) |

### Full register (rc2c)

| ID | Risk | L | C | Score | Evidence (from data unless stated) | Mitigation | Owner |
|---|---|---|---|---|---|---|---|
| R01 | MTOW above the 25.0 kg Boom rule (mass probability) | 4 | 5 | 20 | rc2c bill {{mass.total}} ex-C01 (C01 {{g2c.c01}} held); margin after policy growth {{mass.margin}} ({{g2c.margin_aud}} audited); policy growth P50 {{mass.mc_p50}}, P(≤ 25 kg) {{mass.p_le25}}; audited growth P50 {{g2c.aud.p50}}, {{g2c.aud.p_le25}}; history: G.1 {{g1.mass.total}}, G.0 {{g0.mass.total}}, F.2 {{f2.mass.total}} | Lever tracker (11B), weigh parts on receipt, gated upsides (avionics -0.26 kg, gear -0.18 kg) only with evidence; rule waiver only by the project owner | Mass thread, project owner |
| R02 | Mission fuel exceeds tank | 3 | 4 | 12 | Tank {{g2c.tank}} = 4.43 kg at k 1.24 (extrapolated from six-DOF 20 s-burn runs at k 1.22: 4.41 kg 6 % rating, 4.26 R-lite) + 0.15 ground + 0.30 reserve; fits the 5.0 kg volume; about 2.6 kg per unit k on the old 15 s basis; Monte-Carlo (100 runs) and k 1.24 to 1.34 runs pending (REV_G2_RC2.md rc2b, hand-typed) | Shell bump, shorter dash, racetrack fuel; 1.4 mm shell equivalent growth not in drag or mass | Mission, six-DOF, mass |
| R03 | Dash probability: P(T/D ≥ 1) at M1.05, 8 km | 4 | 5 | 20 | {{g2c.dash.a.h8.mid}} (6 %) / {{g2c.dash.b.h8.mid}} (R-lite) mid Reynolds; none / full: {{g2c.dash.a.h8.none}} / {{g2c.dash.a.h8.full}} and {{g2c.dash.b.h8.none}} / {{g2c.dash.b.h8.full}}; 9 km {{g2c.dash.a.h9.mid}} / {{g2c.dash.b.h9.mid}}; Reynolds thrust loss 7.6 % at 8 km is an assumed exponent; six-DOF dash criterion marginal at k {{g2c.k}} | Gates A and B (R19, R20), drag recovery (R04), thrust rig, flight drag calibration | Propulsion |
| R04 | Drag: CFD calibration (x{{g2c.drag_scale}}) holds only at 9 km M1.05 and is assumed at 8 km and M1.1; recovery levers undemonstrated | 4 | 5 | 20 | Chain {{g2c.D8}} at 8 km (k {{g2c.k}}), {{g2c.D9}} at 9 km against {{g2c.drag_oldchain}} for the old chain; CFD clean about {{g2c.drag_g0}} (G.0 body) against {{g2c.drag_f2}} (F.2 body); externals about +45 N; shaping at 2.57 m gains only 1 to 3 N (Euler), 40 to 70 N of recovery needs the 2.7 m plug, fin sweep and thickness (3-D CFD not run); thin-surface and interference drag not mesh-converged | 3-D CFD of the body with fairing; fin sweep and thickness study; decision on the 2.7 m plug; flight drag calibration | Aero, CFD |
| R05 | Liftoff speed, rotation authority | 3 | 3 | 9 | Six-DOF G.2: liftoff P50 119 kt, P90 127 kt, roll 318 to 359 ft, no tail strikes (REV_G2F_PREP 11:50Z); the gear thread's 141 kt is not supported | Early rotation, tail bumper | Gear, S&C |
| R06 | Landing energy, roll and flare | 4 | 4 | 16 | Touchdown P50 143 kt (P99 154 kt) with the 12 degree alpha limiter against the 135 kt design (rc2c) and the earlier 117 kt; a 14 degree limiter may give about 128 kt (testing); roll-out with chute 694 to 745 ft, strip about 2,100 ft with the chute failed; mains fold aft with over-centre spring, gear-down limit 150 kt | 14 degree limiter, chute about 0.40 m&sup2; (+0.06 kg), brake and tyre ratings; 2,100 ft strip as a site requirement | Gear, six-DOF |
| R07 | SAS plant moment mismatch (canard Cmδ, 8× low) | 3 | 4 | 12 | Six-DOF hand-off item 5 (F.1); awaiting G.2 rerun | Reconcile with CFD, rerun margins | SAS, six-DOF |
| R08 | Failure departure, no FDI | 3 | 5 | 15 | 6 of 19 injected failures depart (F.1 six-DOF, awaiting G.2 rerun) | Redundant rate sensing, fault monitor, failure-case redesign | SAS, avionics |
| R09 | Dutch-roll damping at the dash | 3 | 3 | 9 | Open-loop ζ {{j:sixdof:analysis/sixdof/linear_modes.json#9.dr.zeta|x|2}} and closed-loop 0.14 to 0.19 are F.1 six-DOF; with down fins out the damping is 0.089 and fin-load scatter 16 to 18 % is not yet in the structure booking (REV_G2_RC2.md rc2b) | Yaw gain schedule (Kr off above M0.4), bigger fin, sideslip limiter | SAS |
| R10 | Flutter, GVT not run | 2 | 5 | 10 | Chain minimum ratio {{flutter.min}} against criterion 1.15 (ASSUMED), no DLM on the G.2 wing | DLM rerun on G.2, GVT, flight envelope expansion | Aeroelastics |
| R11 | Hot section and reheat duct heat avionics and structure | 3 | 3 | 9 | DJI unit rated 40 °C, skin 52 °C in the F.2 dash; module shield about 705 K at 15 s (+30 K at 25 s expected), cold face below 450 K (ABM R3.5); liner 1,314 K hot at 20 s | Heat path, thermal bench test BT-09, liner thermocouples on the bench | Avionics, thermal |
| R12 | Structure proof-test failure | 2 | 4 | 8 | Cost model P {{j:cost:cost/out/results.json#events.p_proof.p|pct|0}} (ASSUMED) | Coupons, FEA rerun at G.2 gauges | Structures |
| R13 | No airspace route for supersonic flight (and an 8 km range approval) | 4 | 5 | 20 | Cost hand-off: route unknown; lead 12 to 60 weeks modelled; the {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} P(attempt flown) assumes it is granted | Early agreement with a hosting range; Boom 30-day notice | Project owner |
| R14 | Crew hours drive the schedule | 4 | 3 | 12 | Rank correlation of finish date with hours {{j:cost:cost/out/results.json#options.G-F.spearman.0.rho_end|x|2}} (G-F, G.2 provisional) | Plan at 20 h/week; order the second airframe after gate A | Cost, project owner |
| R15 | Cost basis mostly assumed and one revision behind | 3 | 3 | 9 | About 10 % of the bill by value sourced, 61 % ASSUMED; bill is the G.0 bill, not re-priced for rc2c; ABM build pack ($32.6 k, $40.7 k with contingency) not in it; P550 price $14 k ASSUMED | Replace CLASS and ASSUMED rows with quotes; rerun cost on rc2c | Cost |
| R16 | Airframe or engine loss in test | 4 | 4 | 16 | Cost model (G.2 provisional): mean airframe losses per G-F campaign {{j:cost:cost/out/results.json#options.G-F.losses_mean|x|1}}, Boom attempt flown in {{j:cost:cost/out/results.json#options.G-F.p_success|pct|0}} of runs, engine destroyed given an airframe loss {{j:cost:cost/out/results.json#events.p_engloss.p|pct|0}}, reheat module lost {{j:cost:cost/out/results.json#events.p_abloss.p|pct|0}} (all ASSUMED) | Two airframe sets, spare engine decision, build review, stage gates in section 24A | Test, manufacturing |
| R17 | CAD, cost and models one or more revisions behind | 4 | 2 | 8 | CAD is Rev F.1 (section 17); cost prices the G.0 bill; mass, aero and performance are rc2c | Regenerate CAD at the rc2c freeze; rerun cost after any params change | CAD, cost |
| R18 | Source files disagree | 3 | 2 | 6 | See 21.4: dash chance 0.83 (cost) against {{g2c.dash.a.h8.mid}} (rc2c) and 0.05 to 0.10 (source-conflicts note, clean-G.0 CFD); P(≤ 25 kg) 55 % (cost) against {{mass.p_le25}}; touchdown 117 / 135 / 143 kt | Owners rerun and rename | Package owner |
| R19 | **Gate A fails: efficiency below 0.64 (no-go) or 0.64 to 0.72 (amber), flame holding, or liner wall** | 3 | 5 | 15 | Cost model (G.2 provisional) stop events: efficiency {{j:cost:cost/out/results.json#events.g_eff.p|pct|0}}, flame holding {{j:cost:cost/out/results.json#events.g_flame.p|pct|0}}, wall {{j:cost:cost/out/results.json#events.g_wall.p|pct|0}} (analysis priors, {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} combined); light-off at Mach 0.9 has flame hold 0.83 to 0.87 against 0.94 at the dash, needs spark ignition and about 50 % fuel (REV_G2F_PREP 11:40Z); flame factor 0.85 in the joint | Burner bench on the throttled-inlet stand before any airframe is built; airframe tasks wait for gate A; staging kept unless the bench shows hold without it | Propulsion, test |
| R20 | **Gate B: 6 % or 8 % rating not cleared (burst margin, EGT, vibration)** | 4 | 4 | 16 | Burst margin at 8 %: Ti 1.23, Al 1.08, hot Inconel 1.04 (6 %: 1.26, 1.10, 1.06), crude screen, wheel material unpublished; rating 88,000 rpm at 6 %, 89,600 at 8 % for 8 to 10 s; if 8 % fails R-lite gain falls from +24 N to about +8 N; cost model books 4 % {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}} and none {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}} (ASSUMED, predate the CFD); 28 kPa dynamic-pressure cap | Stepped rating test on the sacrificial P550 behind a containment ring (20.2b); weigh and identify the wheel; fly 6 % if 8 % is not cleared; retire an engine after 150 s above 83,000 rpm | Propulsion, test |
| R21 | Own engine controller will not run the P550 sensors and pump | 3 | 4 | 12 | Cost model {{j:cost:cost/out/results.json#events.p_ctrl.p|pct|0}} (ASSUMED); the stock controller is locked; the build pack adds an independent hardware overspeed trip | Controller bench spin-up on the first sacrificial engine; rework delay {{j:cost:cost/out/results.json#dist.d_ctrl.lo|x|0}} to {{j:cost:cost/out/results.json#dist.d_ctrl.hi|x|0}} weeks | Avionics, propulsion |
| R22 | R-lite nozzle Cv credit (+8 N of +24 N) cannot be proven on the stand | 4 | 3 | 12 | Static stand at nozzle pressure ratio about 1.15 against 3.3 to 3.9 in flight (REPORT_ABM_R3 R3.4; REV_G2F_PREP 11:25Z); without Cv R-lite gains about +17 N, without the 8 % rating about +8 N | Cold-flow nozzle test (buildpack 70), flight drag-thrust decomposition | Propulsion |
| R23 | Tail and fuel-volume fit | 3 | 3 | 9 | Untapered 127 mm burner has zero clearance on the 2.57 m skin flat (diffuser 0.15 m, burner 0.40 m, nozzle 0.17 m); tail friction and tolerance about 4.5 N; solid 0.375 mm skin has dent risk; shell growth for the 5.0 kg volume (REV_G2F_PREP items 5, 8) | CAD tolerance study, skin lift of 1.4 mm at x 2.45 m if the layout is not changed | Structures, CAD |
| R24 | Stuck-open nozzle: 0.44 of dry thrust at takeoff, no full-weight go-around | 2 | 4 | 8 | REV_G2F_PREP item 7; buried elevon servo margin 0.8 mm (item 8) | Reclosable nozzle (+0.10 to 0.15 kg) only if the six-DOF shows a go-around requirement | Propulsion, six-DOF |

The scores are assessed. The evidence column quotes a model value where one exists. Likelihoods for R04 to R09, R11, R18 and the gate risks R19 to R24 are judgement (R19 to R21 draw on cost-model gate odds, of which only gate A is analysed) from the simulation and review findings, not computed probabilities. Owners are workstreams, not named people. The G.2 risk list items 1 to 13 of docs/revG/REV_G2F_PREP.md map as: (1) retract torque, closed by the aft-fold gear; (2) R20; (3) R19; (4) R04; (5) R23; (6) R02; (7) R24; (8) R24; (9) pouch-cell items only if layout Z (not carried); (10) R01; (11) R04; (12) R03; (13) thrust law corrected for the deck-law rating in rc2. Items 14 to 18 are R22, R19, R06 and the strip requirement.

::gen prog.risk_matrix | 5 x 5 risk matrix of the register in 21.2 (the generated figure still carries the 21-risk Rev G list and lags this table; see the open items). | register in 21.2; scales in 21.1
::gen prog.risk_rank | Risks ranked by score (as above). | register in 21.2

## 21.3 Reading the register

**Mass and dash multiply.** R01 and R03 jointly decide whether the vehicle is both legal and capable. On rc2c the joint is {{g2c.joint.a.h8.mid.pol}} / {{g2c.joint.b.h8.mid.pol}} on policy growth and {{g2c.joint.a.h8.mid.aud}} / {{g2c.joint.b.h8.mid.aud}} on audited growth (6 % rating / R-lite, mid Reynolds, 8 km; independence assumed). The joint moves with the drag: REV_G2F_PREP.md (11:40Z, 8 km, audited growth, 20 s burn; an earlier revision of the chain) gave joints of 3 % (6 % rating) and 8 % (R-lite) at the externals-in drag and 33 % and 43 % with 70 N of recovery, so R04 decides the rest.

**Gates before airframes.** R19 and R20 are the two tests that decide whether the route is real. Both are cheap compared with an airframe (the cost model books the burner bench and the sacrificial P550 in the Afterburner and Propulsion groups, section 19), and both can end the program or shrink the dash capability. The cost plan makes the airframe build wait for gate A and the integration wait for gate B. A stop at gate A costs about ${{j:cost:cost/out/results.json#options.G-F.cost.p10|int|0}} (the P10 of the cost distribution, G.2 provisional run) against a P50 of ${{j:cost:cost/out/results.json#options.G-F.cost.p50|int|0}} for the campaign.

**Rule and fuel are coupled.** R01 and R02 pull in opposite directions: fuel grows with the transonic drag factor k (about 2.6 kg per unit k on the old basis; the tank of {{g2c.tank}} assumes k {{g2c.k}}), and any extra fuel adds to a vehicle whose margin after policy growth is {{mass.margin}}. A drag shortfall therefore hurts twice, in dash probability and in mass.

**Rig and range first.** R13 drives the whole programme and has no design fix: the airspace agreement decides whether a Boom attempt is possible at all, and an 8 km dash needs its own approval. It is an early task (T08).

**Failure departure** (R08) is a design gap, not a margin. The F.1 simulation shows that a dead pitch gyro produces a departure; the requirement is redundant sensing or a fail-safe, not a better gain.

## 21.4 Status of the open-issue tracker

The package collects every `::open` item in every section on the status page; the lead and the section owners should close items there rather than here.

::open Source conflicts (rc2c): (a) dash chance in the cost model 0.83 (G.2 mid-Reynolds), 0.76 (G.0), against {{g2c.dash.a.h8.mid}} / {{g2c.dash.b.h8.mid}} on rc2c, and 0.05 at 8 km / 0.10 at 9 km quoted in REV_G2_SOURCE_CONFLICTS.md (09:35Z, clean-G.0 CFD, older than the rc2 calibration); (b) P(MTOW ≤ 25 kg) 55 % in the cost hand-off against {{mass.p_le25}} on rc2c policy growth; (c) the G.0 de-risk report's joint of 85 % at 9 km uses a mass probability of 88 %; (d) touchdown 117 kt (G.0 gear), 135 kt (rc2c design), 143 kt P50 (six-DOF G.2, 12 degree limiter), chain 94 kt; (e) the afterburner thread's plan ($43 k, 14 months, $6 k engines) against the cost model's afterburner and propulsion groups. The numbers of each source are quoted with their revision; none was reconciled here.
::open The register is the first rc2c scoring; likelihoods marked as judgement should be reviewed by the project owner and the workstream leads, and re-scored after gate A, gate B and the first subsonic flights. R07, R08 and R09 still cite F.1/F.2 six-DOF results and are awaiting rerun on rc2c.
::open The generated risk matrix and ranking figures (figs_gen/prog.py, RISKS list) still carry the 21-risk Rev G list; the L and C values of this table (R01 4×5, R02 3×4, R03 4×5, R04 4×5, R05 3×3, R06 4×4, R08 3×5, R19 3×5, R20 4×4, R22 4×3, R23 3×3, R24 2×4, others as listed) must be copied into it.
::open Probabilities from the cost model (gate B, proof test, GVT, per-flight loss and repeat rates, engine loss, controller) are judgement values taken from the cost hand-off; they are not statistics, and the campaign model has no common-cause failure and does not sample the 25 kg rule, so P(attempt flown) ({{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} modal, {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} with rate uncertainty, two airframes) is an upper bound, and its 0.83 dash chance predates the CFD.
::open R16 was re-scored from likelihood 3 to 4 in Rev F.2 because the campaign simulation expects more than one airframe loss per campaign; it stays at 4 and should be revisited after the first flights.
::open The Rev E flight-test risk chapter (chapter_risks.json) predates Rev F.2 and Rev G and is not merged into this register.
