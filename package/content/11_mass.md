---
id: mass
num: 11
title: Mass, center of gravity and the 55 lb rule
group: Vehicle
status: draft
basis: F2
blurb: Bottom-up bill, growth allowance, Monte-Carlo MTOW and sensitivity. Does not close.
links: [performance, gear]
reqs: [R1, R7]
---
::key MTOW bill | {{f2.mass.total}}
::key Boom rule | {{fuel.cap_rule}}
::key Margin after growth | {{f2.mass.margin}}
::key P(MTOW ≤ rule) | {{f2.mass.p_le25}}
::status The Rev F.2 airframe does not meet the Boom MTOW rule. The bill is {{f2.mass.total}} against {{fuel.cap_rule}}, and after the growth allowance the shortfall is {{f2.mass.margin}}. The Monte-Carlo gives a probability of {{f2.mass.p_le25}} of meeting the rule as designed.

## 11.1 Why mass is the governing requirement

Boom prize rule 3.1 sets a maximum take-off mass of 55 lb (25 kg) including fuel and landing gear [@BoomRules]. Mass enters every other discipline. Wing loading sets approach speed, mass sets induced drag and therefore T/D, and mass with its distribution sets the CG, and with it the static margin and the gear station. The airframe, gear and avionics are small compared with the engine, so mass closure is a question of how much of a fixed engine and fuel load the rest can absorb.

The engine and its installation weigh {{f2.mass.engine}}, about half of MTOW. A fixed turbojet (11 kg data-sheet mass) plus 4.5 kg of fuel consumes most of the allowance before the first structural part is counted.

## 11.2 Method: bottom-up bill of mass

The bill (<code>src/ssrc/massprops/bom.py</code>) is the only source of mass in the package. Each row is a part with a mass, a CG station, a status tag (WEIGHED, VENDOR, CALC, ASSUMED) and a one-sigma uncertainty set by the status. The total and CG follow from moment sums:

$$ m = \sum_{i} m_i $$

$$ x_{cg} = \frac{\sum_i m_i x_i}{\sum_i m_i} $$

$$ I_{yy} = \sum_i m_i\left[(x_i - x_{cg})^2 + k_i^2\right] $$

where <i>m<sub>i</sub></i> is the mass of row <i>i</i>, <i>x<sub>i</sub></i> its station measured aft of the nose, and <i>k<sub>i</sub></i> its radius of gyration about its own CG. The airplane CG at full fuel is {{f2.geom.xcg}} aft of the nose in the Rev F.1 evaluation.

A growth allowance on top of the bill follows the usual practice of adding mass to early weight estimates as detail matures [@Raymer]. The growth over the flat contingency is {{f2.mass.growth}}.

::gen mass.groups | Rev F.2 bill of mass by subsystem. The engine and installation is about half of MTOW. | analysis/revF2_budget.json, src/ssrc/massprops/bom.py

## 11.3 Lever ladder from Rev E.6 to Rev F.1

The Rev E.6 bill was {{mass.ladder0}} with the harness row added. The ladder applies each weight lever in order of risk (L low, M medium, H needs a bench test, vendor statement or waiver) and reports the running total.

::gen mass.ladder | Weight lever ladder from the Rev E.6 bill. Every adopted lever is listed in docs/revF/WEIGHT_TRACKER.md with its gate. | analysis/revF_ladder.json

The largest single levers are the HV70 servos (rated high risk, needs a bench test), deleting the recovery parachute (high risk, range safety) and the lighter packs. The hot-section re-estimate added mass back. See the tracker for the full list with owners and gates.

## 11.4 Monte-Carlo MTOW

The bill is a point estimate. To express the uncertainty, each row mass is sampled from a normal distribution with the sigma its status implies, and each lever has a probability of failing in which case its saving returns to the bill (L 5 %, M 25 %, H 50 %, all ASSUMED). The estimator for a probability from <i>n</i> samples is the sample fraction, with standard error

$$ \hat p = \frac{1}{n}\sum_{k=1}^{n} \mathbf{1}\left[m_k \le m_{rule}\right], \qquad \sigma_{\hat p} = \sqrt{\frac{\hat p(1-\hat p)}{n}} $$

The method follows [@MetropolisUlam]. With <i>n</i> = {{f2.mass.mc_n}} samples the standard error of a probability near 0.06 is about 0.001.

::gen mass.quantiles | Monte-Carlo MTOW quantiles against the Boom rule. | analysis/revF_mc_sens.json, src/ssrc/reve_f_mc.py

| Quantile | MTOW |
|---|---|
| P10 | {{f2.mass.mc_p10}} |
| P50 | {{f2.mass.mc_p50}} |
| P80 | {{f2.mass.mc_p80}} |
| P90 | {{f2.mass.mc_p90}} |

The probability that MTOW is at or below the rule is {{f2.mass.p_le25}}; the probability of staying below 26 kg (57.3 lb) is {{f2.mass.p_le26}}. The distribution sits entirely above the rule, so no realistic scatter in row masses closes the gap. Closure needs a design change, a waiver, or an engine change.

## 11.5 Sensitivity

A one-at-a-time sensitivity perturbs each bill group by ±10 % and records the total swing in MTOW. Local sensitivities rank the drivers; they do not capture interactions, which the Monte-Carlo covers [@Saltelli].

::gen mass.tornado | MTOW swing for ±10 % of each bill group. The engine dominates. | analysis/revF_mc_sens.json

The engine swing is the largest because the engine is the largest group, not because it is uncertain: the data-sheet mass is known. The structural groups together swing less than the engine alone. A fuel sensitivity is more useful, since the mission needs more fuel than the tank holds.

::gen mass.fuel | MTOW if the tank grows to cover the fuel the six-DOF mission needs (5.4 to 5.9 kg). | analysis/revF_mc_sens.json, PR #80 sixdof

## 11.6 What closes and what does not

1. The airframe levers recover several kilograms from the Rev E.6 bill but stop at {{f2.mass.total}}.
2. The engine and its installation is fixed by the choice of the JetCat P1000-PRO [@JetCatP1000].
3. Mission fuel needs about 5.4 to 5.9 kg against the 4.5 kg tank, which moves MTOW further from the rule.
4. The project owner decided not to contact Boom and to keep cutting weight as the design matures. The mass thread's compact 0.20 m² wing saved only about 0.7 kg and cost approach speed, so it was set aside for Rev F.1.

::open Closing the rule needs about 2.3 kg plus 1 kg of margin beyond the earlier Rev F.1 bill; see 11.7 for the F.2 closure study. Candidates not yet adopted: delete the down tip fins (0.15 kg, drag and SAS impact), delete engine bay hatches (0.17 kg), a shorter fuselage if the 444 mm engine length is confirmed. None reaches 2.3 kg.
::open Engine length is modelled at 0.55 m but the vendor table gives 0.444 m; the data-sheet drawing carries no length dimension.

## 11.7 Closure study: best path to 25 kg (Rev F.2) and where Rev G.2 stands

Benny kept all requirements, so the design is stated at its honest weight. The closure study below prices each requirement in kilograms, lists the remaining levers with judged probabilities, and compares engines. Probabilities in it are the mass thread's judgement (ASSUMED), not data.

::md base:docs/revF/CLOSURE_STUDY.md | closure study (PR #74, docs/revF/CLOSURE_STUDY.md)

::note Outcome of the closure study: the F.2 route does not close, so the project moved the dash to altitude (25.2) and to a single P550 with reheat, first as Rev G.0, then Rev G.1 (bill {{g1.mass.total}}; P(MTOW ≤ 25 kg) {{g1.mass.p_le25}} on the reconciled mass basis, joint with the dash {{g1.gj.bill.mid}}), and now Rev G.2 (provisional: bill {{mass.total}}; P(MTOW ≤ 25 kg) {{mass.p_le25}}; joint with the dash {{g2.gjmd.mid}}, {{g2.gj.mid}} with the assumed flame, wall and efficiency factors, mid Reynolds loss); see 11B. Section 11 itself remains the Rev F.2 reference and is awaiting its Rev G.2 rerun.

::open The 55 lb (25 kg) Boom mass rule is not met: F.2 bill 60.7 lb, realistic about 58 lb after the savings list. The engine survey and the retract-gear and chute decisions are the open routes.
