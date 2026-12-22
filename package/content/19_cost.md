---
id: cost
num: 19
title: Program cost and schedule for a team of three
group: Program
status: draft
basis: F2
blurb: Rev F.2 costed bill, hours-based labour, resource-levelled schedule, flight-test campaign Monte-Carlo with one to five airframes, tornado, shortening scenarios at 20 h per person per week.
chapters: [cost_schedule]
links: [manufacturing, test, risks]
reqs: [R11]
---
::key Cost P50, dry engine, full test | {{ch:cost_schedule:Cost P10 / P50 / P80, D-F}}
::key Boom attempt done, D-F | {{ch:cost_schedule:Boom attempt complete P50 / P80, D-F}}
::key Person-hours P50 / P80 | {{ch:cost_schedule:Person-hours P50 / P80 (D-F)}}
::key Hours per week sensitivity | Deterministic finish {{j:cost:cost/out/results.json#options.D-F.sweep_hours.3.end|x|0}} weeks at 20 h/week, {{j:cost:cost/out/results.json#options.D-F.sweep_hours.5.end|x|0}} weeks at 40 h/week
::key P(Boom attempt flown), two airframes | {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} at modal flight rates; {{j:cost:cost/out/results.json#options.D-F.p_success|pct|0}} in the Monte-Carlo with rate uncertainty
::key Recommended airframe policy | Full test, two airframe sets (D-F). {{j:cost:cost/out/results.json#options.D-F.cost.p50|int|0}} at P50, {{j:cost:cost/out/results.json#airframe_trade.6.cost_per_success|int|0}} per successful attempt
::status The estimate is re-run on the Rev F.2 bill (cost hand-off, PR #84: ER-200 retracts with custom 90 mm oleos, drag chute, larger canard with two HV70 servos; {{f2.mass.total}} bill mass in this package). The baseline is now a campaign model: the flight-test ladder S0 to S8 of the PR #89 plan is simulated flight by flight with losses, airframe rebuilds and engine replacement, and the plan carries <b>two airframe sets</b>. The Boom attempt is flown in {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} of campaigns at modal flight rates and {{j:cost:cost/out/results.json#options.D-F.p_success|pct|0}} with rate uncertainty, so the headline cost is the price of an <i>attempt</i>, not of a success. Only 13 % of the core bill by value is vendor-sourced, so the dollar figures are an order-of-magnitude plan, not a quote. The schedule is crew-limited: hours per week per person move the finish date far more than money does.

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

Lead times (engine, composite stock, range agreement) are waits, not labour, so they run in parallel with other work. The <i>criticality index</i> of a task is the fraction of Monte-Carlo runs in which it lies on the critical path. In the D-F option the planning chain (design release, drawings) is on the critical path in {{j:cost:cost/out/results.json#options.D-F.crit_index.T01|pct|0}} of runs, the integration, GVT, ground and flight-test tasks T40 to T52 (including the Boom notice T51n) in {{j:cost:cost/out/results.json#options.D-F.crit_index.T40|pct|0}}, the thrust-rig runs (T21) in {{j:cost:cost/out/results.json#options.D-F.crit_index.T21|pct|0}}, and the fuselage and fuel-system tasks T32 and T34 in {{j:cost:cost/out/results.json#options.D-F.crit_index.T32|pct|0}} and {{j:cost:cost/out/results.json#options.D-F.crit_index.T34|pct|0}}.

::gen prog.pert | Triangular distribution used in the cost model against the PERT beta for the same mode. | theory, Malcolm et al. 1959

### Flight-test campaign model and airframe count
Rev F.1 priced a crash as a lump event. Rev F.2 simulates the campaign itself, using the nine-stage ladder of the flight-test plan (section 24A): each stage S<i>i</i> needs <i>n<sub>i</sub></i> successful flights, each flight is lost with probability <i>p<sub>ℓ,i</sub></i> and, if it survives, may be a no-go repeat with probability <i>p<sub>r,i</sub></i>; the dash stages use a dash success probability scaled by an engine thrust factor. A lost airframe costs repair or a new set, a rebuild delay and, with probability {{j:cost:cost/out/results.json#events.p_engloss.p|pct|0}}, the engine; if a spare set exists the campaign resumes after a short wait and re-flies half the earlier stages. The Boom attempt (S8) is flown if the campaign reaches it before the airframes and the budget run out. With <i>A</i> airframe sets the probability of reaching S8 is approximately

$$ P_{attempt}(A) \approx 1 - \prod_{a=1}^{A}\bigl(1 - P_a\bigr) $$

where <i>P<sub>a</sub></i> is the probability that set <i>a</i> survives to S8 given the earlier ones were lost (the simulation does the bookkeeping because retest fractions and engine losses couple the sets). The trade of cost per successful attempt against <i>A</i> is the reason the baseline is two sets: the third set raises <i>P<sub>attempt</sub></i> but its marginal cost per additional success is higher. Every per-flight rate is ASSUMED (judgement carried from the PR #89 ladder); no common-cause failure (a systematic defect that kills every airframe) is modelled, so the probabilities are upper bounds.

### Monte-Carlo and sensitivity
Cost and finish date are sampled together ({{j:cost:cost/out/results.json#n_mc|int|0}} runs per option) so their correlation is kept. Quantiles P10, P50 and P80 are read from the sample. Sensitivity is given two ways: a one-at-a-time <b>tornado</b> (each input moved from its P10-like to P90-like value with the rest at the mode) and a rank-correlation table (Spearman, [@Spearman1904]) from the Monte-Carlo sample, which stays valid when the model is nonlinear. For global rather than local sensitivity indices see [@Saltelli]; the sampling idea goes back to [@MetropolisUlam].

## 19.2 Inputs

Every price, hours value and distribution carries a status: SOURCED (vendor page read, URL and date), CLASS (typical catalogue class, quote needed) or ASSUMED (judgement). The Rev F.2 bill has 77 core lines in the cost workstream. The hand-typed lines below are from the cost hand-off (cost/HANDOFF.md, PR #84).

- Sourced share of the core bill by value is 13.2 % (18 of 77 lines), CLASS 38.1 % and ASSUMED 48.7 % (flight operations, engine, Volz servos, rig air supply). The engine is $16 k, scaled from a P300-PRO price of $6,842, because the vendor lists the P1000-PRO as price on request.
- Crew: three people at {{j:cost:cost/out/results.json#dist.hrs_wk.mode|x|0}} h/week mode, triangular {{j:cost:cost/out/results.json#dist.hrs_wk.lo|x|0}} to {{j:cost:cost/out/results.json#dist.hrs_wk.hi|x|0}}.
- Event probabilities (all judgement): first prepreg cure scrapped {{j:cost:cost/out/results.json#events.p_cure.p|pct|0}}, rig EGT above limit {{j:cost:cost/out/results.json#events.p_egt.p|pct|0}}, proof-test failure {{j:cost:cost/out/results.json#events.p_proof.p|pct|0}}, GVT finding {{j:cost:cost/out/results.json#events.p_gvt.p|pct|0}}, reheat-module findings {{j:cost:cost/out/results.json#events.p_ab.p|pct|0}}, reheat module lost {{j:cost:cost/out/results.json#events.p_abloss.p|pct|0}}, engine lost given an airframe loss {{j:cost:cost/out/results.json#events.p_engloss.p|pct|0}}.
- Four options: dry or reheat (afterburner) engine, lean or full test programme (D-L, D-F, A-L, A-F). Lean carries one airframe set and no spare, full carries two. D-F (dry engine, full test, two airframes) is the recommended basis; the airframe count A = 1 to 5 is a separate trade.
- Flight campaign: flyable days per week {{j:cost:cost/out/results.json#dist.rate.lo|x|2}} / {{j:cost:cost/out/results.json#dist.rate.mode|x|2}} / {{j:cost:cost/out/results.json#dist.rate.hi|x|2}}, flights per flight day {{j:cost:cost/out/results.json#dist.fpd.lo|x|1}} to {{j:cost:cost/out/results.json#dist.fpd.hi|x|1}}, rebuild after a loss {{j:cost:cost/out/results.json#dist.rebuild_wk.lo|x|0}} to {{j:cost:cost/out/results.json#dist.rebuild_wk.hi|x|0}} weeks, per-flight loss multiplier {{j:cost:cost/out/results.json#dist.loss_mult.lo|x|1}} to {{j:cost:cost/out/results.json#dist.loss_mult.hi|x|1}}. The stage table is below.
- Start date 2026-12-28.

| Stage | Successful flights needed | Loss probability per flight | No-go repeat probability |
|---|---|---|---|
| {{j:cost:cost/out/results.json#stages.0.0} | {{j:cost:cost/out/results.json#stages.0.1|int|0} | {{j:cost:cost/out/results.json#stages.0.2|pct|1} | {{j:cost:cost/out/results.json#stages.0.3|pct|0} |
| {{j:cost:cost/out/results.json#stages.1.0} | {{j:cost:cost/out/results.json#stages.1.1|int|0} | {{j:cost:cost/out/results.json#stages.1.2|pct|1} | {{j:cost:cost/out/results.json#stages.1.3|pct|0} |
| {{j:cost:cost/out/results.json#stages.2.0} | {{j:cost:cost/out/results.json#stages.2.1|int|0} | {{j:cost:cost/out/results.json#stages.2.2|pct|1} | {{j:cost:cost/out/results.json#stages.2.3|pct|0} |
| {{j:cost:cost/out/results.json#stages.3.0} | {{j:cost:cost/out/results.json#stages.3.1|int|0} | {{j:cost:cost/out/results.json#stages.3.2|pct|1} | {{j:cost:cost/out/results.json#stages.3.3|pct|0} |
| {{j:cost:cost/out/results.json#stages.4.0} | {{j:cost:cost/out/results.json#stages.4.1|int|0} | {{j:cost:cost/out/results.json#stages.4.2|pct|1} | {{j:cost:cost/out/results.json#stages.4.3|pct|0} |
| {{j:cost:cost/out/results.json#stages.5.0} | {{j:cost:cost/out/results.json#stages.5.1|int|0} | {{j:cost:cost/out/results.json#stages.5.2|pct|1} | {{j:cost:cost/out/results.json#stages.5.3|pct|0} |
| {{j:cost:cost/out/results.json#stages.6.0} | {{j:cost:cost/out/results.json#stages.6.1|int|0} | {{j:cost:cost/out/results.json#stages.6.2|pct|1} | {{j:cost:cost/out/results.json#stages.6.3|pct|0} |
| {{j:cost:cost/out/results.json#stages.7.0} | {{j:cost:cost/out/results.json#stages.7.1|int|0} | {{j:cost:cost/out/results.json#stages.7.2|pct|1} | {{j:cost:cost/out/results.json#stages.7.3|pct|0} |
| {{j:cost:cost/out/results.json#stages.8.0} | {{j:cost:cost/out/results.json#stages.8.1|int|0} | {{j:cost:cost/out/results.json#stages.8.2|pct|1} | {{j:cost:cost/out/results.json#stages.8.3|pct|0} |

All stage rates are ASSUMED (PR #89 flight-test logic carried into the cost model).

## 19.3 Results

| Option | Airframe sets | P(attempt flown, MC) | Cost P10 / P50 / P80 | Boom attempt complete P50 / P80 |
|---|---|---|---|---|
| Dry engine, lean test (D-L) | {{j:cost:cost/out/results.json#options.D-L.airframes|int|0} | {{j:cost:cost/out/results.json#options.D-L.p_success|pct|0} | {{ch:cost_schedule:Cost P10 / P50 / P80, D-L}} | {{ch:cost_schedule:Boom attempt complete P50 / P80, D-L}} |
| Dry engine, full test (D-F) | {{j:cost:cost/out/results.json#options.D-F.airframes|int|0} | {{j:cost:cost/out/results.json#options.D-F.p_success|pct|0} | {{ch:cost_schedule:Cost P10 / P50 / P80, D-F}} | {{ch:cost_schedule:Boom attempt complete P50 / P80, D-F}} |
| Afterburner, lean test (A-L) | {{j:cost:cost/out/results.json#options.A-L.airframes|int|0} | {{j:cost:cost/out/results.json#options.A-L.p_success|pct|0} | {{ch:cost_schedule:Cost P10 / P50 / P80, A-L}} | {{ch:cost_schedule:Boom attempt complete P50 / P80, A-L}} |
| Afterburner, full test (A-F) | {{j:cost:cost/out/results.json#options.A-F.airframes|int|0} | {{j:cost:cost/out/results.json#options.A-F.p_success|pct|0} | {{ch:cost_schedule:Cost P10 / P50 / P80, A-F}} | {{ch:cost_schedule:Boom attempt complete P50 / P80, A-F}} |

The cost and date are for the Boom attempt <i>flown or the programme ended</i>, not for a success: in {{j:cost:cost/out/results.json#options.D-F.p_success|pct|0}} of D-F campaigns the airframes get through the ladder to S8. The expected number of airframe losses is {{j:cost:cost/out/results.json#options.D-F.losses_mean|x|1}} per campaign (median flights {{j:cost:cost/out/results.json#options.D-F.flights_p50|int|0}}). Cost per successful attempt is ${{j:cost:cost/out/results.json#options.D-F.cost_per_success|int|0}} for D-F against ${{j:cost:cost/out/results.json#options.D-L.cost_per_success|int|0}} for the lean one-airframe plan, which is cheaper to start but about twice as expensive per successful attempt.

The recommended D-F plan needs {{ch:cost_schedule:Person-hours P50 / P80 (D-F)}} of crew time at P50 and P80 against a deterministic {{j:cost:cost/out/results.json#options.D-F.hours.det|int|0}} task hours (crew hours {{j:cost:cost/out/results.json#options.D-F.hours.crew_det|int|0}} after the learning factor). Of the deterministic cash cost of ${{j:cost:cost/out/results.json#options.D-F.det_cost|int|0}}, flight operations are ${{j:cost:cost/out/results.json#options.D-F.det_groups.Flight ops|int|0}}, the thrust rig ${{j:cost:cost/out/results.json#options.D-F.det_groups.Thrust rig|int|0}}, tooling ${{j:cost:cost/out/results.json#options.D-F.det_groups.Tooling|int|0}} and propulsion ${{j:cost:cost/out/results.json#options.D-F.det_groups.Propulsion|int|0}}. Within the D-F cost, the campaign adds loss repair ${{j:cost:cost/out/results.json#options.D-F.det_groups.Loss repair and requalification|int|0}} and engine replacement ${{j:cost:cost/out/results.json#options.D-F.det_groups.Engine replacement after losses|int|0}} to the deterministic total. A reheat module adds about ${{j:cost:cost/out/results.json#extras.ab_delta_cost.F|int|0}} and {{j:cost:cost/out/results.json#extras.ab_delta_wk.F|x|1}} weeks in the full test programme.

::fig cost:cost/figs/fig1_cost_stack.png | Cost by category and option. | cost/ (PR #84)
::gen prog.scatter | Cost and completion of the four options (P10 to P80 boxes) and the seven shortening scenarios. | cost/out/results.json
::fig cost:cost/figs/fig2_cost_cdf.png | Cost distribution (Monte-Carlo). | cost/ (PR #84)
::fig cost:cost/figs/fig3_end_cdf.png | Completion-date distribution. | cost/ (PR #84)

### Airframe-count trade

::gen prog.airframes | P(Boom attempt flown) and cost per successful attempt against the number of airframe sets, lean and full test. | cost/out/results.json
::fig cost:cost/figs/fig11_airframes.png | Airframe-count trade (workstream figure). | cost/ (PR #84)

| Airframe sets | P(attempt flown), modal rates | P(attempt flown), with rate uncertainty | Cost P50 (full test) | Cost per success (full test) |
|---|---|---|---|---|
| 1 | {{j:cost:cost/out/results.json#airframe_trade.5.p_success_modal|pct|0} | {{j:cost:cost/out/results.json#airframe_trade.5.p_success|pct|0} | ${{j:cost:cost/out/results.json#airframe_trade.5.cost.p50|int|0} | ${{j:cost:cost/out/results.json#airframe_trade.5.cost_per_success|int|0} |
| 2 | {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0} | {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0} | ${{j:cost:cost/out/results.json#airframe_trade.6.cost.p50|int|0} | ${{j:cost:cost/out/results.json#airframe_trade.6.cost_per_success|int|0} |
| 3 | {{j:cost:cost/out/results.json#airframe_trade.7.p_success_modal|pct|0} | {{j:cost:cost/out/results.json#airframe_trade.7.p_success|pct|0} | ${{j:cost:cost/out/results.json#airframe_trade.7.cost.p50|int|0} | ${{j:cost:cost/out/results.json#airframe_trade.7.cost_per_success|int|0} |
| 4 | {{j:cost:cost/out/results.json#airframe_trade.8.p_success_modal|pct|0} | {{j:cost:cost/out/results.json#airframe_trade.8.p_success|pct|0} | ${{j:cost:cost/out/results.json#airframe_trade.8.cost.p50|int|0} | ${{j:cost:cost/out/results.json#airframe_trade.8.cost_per_success|int|0} |
| 5 | {{j:cost:cost/out/results.json#airframe_trade.9.p_success_modal|pct|0} | {{j:cost:cost/out/results.json#airframe_trade.9.p_success|pct|0} | ${{j:cost:cost/out/results.json#airframe_trade.9.cost.p50|int|0} | ${{j:cost:cost/out/results.json#airframe_trade.9.cost_per_success|int|0} |

A second airframe set lifts P(attempt flown) from {{j:cost:cost/out/results.json#airframe_trade.5.p_success_modal|pct|0}} to {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} at modal rates ({{j:cost:cost/out/results.json#airframe_trade.5.p_success|pct|0}} to {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} with rate uncertainty). Cost P50 rises from ${{j:cost:cost/out/results.json#airframe_trade.5.cost.p50|int|0}} to ${{j:cost:cost/out/results.json#airframe_trade.6.cost.p50|int|0}}, so the second set costs much less than the first because tooling, the rig and the campaign overhead are shared, and cost per success falls from ${{j:cost:cost/out/results.json#airframe_trade.5.cost_per_success|int|0}} to ${{j:cost:cost/out/results.json#airframe_trade.6.cost_per_success|int|0}}. A third set reaches {{j:cost:cost/out/results.json#airframe_trade.7.p_success_modal|pct|0}} at ${{j:cost:cost/out/results.json#airframe_trade.7.cost.p50|int|0}} (P50). Two is the baseline because the third set adds build weeks and money for a gain that unmodelled common-cause failures (one wrong assumption kills every airframe) would erode; cost per success is flat beyond four sets. Lean and full test share the same flight-campaign model, so their P(attempt flown) columns are identical; the lean plan only differs in cost and in what it leaves untested before flight. The probabilities depend entirely on ASSUMED per-flight rates.

## 19.4 Schedule and milestones

::gen prog.milestones | D-F milestones with P10 to P80 spread, from design release to the Boom attempt. | cost/out/results.json
::fig cost:cost/figs/fig6_gantt.png | Resource-levelled Gantt. | cost/ (PR #84)
::fig cost:cost/figs/fig7_loading.png | Crew loading by week. | cost/ (PR #84)

The Rev F.2 ladder adds the chute and landing-data stage (S3) and the Boom 30-day notice (T51n); the Boom attempt (T52) is {{j:cost:cost/out/results.json#options.D-F.tasks.31.f50|x|0}} weeks at P50 (P50 / P80 dates {{ch:cost_schedule:Boom attempt complete P50 / P80, D-F}}). The long poles are the thrust rig Phase A (engine accepted at P50 week {{j:cost:cost/out/results.json#options.D-F.milestones.Rig Phase A complete, engine accepted.p50|x|0}} from 2026-12-28) and structural proof tests. The Boom attempt itself needs a supersonic airspace agreement: task T08 models an agreement lead of 12 to 60 weeks, but it cannot model a failed route, and the cost hand-off states that no authorisation route is known for supersonic flight at 4 to 5 km above ground [@FAR]. That is carried as risk R13 in section 21.

## 19.5 Sensitivity

::fig cost:cost/figs/fig4_tornado_cost.png | Cost sensitivity (tornado). | cost/ (PR #84)
::fig cost:cost/figs/fig5_tornado_end.png | Completion-date sensitivity. | cost/ (PR #84)

The strongest rank correlations of cost in D-F are the CLASS price multiplier (ρ = {{j:cost:cost/out/results.json#options.D-F.spearman.24.rho_cost|x|2}}), the range fee ({{j:cost:cost/out/results.json#options.D-F.spearman.27.rho_cost|x|2}}), the flight-day cost ({{j:cost:cost/out/results.json#options.D-F.spearman.29.rho_cost|x|2}}), the legal cost ({{j:cost:cost/out/results.json#options.D-F.spearman.28.rho_cost|x|2}}) and the ASSUMED price multiplier ({{j:cost:cost/out/results.json#options.D-F.spearman.25.rho_cost|x|2}}). The finish date is driven by hours per week (ρ = {{j:cost:cost/out/results.json#options.D-F.spearman.0.rho_end|x|2}}), effort growth ({{j:cost:cost/out/results.json#options.D-F.spearman.2.rho_end|x|2}}), the learning factor ({{j:cost:cost/out/results.json#options.D-F.spearman.1.rho_end|x|2}}) and, new in Rev F.2, the flyable-days-per-week rate ({{j:cost:cost/out/results.json#options.D-F.spearman.12.rho_end|x|2}}) of the flight campaign; lead times of individual parts have near zero rank correlation because those parts are not on the dominant chain.

The campaign model also makes <i>P(attempt flown)</i> an output of the sensitivity run. In the tornado the per-flight loss multiplier moves it from {{j:cost:cost/out/results.json#options.D-F.tornado.rows.14.ok_lo|pct|0}} to {{j:cost:cost/out/results.json#options.D-F.tornado.rows.14.ok_hi|pct|0}} (low to high loss rate), the repeat multiplier from {{j:cost:cost/out/results.json#options.D-F.tornado.rows.15.ok_lo|pct|0}} to {{j:cost:cost/out/results.json#options.D-F.tornado.rows.15.ok_hi|pct|0}}, and a 0.6 engine thrust factor on the dash drops it to {{j:cost:cost/out/results.json#options.D-F.tornado.rows.17.ok_lo|pct|0}} against a base of {{j:cost:cost/out/results.json#options.D-F.tornado.base_ok|pct|0}}. Nothing else moves it, including crew hours, so more hours make the attempt earlier but not more likely.

### Hours per week
Because the schedule is crew-limited, completion varies roughly as the inverse of weekly hours while cost barely moves:

::gen prog.hours | Deterministic completion and cost against hours per person per week for the four options (3 people). | cost/out/results.json
::fig cost:cost/figs/fig8_hours_sweep.png | Completion date against hours per week (workstream figure, Monte-Carlo). | cost/ (PR #84)

| Hours per person per week | Completion (D-F, deterministic) | Cost (D-F) |
|---|---|---|
| 10 | week {{j:cost:cost/out/results.json#options.D-F.sweep_hours.1.end|x|0}} | ${{j:cost:cost/out/results.json#options.D-F.sweep_hours.1.cost|int|0}} |
| 20 | week {{j:cost:cost/out/results.json#options.D-F.sweep_hours.3.end|x|0}} | ${{j:cost:cost/out/results.json#options.D-F.sweep_hours.3.cost|int|0}} |
| 40 | week {{j:cost:cost/out/results.json#options.D-F.sweep_hours.5.end|x|0}} | ${{j:cost:cost/out/results.json#options.D-F.sweep_hours.5.cost|int|0}} |

Doubling hours from 20 to 40 moves the deterministic finish from week {{j:cost:cost/out/results.json#options.D-F.sweep_hours.3.end|x|0}} to week {{j:cost:cost/out/results.json#options.D-F.sweep_hours.5.end|x|0}}, with diminishing return because lead times and rig runs do not scale with crew.

## 19.6 Shortening options

::fig cost:cost/figs/fig9_leadtimes.png | Lead-time sensitivity. | cost/ (PR #84)
::fig cost:cost/figs/fig10_shorten.png | Shortening scenarios (cost against date). | cost/ (PR #84)

The Rev F.2 report prices eight plans (P0 to P7), all against the baseline of full test and two airframe sets.

| Plan | Cost P50 | Boom attempt P50 (weeks) | P(attempt flown) |
|---|---|---|---|
| {{j:cost:cost/out/results.json#scenarios.0.id} {{j:cost:cost/out/results.json#scenarios.0.name} | ${{j:cost:cost/out/results.json#scenarios.0.cost.p50|int|0} | {{j:cost:cost/out/results.json#scenarios.0.end.p50|x|0} | {{j:cost:cost/out/results.json#scenarios.0.p_success|pct|0} |
| {{j:cost:cost/out/results.json#scenarios.1.id} {{j:cost:cost/out/results.json#scenarios.1.name} | ${{j:cost:cost/out/results.json#scenarios.1.cost.p50|int|0} | {{j:cost:cost/out/results.json#scenarios.1.end.p50|x|0} | {{j:cost:cost/out/results.json#scenarios.1.p_success|pct|0} |
| {{j:cost:cost/out/results.json#scenarios.2.id} {{j:cost:cost/out/results.json#scenarios.2.name} | ${{j:cost:cost/out/results.json#scenarios.2.cost.p50|int|0} | {{j:cost:cost/out/results.json#scenarios.2.end.p50|x|0} | {{j:cost:cost/out/results.json#scenarios.2.p_success|pct|0} |
| {{j:cost:cost/out/results.json#scenarios.3.id} {{j:cost:cost/out/results.json#scenarios.3.name} | ${{j:cost:cost/out/results.json#scenarios.3.cost.p50|int|0} | {{j:cost:cost/out/results.json#scenarios.3.end.p50|x|0} | {{j:cost:cost/out/results.json#scenarios.3.p_success|pct|0} |
| {{j:cost:cost/out/results.json#scenarios.4.id} {{j:cost:cost/out/results.json#scenarios.4.name} | ${{j:cost:cost/out/results.json#scenarios.4.cost.p50|int|0} | {{j:cost:cost/out/results.json#scenarios.4.end.p50|x|0} | {{j:cost:cost/out/results.json#scenarios.4.p_success|pct|0} |
| {{j:cost:cost/out/results.json#scenarios.5.id} {{j:cost:cost/out/results.json#scenarios.5.name} | ${{j:cost:cost/out/results.json#scenarios.5.cost.p50|int|0} | {{j:cost:cost/out/results.json#scenarios.5.end.p50|x|0} | {{j:cost:cost/out/results.json#scenarios.5.p_success|pct|0} |
| {{j:cost:cost/out/results.json#scenarios.6.id} {{j:cost:cost/out/results.json#scenarios.6.name} | ${{j:cost:cost/out/results.json#scenarios.6.cost.p50|int|0} | {{j:cost:cost/out/results.json#scenarios.6.end.p50|x|0} | {{j:cost:cost/out/results.json#scenarios.6.p_success|pct|0} |
| {{j:cost:cost/out/results.json#scenarios.7.id} {{j:cost:cost/out/results.json#scenarios.7.name} | ${{j:cost:cost/out/results.json#scenarios.7.cost.p50|int|0} | {{j:cost:cost/out/results.json#scenarios.7.end.p50|x|0} | {{j:cost:cost/out/results.json#scenarios.7.p_success|pct|0} |

Shortening now costs money. Outsourcing the labour-heavy packages (P4) buys the date but adds ${{j:cost:cost/out/results.json#scenarios.4.extra_total|int|0}} and takes the P50 from week {{j:cost:cost/out/results.json#scenarios.0.end.p50|x|0}} to week {{j:cost:cost/out/results.json#scenarios.4.end.p50|x|0}}; COTS assemblies (P3) add ${{j:cost:cost/out/results.json#scenarios.3.extra_total|int|0}} and cost about 1.3 kg of gear mass, which section 11 would have to absorb. The combined shortened plan with a lean test (P5) lands at ${{j:cost:cost/out/results.json#scenarios.5.cost.p50|int|0}} and week {{j:cost:cost/out/results.json#scenarios.5.end.p50|x|0}} (P50), against ${{j:cost:cost/out/results.json#scenarios.0.cost.p50|int|0}} and week {{j:cost:cost/out/results.json#scenarios.0.end.p50|x|0}} for the baseline; the cheapest and fastest plan (P7, one airframe) reaches week {{j:cost:cost/out/results.json#scenarios.7.end.p50|x|0}} but drops P(attempt flown) to {{j:cost:cost/out/results.json#scenarios.7.p_success|pct|0}}. The lean test option on two airframes (P1) is the cheapest plan that keeps the same P(attempt) as the baseline (${{j:cost:cost/out/results.json#scenarios.1.cost.p50|int|0}}), at the price of the Phase B ram-air rig and some ladder flights, so it carries more unresolved risk (section 21, R03). The cost workstream recommends D-F with two airframes. The scenario baseline P0 is a separate Monte-Carlo run from option D-F, so the two P50s differ by under 1 %.

## 19.7 Status against Rev F.2

::open The estimate prices the Rev F.2 bill (cost hand-off, branch head f4e59a6). It has not been re-run for any later change to the F.2 params; the full rerun is `python3 cost/build_cost.py 3000` (about 3.5 min). The workstream notes that results.json has the modal success columns injected by a one-off script until that rerun.
::open Only 13 % of the core bill by value is sourced (38 % CLASS, 49 % ASSUMED); the engine price ($16 k) is a guess until a quote arrives, and range, legal and flight-day costs are ASSUMED.
::open Every per-flight loss and repeat rate in the campaign model (stage table, 19.2) is ASSUMED, taken from the PR #89 ladder, and no common-cause failure is modelled, so P(attempt flown) is an upper bound; with rate uncertainty it falls from {{j:cost:cost/out/results.json#airframe_trade.6.p_success_modal|pct|0}} to {{j:cost:cost/out/results.json#airframe_trade.6.p_success|pct|0}} for two airframes.
::open Redesign time to reach 25 kg (levers L1 to L5, section 11) is not in the schedule, and no waiver or launch-method decision is priced. The Boom attempt is assumed to be allowed: the no-authorisation-route finding (R13) is not a modelled failure.
::open The mass in the cost bill (quantities of prepreg and foam scaled from areas) should be re-derived when PR #74 and #76 parameters change.
