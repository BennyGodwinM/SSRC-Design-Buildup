---
id: revg
num: 11B
title: Rev G.1 baseline candidate
group: Vehicle
status: draft
blurb: One JetCat P550 with M6 reheat module and a 6 % rating, wing 0.20 m², Mach 1.05 dash at 8 to 9 km. Reconciled mass basis, probabilities, ranked movers, theory, gates and risks. Rev G.0 and F.2 kept for comparison.
links: [mass, performance, unconventional, overview]
reqs: [R1, R3, R6, R13]
---
::key MTOW bill, Rev G.1 | {{mass.total}}
::key P50 MTOW, basis F | {{mass.mc_p50}}
::key P(MTOW ≤ 25 kg), basis F | {{mass.p_le25}}
::key P(dash) M1.05, 8 km, mid Reynolds loss | {{gd.bill.mid}}
::key Joint, booked (mid) | {{gj.bill.mid}}
::status Rev G.1 is the baseline candidate, not a proven design. The booked bill is {{mass.total}} against {{fuel.cap_rule}} but the margin after the growth allowance is {{mass.margin}}. On the reconciled mass basis F (lumpy growth with mean equal to the project policy) the MTOW P50 is {{mass.mc_p50}} and P(MTOW ≤ 25 kg) is {{mass.p_le25}}. The Mach 1.05 dash at 8 km has P(T/D ≥ 1) of {{gd.bill.none}} / {{gd.bill.mid}} / {{gd.bill.full}} (no / mid / full Reynolds-index loss), so the joint probability on booked numbers is {{gj.bill.none}} / {{gj.bill.mid}} / {{gj.bill.full}}: about {{gj.bill.mid}} (mid). With the structure input and the down fins out it is {{gj.fins.mid}}; with the short reheat module M5 proven it is {{gj.m5.mid}}. Two gates decide whether it is real: an afterburner bench test and an engine rating test.

## 11B.1 Definition and why it exists

The route in order: <b>F.2 reference</b> (P1000, no reheat) does not close the 55 lb rule (section 1, 11.7) → <b>closure study and engine survey</b> find no COTS engine that closes 25 kg with a good dry dash probability at 4 km (25.5) → <b>altitude insight</b>: drag at fixed Mach scales with static pressure, thrust with density to a power below one, so a dash at 8 to 9 km needs far less thrust margin (12, 25.2) → <b>Rev G.0</b> (frozen 2026-12-22, <code>SSRC_REV=G</code>): one P550 with a 0.65 m reheat module, bill {{g0.mass.total}} → <b>Rev G.1</b> (run <code>SSRC_REV=G1</code>, <code>docs/revG/REV_G1.md</code>): booked inputs G6 to G8, bill {{mass.total}}, and the mass basis reconciled (11B.5). Rev G.1 is the baseline candidate; G.0 and F.2 stay as comparison columns. Definition, hand-typed from <code>docs/revG/REV_G1.md</code> where noted:

- One JetCat P550-GH, reheat temperature 2000 K, 6 % engine rating (thrust ×1.12 in the chain, sampled 1.0 to 1.12 in the Monte-Carlo). The reheat module M6 (0.7 m duct, 0.5 mm film liner, one-shot nozzle) is 3.02 kg plus 0.30 kg relight and controller, 3.32 kg in total against 3.70 kg for the G.0 module (hand-typed from REV_G1.md).
- Wing {{geom.wing_area}} (aspect ratio {{geom.ar}}, span {{geom.span}}), canard {{geom.canard}}, fin {{geom.fin}}, fuselage 2.5 m (hand-typed), tank {{fuel.tank}}. Gear 1.73 kg plus chute 0.22 kg (gear PR #81 had 1.95 kg), avionics net −0.151 kg, mains moved ×1.67 m, wing at 1.6745 m (hand-typed from REV_G1.md); the gear bill group is {{gear.bill}}.
- Dash target Mach 1.05 at 8 to 9 km (project-owner choice). Rev F.2 weighs {{f2.mass.total}} and cannot meet 55 lb; Rev G.0 weighed {{g0.mass.total}}.

Sections not yet rerun carry a "Rev F.2 reference" banner and are listed on the status page as awaiting rerun.

## 11B.2 Mass bill: F.2, G.0 and G.1

The bill is built bottom-up by the same code as 11.2 (<code>massprops/bom.py</code> with the revG blocks and levers N1 to N3, G2 to G8). The engine and installation fall from {{f2.mass.engine}} (F.2) to {{mass.engine}}; fuel system and fuel rise to hold {{fuel.tank}}.

| Group | Rev F.2 reference | Rev G.0 | Rev G.1 |
|---|---:|---:|---:|
| Engine and installation | {{j:base:analysis/revF2_budget.json#groups.0.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.0.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.0.kg|kg|2}} |
| Fuel system and fuel | {{j:base:analysis/revF2_budget.json#groups.1.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.1.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.1.kg|kg|2}} |
| Fuselage structure | {{j:base:analysis/revF2_budget.json#groups.2.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.2.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.2.kg|kg|2}} |
| Wing, canard, tip fins | {{j:base:analysis/revF2_budget.json#groups.3.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.3.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.3.kg|kg|2}} |
| Landing gear | {{j:base:analysis/revF2_budget.json#groups.4.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.4.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.4.kg|kg|2}} |
| Avionics, servos, power, harness | {{j:base:analysis/revF2_budget.json#groups.5.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.5.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.5.kg|kg|2}} |
| Recovery parachute | {{j:base:analysis/revF2_budget.json#groups.6.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.6.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.6.kg|kg|2}} |
| Joints and local patches | {{j:base:analysis/revF2_budget.json#groups.7.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.7.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.7.kg|kg|2}} |
| Contingency | {{j:base:analysis/revF2_budget.json#groups.8.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.8.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.8.kg|kg|2}} |
| Other | {{j:base:analysis/revF2_budget.json#groups.9.kg|kg|2}} | {{j:base:analysis/revG_budget.json#groups.9.kg|kg|2}} | {{j:base:analysis/revG1_budget.json#groups.9.kg|kg|2}} |
| **Total** | {{f2.mass.total}} | {{g0.mass.total}} | {{g1.mass.total}} |

::gen revg.bill | Mass bill by group: Rev F.2 reference (grey) and the active baseline (blue). | analysis/revF2_budget.json, analysis/revG1_budget.json

The contingency is {{j:base:analysis/revG1_budget.json#groups.8.kg|kg|2}} and the growth allowance over it is {{mass.growth}}; after growth the margin to the rule is {{mass.margin}}. The bill meets 25 kg only because savings levers are booked and growth is not in it. The probability that the as-built aircraft meets 25 kg depends almost entirely on how much growth is expected, which is the subject of 11B.5.

## 11B.3 Dash probability against altitude

<b>Why altitude helps.</b> At fixed Mach, dynamic pressure is <i>q = ½ γ p M²</i>, so drag scales with static pressure <i>p</i>, while turbine thrust falls as <i>(ρ/ρ₀)ⁿ</i> with <i>n</i> of 0.7 to 0.8 [@Mattingly; @WalshFletcher]. Because <i>p</i> falls faster with height than <i>ρ<sup>0.75</sup></i> in the troposphere, T/D rises with altitude until the engine runs short of air or the compressor loses Reynolds index. The standard atmosphere is from [@USStdAtm1976]. Full derivation: 25.2 and 12.

::gen revg.alt | Dash probability against altitude: the dry F.2 P1000 at Mach 1.1 (PR #91 altitude study) against Rev G.1 with reheat. The selected band is 8 to 9 km. | inv:invention/out/dash_alt.json; engine_survey/out/revG_mc.json

The Rev G dash Monte-Carlo, rerun on the G.1 bill (<code>engine_survey/revg_mc.py</code>, 400 engine draws, reheat gain realised triangular (0.75, 0.92, 1.08), drag sigma 6 %, and a compressor Reynolds-index loss uniform 0 to 1 × 7/12/14 % at 8/9/10 km, ×1.3 [hand-typed from REV_G0.md]) gives:

| Dash Mach | 8 km | 9 km | 10 km |
|---|---:|---:|---:|
| M 1.02 P(T/D ≥ 1) | {{g.pdash.1p02.h8}} | {{g.pdash.1p02.h9}} | {{g.pdash.1p02.h10}} |
| M 1.02 median T/D | {{g.td50.1p02.h8}} | {{g.td50.1p02.h9}} | {{g.td50.1p02.h10}} |
| M 1.05 (target) P(T/D ≥ 1) | {{g.pdash.1p05.h8}} | {{g.pdash.1p05.h9}} | {{g.pdash.1p05.h10}} |
| M 1.05 (target) median T/D | {{g.td50.1p05.h8}} | {{g.td50.1p05.h9}} | {{g.td50.1p05.h10}} |
| M 1.10 P(T/D ≥ 1) | {{g.pdash.1p1.h8}} | {{g.pdash.1p1.h9}} | {{g.pdash.1p1.h10}} |
| M 1.10 median T/D | {{g.td50.1p1.h8}} | {{g.td50.1p1.h9}} | {{g.td50.1p1.h10}} |

::gen revg.pdash | Left: P(T/D ≥ 1) with reheat at 8, 9 and 10 km for three Mach numbers. Right: median T/D (bar down to the P10). | engine_survey/out/revG_mc.json

The Reynolds-index loss is the single largest unbooked-versus-booked difference: without it REV_G0.md quotes 93 % at 8 km and 97 % at 9 km for Mach 1.05, which is the Rev G thread's 96 % (the earlier optimistic claim); the loss alone is worth about 20 points. The low-altitude rows of the Rev G.1 chain (T/D at M1.1, 3 km {{td.h3.m1p1}}, 5 km {{td.h5.m1p1}}) come from the E.6 pitch calibration and are dry-ish; they are not the dash design point.

## 11B.4 Reheat and rating theory

<b>Reheat.</b> Burning more fuel downstream of the turbine raises the nozzle total temperature <i>T<sub>t7</sub></i> at nearly constant nozzle pressure ratio. Exhaust velocity rises as <i>V<sub>e</sub> ∝ √T<sub>t7</sub></i>, and net thrust per unit airflow is

$$ \frac{F}{\dot m_a} = (1+f)V_e - V_0 + \frac{(p_e - p_0)A_e}{\dot m_a} $$

so for a fixed nozzle pressure ratio the exhaust-velocity term scales with <i>√T<sub>t7</sub></i>, and the dimensionless trend √(T<sub>t7</sub>/T<sub>t5</sub>) is plotted below [@Mattingly; @HillPeterson; @WalshFletcher]. Because <i>V<sub>0</sub></i> is large at Mach 1.05 the same rise in <i>V<sub>e</sub></i> is a larger fraction of net thrust, so reheat pays most in the dash. The costs are fuel flow several times the dry flow per unit thrust, a liner pressure loss, and the module mass (M6 3.32 kg; G.0 3.70 kg; the lighter M5 0.5 m duct would save 0.6 kg but needs burner efficiency ≥ 0.72). Real small-engine dump afterburners reach far less than ideal: the M-DOT dump afterburner on a TJ-90 is the closest published hobby-scale data point [@TJ90Reheat].

::gen revg.reheat | Left: ideal thrust ratio √(T<sub>t7</sub>/T<sub>t5</sub>) against reheat temperature for three assumed turbine-exit temperatures (illustrative, theory curve). Right: cycle reheat gain from the Rev G dash model for each dash point, before the realisation factor. | engine_survey/out/revG_mc.json; Mattingly

The Monte-Carlo samples a realisation factor on that cycle gain (triangular 0.75, 0.92, 1.08): the gain is not validated for this module, so the bench test is gate 1.

<b>Rating.</b> A turbine's thrust rises with rotor speed roughly as <i>F ∝ N^k</i> with <i>k</i> of 2.6 to 3.5 in the custom-engine study against a deck slope of 5.5 (section 25.4), at the price of higher EGT and bearing life. The 6 % rating gives ×1.12 thrust in the chain and 1.0 to 1.12 in the Monte-Carlo; it needs a controller that the vendor does not supply, and the P550 high-altitude relight and operating envelope are not stated by the vendor (REV_G0.md). That is gate 2. Water injection stays excluded (section 25.4).

## 11B.5 Reconciled mass basis: why 57 % and 30 % became 25 %

Two Rev G Monte-Carlos gave P(MTOW ≤ 25 kg) of 57 % (closure-style, <code>engine_survey/revg_mc.py</code>) and 30 % (<code>reve_f_mc</code>), and an earlier package build listed the 43 % against 26 % pair as a conflict. <code>revG2/mass_basis.py</code> (n = 200,000 on the G.1 bill, hand-typed from <code>docs/revG/MASS_BASIS.md</code>) samples the same bill rows with the same status sigmas (row scatter {{mb.sigma}}); the bases differ only in the bias term added to the mean.

**Theory.** Let the as-built mass be <i>M = Σ m<sub>i</sub> (1 + ε<sub>i</sub>) + G</i>, where <i>ε<sub>i</sub></i> is the row error with a status-dependent sigma (WEIGHED small, ASSUMED large) and <i>G</i> is growth: the mass that appears after the estimate (fasteners, wiring, repairs, re-estimates). The bill is the sum of estimates; if <i>G</i> has mean <i>μ<sub>G</sub></i>, then

$$ P(M \le 25) = \Phi\left(\frac{25 - (m_{bill} + \mu_G)}{\sqrt{\sigma_{rows}^2 + \sigma_G^2}}\right) $$

for a normal approximation, so the answer is set by <i>μ<sub>G</sub></i> first and by the spread second. The project's growth history arrives in lumps (hot section +0.75 kg, additive manufacturing +0.30, gear +0.26, FPV packs +0.21 and others: about 2.3 kg up against 0.3 kg of downward corrections), so basis F models <i>G</i> as a compound Poisson sum with lognormal events (median 0.15 kg, σ<sub>ln</sub> 0.9) whose mean is the project policy growth {{mb.growth}}.

| Basis | what it adds | mean | P50 | P(≤ 25 kg) | status |
|---|---|---:|---:|---:|---|
| A closure-style | flat +0.77 kg, an F.2-era constant | {{mb.A.mean}} | {{mb.A.p50}} | {{mb.A.p_le25}} | retired: stale constant |
| B <code>reve_f_mc</code> as written | Bernoulli put-back of every lever saving | {{mb.B.mean}} | {{mb.B.p50}} | {{mb.B.p_le25}} | retired: right outcome, wrong mechanism |
| C B restricted to unbuilt levers | only S/V/E2/E3 savings | {{mb.C.mean}} | {{mb.C.p50}} | {{mb.C.p_le25}} | reference only |
| D rigid policy growth | + {{mb.growth}} | {{mb.D.mean}} | {{mb.D.p50}} | {{mb.D.p_le25}} | conservative shape |
| E half policy growth | + about 0.87 kg | {{mb.E.mean}} | {{mb.E.p50}} | {{mb.E.p_le25}} | optimistic reading |
| **F lumpy growth, mean = policy** | compound Poisson | {{mb.F.mean}} | {{mb.F.p50}} | **{{mb.F.p_le25}}** | **working basis** |

::gen revg.mc | MTOW P10 to P90 by mass basis (F.2 reference, retired bases A and B, D, and basis F) and MTOW swing for ±10 % of each bill group. | revG2/out/mass_basis.json, analysis/revG1_mc_sens.json, analysis/revF2_mc_sens.json

::gen revg.basis | P(MTOW ≤ 25 kg) against the mean growth added to the rows: the answer is set by one number. | revG2/out/mass_basis.json

The probability against mean growth is {{mb.pgrowth.0p00}} at 0 kg, {{mb.pgrowth.0p50}} at 0.5, {{mb.pgrowth.0p77}} at 0.77, {{mb.pgrowth.1p00}} at 1.0, {{mb.pgrowth.1p50}} at 1.5, {{mb.pgrowth.1p74}} at 1.74 and {{mb.pgrowth.2p00}} at 2.0 kg. The data do not support less than about 1.5 kg.

**Why A and B are retired** (MASS_BASIS.md findings). (1) A adds 0.77 kg, which is the F.2 growth over contingency; the G.1 policy gives {{mb.growth}} ({{mb.growth}} less contingency {{mb.contingency}} is the net), so A cannot show 57 % while the headline margin is {{mass.margin}}. (2) B's put-back averages {{mb.putback}}, but {{mb.putback}} less {{mb.putback_fixed}} of that comes from architecture and datasheet rows treated as coin flips (G2 engine swap −2.49 kg, G3 to G8, N1, N2, E1, H1: their uncertainty is already row sigma) and 0.11 kg from X1, the chute deletion that the requirements forbid. Fixing only the mechanism moves B to {{mb.C.p_le25}}, so B's 30 % was the accident of two errors. (3) Fuel is given no sigma beyond CALC 5 %; a mission that needs more than the tank holds shows up as dash or mission failure, not as MTOW.

The run of <code>reve_f_mc</code> on the G.1 bill (P10/P50/P80/P90 {{j:base:analysis/revG1_mc_sens.json#mtow.p10|kg|2}} / {{j:base:analysis/revG1_mc_sens.json#mtow.p50|kg|2}} / {{j:base:analysis/revG1_mc_sens.json#mtow.p80|kg|2}} / {{j:base:analysis/revG1_mc_sens.json#mtow.p90|kg|2}}, P(≤ 25 kg) {{j:base:analysis/revG1_mc_sens.json#mtow.p_le_25|pct|0}}) is basis B and is kept for its sensitivity tables, not its probability. The Rev G.0 run, for comparison, gave P50 {{g0.mass.mc_p50}} and P(≤ 25 kg) {{g0.mass.p_le25}} with the same lever-shortfall mechanism.

Sensitivity of T/D at M1.1, 4 km in the chain (base {{td.base_4km}}; a dry-ish low-altitude row, not the dash point):

| Driver | low | high |
|---|---:|---:|
| Drag +/- 12 % (CFD sigma) | {{j:base:analysis/revG1_mc_sens.json#sens_td.0.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.0.hi|x|2}} |
| Net thrust -/+ 6 % (model sigma) | {{j:base:analysis/revG1_mc_sens.json#sens_td.1.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.1.hi|x|2}} |
| EGT cap 695 C | {{j:base:analysis/revG1_mc_sens.json#sens_td.2.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.2.hi|x|2}} |
| Engine installation loss | {{j:base:analysis/revG1_mc_sens.json#sens_td.3.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.3.hi|x|2}} |
| Pod and FPV fairing drag | {{j:base:analysis/revG1_mc_sens.json#sens_td.4.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.4.hi|x|2}} |
| Mass +/- 1 kg | {{j:base:analysis/revG1_mc_sens.json#sens_td.5.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.5.hi|x|2}} |

The engine and installation (±10 % swings the MTOW by {{j:base:analysis/revG1_mc_sens.json#sens_mtow.0.swing_mtow_kg|kg|2}}) and the fuel load dominate the mass; drag and thrust sigma dominate the dash.

## 11B.6 Honest probabilities: reviewed (booked) and claimed

Both views stay visible. The <b>optimistic claims</b> are the Rev G.0 thread's 63 to 77 % joint (stacks about 1 kg of unbooked levers and omits the Reynolds-index loss) and the Rev G.1 close-out's 43 to 52 % joint (basis A, closure-style +0.77 kg). The <b>reviewed numbers</b> use basis F and the dash at 8 km, with the Reynolds-index loss none / mid / full (hand-typed from REV_G1.md: loss factors 7/12/14 % at 8/9/10 km, ×1.3 at the full loss).

| Quantity | Reviewed (basis F) | Claimed or retired |
|---|---:|---:|
| Bill against 25 kg | {{mass.total}}, margin after growth {{mass.margin}} | n/a |
| P50 MTOW | {{mass.mc_p50}} | {{mb.A.p50}} (basis A) |
| P(MTOW ≤ 25 kg) | {{mass.p_le25}} | {{mb.A.p_le25}} (A), {{mb.B.p_le25}} (B), 63 to 77 % joint (G.0 thread) |
| P(dash) M1.05, 8 km, none / mid / full | {{gd.bill.none}} / {{gd.bill.mid}} / {{gd.bill.full}} | 96 % without Reynolds loss (G.0 thread) |
| **Joint, G.1 bill, none / mid / full** | **{{gj.bill.none}} / {{gj.bill.mid}} / {{gj.bill.full}}** | {{gjA.bill.none}} / {{gjA.bill.mid}} / {{gjA.bill.full}} (basis A) |
| Joint, rigid policy growth (D) | {{gjD.bill.none}} / {{gjD.bill.mid}} / {{gjD.bill.full}} | conservative bound |

::gen revg.joint | Reviewed (basis F) against optimistic (basis A) probabilities for Mach 1.05 at 8 km, mid Reynolds loss; the claimed band is hand-typed from docs/revG/REV_G0.md. Independence of the mass and dash draws is assumed. | revG2/out/mass_basis.json

**Bottom line (MASS_BASIS.md):** on the corrected basis the G.1 joint is about {{gj.bill.mid}} (mid), not 43 to 52 %, and about {{gj.fins.mid}} with the structure input. Also available, from the dash file <code>engine_survey/out/revG_mc.json</code> with the Reynolds loss sampled uniformly: P(dash) M1.05 {{g.pdash.1p05.h8}} at 8 km, {{g.pdash.1p05.h9}} at 9 km, {{g.pdash.1p05.h10}} at 10 km, and Mach 1.1 {{g.pdash.1p1.h9}} at 9 km.

For comparison the Rev G altitude study (PR #91) claims P(≤ 25 kg) of {{j:inv:invention/out/rev_g.json#ladder.8.P25|pct|0}} with all levers on the F.2 P1000 base (25.3, claimed); that is a different route from the single-P550 vehicle.

## 11B.7 Ranked movers: what changes the joint

Joint probability at Mach 1.05, 8 km, mid Reynolds loss, cumulative, basis F. Source: <code>revG2/out/mass_basis.json</code> (<code>joint_table</code>); the stale basis A is shown in brackets.

| Case (cumulative) | shift kg | MTOW P50 | P(≤ 25 kg) | P(dash) | Joint, F | [Joint, A] |
|---|---:|---:|---:|---:|---:|---:|
| G.1 bill | {{gj.bill.shift}} | {{gj.bill.p50}} | {{gj.bill.pmass}} | {{gd.bill.mid}} | {{gj.bill.mid}} | [{{gjA.bill.mid}}] |
| + structure firm −0.146 (28 kPa input), fins out | {{gj.fins.shift}} | {{gj.fins.p50}} | {{gj.fins.pmass}} | {{gd.fins.mid}} | {{gj.fins.mid}} | [{{gjA.fins.mid}}] |
| + conditional shell-as-structure −0.20 | {{gj.shell.shift}} | {{gj.shell.p50}} | {{gj.shell.pmass}} | {{gd.shell.mid}} | {{gj.shell.mid}} | [{{gjA.shell.mid}}] |
| + M5 0.5 m module −0.60 (burner efficiency ≥ 0.72, unproven) | {{gj.m5.shift}} | {{gj.m5.p50}} | {{gj.m5.pmass}} | {{gd.m5.mid}} | {{gj.m5.mid}} | [{{gjA.m5.mid}}] |
| + tank 5.0 kg −0.56 | {{gj.tank50.shift}} | {{gj.tank50.p50}} | {{gj.tank50.pmass}} | {{gd.tank50.mid}} | {{gj.tank50.mid}} | [{{gjA.tank50.mid}}] |
| + tank 4.5 kg −1.12 | {{gj.tank45.shift}} | {{gj.tank45.p50}} | {{gj.tank45.pmass}} | {{gd.tank45.mid}} | {{gj.tank45.mid}} | [{{gjA.tank45.mid}}] |

::gen revg.movers | Joint probability (basis F) for each cumulative case at none, mid and full Reynolds-index loss; the black ticks are the retired basis A at mid. | revG2/out/mass_basis.json

Ranked by effect on the joint (basis F, mid): the <b>M5 short reheat module</b> (0.6 kg of a 20 % sigma row, from burner bench) is the biggest single mover; then the <b>structure input with fins out</b> (a few points); the conditional shell-as-structure; the tank cuts, which conflict with the six-DOF fuel need of 5.4 to 6.0 kg and are not credible until the close-in racetrack fuel lands. The lever tracker below is the authoritative list of what is booked, conditional and rejected (hand-typed IDs and masses from <code>docs/revG/LEVER_TRACKER.md</code>, included verbatim):

::md base:docs/revG/LEVER_TRACKER.md | lever tracker (docs/revG/LEVER_TRACKER.md, 2026-12-22 08:30Z) | 9000

## 11B.8 Gates and test plan

1. <b>Gate 1, afterburner bench test.</b> Run the P550 with the M6 liner on a static rig: reheat thrust gain against the 0.75 to 1.08 realisation band, liner temperature, light-off reliability, fuel flow and duration. The same rig answers the M5 question (burner efficiency ≥ 0.72 on a throttled inlet). Pass: realised gain at or above 0.92 of the cycle gain with repeatable light-off. Fail: the dash probability falls toward the dry value.
2. <b>Gate 2, engine rating test.</b> Over-rate the P550 by 6 % with the vendor controller: thrust, EGT, bearing temperature, acceleration, and a relight at altitude equivalent. Pass: thrust ×1.12 at EGT within limits.
3. Then the thrust rig and drag measurements of 24 and 24A (F.2-based, awaiting rerun), the 9 km range approval, and the flight-test ladder. Weigh parts on receipt: the mass basis improves only when rows are weighed.

## 11B.9 Risks

- Reheat gain unvalidated; duration 13 s in the six-DOF at M1.05 against a 30 s budget; two reciprocal runs need two bursts but the tank {{fuel.tank}} covers one dash.
- Fuel volume: 7.08 L needed against a 4.74 L annulus; closes only with a shell bump of about 3.7 mm (+7 N drag) or the +24 mm swell (GP1, not in params; hand-typed from REV_G1.md).
- Rating needs a vendor controller; P550 high-altitude envelope unstated; 9 km flight needs range approval; a 28 kPa dynamic-pressure cap as an operating limit (G.1 dash q is 24 to 27 kPa) must be honoured by the six-DOF schedule.
- Any external item above 20 N costs about 5 points of joint probability (GX1); drag credit is chain-only: no CFD of the P550 body.
- Not rerun: 3-D CFD, FEA, flutter on the new wing (the chain gives a minimum ratio of {{flutter.min}}), SAS plant, CAD master, gear stations, pitch calibration, cost and schedule.
- Chain landing: approach {{app.kt}} with a 110 kt alpha-limiter floor, about 125 kt as F.2.

::open Gate 1 (afterburner bench) and gate 2 (engine rating) are untested; reheat duration, P550 altitude envelope and 9 km approval are unresolved.
::open The reconciled basis F is a working basis until rows are weighed; basis D (rigid policy growth) gives {{mb.D.p_le25}} and basis E (half growth) {{mb.E.p_le25}}. State both bounds when quoting.
