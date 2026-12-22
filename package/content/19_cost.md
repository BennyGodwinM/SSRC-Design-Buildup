---
id: cost
num: 19
title: Program cost and schedule for a team of three
group: Program
status: draft
blurb: Costed bill of materials, labour, resource-levelled schedule, Monte-Carlo and sensitivity at 20 h per person per week.
chapters: [cost_schedule]
links: [manufacturing]
reqs: [R11]
---
::key Cost P50, dry, full test | {{ch:cost_schedule:Cost P10 / P50 / P80, D-F}}
::key Boom attempt done | {{ch:cost_schedule:Boom attempt complete P50 / P80, D-F}}
::key Person-hours P50 / P80 | {{ch:cost_schedule:Person-hours P50 / P80 (D-F)}}
::status The estimate is assumption-heavy: only a small share of core cost is sourced (the engine price is on request). It is crew-limited, so hours per week per person drive the date more than money does.

## 19.1 Method

Cost is the sum of material and purchased-part lines, labour hours times a rate, test-range and flight-day costs, and contingency. Each line has a distribution set by its source class (sourced, class estimate, assumed). The schedule is a resource-levelled network of work packages over three people at a fixed weekly hours. Total cost and the finish date are sampled together:

$$ C = \sum_j p_j\,m_j + r\sum_k h_k\,g_k + C_{test}, \qquad t_{end} = \max_{paths}\ \sum_k \frac{h_k\,g_k}{n_k\,w} $$

where <i>p<sub>j</sub></i> are prices, <i>m<sub>j</sub></i> the quantity multipliers, <i>h<sub>k</sub></i> the task hours, <i>g<sub>k</sub></i> the learning-factor growth, <i>n<sub>k</sub></i> the people assigned and <i>w</i> the weekly hours. Sensitivity is by one-at-a-time swings and rank-ordered tornadoes [@Saltelli; @MetropolisUlam].

## 19.2 Results

| Option | Cost P10 / P50 / P80 |
|---|---|
| Dry engine, lean test (D-L) | {{ch:cost_schedule:Cost P10 / P50 / P80, D-L}} |
| Dry engine, full test (D-F) | {{ch:cost_schedule:Cost P10 / P50 / P80, D-F}} |
| Afterburner, lean test (A-L) | {{ch:cost_schedule:Cost P10 / P50 / P80, A-L}} |
| Afterburner, full test (A-F) | {{ch:cost_schedule:Cost P10 / P50 / P80, A-F}} |

::fig cost:cost/figs/fig1_cost_stack.png | Cost by category and option. | cost/ (PR #84)
::fig cost:cost/figs/fig2_cost_cdf.png | Cost distribution (Monte-Carlo). | cost/ (PR #84)
::fig cost:cost/figs/fig3_end_cdf.png | Completion-date distribution. | cost/ (PR #84)
::fig cost:cost/figs/fig4_tornado_cost.png | Cost sensitivity (tornado). | cost/ (PR #84)
::fig cost:cost/figs/fig5_tornado_end.png | Completion-date sensitivity. | cost/ (PR #84)
::fig cost:cost/figs/fig6_gantt.png | Resource-levelled Gantt. | cost/ (PR #84)
::fig cost:cost/figs/fig7_loading.png | Crew loading. | cost/ (PR #84)
::fig cost:cost/figs/fig8_hours_sweep.png | Completion date against hours per week. | cost/ (PR #84)
::fig cost:cost/figs/fig9_leadtimes.png | Lead-time sensitivity. | cost/ (PR #84)

::open Only a small share of core cost is sourced; the engine price is a guess until a quote arrives.
::open Estimate is for Rev F.1; Rev F.2 (drag chute, larger canard, more fuel) must be re-run.
