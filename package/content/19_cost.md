---
id: cost
num: 19
title: Program cost and schedule for a team of three
group: Program
status: draft
basis: G
blurb: Rev G.2 provisional cost and schedule run (one JetCat P550 with the ABM-1 reheat module; priced on the Rev G.0 bill, not yet re-priced for rc2c), hours-based labour, resource-levelled schedule, analysed gate A and assumed gate B branches, flight-test campaign Monte-Carlo with one to five airframes, tornado, shortening plans and the F.2 and G.0 comparison.
chapters: [cost_schedule]
links: [manufacturing, test, risks, revg]
reqs: [R11]
---
::key Cost P10 / P50 / P80, Rev G.2 provisional run (full test, 2 airframes, G-F; priced on the G.0 bill) | {{ch:cost_schedule:Cost P10 / P50 / P80, G-F}}
::key Program over (boom attempt flown or program ended), G-F | {{ch:cost_schedule:Program over P50 / P80, G-F}}
::key Person-hours P50 / P80 | {{ch:cost_schedule:Person-hours P50 / P80 (G-F)}}
::key P(stop at gate A), analysed odds | {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} of campaigns end at the burner bench decision (efficiency {{j:cost:cost/out/results.json#events.g_eff.p|pct|0}}, flame holding {{j:cost:cost/out/results.json#events.g_flame.p|pct|0}}, wall {{j:cost:cost/out/results.json#events.g_wall.p|pct|0}})
::key P(Boom attempt flown), two airframes | {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} with rate uncertainty; {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} at modal flight rates given gate A passed. <b>Dash odds in this model predate the CFD (0.83 chance, gate B odds ASSUMED)</b>; the rc2c dash probability is {{g2c.dash.a.h8.mid}} (6 % rating) / {{g2c.dash.b.h8.mid}} (R-lite), so treat 28 % as an upper bound
::key Best shortening plan (P6: lean, 2 airframes, COTS gear, outsourcing, early airframe) | P50 ${{j:cost:cost/out/results.json#scenarios.6.cost.p50|int|0}}, P(attempt flown) {{j:cost:cost/out/results.json#scenarios.6.p_success|pct|0}}, program over about October 2029 (hand-off, 2026-12-22)
::key Same model, earlier revisions | Rev G.0 P50 ${{j:cost:cost/out/results.json#g0.options.G-F.cost.p50|int|0}} and {{j:cost:cost/out/results.json#g0.options.G-F.p_success|pct|0}}; Rev F.2 (D-F) ${{j:cost:cost/out/results.json#f2.options.D-F.cost.p50|int|0}} and {{j:cost:cost/out/results.json#f2.options.D-F.p_success|pct|0}}
::status The estimate is the <b>Rev G.2 provisional rerun</b> of the cost hand-off (PR #84, commit c9d1f80, 2026-12-22). It prices the <b>Rev G.0 bill unchanged</b> (hand-off: geometry quantities not updated for G.2), so the active baseline, Rev G.2 rc2c (bill {{g2c.bill}} ex-C01, tank {{g2c.tank}}, R-lite module {{g2c.module}}, fuselage 2.57 m, wing 0.20 m&sup2;), has <b>not been re-priced</b>. P50 cost is ${{j:cost:cost/out/results.json#options.G-F.cost.p50|int|0}} and P80 ${{j:cost:cost/out/results.json#options.G-F.cost.p80|int|0}} for the full-test, two-airframe plan (G-F), the program ends at about July 2030 (P50) or March 2031 (P80), and the Boom attempt is flown in {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} of runs. What changed against the G.0 run of the same model: gate A odds are now <i>analysed</i> (afterburner thread: efficiency, flame holding and wall limit, any one failing ends the program, {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} of runs); the dash chance is 0.83 (G.2 provisional mid Reynolds); the shortening plans were rerun. <b>What is still not on rc2c:</b> gate B rating odds (45 / {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}} / {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}} %), the dash multipliers, the controller odds and every per-flight rate remain ASSUMED placeholders; the 0.83 dash chance predates the CFD-calibrated drag (rc2c: {{g2c.dash.a.h8.mid}} with the 6 % rating, {{g2c.dash.b.h8.mid}} with R-lite); the campaign does not sample the 25 kg rule (rc2c P(MTOW ≤ 25 kg) {{g2c.pol.p_le25}} on policy growth, {{g2c.aud.p_le25}} audited). Only about 10 % of the bill by value is vendor-sourced, so the dollar figures are a plan, not a quote.

## 19.0 Rev G.2 rc2c: what the cost model says and which revision each number comes from

The cost workstream is one revision behind the mass and performance chain. The table keeps the revisions apart; section text below always names the one it uses.

| Item | Value | Revision and source |
|---|---|---|
| Bill priced | Rev G.0 geometry and quantities, 98 lines | cost HANDOFF, G.0 and G.2 entries |
| Active bill (not priced) | {{g2c.bill}} ex-C01, {{g2c.bill_c01}} with C01 held | rc2c, revG2/out/rc2.json |
| Cost P50 / P80 | ${{j:cost:cost/out/results.json#options.G-F.cost.p50|int|0}} / ${{j:cost:cost/out/results.json#options.G-F.cost.p80|int|0}} | G.2 provisional rerun (PR #84, c9d1f80) |
| Program over, P50 / P80 | {{ch:cost_schedule:Program over P50 / P80, G-F}} | same |
| Gate A odds | efficiency {{j:cost:cost/out/results.json#events.g_eff.p|pct|0}}, flame {{j:cost:cost/out/results.json#events.g_flame.p|pct|0}}, wall {{j:cost:cost/out/results.json#events.g_wall.p|pct|0}} fail | analysed, afterburner thread (G.2 provisional; flame holding there is 0.94, rc2c uses 0.85 in the joint) |
| Gate B odds | 6 % rating 45 %, 4 % {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}}, none {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}} | ASSUMED (G.0), unchanged |
| Dash chance | 0.83 base, mid Reynolds (hand-off) | G.2 provisional; superseded by the CFD-calibrated rc2c row below |
| rc2c dash probability, M1.05 at 8 km, mid Reynolds | {{g2c.dash.a.h8.mid}} (6 % rating) / {{g2c.dash.b.h8.mid}} (R-lite); none / full Reynolds R-lite {{g2c.dash.b.h8.none}} / {{g2c.dash.b.h8.full}} | rc2c |
| rc2c joint with the mass rule | R-lite {{g2c.joint.b.h8.mid.pol}} policy, {{g2c.joint.b.h8.mid.aud}} audited; 6 % rating {{g2c.joint.a.h8.mid.pol}} / {{g2c.joint.a.h8.mid.aud}} | rc2c (flame 0.85, wall 0.99, efficiency 0.92) |
| Mass compliance in the cost hand-off | 55 % (compliance row; joint = success × 0.55) | G.2 provisional; rc2c {{g2c.pol.p_le25}} policy, {{g2c.aud.p_le25}} audited |
| Afterburner build pack | $32.6 k, $40.7 k with 25 % contingency | customengine/abm/buildpack (R3.4, 2026-12-22), <b>not yet in the cost bill</b> (the model carries the module, bench and two engines at ${{j:cost:cost/out/results.json#options.G-F.det_groups.Afterburner|int|0}} plus propulsion ${{j:cost:cost/out/results.json#options.G-F.det_groups.Propulsion|int|0}}) |

The afterburner thread's own plan (thread estimate $43 k, P50 about 14 months for gates A and B, from its Round 1 simulation) uses $6 k engines that are not sourced; the cost model prices a P550 at $14 k ASSUMED. The two are not reconciled (hand-off). Quoted shortening result: the best plan reaches the attempt at about ${{j:cost:cost/out/results.json#scenarios.6.cost.p50|int|0}} P50 in about October 2029 with P(attempt flown) {{j:cost:cost/out/results.json#scenarios.6.p_success|pct|0}}; but with the CFD-calibrated dash odds all P(attempt flown) values here fall (direction only: not recomputed).

::fig cost:cost/figs/fig12_f2_vs_g0.png | P(Boom attempt flown) and cost P50 against airframe sets, Rev F.2 against Rev G.0 in the same model (figure from the G.0 build; the G.2 run is in 19.3). All gate odds ASSUMED except gate A. | cost/ (PR #84)

## 19.1 Governing theory

### Parametric cost estimating
Conceptual-stage cost is usually built from cost-estimating relationships (CERs): regressions of cost or hours on a few physical drivers such as empty weight, speed and quantity. The RAND airframe CERs [@HessRomanoff] and the Raymer cost chapter [@Raymer] have the power-law form

$$ H = a\,W^{b_1}\,V^{b_2}\,Q^{b_3} \,F_{cplx}, \qquad C = H\,r $$

with hours <i>H</i>, empty weight <i>W</i>, maximum speed <i>V</i>, quantity <i>Q</i>, a complexity factor <i>F<sub>cplx</sub></i> and a labour rate <i>r</i>. Those CERs are calibrated on manned aircraft of 1 000 lb and up and carry no information about a 60 lb amateur-built vehicle, so this program does not use them for the answer. It uses a <b>bottom-up</b> estimate instead: every purchased part is a priced line, every task has hours, and the CER is kept only as a sanity check on the labour total. The same reasoning applies to software-style effort models with a size exponent [@Boehm1981]: they tell you which way effort scales, not the number.

### Bottom-up cost
Total cost is purchased material, labour, test and range costs and expected loss events:

$$ C = \sum_j p_j\,m_j\;+\;r\sum_k h_k\,g\,\epsilon\;+\;C_{test}\;+\;\sum_e P_e\,L_e $$

where <i>p<sub>j</sub></i> is a unit price, <i>m<sub>j</sub></i> a quantity multiplier, <i>h<sub>k</sub></i> the task hours, <i>g</i> the amateur learning factor, <i>ε</i> effort growth (rework and scope creep), and the last term is the expected cost of discrete loss events (a scrapped first cure, a lost airframe, a lost engine) with probability <i>P<sub>e</sub></i> and loss <i>L<sub>e</sub></i>. Because the team is volunteer time, the cash cost excludes labour: the workbook carries a shadow rate of ${{j:cost:cost/out/results.json#extras.labour_rate_shadow|int|0}} per hour for comparison only.

### Learning curve
Repeated work gets faster. The Wright curve [@Wright1936] gives the time of unit <i>n</i> from the first:

$$ T_n = T_1\,n^{b}, \qquad b = \frac{\ln s}{\ln 2} $$

where <i>s</i> is the slope (0.8 means every doubling of quantity cuts unit time 20 %). The program builds one or two airframe sets (two in the baseline), so the curve matters less than the opposite effect: a first-time amateur is slower than a professional by the factor <i>g</i>. The model samples <i>g</i> from a triangular distribution with minimum {{j:cost:cost/out/results.json#dist.learn.lo|x|1}}, mode {{j:cost:cost/out/results.json#dist.learn.mode|x|1}} and maximum {{j:cost:cost/out/results.json#dist.learn.hi|x|1}} on hands-on tasks. The learning curve is the reason a second airframe set is cheaper per unit than the first, which is why a second airframe set costs much less than the first (airframe trade, 19.3).

::gen prog.learning | Wright learning curves for 70, 80 and 90 % slopes. The program is dominated by first-article time, not by repeat units. | theory, Wright 1936

### Schedule: PERT, critical path and critical chain
Each task duration is uncertain. The PERT method [@Malcolm1959] takes optimistic <i>a</i>, most likely <i>m</i> and pessimistic <i>b</i> estimates and uses a beta distribution with

$$ \mu = \frac{a + 4m + b}{6}, \qquad \sigma = \frac{b-a}{6} $$

The classical critical-path method [@KelleyWalker] adds durations along the longest dependency chain. Two well-known errors follow when it is used on its own. First, the expected project finish is later than the sum of the expected durations along the deterministic critical path (the <i>merge bias</i>): when parallel paths converge the finish is the maximum of random variables, and E[max] ≥ max E. Second, it ignores resource limits. Critical-chain scheduling [@Goldratt1997] adds the resource constraint: with three people no task chain can use more than three people at once, and the chain that matters is the longest path through tasks and shared people. This program therefore runs a <b>resource-levelled weekly scheduler</b> inside a Monte-Carlo loop. A task is ready when its predecessors finish, takes crew hours of <i>h<sub>k</sub> g ε</i> divided by the people assigned and the weekly hours <i>w</i>, and a bounded number of people may work it:

$$ t_{end} = \max_{\text{paths}} \sum_k \frac{h_k\,g\,\epsilon}{n_k\,w} \;+\; \text{lead-time waits}, \qquad n_k \le \min(n_{max,k},\,3) $$

Lead times (engine, composite stock, range agreement) are waits, not labour, so they run in parallel with other work. The <i>criticality index</i> of a task is the fraction of Monte-Carlo runs in which it lies on the critical path. In the full-test plan (G-F, G.2 provisional run) the planning chain (design release, drawings, T01 and T02) is on the critical path in {{j:cost:cost/out/results.json#options.G-F.crit_index.T01|pct|0}} of runs, the integration, GVT, ground and flight-test tasks T40 to T52 (including the Boom notice T51n) in {{j:cost:cost/out/results.json#options.G-F.crit_index.T40|pct|0}}, the fuselage and fuel-system tasks T32 and T34 in {{j:cost:cost/out/results.json#options.G-F.crit_index.T32|pct|0}} and {{j:cost:cost/out/results.json#options.G-F.crit_index.T34|pct|0}}, and the new reheat chain (rig runs T21, reheat module T24 and gate A, T25) in {{j:cost:cost/out/results.json#options.G-F.crit_index.T21|pct|0}} to {{j:cost:cost/out/results.json#options.G-F.crit_index.T25|pct|0}}. The airframe build waits for gate A, so the burner bench is on the critical path in more than half the runs.

::gen prog.pert | Triangular distribution used in the cost model against the PERT beta for the same mode. | theory, Malcolm et al. 1959

### Flight-test campaign model, de-risk gates and airframe count
Rev F.1 priced a crash as a lump event. Since Rev F.2 the model simulates the campaign itself, using the nine-stage ladder of the flight-test plan (section 24A): each stage S<i>i</i> needs <i>n<sub>i</sub></i> successful flights, each flight is lost with probability <i>p<sub>ℓ,i</sub></i> and, if it survives, may be a no-go repeat with probability <i>p<sub>r,i</sub></i>. A lost airframe costs repair or a new set, a rebuild delay and, with probability {{j:cost:cost/out/results.json#events.p_engloss.p|pct|0}}, the engine; if a spare set exists the campaign resumes after a short wait and re-flies half the earlier stages. The Boom attempt (S8) is flown if the campaign reaches it before the airframes and the budget run out.

Rev G.0 added two <b>gate branches</b> before the airframe build (tasks T25 and T27) and replaced the F.2 engine thrust factor with a dash capability drawn once per campaign run. In the G.2 provisional run <b>gate A is no longer a three-way assumption</b>: the afterburner thread's analysis gives three independent pass probabilities for the burner bench (efficiency 0.92, flame holding 0.94, liner wall 0.99), booked as three stop events: efficiency below 0.72 with probability {{j:cost:cost/out/results.json#events.g_eff.p|pct|0}}, flame holding fails {{j:cost:cost/out/results.json#events.g_flame.p|pct|0}}, wall limit fails {{j:cost:cost/out/results.json#events.g_wall.p|pct|0}}. Any one failing ends the program (the cost is a fraction of the group spend plus overhead); the hand-off combines them to about 14.4 %, and the Monte-Carlo gives {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} for G-F. There is no 'amber' branch any more (the old amber-redesign loop of the G.0 run was replaced by the analysed stop events); the amber band of the bench procedure (efficiency 0.64 to 0.72, section 20.2a) is still a test outcome but is not modelled. The efficiency, flame and wall figures are <i>analysis priors</i> (rig priors in the afterburner thread, flame hold 0.94 at the dash point; the rc2c joint uses 0.85 for light-off at Mach 0.9), not measurements. Gate B, the stepped rating test on the sacrificial engine, is still <b>ASSUMED</b>: the full 6 % rating (45 %, by difference), a 4 % rating (probability {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}}, dash chance ×0.93) or no rating (probability {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}}, dash chance ×0.45). The model does <b>not</b> contain the R-lite 8 % rating or the nozzle Cv credit (rc2c); gate B is a 6 / 4 / 0 % test in the cost model. An additional branch represents the own controller failing to run the P550 sensors and pump ({{j:cost:cost/out/results.json#events.p_ctrl.p|pct|0}}, ASSUMED). The base dash chance is 0.83 (G.2 provisional, mid Reynolds loss; 0.76 in the G.0 run) and the multipliers are hand-typed from the cost hand-off. With <i>A</i> airframe sets the probability of flying the Boom attempt is approximately

$$ P_{attempt}(A) \approx (1-P_{stopA})\,\Bigl[1 - \prod_{a=1}^{A}\bigl(1 - P_a\bigr)\Bigr] $$

where <i>P<sub>a</sub></i> is the probability that airframe set <i>a</i> survives to S8 given the earlier ones were lost; the simulation does the bookkeeping because retest fractions and engine losses couple the sets, and the dash multipliers act inside the S6 to S8 stage probabilities. The first factor is the cost of de-risking: every campaign pays for the bench before it can learn whether the vehicle has a chance. The trade of cost per successful attempt against <i>A</i> is the reason the baseline stays at two sets. Every per-flight rate is ASSUMED (judgement carried from the PR #89 ladder); no common-cause failure (a systematic defect that kills every airframe) is modelled, so the probabilities are upper bounds. The campaign does <b>not</b> model the 25 kg rule: the mass probability of section 11B is not an input of this model (see 19.7).

### Monte-Carlo and sensitivity
Cost and finish date are sampled together ({{j:cost:cost/out/results.json#n_mc|int|0}} runs per option) so their correlation is kept. Quantiles P10, P50 and P80 are read from the sample. Sensitivity is given two ways: a one-at-a-time <b>tornado</b> (each input moved from its P10-like to P90-like value with the rest at the mode) and a rank-correlation table (Spearman, [@Spearman1904]) from the Monte-Carlo sample, which stays valid when the model is nonlinear. For global rather than local sensitivity indices see [@Saltelli]; the sampling idea goes back to [@MetropolisUlam].

## 19.2 Inputs

Every price, hours value and distribution carries a status: SOURCED (vendor page read, URL and date), CLASS (typical catalogue class, quote needed) or ASSUMED (judgement). The bill (Rev G.0 geometry, unchanged in the G.2 provisional run) has 98 lines in the cost workstream. The hand-typed lines below are from the cost hand-off (cost/HANDOFF.md, PR #84, G.2 provisional update, 2026-12-22).

- Sourced share of all lines (full test) is 19 of 98 lines, 10 % of the value SOURCED, 29 % CLASS and 61 % ASSUMED (flight operations, engine, controller, reheat hardware, rig air supply; hand-typed from HANDOFF). The P550 is priced at $14 k ASSUMED: dealer pages say price on request and the anchor is a P400-PRO-LN at EUR 10,748.
- New bill lines in Rev G.0 (hand-off): bench P550 (P01b) and a sacrificial P550 (P01c, used), reheat bench items AB12 to AB15 (throttled-inlet bench, burst shield, controller, bleed and nozzle), long-range link, antenna tracker and beacons (AV21 to AV23), high-altitude operations (F08) and raised flight-day and range lines (F04, F05) for 30,000 ft. The Phase B ram-air rig is dropped; the throttled-inlet bench (AB12) replaces it.
- New tasks: reheat module build (T24), gate A (T25), own controller (T26) and gate B (T27). The airframe build tasks T30 to T32 wait for T25 and the integration task T40 waits for T27.
- Crew: three people at {{j:cost:cost/out/results.json#dist.hrs_wk.mode|x|0}} h/week mode, triangular {{j:cost:cost/out/results.json#dist.hrs_wk.lo|x|0}} to {{j:cost:cost/out/results.json#dist.hrs_wk.hi|x|0}}.
- Event probabilities (all judgement): first prepreg cure scrapped {{j:cost:cost/out/results.json#events.p_cure.p|pct|0}}, rig EGT above limit {{j:cost:cost/out/results.json#events.p_egt.p|pct|0}}, proof-test failure {{j:cost:cost/out/results.json#events.p_proof.p|pct|0}}, GVT finding {{j:cost:cost/out/results.json#events.p_gvt.p|pct|0}}, own controller will not run the P550 {{j:cost:cost/out/results.json#events.p_ctrl.p|pct|0}}, reheat module lost {{j:cost:cost/out/results.json#events.p_abloss.p|pct|0}}, engine lost given an airframe loss {{j:cost:cost/out/results.json#events.p_engloss.p|pct|0}}.
- Gate A (analysed, G.2 provisional): burner efficiency below 0.72 {{j:cost:cost/out/results.json#events.g_eff.p|pct|0}}, flame holding fails {{j:cost:cost/out/results.json#events.g_flame.p|pct|0}}, liner wall limit fails {{j:cost:cost/out/results.json#events.g_wall.p|pct|0}}; each failure stops the program. Gate B (ASSUMED): 4 % rating {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}}, no rating {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}} (45 % full 6 %, by difference). Redesign delay after an amber gate A, from the older G.0 branch, {{j:cost:cost/out/results.json#dist.d_amber.lo|x|0}} to {{j:cost:cost/out/results.json#dist.d_amber.hi|x|0}} weeks (listed in the model, not used by a gate-A branch now), controller rework {{j:cost:cost/out/results.json#dist.d_ctrl.lo|x|0}} to {{j:cost:cost/out/results.json#dist.d_ctrl.hi|x|0}} weeks, rating-test follow-up {{j:cost:cost/out/results.json#dist.d_rate.lo|x|0}} to {{j:cost:cost/out/results.json#dist.d_rate.hi|x|0}} weeks.
- Four options (the afterburner is the baseline, so there is no dry option any more): G-L lean test with one airframe, G-L2 lean test with two, G-F full test with two (baseline) and G-F3 full test with three.
- Flight campaign: flyable days per week {{j:cost:cost/out/results.json#dist.rate.lo|x|2}} / {{j:cost:cost/out/results.json#dist.rate.mode|x|2}} / {{j:cost:cost/out/results.json#dist.rate.hi|x|2}}, flights per flight day {{j:cost:cost/out/results.json#dist.fpd.lo|x|1}} to {{j:cost:cost/out/results.json#dist.fpd.hi|x|1}}, rebuild after a loss {{j:cost:cost/out/results.json#dist.rebuild_wk.lo|x|0}} to {{j:cost:cost/out/results.json#dist.rebuild_wk.hi|x|0}} weeks, per-flight loss multiplier {{j:cost:cost/out/results.json#dist.loss_mult.lo|x|1}} to {{j:cost:cost/out/results.json#dist.loss_mult.hi|x|1}}. The stage table is below (stage names hand-typed from the same file).
- Start date 2026-12-28.

| Stage | Successful flights needed | Loss probability per flight | No-go repeat probability |
|---|---|---|---|
| S0 Taxi and brake | {{j:cost:cost/out/results.json#stages.0.1|int|0}} | {{j:cost:cost/out/results.json#stages.0.2|pct|1}} | {{j:cost:cost/out/results.json#stages.0.3|pct|0}} |
| S1 First flight | {{j:cost:cost/out/results.json#stages.1.1|int|0}} | {{j:cost:cost/out/results.json#stages.1.2|pct|1}} | {{j:cost:cost/out/results.json#stages.1.3|pct|0}} |
| S2 Handling, gear cycle, SAS | {{j:cost:cost/out/results.json#stages.2.1|int|0}} | {{j:cost:cost/out/results.json#stages.2.2|pct|1}} | {{j:cost:cost/out/results.json#stages.2.3|pct|0}} |
| S3 Chute and landing data | {{j:cost:cost/out/results.json#stages.3.1|int|0}} | {{j:cost:cost/out/results.json#stages.3.2|pct|1}} | {{j:cost:cost/out/results.json#stages.3.3|pct|0}} |
| S4 Subsonic envelope to M0.8 | {{j:cost:cost/out/results.json#stages.4.1|int|0}} | {{j:cost:cost/out/results.json#stages.4.2|pct|1}} | {{j:cost:cost/out/results.json#stages.4.3|pct|0}} |
| S5 Transonic M0.85 to 0.95 | {{j:cost:cost/out/results.json#stages.5.1|int|0}} | {{j:cost:cost/out/results.json#stages.5.2|pct|1}} | {{j:cost:cost/out/results.json#stages.5.3|pct|0}} |
| S6 Supersonic M1.02 at 5 km (F.2 label) | {{j:cost:cost/out/results.json#stages.6.1|int|0}} | {{j:cost:cost/out/results.json#stages.6.2|pct|1}} | {{j:cost:cost/out/results.json#stages.6.3|pct|0}} |
| S7 Dash build-up (F.2 label: M1.1) | {{j:cost:cost/out/results.json#stages.7.1|int|0}} | {{j:cost:cost/out/results.json#stages.7.2|pct|1}} | {{j:cost:cost/out/results.json#stages.7.3|pct|0}} |
| S8 Boom attempt (F.2 label: M1.1 at 4 km; G.2 baseline is M1.05 at 8 km) | {{j:cost:cost/out/results.json#stages.8.1|int|0}} | {{j:cost:cost/out/results.json#stages.8.2|pct|1}} | {{j:cost:cost/out/results.json#stages.8.3|pct|0}} |

All stage rates are ASSUMED (PR #89 flight-test logic carried into the cost model). The cost model still labels S6 to S8 with the F.2 Mach and altitude points (M1.02 at 5 km, M1.1 at 4 km); the Rev G.2 rc2c dash is Mach 1.05 at 8 km, so the stage labels are awaiting a rerun even though the loss and repeat rates are unchanged.

## 19.3 Results

| Option | Airframe sets | P(stop at gate A) | P(attempt flown, MC) | Cost P10 / P50 / P80 | Program over P50 / P80 |
|---|---|---|---|---|---|
| Lean test, 1 airframe (G-L) | {{j:cost:cost/out/results.json#options.G-L.airframes|int|0}} | {{j:cost:cost/out/results.json#options.G-L.p_stop|pct|0}} | {{j:cost:cost/out/results.json#options.G-L.p_success|pct|0}} | {{ch:cost_schedule:Cost P10 / P50 / P80, G-L}} | {{ch:cost_schedule:Program over P50 / P80, G-L}} |
| Lean test, 2 airframes (G-L2) | {{j:cost:cost/out/results.json#options.G-L2.airframes|int|0}} | {{j:cost:cost/out/results.json#options.G-L2.p_stop|pct|0}} | {{j:cost:cost/out/results.json#options.G-L2.p_success|pct|0}} | {{ch:cost_schedule:Cost P10 / P50 / P80, G-L2}} | {{ch:cost_schedule:Program over P50 / P80, G-L2}} |
| **Full test, 2 airframes (G-F, baseline)** | {{j:cost:cost/out/results.json#options.G-F.airframes|int|0}} | {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} | {{j:cost:cost/out/results.json#options.G-F.p_success|pct|0}} | {{ch:cost_schedule:Cost P10 / P50 / P80, G-F}} | {{ch:cost_schedule:Program over P50 / P80, G-F}} |
| Full test, 3 airframes (G-F3) | {{j:cost:cost/out/results.json#options.G-F3.airframes|int|0}} | {{j:cost:cost/out/results.json#options.G-F3.p_stop|pct|0}} | {{j:cost:cost/out/results.json#options.G-F3.p_success|pct|0}} | {{ch:cost_schedule:Cost P10 / P50 / P80, G-F3}} | {{ch:cost_schedule:Program over P50 / P80, G-F3}} |

"Program over" is the date on which the Boom attempt has been flown <i>or the programme has ended</i> (a gate A stop ends it), not the date of a success. In {{j:cost:cost/out/results.json#options.G-F.p_success|pct|0}} of G-F campaigns the airframes get through the ladder to S8; the other branches are the gate A stop ({{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}}) and campaigns that run out of airframes, engines or money. The cost distribution is bimodal: the mean is ${{j:cost:cost/out/results.json#options.G-F.cost.mean|int|0}}, the P10 of ${{j:cost:cost/out/results.json#options.G-F.cost.p10|int|0}} is the price of stopping at the bench and the P20 of ${{j:cost:cost/out/results.json#options.G-F.cost.p20|int|0}} is already a campaign that built the airframes, so the P50 describes the main branch, not the average. The expected number of airframe losses is {{j:cost:cost/out/results.json#options.G-F.losses_mean|x|1}} per campaign (median flights {{j:cost:cost/out/results.json#options.G-F.flights_p50|int|0}}). Cost per successful attempt is ${{j:cost:cost/out/results.json#options.G-F.cost_per_success|int|0}} for G-F, ${{j:cost:cost/out/results.json#options.G-L.cost_per_success|int|0}} for the lean one-airframe plan and ${{j:cost:cost/out/results.json#options.G-F3.cost_per_success|int|0}} for three airframes: each success costs on the order of a million dollars because three quarters of campaigns end without one.

The G-F plan needs {{ch:cost_schedule:Person-hours P50 / P80 (G-F)}} of crew time at P50 and P80 against a deterministic {{j:cost:cost/out/results.json#options.G-F.hours.det|int|0}} task hours (crew hours {{j:cost:cost/out/results.json#options.G-F.hours.crew_det|int|0}} after the learning factor). Of the deterministic cash cost of ${{j:cost:cost/out/results.json#options.G-F.det_cost|int|0}}, flight operations are ${{j:cost:cost/out/results.json#options.G-F.det_groups.Flight ops|int|0}}, propulsion ${{j:cost:cost/out/results.json#options.G-F.det_groups.Propulsion|int|0}}, the reheat module and bench ${{j:cost:cost/out/results.json#options.G-F.det_groups.Afterburner|int|0}}, tooling ${{j:cost:cost/out/results.json#options.G-F.det_groups.Tooling|int|0}} and the thrust rig ${{j:cost:cost/out/results.json#options.G-F.det_groups.Thrust rig|int|0}}. Within it, the campaign adds loss repair ${{j:cost:cost/out/results.json#options.G-F.det_groups.Loss repair and requalification|int|0}}, engine replacement ${{j:cost:cost/out/results.json#options.G-F.det_groups.Engine replacement after losses|int|0}} and the expected reheat-module loss ${{j:cost:cost/out/results.json#options.G-F.det_groups.Reheat module loss|int|0}}.

::fig cost:cost/figs/fig1_cost_stack.png | Cost by category and option (G.2 provisional run, Rev G.0 bill). | cost/ (PR #84)
::gen prog.scatter | Cost and completion of the four options of the G.2 provisional run (P10 to P80 boxes), with the Rev F.2 plan (D-F) of the same model as a grey reference. | cost/out/results.json
::fig cost:cost/figs/fig2_cost_cdf.png | Cost distribution (Monte-Carlo); the step near the P20 is the gate A stop branch. | cost/ (PR #84)
::fig cost:cost/figs/fig3_end_cdf.png | Completion-date distribution (Monte-Carlo). | cost/ (PR #84)

### Rev F.2 and G.0 comparison (same model, three runs)

| Quantity | Rev F.2, D-F (reference) | Rev G.0, G-F (history) | Rev G.2 provisional, G-F |
|---|---|---|---|
| Cost P50 | ${{j:cost:cost/out/results.json#f2.options.D-F.cost.p50|int|0}} | ${{j:cost:cost/out/results.json#g0.options.G-F.cost.p50|int|0}} | ${{j:cost:cost/out/results.json#options.G-F.cost.p50|int|0}} |
| Cost P80 | ${{j:cost:cost/out/results.json#f2.options.D-F.cost.p80|int|0}} | ${{j:cost:cost/out/results.json#g0.options.G-F.cost.p80|int|0}} | ${{j:cost:cost/out/results.json#options.G-F.cost.p80|int|0}} |
| P(attempt flown) | {{j:cost:cost/out/results.json#f2.options.D-F.p_success|pct|0}} | {{j:cost:cost/out/results.json#g0.options.G-F.p_success|pct|0}} | {{j:cost:cost/out/results.json#options.G-F.p_success|pct|0}} |
| P(stop at gate A) | no gate | {{j:cost:cost/out/results.json#g0.options.G-F.p_stop|pct|0}} (assumed 20 %) | {{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} (analysed) |
| Program over P50 (weeks from 2026-12-28) | {{j:cost:cost/out/results.json#f2.options.D-F.end.p50|x|0}} | {{j:cost:cost/out/results.json#g0.options.G-F.end.p50|x|0}} | {{j:cost:cost/out/results.json#options.G-F.end.p50|x|0}} |

Rev G costs more than F.2 and is less likely to reach the attempt because it carries the gates and the reheat hardware, and because the dash capability is not a prior on a dry engine but a sequence of gate outcomes. The G.2 provisional run is slightly better than G.0 mainly because the gate A stop odds fell from an assumed 20 % to an analysed value and the dash chance rose. It is <b>not</b> evidence that the rc2c vehicle is more likely to fly: that dash chance (0.83) predates the CFD drag.

::fig cost:cost/figs/fig10_shorten.png | Shortening plans of the G.2 provisional rerun (cost against completion; see 19.6). | cost/ (PR #84)

### Airframe-count trade

::gen prog.airframes | P(Boom attempt flown) and cost per successful attempt against the number of airframe sets, lean and full test, G.2 provisional run. | cost/out/results.json
::fig cost:cost/figs/fig11_airframes.png | Airframe-count trade (workstream figure). | cost/ (PR #84)

| Airframe sets | P(attempt flown), modal rates, given gate A passed | P(attempt flown), with rate uncertainty | Cost P50 (full test) | Cost per success (full test) |
|---|---|---|---|---|
| 1 | {{j:cost:cost/out/results.json#airframe_trade.5.p_success_modal|pct|0}} | {{j:cost:cost/out/results.json#airframe_trade.5.p_success|pct|0}} | ${{j:cost:cost/out/results.json#airframe_trade.5.cost.p50|int|0}} | ${{j:cost:cost/out/results.json#airframe_trade.5.cost_per_success|int|0}} |
| 2 | {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} | {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} | ${{j:cost:cost/out/results.json#airframe_trade.6.cost.p50|int|0}} | ${{j:cost:cost/out/results.json#airframe_trade.6.cost_per_success|int|0}} |
| 3 | {{j:cost:cost/out/results.json#airframe_trade.7.p_success_modal|pct|0}} | {{j:cost:cost/out/results.json#airframe_trade.7.p_success|pct|0}} | ${{j:cost:cost/out/results.json#airframe_trade.7.cost.p50|int|0}} | ${{j:cost:cost/out/results.json#airframe_trade.7.cost_per_success|int|0}} |
| 4 | {{j:cost:cost/out/results.json#airframe_trade.8.p_success_modal|pct|0}} | {{j:cost:cost/out/results.json#airframe_trade.8.p_success|pct|0}} | ${{j:cost:cost/out/results.json#airframe_trade.8.cost.p50|int|0}} | ${{j:cost:cost/out/results.json#airframe_trade.8.cost_per_success|int|0}} |
| 5 | {{j:cost:cost/out/results.json#airframe_trade.9.p_success_modal|pct|0}} | {{j:cost:cost/out/results.json#airframe_trade.9.p_success|pct|0}} | ${{j:cost:cost/out/results.json#airframe_trade.9.cost.p50|int|0}} | ${{j:cost:cost/out/results.json#airframe_trade.9.cost_per_success|int|0}} |

A second airframe set lifts P(attempt flown) from {{j:cost:cost/out/results.json#airframe_trade.5.p_success|pct|0}} to {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} for ${{j:cost:cost/out/results.json#airframe_trade.6.cost.p50|int|0}} against ${{j:cost:cost/out/results.json#airframe_trade.5.cost.p50|int|0}} at P50, and a third to {{j:cost:cost/out/results.json#airframe_trade.7.p_success|pct|0}} at ${{j:cost:cost/out/results.json#airframe_trade.7.cost.p50|int|0}}. Cost per success keeps falling to five sets in the model, but the model has no common-cause failure, and the gate A stop ceiling ({{j:cost:cost/out/results.json#options.G-F.p_stop|pct|0}} of campaigns never fly) limits every curve, so airframes beyond two buy only the later part of the campaign. Because airframe builds wait for gate A, one cheap and useful lever is to order the second set only after the bench result is known: the stop branch then saves the second set. The probabilities depend entirely on ASSUMED per-flight rates and gate odds.

## 19.4 Schedule and milestones

::gen prog.milestones | G-F milestones with P10 to P80 spread (G.2 provisional run), from design release through gates A and B to the Boom attempt or end of programme. | cost/out/results.json
::fig cost:cost/figs/fig6_gantt.png | Resource-levelled Gantt, G.2 provisional run. | cost/ (PR #84)
::fig cost:cost/figs/fig7_loading.png | Crew loading by week. | cost/ (PR #84)

Gate A (the burner bench decision, T25) falls at P50 week {{j:cost:cost/out/results.json#options.G-F.milestones.Gate A: burner bench decision.p50|x|0}} from 2026-12-28 (about 2028-02-12) and gate B (the rating test, T27) at week {{j:cost:cost/out/results.json#options.G-F.milestones.Gate B: rating test decision.p50|x|0}} (about 2028-05-28; dates from cost/out/results.json, G.2 provisional run). The airframe builds therefore start only after the first decision, and the integration task T40 only after the second, so the gates sit in series with the build; the program is over at P50 week {{j:cost:cost/out/results.json#options.G-F.end.p50|x|0}} against {{j:cost:cost/out/results.json#f2.options.D-F.end.p50|x|0}} for the Rev F.2 plan in the same model. The program is over (Boom attempt flown or ended) at week {{j:cost:cost/out/results.json#options.G-F.tasks.32.f50|x|0}} at P50 (P50 / P80 dates {{ch:cost_schedule:Program over P50 / P80, G-F}}). The long poles are the engine (on hand at P50 week {{j:cost:cost/out/results.json#options.G-F.milestones.Engine on hand.p50|x|0}}), the rig phase A (engine accepted at week {{j:cost:cost/out/results.json#options.G-F.milestones.Rig Phase A complete, engine accepted.p50|x|0}}) and the structural proof tests.

<b>Gate order.</b> The G.2 provisional run also compared three orders for the two gates (no-go means gate A fails or the rating is 0 %; no-go probability {{j:cost:cost/out/results.json#gate_orders.0.p_nogo|pct|1}}, which uses the assumed gate B odds):

| Order | Decision P50 (weeks) | Decision P80 (weeks) | Mean spend to the decision | Program over P50 (weeks) |
|---|---|---|---|---|
| A first, then B (baseline) | {{j:cost:cost/out/results.json#gate_orders.0.t_dec_p50|x|0}} | {{j:cost:cost/out/results.json#gate_orders.0.t_dec_p80|x|0}} | ${{j:cost:cost/out/results.json#gate_orders.0.c_dec_mean|int|0}} | {{j:cost:cost/out/results.json#gate_orders.0.end_p50|x|0}} |
| B first, then A | {{j:cost:cost/out/results.json#gate_orders.1.t_dec_p50|x|0}} | {{j:cost:cost/out/results.json#gate_orders.1.t_dec_p80|x|0}} | ${{j:cost:cost/out/results.json#gate_orders.1.c_dec_mean|int|0}} | {{j:cost:cost/out/results.json#gate_orders.1.end_p50|x|0}} |
| A and B in parallel | {{j:cost:cost/out/results.json#gate_orders.2.t_dec_p50|x|0}} | {{j:cost:cost/out/results.json#gate_orders.2.t_dec_p80|x|0}} | ${{j:cost:cost/out/results.json#gate_orders.2.c_dec_mean|int|0}} | {{j:cost:cost/out/results.json#gate_orders.2.end_p50|x|0}} |

Running the gates in parallel decides soonest (decision P50 about 2028-03-22 against 2028-05-09 for A first, per the hand-off) and cheapest, but the differences are small and the rating odds are assumed. Starting the airframe before gate A saves no time because the crew is the limit (hand-off, scenario P5).

The Boom attempt needs a supersonic airspace agreement: task T08 models a lead of 12 to 60 weeks, but it cannot model a failed route, and the cost hand-off states that no authorisation route is known for supersonic flight at 4 to 5 km above ground [@FAR]. The G.2 dash is at 8 km, which needs a still different approval; this is carried as risk R13 in section 21.

## 19.5 Sensitivity

::fig cost:cost/figs/fig4_tornado_cost.png | Cost sensitivity (tornado), G-F. | cost/ (PR #84)
::fig cost:cost/figs/fig5_tornado_end.png | Completion-date sensitivity, G-F. | cost/ (PR #84)

The strongest positive rank correlations of cost in G-F are the ASSUMED price multiplier (ρ = {{j:cost:cost/out/results.json#options.G-F.spearman.29.rho_cost|x|2}}), the CLASS price multiplier ({{j:cost:cost/out/results.json#options.G-F.spearman.28.rho_cost|x|2}}), the range fee ({{j:cost:cost/out/results.json#options.G-F.spearman.31.rho_cost|x|2}}), the engine price ({{j:cost:cost/out/results.json#options.G-F.spearman.30.rho_cost|x|2}}), the legal cost ({{j:cost:cost/out/results.json#options.G-F.spearman.32.rho_cost|x|2}}) and the flight-day cost ({{j:cost:cost/out/results.json#options.G-F.spearman.33.rho_cost|x|2}}). The largest single correlations are negative and belong to the gate A stop events: burner efficiency ({{j:cost:cost/out/results.json#options.G-F.spearman.40.rho_cost|x|2}} with cost and {{j:cost:cost/out/results.json#options.G-F.spearman.40.rho_end|x|2}} with finish date) and flame holding ({{j:cost:cost/out/results.json#options.G-F.spearman.41.rho_cost|x|2}} and {{j:cost:cost/out/results.json#options.G-F.spearman.41.rho_end|x|2}}), because a stopped campaign is cheaper and finishes earlier; the reheat-module loss event has the opposite sign ({{j:cost:cost/out/results.json#options.G-F.spearman.47.rho_cost|x|2}}). The finish date is driven by hours per week (ρ = {{j:cost:cost/out/results.json#options.G-F.spearman.0.rho_end|x|2}}), effort growth ({{j:cost:cost/out/results.json#options.G-F.spearman.2.rho_end|x|2}}), the learning factor ({{j:cost:cost/out/results.json#options.G-F.spearman.1.rho_end|x|2}}) and the flyable-days-per-week rate ({{j:cost:cost/out/results.json#options.G-F.spearman.16.rho_end|x|2}}); individual lead times have near-zero rank correlation because those parts are not on the dominant chain.

<i>P(attempt flown)</i> is an output of the sensitivity run. In the tornado (whose base point is {{j:cost:cost/out/results.json#options.G-F.tornado.base_ok|pct|0}}, the one-at-a-time mode-input point, not the Monte-Carlo {{j:cost:cost/out/results.json#options.G-F.p_success|pct|0}}) the per-flight loss multiplier moves it from {{j:cost:cost/out/results.json#options.G-F.tornado.rows.18.ok_lo|pct|0}} to {{j:cost:cost/out/results.json#options.G-F.tornado.rows.18.ok_hi|pct|0}} (low to high loss rate), the repeat multiplier from {{j:cost:cost/out/results.json#options.G-F.tornado.rows.19.ok_lo|pct|0}} to {{j:cost:cost/out/results.json#options.G-F.tornado.rows.19.ok_hi|pct|0}}, and the gate A flame-holding probability from {{j:cost:cost/out/results.json#options.G-F.tornado.rows.41.ok_lo|pct|0}} to {{j:cost:cost/out/results.json#options.G-F.tornado.rows.41.ok_hi|pct|0}}. The tornado does not resolve the gate B odds (rows are flat at the base), although the rank correlation of P(attempt) with the gate B no-rating event ({{j:cost:cost/out/results.json#options.G-F.spearman.44.rho_ok|x|2}}) and with the reheat-module loss ({{j:cost:cost/out/results.json#options.G-F.spearman.47.rho_ok|x|2}}) and engine loss ({{j:cost:cost/out/results.json#options.G-F.spearman.46.rho_ok|x|2}}) is larger, because those events occur only on the branches that reached the flights. Crew hours make the attempt earlier but not more likely.

### Hours per week
Because the schedule is crew-limited, completion varies roughly as the inverse of weekly hours while cost barely moves:

::gen prog.hours | Deterministic completion and cost against hours per person per week for the four options of the G.2 provisional run (3 people). | cost/out/results.json
::fig cost:cost/figs/fig8_hours_sweep.png | Completion date against hours per week (workstream figure, Monte-Carlo). | cost/ (PR #84)

| Hours per person per week | Completion (G-F, deterministic) | Cost (G-F) |
|---|---|---|
| 10 | week {{j:cost:cost/out/results.json#options.G-F.sweep_hours.1.end|x|0}} | ${{j:cost:cost/out/results.json#options.G-F.sweep_hours.1.cost|int|0}} |
| 20 | week {{j:cost:cost/out/results.json#options.G-F.sweep_hours.3.end|x|0}} | ${{j:cost:cost/out/results.json#options.G-F.sweep_hours.3.cost|int|0}} |
| 40 | week {{j:cost:cost/out/results.json#options.G-F.sweep_hours.5.end|x|0}} | ${{j:cost:cost/out/results.json#options.G-F.sweep_hours.5.cost|int|0}} |

Doubling hours from 20 to 40 moves the deterministic finish from week {{j:cost:cost/out/results.json#options.G-F.sweep_hours.3.end|x|0}} to week {{j:cost:cost/out/results.json#options.G-F.sweep_hours.5.end|x|0}}, with diminishing return because lead times and bench runs do not scale with crew.

## 19.6 Shortening options (G.2 provisional rerun)

The shortening scenarios (<code>scenarios.py</code>) were rerun for the G.2 provisional model (hand-off, 2026-12-22), now including the early-airframe lever. The plans are priced on the G.0 bill and use the same assumed gate B odds, so only the ranking is informative.

::fig cost:cost/figs/fig9_leadtimes.png | Lead-time sensitivity. | cost/ (PR #84)

| Plan (G.2 provisional run) | Cost P50 | Boom attempt P50 (weeks) | P(attempt flown) |
|---|---|---|---|
| P0 Baseline: full test, 2 airframes | ${{j:cost:cost/out/results.json#scenarios.0.cost.p50|int|0}} | {{j:cost:cost/out/results.json#scenarios.0.end.p50|x|0}} | {{j:cost:cost/out/results.json#scenarios.0.p_success|pct|0}} |
| P1 Lean test, 2 airframes | ${{j:cost:cost/out/results.json#scenarios.1.cost.p50|int|0}} | {{j:cost:cost/out/results.json#scenarios.1.end.p50|x|0}} | {{j:cost:cost/out/results.json#scenarios.1.p_success|pct|0}} |
| P2 Full test, 3 airframes | ${{j:cost:cost/out/results.json#scenarios.2.cost.p50|int|0}} | {{j:cost:cost/out/results.json#scenarios.2.end.p50|x|0}} | {{j:cost:cost/out/results.json#scenarios.2.p_success|pct|0}} |
| P3 Full test, 2 airframes, COTS gear set (ER-200) | ${{j:cost:cost/out/results.json#scenarios.3.cost.p50|int|0}} | {{j:cost:cost/out/results.json#scenarios.3.end.p50|x|0}} | {{j:cost:cost/out/results.json#scenarios.3.p_success|pct|0}} |
| P4 Full test, 2 airframes, outsource labour-heavy packages | ${{j:cost:cost/out/results.json#scenarios.4.cost.p50|int|0}} | {{j:cost:cost/out/results.json#scenarios.4.end.p50|x|0}} | {{j:cost:cost/out/results.json#scenarios.4.p_success|pct|0}} |
| P5 Full test, 2 airframes, airframe build starts before gate A | ${{j:cost:cost/out/results.json#scenarios.5.cost.p50|int|0}} | {{j:cost:cost/out/results.json#scenarios.5.end.p50|x|0}} | {{j:cost:cost/out/results.json#scenarios.5.p_success|pct|0}} |
| P6 Shortened: lean, 2 airframes, COTS, outsourcing, early airframe | ${{j:cost:cost/out/results.json#scenarios.6.cost.p50|int|0}} | {{j:cost:cost/out/results.json#scenarios.6.end.p50|x|0}} | {{j:cost:cost/out/results.json#scenarios.6.p_success|pct|0}} |
| P7 Cheapest and fastest: lean, 1 airframe, COTS, outsourcing, early airframe | ${{j:cost:cost/out/results.json#scenarios.7.cost.p50|int|0}} | {{j:cost:cost/out/results.json#scenarios.7.end.p50|x|0}} | {{j:cost:cost/out/results.json#scenarios.7.p_success|pct|0}} |

The best plan that keeps two airframes (P6) costs about ${{j:cost:cost/out/results.json#scenarios.6.cost.p50|int|0}} at P50 for a Boom attempt in about October 2029 with P(attempt flown) {{j:cost:cost/out/results.json#scenarios.6.p_success|pct|0}} (hand-off). Outsourcing (P4) buys the date for money (extra ${{j:cost:cost/out/results.json#scenarios.4.extra_total|int|0}}); the one-airframe plan (P7) is the cheapest ($279 k, March 2029 in the hand-off) but gives up most of the chance ({{j:cost:cost/out/results.json#scenarios.7.p_success|pct|0}}). Starting an airframe before gate A (P5) saves no time because the crew is the limit. The earlier F.2 plans of the same table (dry engine, no gates) are in results.json under f2.scenarios and are not reproduced here.

## 19.7 Status against Rev G.2 rc2c

::open The estimate prices the <b>Rev G.0 bill</b> (cost hand-off, PR #84 c9d1f80, G.2 provisional rerun). The package baseline is Rev G.2 rc2c (bill {{g2c.bill}} ex-C01 against {{g0.mass.total}} for G.0: module {{g2c.module}}, gear and chute {{g2c.gear_chute}}, tank {{g2c.tank}}, fuselage 2.57 m); the bill has not been re-priced. The afterburner build pack ($32.6 k, $40.7 k with contingency, customengine/abm/buildpack) is not in the cost bill. Rerun: <code>python3 cost/build_cost.py 3000</code> (about 12 min) then <code>python3 cost/build_report.py</code>.
::open Gate A odds are analysed priors (efficiency, flame holding, wall); gate B odds (4 % rating {{j:cost:cost/out/results.json#events.g_r4.p|pct|0}}, no rating {{j:cost:cost/out/results.json#events.g_r0.p|pct|0}}), the dash multipliers (×0.93, ×0.45) and controller incompatibility ({{j:cost:cost/out/results.json#events.p_ctrl.p|pct|0}}) are ASSUMED and <b>predate the CFD</b>. The base dash chance 0.83 is not the rc2c P(dash) ({{g2c.dash.a.h8.mid}} with the 6 % rating, {{g2c.dash.b.h8.mid}} R-lite, mid Reynolds, M1.05 at 8 km); the campaign does not sample the 25 kg rule (P(MTOW ≤ 25 kg) {{g2c.pol.p_le25}} policy, {{g2c.aud.p_le25}} audited; the cost hand-off uses a 55 % compliance row), and the model has no R-lite (8 % rating) branch. The "P(attempt flown)" of this section is not the joint of section 11B ({{g2c.joint.b.h8.mid.pol}} to {{g2c.joint.b.h8.mid.aud}} for R-lite).
::open Only about 10 % of the bill by value is sourced (29 % CLASS, 61 % ASSUMED); the P550 price ($14 k) is a guess until a quote arrives; range, legal, flight-day and high-altitude operations costs are ASSUMED. The afterburner thread's own cost ($43 k, 14 months, $6 k engines) is not reconciled with the model's afterburner and propulsion groups.
::open Every per-flight loss and repeat rate in the campaign model (stage table, 19.2) is ASSUMED, taken from the PR #89 ladder, and no common-cause failure is modelled, so P(attempt flown) is an upper bound; with rate uncertainty it falls from {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} (modal, given gate A passed) to {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} for two airframes. Stage labels S6 to S8 still carry the F.2 Mach and altitude points.
::open Redesign time to reach 25 kg is not in the schedule. No authorisation route is known for supersonic flight at 4 to 5 km; the 8 km dash needs its own approval. The Boom attempt is assumed to be allowed: the no-route finding (R13) is not a modelled failure.
::open Quantities of prepreg and foam use scaled areas and should be re-derived for the rc2c fuselage (2.57 m) and wing (0.20 m&sup2;).
