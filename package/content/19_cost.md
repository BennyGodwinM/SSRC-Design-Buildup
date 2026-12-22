---
id: cost
num: 19
title: Program cost and schedule for a team of three
group: Program
status: draft
blurb: Costed bill of materials, hours-based labour, resource-levelled schedule, Monte-Carlo, tornado and shortening options at 20 h per person per week.
chapters: [cost_schedule]
links: [manufacturing, test, risks]
reqs: [R11]
---
::key Cost P50, dry engine, full test | {{ch:cost_schedule:Cost P10 / P50 / P80, D-F}}
::key Boom attempt done, D-F | {{ch:cost_schedule:Boom attempt complete P50 / P80, D-F}}
::key Person-hours P50 / P80 | {{ch:cost_schedule:Person-hours P50 / P80 (D-F)}}
::key Hours per week sensitivity | Deterministic finish {{j:cost:cost/out/results.json#options.D-F.sweep_hours.3.end|x|0}} weeks at 20 h/week, {{j:cost:cost/out/results.json#options.D-F.sweep_hours.5.end|x|0}} weeks at 40 h/week
::status The estimate is complete as a method and a model, but it prices the Rev F.1 airframe (26.6 kg bill, 0.045 m² canard, 4.5 kg tank). Rev F.2 (27.5 kg bill, larger canard, 0.4 m² chute, about 5.2 kg tank, new gear stations) has not been re-run through the cost model. Only 14 % of the core bill by value (cost hand-off) is vendor-sourced, so the dollar figures are an order-of-magnitude plan, not a quote. The schedule is crew-limited: hours per week per person move the finish date far more than money does.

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

where <i>s</i> is the slope (0.8 means every doubling of quantity cuts unit time 20 %). The program builds one airframe set (maybe two), so the curve matters less than the opposite effect: a first-time amateur is slower than a professional by the factor <i>g</i>. The model samples <i>g</i> from a triangular distribution with minimum {{j:cost:cost/out/results.json#dist.learn.lo|x|1}}, mode {{j:cost:cost/out/results.json#dist.learn.mode|x|1}} and maximum {{j:cost:cost/out/results.json#dist.learn.hi|x|1}} on hands-on tasks. The learning curve is the reason a second airframe set is cheaper per unit than the first, which is why the "one airframe set" shortening option saves less than its parts count suggests.

::gen prog.learning | Wright learning curves for 70, 80 and 90 % slopes. The program is dominated by first-article time, not by repeat units. | theory, Wright 1936

### Schedule: PERT, critical path and critical chain
Each task duration is uncertain. The PERT method [@Malcolm1959] takes optimistic <i>a</i>, most likely <i>m</i> and pessimistic <i>b</i> estimates and uses a beta distribution with

$$ \mu = \frac{a + 4m + b}{6}, \qquad \sigma = \frac{b-a}{6} $$

The classical critical-path method [@KelleyWalker] adds durations along the longest dependency chain. Two well-known errors follow when it is used on its own. First, the expected project finish is later than the sum of the expected durations along the deterministic critical path (the <i>merge bias</i>): when parallel paths converge the finish is the maximum of random variables, and E[max] ≥ max E. Second, it ignores resource limits. Critical-chain scheduling [@Goldratt1997] adds the resource constraint: with three people no task chain can use more than three people at once, and the chain that matters is the longest path through tasks and shared people. This program therefore runs a <b>resource-levelled weekly scheduler</b> inside a Monte-Carlo loop. A task is ready when its predecessors finish, takes crew hours of <i>h<sub>k</sub> g ε</i> divided by the people assigned and the weekly hours <i>w</i>, and a bounded number of people may work it:

$$ t_{end} = \max_{\text{paths}} \sum_k \frac{h_k\,g\,\epsilon}{n_k\,w} \;+\; \text{lead-time waits}, \qquad n_k \le \min(n_{max,k},\,3) $$

Lead times (engine, composite stock, range agreement) are waits, not labour, so they run in parallel with other work. The <i>criticality index</i> of a task is the fraction of Monte-Carlo runs in which it lies on the critical path. In the D-F option the planning chain (design release, drawings) is on the critical path in {{j:cost:cost/out/results.json#options.D-F.crit_index.T01|pct|0}} of runs, the integration, GVT, ground and flight-test tasks T40 to T52 in about {{j:cost:cost/out/results.json#options.D-F.crit_index.T40|pct|0}}, and the thrust-rig runs (T21) in {{j:cost:cost/out/results.json#options.D-F.crit_index.T21|pct|0}}.

::gen prog.pert | Triangular distribution used in the cost model against the PERT beta for the same mode. | theory, Malcolm et al. 1959

### Monte-Carlo and sensitivity
Cost and finish date are sampled together ({{j:cost:cost/out/results.json#n_mc|int|0}} runs per option) so their correlation is kept. Quantiles P10, P50 and P80 are read from the sample. Sensitivity is given two ways: a one-at-a-time <b>tornado</b> (each input moved from its P10-like to P90-like value with the rest at the mode) and a rank-correlation table (Spearman, [@Spearman1904]) from the Monte-Carlo sample, which stays valid when the model is nonlinear. For global rather than local sensitivity indices see [@Saltelli]; the sampling idea goes back to [@MetropolisUlam].

## 19.2 Inputs

Every price, hours value and distribution carries a status: SOURCED (vendor page read, URL and date), CLASS (typical catalogue class, quote needed) or ASSUMED (judgement). The bill has 86 lines in the cost workstream. The hand-typed lines below are from the cost hand-off (cost/HANDOFF.md, PR #84).

- Sourced share of the core bill by value is 14 % (18 of 86 lines); about 48 % is ASSUMED (flight operations, engine, Volz servos, rig air supply, oven). The engine is $16 k, scaled from a P300-PRO price of $6,842, because the vendor lists the P1000-PRO as price on request.
- Crew: three people at {{j:cost:cost/out/results.json#dist.hrs_wk.mode|x|0}} h/week mode, triangular {{j:cost:cost/out/results.json#dist.hrs_wk.lo|x|0}} to {{j:cost:cost/out/results.json#dist.hrs_wk.hi|x|0}}.
- Event probabilities (all judgement): first prepreg cure scrapped {{j:cost:cost/out/results.json#events.p_cure.p|pct|0}}, rig EGT above limit {{j:cost:cost/out/results.json#events.p_egt.p|pct|0}}, proof-test failure {{j:cost:cost/out/results.json#events.p_proof.p|pct|0}}, GVT finding {{j:cost:cost/out/results.json#events.p_gvt.p|pct|0}}, reheat-module findings {{j:cost:cost/out/results.json#events.p_ab.p|pct|0}}, reheat module lost {{j:cost:cost/out/results.json#events.p_abloss.p|pct|0}}, engine lost given an airframe loss {{j:cost:cost/out/results.json#events.p_engloss.p|pct|0}}.
- Four options: dry or reheat (afterburner) engine, lean or full test programme (D-L, D-F, A-L, A-F). D-F is the recommended basis.
- Start date 2026-12-28.

## 19.3 Results

| Option | Cost P10 / P50 / P80 | Boom attempt complete P50 / P80 |
|---|---|---|
| Dry engine, lean test (D-L) | {{ch:cost_schedule:Cost P10 / P50 / P80, D-L}} | {{ch:cost_schedule:Boom attempt complete P50 / P80, D-L}} |
| Dry engine, full test (D-F) | {{ch:cost_schedule:Cost P10 / P50 / P80, D-F}} | {{ch:cost_schedule:Boom attempt complete P50 / P80, D-F}} |
| Afterburner, lean test (A-L) | {{ch:cost_schedule:Cost P10 / P50 / P80, A-L}} | {{ch:cost_schedule:Boom attempt complete P50 / P80, A-L}} |
| Afterburner, full test (A-F) | {{ch:cost_schedule:Cost P10 / P50 / P80, A-F}} | {{ch:cost_schedule:Boom attempt complete P50 / P80, A-F}} |

The recommended D-F plan needs {{ch:cost_schedule:Person-hours P50 / P80 (D-F)}} of crew time at P50 and P80 against a deterministic {{j:cost:cost/out/results.json#options.D-F.hours.det|int|0}} task hours (crew hours {{j:cost:cost/out/results.json#options.D-F.hours.crew_det|int|0}} after the learning factor). Of the deterministic cash cost of ${{j:cost:cost/out/results.json#options.D-F.det_cost|int|0}}, flight operations are ${{j:cost:cost/out/results.json#options.D-F.det_groups.Flight ops|int|0}}, the thrust rig ${{j:cost:cost/out/results.json#options.D-F.det_groups.Thrust rig|int|0}}, tooling ${{j:cost:cost/out/results.json#options.D-F.det_groups.Tooling|int|0}} and propulsion ${{j:cost:cost/out/results.json#options.D-F.det_groups.Propulsion|int|0}}. A reheat module adds about ${{j:cost:cost/out/results.json#extras.ab_delta_cost.F|int|0}} and {{j:cost:cost/out/results.json#extras.ab_delta_wk.F|x|1}} weeks in the full test programme.

::fig cost:cost/figs/fig1_cost_stack.png | Cost by category and option. | cost/ (PR #84)
::gen prog.scatter | Cost and completion of the four options (P10 to P80 boxes) and the seven shortening scenarios. | cost/out/results.json
::fig cost:cost/figs/fig2_cost_cdf.png | Cost distribution (Monte-Carlo). | cost/ (PR #84)
::fig cost:cost/figs/fig3_end_cdf.png | Completion-date distribution. | cost/ (PR #84)

## 19.4 Schedule and milestones

::gen prog.milestones | D-F milestones with P10 to P80 spread, from design release to the Boom attempt. | cost/out/results.json
::fig cost:cost/figs/fig6_gantt.png | Resource-levelled Gantt. | cost/ (PR #84)
::fig cost:cost/figs/fig7_loading.png | Crew loading by week. | cost/ (PR #84)

The long poles are the thrust rig Phase A (engine accepted at P50 week {{j:cost:cost/out/results.json#options.D-F.milestones.Rig Phase A complete, engine accepted.p50|x|0}} from 2026-12-28) and structural proof tests. The Boom attempt itself needs a supersonic airspace agreement: task T08 models an agreement lead of 12 to 60 weeks, but it cannot model a failed route, and the cost hand-off states that no authorisation route is known for supersonic flight at 4 to 5 km above ground [@FAR]. That is carried as risk R13 in section 21.

## 19.5 Sensitivity

::fig cost:cost/figs/fig4_tornado_cost.png | Cost sensitivity (tornado). | cost/ (PR #84)
::fig cost:cost/figs/fig5_tornado_end.png | Completion-date sensitivity. | cost/ (PR #84)

The strongest rank correlations of cost in D-F are the CLASS price multiplier (ρ = {{j:cost:cost/out/results.json#options.D-F.spearman.19.rho_cost|x|2}}), the range fee, the flight-day cost and the legal cost. The finish date is driven by hours per week (ρ = {{j:cost:cost/out/results.json#options.D-F.spearman.0.rho_end|x|2}}), effort growth ({{j:cost:cost/out/results.json#options.D-F.spearman.2.rho_end|x|2}}) and the learning factor ({{j:cost:cost/out/results.json#options.D-F.spearman.1.rho_end|x|2}}); lead times of individual parts have near zero rank correlation because those parts are not on the dominant chain.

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

The best shortened plan in the cost report (lean test, one airframe set, COTS assemblies, outsourcing; scenario P5) costs about ${{j:cost:cost/out/results.json#scenarios.5.cost.p50|int|0}} at P50 and finishes at week {{j:cost:cost/out/results.json#scenarios.5.end.p50|x|0}} (P50, about 2028-08), against ${{j:cost:cost/out/results.json#scenarios.0.cost.p50|int|0}} and week {{j:cost:cost/out/results.json#scenarios.0.end.p50|x|0}} for the baseline. A lean test drops the Phase B ram-air rig and some flights, so it carries more unresolved risk (section 21, R03). The cost workstream recommends D-F.

## 19.7 Status against Rev F.2

::open Estimate is for Rev F.1 geometry. Rev F.2 changes the bill (MTOW {{mass.total}}), adds a 0.4 m² chute and about 5.2 kg of fuel, and moves the main gear: re-run `python3 cost/build_cost.py 3000` after the params freeze.
::open Only 14 % of the core bill by value is sourced; the engine price ($16 k) is a guess until a quote arrives, and range, legal and flight-day costs are ASSUMED.
::open Redesign time to reach 25 kg (levers L1 to L5, section 11) is not in the schedule, and no waiver or launch-method decision is priced.
::open Probability and loss values for the crash, engine-loss and reheat-loss events are judgement; they should be revisited after the rig and the first subsonic flights.
