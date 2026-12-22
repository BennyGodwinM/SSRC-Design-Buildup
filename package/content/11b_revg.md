---
id: revg
num: 11B
title: Rev G.0 baseline candidate
group: Vehicle
status: draft
blurb: One JetCat P550 with 2000 K dash reheat and a 6 % rating, wing 0.20 m², Mach 1.05 dash at 8 to 9 km. Bill, probabilities, theory, gates and risks.
links: [mass, performance, unconventional, overview]
reqs: [R1, R3, R6, R13]
---
::key MTOW bill | {{mass.total}}
::key P(MTOW ≤ 25 kg), booked | {{mass.p_le25}}
::key P(dash), M1.05 at 9 km | {{g.pdash.1p05.h9}}
::key Joint, booked | {{g.jointbooked.1p05.h9}}
::status Rev G.0 is the baseline candidate, not a proven design. On booked numbers the bill is {{mass.total}} against {{fuel.cap_rule}} but the margin after growth is {{mass.margin}}, and the Monte-Carlo gives P50 {{mass.mc_p50}} and only {{mass.p_le25}} for meeting the rule. The Mach 1.05 dash at 9 km closes with probability {{g.pdash.1p05.h9}}, so the joint probability of meeting both is about {{g.jointbooked.1p05.h9}}. Two gates decide whether it is real: an afterburner bench test and an engine rating test.

## 11B.1 Definition and why it exists

Rev G.0 (frozen 2026-12-22, run <code>SSRC_REV=G</code>) answers the closure study (11.7) and the engine survey: no COTS engine closes the 55 lb rule with a good dry dash probability at low altitude, so the dash is moved to altitude and a single smaller engine is made to do it with reheat. The definition, from <code>docs/revG/REV_G0.md</code> (hand-typed where noted):

- One JetCat P550-GH with a dash reheat module (0.65 m tail liner), reheat temperature 2000 K, and a 6 % engine rating (thrust ×1.12 in the chain, sampled 1.0 to 1.12 in the Monte-Carlo).
- Wing {{geom.wing_area}} (aspect ratio {{geom.ar}}, span {{geom.span}}), canard {{geom.canard}}, fin {{geom.fin}}, fuselage 2.5 m (hand-typed from REV_G0.md), gear ER-150 set at {{gear.bill}} (F.2 gear station geometry; Rev G stations not rerun), tank {{fuel.tank}}.
- Dash target Mach 1.05 at 8 to 9 km (project-owner choice). Rev F.2 (P1000, no reheat, dash at 3 to 5 km) stays as the reference that cannot meet 55 lb: it weighs {{f2.mass.total}}.

The story in order: F.2 does not close (section 1, 11.7); the survey finds no light engine (25.5); altitude raises dry dash probability because drag falls with static pressure while thrust falls with density (section 12, 25.2); the single P550 with reheat then gives the lightest vehicle that still dashes. This section is the Rev G.0 detail. Sections that have not been rerun on G.0 carry a "Rev F.2 reference" banner and are listed on the status page as awaiting rerun.

## 11B.2 Mass bill, Rev G.0 against Rev F.2

The bill is built bottom-up by the same code as 11.2 (<code>massprops/bom.py</code> with the revG block and levers N1 to N3, G2 to G5). The engine and installation fall from {{f2.mass.engine}} to {{mass.engine}} (P550 5.40 kg plus reheat module 3.70 kg, hand-typed from REV_G0.md); fuel system and fuel rise to hold {{fuel.tank}}.

| Group | Rev F.2 reference | Rev G.0 | Change |
|---|---:|---:|---:|
| Engine and installation | {{j:base:analysis/revF2_budget.json#groups.0.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.0.kg|kg|2}} | see 11B.2 |
| Fuel system and fuel | {{j:base:analysis/revF2_budget.json#groups.1.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.1.kg|kg|2}} | |
| Fuselage structure | {{j:base:analysis/revF2_budget.json#groups.2.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.2.kg|kg|2}} | |
| Wing, canard, tip fins | {{j:base:analysis/revF2_budget.json#groups.3.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.3.kg|kg|2}} | |
| Landing gear | {{j:base:analysis/revF2_budget.json#groups.4.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.4.kg|kg|2}} | |
| Avionics, servos, power, harness | {{j:base:analysis/revF2_budget.json#groups.5.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.5.kg|kg|2}} | |
| Recovery parachute | {{j:base:analysis/revF2_budget.json#groups.6.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.6.kg|kg|2}} | |
| Joints and local patches | {{j:base:analysis/revF2_budget.json#groups.7.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.7.kg|kg|2}} | |
| Contingency | {{j:base:analysis/revF2_budget.json#groups.8.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.8.kg|kg|2}} | |
| Other | {{j:base:analysis/revF2_budget.json#groups.9.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.9.kg|kg|2}} | |
| **Total** | {{f2.mass.total}} | {{mass.total}} | |

::gen revg.bill | Mass bill by group: Rev F.2 reference (grey) and Rev G.0 (blue). | analysis/revF2_budget.json, analysis/revG_budget.json

The contingency is {{j:base:analysis/revG_budget.json#groups.8.kg|kg|2}} and the growth allowance over it is {{mass.growth}}; after growth the margin to the rule is {{mass.margin}}. The bill meets 25 kg only because the savings levers are booked; an unachieved lever puts its mass back, which is what the Monte-Carlo below samples.

## 11B.3 Dash probability against altitude

<b>Why altitude helps.</b> At fixed Mach, dynamic pressure is <i>q = ½ γ p M²</i>, so drag scales with static pressure <i>p</i>, while turbine thrust falls as <i>(ρ/ρ₀)ⁿ</i> with <i>n</i> of 0.7 to 0.8 [@Mattingly; @WalshFletcher]. Because <i>p</i> falls faster with height than <i>ρ<sup>0.75</sup></i> in the troposphere, T/D rises with altitude until the engine runs short of air or the compressor loses Reynolds index. The standard atmosphere is from [@USStdAtm1976]. Full derivation: 25.2 and 12.

::gen revg.alt | Dash probability against altitude: the dry F.2 P1000 at Mach 1.1 (PR #91 altitude study) against Rev G.0 with reheat. The selected band is 8 to 9 km. | inv:invention/out/dash_alt.json; engine_survey/out/revG_mc.json

The Rev G.0 dash Monte-Carlo (<code>engine_survey/revg_mc.py</code>, 400 engine draws, reheat gain realised triangular (0.75, 0.92, 1.08), drag sigma 6 %, and a compressor Reynolds-index loss uniform 0 to 1 × 7/12/14 % at 8/9/10 km, ×1.3 [hand-typed from REV_G0.md]) gives:

| Dash Mach | 8 km | 9 km | 10 km |
|---|---:|---:|---:|
| M 1.02 P(T/D ≥ 1) | {{g.pdash.1p02.h8}} | {{g.pdash.1p02.h9}} | {{g.pdash.1p02.h10}} |
| M 1.02 median T/D | {{g.td50.1p02.h8}} | {{g.td50.1p02.h9}} | {{g.td50.1p02.h10}} |
| M 1.05 (target) P(T/D ≥ 1) | {{g.pdash.1p05.h8}} | {{g.pdash.1p05.h9}} | {{g.pdash.1p05.h10}} |
| M 1.05 (target) median T/D | {{g.td50.1p05.h8}} | {{g.td50.1p05.h9}} | {{g.td50.1p05.h10}} |
| M 1.10 P(T/D ≥ 1) | {{g.pdash.1p1.h8}} | {{g.pdash.1p1.h9}} | {{g.pdash.1p1.h10}} |
| M 1.10 median T/D | {{g.td50.1p1.h8}} | {{g.td50.1p1.h9}} | {{g.td50.1p1.h10}} |

::gen revg.pdash | Left: P(T/D ≥ 1) with reheat at 8, 9 and 10 km for three Mach numbers. Right: median T/D (bar down to the P10). | engine_survey/out/revG_mc.json

The Reynolds-index loss is the single largest unbooked-versus-booked difference: without it REV_G0.md quotes 93 % at 8 km and 97 % at 9 km for Mach 1.05, which is the Rev G thread's 96 %; the loss alone is worth about 20 points. The low-altitude rows of the Rev G.0 chain (T/D at M1.1, 3 km {{td.h3.m1p1}}, 5 km {{td.h5.m1p1}}) come from the E.6 pitch calibration and are dry-ish; they are not the dash design point.

## 11B.4 Reheat and rating theory

<b>Reheat.</b> Burning more fuel downstream of the turbine raises the nozzle total temperature <i>T<sub>t7</sub></i> at nearly constant nozzle pressure ratio. Exhaust velocity rises as <i>V<sub>e</sub> ∝ √T<sub>t7</sub></i>, and net thrust per unit airflow is

$$ \frac{F}{\dot m_a} = (1+f)V_e - V_0 + \frac{(p_e - p_0)A_e}{\dot m_a} $$

so for a fixed nozzle pressure ratio the exhaust-velocity term scales with <i>√T<sub>t7</sub></i>, and the dimensionless trend √(T<sub>t7</sub>/T<sub>t5</sub>) is plotted below [@Mattingly; @HillPeterson; @WalshFletcher]. Because <i>V<sub>0</sub></i> is large at Mach 1.05 the same rise in <i>V<sub>e</sub></i> is a larger fraction of net thrust, so reheat pays most in the dash. The costs are fuel flow several times the dry flow per unit thrust, a liner pressure loss, and the liner mass (3.70 kg module). Real small-engine dump afterburners reach far less than ideal: the M-DOT dump afterburner on a TJ-90 is the closest published hobby-scale data point [@TJ90Reheat].

::gen revg.reheat | Left: ideal thrust ratio √(T<sub>t7</sub>/T<sub>t5</sub>) against reheat temperature for three assumed turbine-exit temperatures (illustrative, theory curve). Right: cycle reheat gain from the Rev G dash model for each dash point, before the realisation factor. | engine_survey/out/revG_mc.json; Mattingly

The Monte-Carlo samples a realisation factor on that cycle gain (triangular 0.75, 0.92, 1.08): the gain is not validated for this module, so the bench test is gate 1.

<b>Rating.</b> A turbine's thrust rises with rotor speed roughly as <i>F ∝ N^k</i> with <i>k</i> of 2.6 to 3.5 in the custom-engine study against a deck slope of 5.5 (section 25.4), at the price of higher EGT and bearing life. The 6 % rating gives ×1.12 thrust in the chain and 1.0 to 1.12 in the Monte-Carlo; it needs a controller that the vendor does not supply, and the P550 high-altitude relight and operating envelope are not stated by the vendor (REV_G0.md). That is gate 2. Water injection stays excluded (section 25.4).

## 11B.5 Monte-Carlo MTOW and sensitivity

The mass Monte-Carlo (<code>reve_f_mc</code>, n = {{mass.mc_n}}) samples row uncertainties by status (WEIGHED, VENDOR, CALC, ASSUMED) and puts a failed lever's saving back with probabilities of 5, 25 and 50 % for low, medium and high risk (ASSUMED). Booked result: P10 {{mass.mc_p10}}, P50 {{mass.mc_p50}}, P80 {{mass.mc_p80}}, P90 {{mass.mc_p90}}; P(≤ 25 kg) {{mass.p_le25}}; P(≤ 26 kg) {{mass.p_le26}}. The closure-style sampling without lever shortfall (<code>engine_survey/out/revG_mc.json</code>) gives P50 {{g.mc_noshort.p50}} and P(≤ 25 kg) {{g.mc_noshort.p_le25}}; the two are listed as a conflict on the status page and the booked figure is the one the package uses.

::gen revg.mc | Left: MTOW P10 to P90 for the F.2 reference and Rev G.0 (green: Rev G.0 P50 without lever shortfall). Right: MTOW swing for ±10 % of each bill group. | analysis/revG_mc_sens.json, analysis/revF2_mc_sens.json

Sensitivity of T/D at M1.1, 4 km in the chain (base {{td.base_4km}}; dry-ish low-altitude row):

| Driver | low | high |
|---|---:|---:|
| Drag +/- 12 % (CFD sigma) | {{j:base:analysis/revG_mc_sens.json#sens_td.0.lo|x|2}} | {{j:base:analysis/revG_mc_sens.json#sens_td.0.hi|x|2}} |
| Net thrust -/+ 6 % (model sigma) | {{j:base:analysis/revG_mc_sens.json#sens_td.1.lo|x|2}} | {{j:base:analysis/revG_mc_sens.json#sens_td.1.hi|x|2}} |
| EGT cap 695 C | {{j:base:analysis/revG_mc_sens.json#sens_td.2.lo|x|2}} | {{j:base:analysis/revG_mc_sens.json#sens_td.2.hi|x|2}} |
| Engine installation loss | {{j:base:analysis/revG_mc_sens.json#sens_td.3.lo|x|2}} | {{j:base:analysis/revG_mc_sens.json#sens_td.3.hi|x|2}} |
| Pod and FPV fairing drag | {{j:base:analysis/revG_mc_sens.json#sens_td.4.lo|x|2}} | {{j:base:analysis/revG_mc_sens.json#sens_td.4.hi|x|2}} |
| Mass +/- 1 kg | {{j:base:analysis/revG_mc_sens.json#sens_td.5.lo|x|2}} | {{j:base:analysis/revG_mc_sens.json#sens_td.5.hi|x|2}} |

The engine and installation (±10 % swings the MTOW by {{j:base:analysis/revG_mc_sens.json#sens_mtow.0.swing_mtow_kg|kg|2}}) and fuel load dominate the mass; drag and thrust sigma dominate the dash.

## 11B.6 Honest probabilities: booked against claimed

The Rev G thread (PR #91) and the first Rev G.0 summary quote 63 to 77 % for the joint probability of meeting both the mass rule and the dash. Those figures stack levers that are not in the bill (hatches, weigh-as-built, down fins, engine length, paint, thin ply, lattice: about −1 kg) and omit the Reynolds-index loss. The reviewed numbers are:

| Quantity | Booked (reviewed) | Claimed (as quoted) |
|---|---:|---:|
| P(MTOW ≤ 25 kg) | {{mass.p_le25}} | 63 to 77 % joint, unbooked levers |
| P(dash), M1.05, 9 km | {{g.pdash.1p05.h9}} | 96 % without Reynolds loss |
| Joint, 9 km | {{g.jointbooked.1p05.h9}} | 63 to 77 % |
| P(MTOW ≤ 25 kg), no lever shortfall | {{g.mc_noshort.p_le25}} | n/a |

::gen revg.joint | Booked against claimed probabilities. The joint assumes independent draws; the claimed band is hand-typed from docs/revG/REV_G0.md. | analysis/revG_mc_sens.json, engine_survey/out/revG_mc.json

For comparison the Rev G altitude study claims P(≤ 25 kg) of {{j:inv:invention/out/rev_g.json#ladder.8.P25|pct|0}} with all levers on the F.2 P1000 base (25.3, claimed); that claim is a different route from the single-P550 vehicle, whose booked joint of {{g.jointbooked.1p05.h9}} is the honest figure until the gates pass and levers are booked.

## 11B.7 Gates and test plan

1. <b>Gate 1, afterburner bench test.</b> Run the P550 with the 0.65 m liner on a static rig: measure reheat thrust gain against the 0.75 to 1.08 realisation band, liner temperature, light-off reliability, fuel flow and duration. Pass: realised gain at or above 0.92 of the cycle gain with repeatable light-off. Fail: the dash probability falls toward the dry value (about 37 % for the F.2 P1000 at 4 km).
2. <b>Gate 2, engine rating test.</b> Over-rate the P550 by 6 % with the vendor controller: thrust, EGT, bearing temperature, acceleration, and a relight at altitude equivalent. Pass: thrust ×1.12 at EGT within limits.
3. Then the thrust rig and drag measurements of 24 and 24A (F.2-based, awaiting rerun on G.0), the 9 km range approval, and the flight-test ladder.

## 11B.8 Risks

- Reheat gain unvalidated (the model assumes 5 to 27 % realised gain at ×1.3); duration 13 s in the six-DOF at M1.05 against a 30 s budget; two reciprocal runs need two bursts but fuel {{fuel.tank}} covers one dash.
- Rating needs a vendor controller; P550 high-altitude envelope unstated; 9 km flight needs range approval.
- Resize drag credit is chain-only: no CFD of the P550 body; CG and stability floor with the 5.5 kg tank are not flown; the wing 0.20 m² landing static margin is +0.03 at 15 % fuel.
- Not rerun on G.0: 3-D CFD, FEA, flutter on the new wing (the chain gives a minimum ratio of {{flutter.min}}), SAS plant, CAD master, gear stations, pitch calibration, cost and schedule. Items in the status page.
- Chain landing: approach {{app.kt}} with a 110 kt alpha-limiter floor, about 125 kt as F.2.

::open Gate 1 (afterburner bench) and gate 2 (engine rating) are untested; reheat duration, P550 altitude envelope and 9 km approval are unresolved.
::open Two Rev G.0 Monte-Carlo files give P(MTOW ≤ 25 kg) of {{mass.p_le25}} and {{g.mc_noshort.p_le25}}; the package uses the booked (lever shortfall) figure.
