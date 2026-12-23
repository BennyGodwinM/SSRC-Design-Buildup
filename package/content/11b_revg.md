---
id: revg
num: 11B
title: Rev G.2 rc8 baseline candidate and history
group: Vehicle
status: draft
blurb: One JetCat P550 with the 127 mm ABM-1 afterburner and a 6 % rating, wing 0.20 m², Mach 1.05 dash at 8 km. G.0 to G.1 to G.2 progression, reconciled mass basis, probabilities, movers, ABM-1, placeholders, gates and risks. G.1, G.0 and F.2 kept for comparison.
links: [mass, performance, unconventional, overview]
reqs: [R1, R3, R6, R13]
---
::key MTOW bill, Rev G.2 rc8 (incl. C01 {{g2c.c01}}) | {{rc5.bill_c01}}
::key P50 MTOW, policy growth / audited growth | {{mass.mc_p50}} / {{g2c.aud.p50}}
::key P(MTOW ≤ 25 kg), policy / audited | {{mass.p_le25}} / {{g2c.aud.p_le25}}
::key Fuel load, reheat module, gear plus chute | {{g2c.tank}} / {{g2c.module}} / {{g2c.gear_chute}}
::key P(dash) / joint ex-fuel (policy) / per attempt, 8 km, 6 % rating | {{rc5.dash.a.mid}} / {{rc5.joint.a.mid}} / {{rc7.attempt.pol}}
::status Rev G.2 rc8 is the baseline candidate. The bill is {{rc5.bill_c01}} including the contingency against the {{fuel.cap_rule}} rule; MTOW P50 is {{mass.mc_p50}} and P(MTOW ≤ 25 kg) is {{mass.p_le25}} on the project growth policy, and {{g2c.aud.p50}} and {{g2c.aud.p_le25}} on the audited basis. Drag at Mach 1.05, 8 km is {{rc5.drag8}} booked from CAD jet-on 3-D Euler CFD, giving a dash probability of {{rc5.dash.a.mid}} and a joint of {{rc5.joint.a.mid}} policy / {{rc5.joint.k10.a.mid.aud}} audited ex-fuel ({{rc7.attempt.pol}} / {{rc7.attempt.aud}} per attempt with fuel adequacy 0.90). Chain-based dash numbers (rc2c to rc4) are history. Rev F.2 (P1000, Mach 1.1) is the reference. Gates: ABM-1 afterburner bench and the engine rating test.

## 11B.0 Rev G.2 rc8: what is booked, and the route from rc2c

Sources: <code>docs/revG/REV_G2_RC7.md</code> (with the 23:15Z update), <code>REV_G2_RC6.md</code>, <code>MASS_RECON_RC61.md</code>, <code>CG_TRAVEL.md</code>; <code>revG2/out/rc7_headline.json</code> (mass, dash and joint at k 1.0), <code>rc5_k11.json</code> and <code>rc5_k124.json</code> (dash sweep; joint recomputed on the rc7 mass), <code>rc6_*.json</code> (history).

**rc7 changes since rc5.** Gear d2/d3 wing-root stowage (gear plus chute {{g2c.gear_chute}} booked); aft-only 16-ply fin patch with the 235 mm fin; avionics firm set G22; verified mass recovery G23 (engine group 5.40 to 5.00 kg against the JetCat P550 PRO datasheet 4.9 kg, tailpipe sleeve -0.081 kg, hot-section increment -0.106 kg, pod rim caps -0.12 kg, S41 restored +0.05 kg); fuel load 4.90 kg (light-air P90 4.31 kg + 0.45 kg reserve + 3 % unusable; per-attempt fuel adequacy prior 0.90); CG baseline without a wing move (landing 22 of 24 inside limits at CG 1.573, 1.581 and 1.594 m). The engine weighing gate (GL variant +0.305 kg) lowers P(≤ 25 kg) by about 10 points; the full 0.5 kg engine cushion coming back lowers it by about 20.

**Mass.** Bill {{rc5.bill_c01}} including the C01 contingency (3 % of dry mass) ({{mass.total}} ex-C01, which is the Monte-Carlo base). Reheat module {{g2c.module}} (R-lite), gear plus chute {{g2c.gear_chute}}, fuel load {{g2c.tank}} (tank volume sized for 5.4 kg). Layout B' (engine, module, firewall and chute 0.07 m aft, nose leg +60 mm) is carried from rc5. CG at landing sits 0.03 to 0.05 m aft of the neutral point (1.544 m core, 1.556 m with gear D3): the SAS is flight-critical there and the 0.45 kg reserve must remain after approach. Two mass bases are always shown: <b>policy growth</b> (mean {{g2c.pol.growth}}, MTOW P50 {{g2c.pol.p50}}, P80 {{g2c.pol.p80}}, P(≤ 25 kg) {{g2c.pol.p_le25}}) and <b>audited growth</b> (module 10 %, fuel a load, COTS gear 3 %, avionics 5 %; mean {{g2c.aud.growth}}, P50 {{g2c.aud.p50}}, P80 {{g2c.aud.p80}}, P(≤ 25 kg) {{g2c.aud.p_le25}}). Margin after growth against 25 kg: {{g2c.margin_pol}} (policy), {{g2c.margin_aud}} (audited).

**Drag and dash (rc5 CFD basis, carried into rc7; a rerun on the CAD skin with the ABM-1 tail growth is pending and +10 N is carried).** Dash drag at Mach 1.05, 8 km, jet on: CFD airframe pressure 213 N booked (200 N expected, band ±30 to 50 N for nose and inlet) plus 166 N friction plus 30 N externals (spine 15, fairing 15, chute 0.5) gives {{rc5.drag8}} booked (k 1.00), {{rc5.drag8exp}} expected (k 0.96) and {{rc5.drag8top}} at the top of the band (k 1.12) (docs/revG/REV_G2_RC5.md). The x1.87 chain scale is not used. Six-DOF (8 km, 20 s burn, light-off at Mach 0.9, cut at Mach 1.06): 9.5 s above Mach 1.02 at k 1.0 for the 6 % rating (R-lite 9.0 s) and 10.0 s at k 1.1, all runs landed.

| Case (8 km, mid Reynolds, flame 0.85, wall 0.99, efficiency 0.92) | Dash | Joint policy / audited |
|---|---|---|
| 6 % rating, k 1.00 (booked) | {{rc5.dash.k10.a.mid}} | {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}} |
| 6 % rating, k 1.10 | {{rc5.dash.k11.a.mid}} | {{rc5.joint.k11.a.mid.pol}} / {{rc5.joint.k11.a.mid.aud}} |
| 6 % rating, k 1.24 (old chain clean, bound) | {{rc5.dash.k124.a.mid}} | {{rc5.joint.k124.a.mid.pol}} / {{rc5.joint.k124.a.mid.aud}} |
| R-lite (k<sub>BE</sub> 1.40 assumed), k 1.00 | {{rc5.dash.k10.b.mid}} | {{rc5.joint.k10.b.mid.pol}} / {{rc5.joint.k10.b.mid.aud}} |
| R-lite, k 1.24 | {{rc5.dash.k124.b.mid}} | {{rc5.joint.k124.b.mid.pol}} / {{rc5.joint.k124.b.mid.aud}} |

Reynolds none and full give the same at k ≤ 1.1 (dash ≥ 96 %). The joint is capped by mass ({{mass.p_le25}} policy, {{g2c.aud.p_le25}} audited) and by the burner rig priors (0.77 = flame 0.85 × wall 0.99 × efficiency 0.92). Ranked movers (rc5 analysis, policy basis; magnitudes shift with the rc7 mass): rig priors (flame 0.85 to 1.0 would add about 7 points, certain efficiency about 3), tank at the fuel P90 (−9 points; −0.2 kg would add about 6), the growth audit (+20 points, the audited basis), the dorsal fin (−0.15 kg, about +5 points) and the liner and servo levers (−0.6 kg conditional). Drag matters through fuel (about 1.5 kg per unit k) and the k ≥ 1.24 downside, no longer through the dash.

**The route (history).**

| Step | What changed | Source |
|---|---|---|
| Rev G.2 provisional (e540b34) | ABM-1 module, bill 23.82 kg, tank 5.0 kg | REV_G2_PROVISIONAL.md |
| rc1 (47aba85) | 2.57 m tail, bill 24.07 kg | REV_G2_RC1.md |
| rc2 / rc2b / rc2c | chain recalibrated x1.87 to CFD, R-lite booked, tank 4.9 kg, gear plus chute 1.94 kg; P50 24.80 kg, dash 31 to 63 % | REV_G2_RC2.md |
| rc4 | six-DOF dash criterion, tank 4.95 kg; drag basis then found to contain closed-base suction | REV_G2_RC4.md |
| rc5 | CAD jet-on CFD drag basis, layout B', bill 23.84 kg, P50 24.88 kg, 55 % / 80 % | REV_G2_RC5.md |
| rc6 / rc6.1 | gear d2/d3 stowage, 16-ply fin patch, avionics G22; bill 24.14 kg, P(≤ 25 kg) 43 / 70 % | REV_G2_RC6.md, MASS_RECON_RC61.md |
| rc7 | verified recovery G23, fuel load 4.90 kg, CG baseline; bill {{rc5.bill_c01}}, P(≤ 25 kg) {{mass.p_le25}} / {{g2c.aud.p_le25}} | REV_G2_RC7.md |

**Why the drag basis changed.** The first clean 3-D Euler runs gave 440 N (G.0) and 491 N (F.2) at Mach 1.05, 9 km against 357 N in the old chain, so every earlier dash figure was thought optimistic and the chain was scaled by x1.87. A second CFD thread then found 163.7 N of a 383.6 N CAD G.2 case was suction on the flat end cap of a plume stand-in solid, and a smaller part of the G.0 and F.2 totals was closed-base artefact; with the jet exhaust modelled the G.2 dash drag is about 400 N at 8 km, not 510 N. The rc2c to rc4 dash probabilities (31 to 63 % at 8 km, mid Reynolds loss; joint 14 to 40 %) therefore understated the dash and are history only.

Placeholders still open (REV_G2_RC5.md and RC7.md): landing at CG 0.03 to 0.05 m aft of the neutral point (22 of 24 runs inside limits at the 140 kt minimal-flare concept, SAS critical); takeoff liftoff 121 to 130 kt at CG 1.40 m with canard +15° and nose leg +60 mm; engine group weight gate (GL +0.305 kg); aft metal skin re-gauge; jet-on rerun on the CAD skin with tail growth and gear D3; flow-through inlet case (nose band ±30 to 50 N); Mach sweep for dry acceleration through Mach 1.0; fitted-skin CFD; fairing 15 N (Euler +4 N); rig priors; R-lite break-even k<sub>BE</sub> 1.40 assumed; B' engine move not in the chain drag; swept fins not booked. Everything below 11B.1 is history or comparison from earlier revisions and says so in its heading.

## 11B.1 Definition, route and progression G.0 → G.1 → G.2

The route in order: <b>F.2 reference</b> (P1000, no reheat) does not close the 55 lb rule (section 1, 11.7) → <b>closure study and engine survey</b> find no COTS engine that closes 25 kg with a good dry dash probability at 4 km (25.5) → <b>altitude insight</b>: drag at fixed Mach scales with static pressure, thrust with density to a power below one, so a dash at 8 to 9 km needs far less thrust margin (12, 25.2) → <b>Rev G.0</b> (<code>SSRC_REV=G</code>): one P550 with a 0.65 m reheat module, bill {{g0.mass.total}} → <b>Rev G.1</b> (<code>SSRC_REV=G1</code>): booked inputs G6 to G8, bill {{g1.mass.total}}, mass basis reconciled (11B.5) → <b>Rev G.2 (provisional)</b> (<code>SSRC_REV=G2</code>, <code>params/ssrc1_revG2.json</code>, <code>docs/revG/REV_G2_PROVISIONAL.md</code>): the ABM-1 afterburner replaces the M6 module, bill {{mass.total}}. Rev G.2 is the active baseline candidate and is PROVISIONAL; G.1, G.0 and F.2 stay as comparison columns.

Rev G.2 provisional definition (history; current definition in 11B.0) (hand-typed from <code>docs/revG/REV_G2_PROVISIONAL.md</code>, labelled; numbers in the table are read from <code>revG2/out/g2_mc.json</code>):

- G.1 plus the <b>ABM-1</b> 127 mm afterburner with the O6 option (26 mm gutter, staged fuel with 60 % to the gutter zone), module 3.025 kg (2.79 + engine-ECU delta 0.075 + O6 0.12 + insulation 0.04); a fuller tail for it and the engine moved 0.07 m forward.
- Structure net −0.12 kg: hatches and down fins out, 24-ply up-fin patch, titanium frames, shell-as-structure −0.07 (conditional). Tail placeholder +0.05 kg.
- Tank {{g2.tank}} (hand-typed; the six-DOF fuel Monte-Carlo at 8 km needs P50 {{g2.fuel.p50}}, P90 {{g2.fuel.p90}}, P99 {{g2.fuel.p99}}, tank sized at P90). A 28 kPa dynamic-pressure operating cap, enforced by a SAS sideslip and fin-load limiter.
- Wing {{geom.wing_area}} (aspect ratio {{geom.ar}}, span {{geom.span}}), canard {{geom.canard}}, up-fin area {{geom.fin}} (all from <code>analysis/revG2_eval.json</code>); Mach 1.05 at 8 km.

::gen revg.g2prog | Progression G.0 → G.1 → G.2 (provisional): booked bill, MTOW P50, and the basis F probabilities for G.1 and G.2. The G.0 P50 is from its own Monte-Carlo on the older basis B and is not comparable. | analysis/revG_budget.json; analysis/revG1_budget.json; revG2/out/mass_basis.json; revG2/out/g2_mc.json

| Quantity | Rev G.0 | Rev G.1 (basis F) | Rev G.2 provisional (basis F) |
|---|---:|---:|---:|
| Booked bill | {{g0.mass.total}} | {{g1.mass.total}} | {{mass.total}} |
| Margin after growth allowance | {{g0.mass.margin}} | {{g1.mass.margin}} | {{mass.margin}} |
| MTOW P50 | {{g0.mass.mc_p50}} (own MC, older basis B) | {{g1.mass.mc_p50}} | {{mass.mc_p50}} |
| P(MTOW ≤ 25 kg) | {{g0.mass.p_le25}} (own MC, basis B) | {{g1.mass.p_le25}} | {{mass.p_le25}} |
| P(dash) M1.05, 8 km (none / mid / full) | 93 % without Reynolds loss (REV_G0.md, hand-typed; not rerun) | {{g1.gd.bill.none}} / {{g1.gd.bill.mid}} / {{g1.gd.bill.full}} | {{g2.gd.none}} / {{g2.gd.mid}} / {{g2.gd.full}} |
| Joint, mass × dash (none / mid / full) | 63 to 77 % claimed (G.0 thread, unbooked levers) | {{g1.gj.bill.none}} / {{g1.gj.bill.mid}} / {{g1.gj.bill.full}} | {{g2.gjmd.none}} / {{g2.gjmd.mid}} / {{g2.gjmd.full}} |
| Joint with flame, wall, efficiency factors | not modelled | not modelled | {{g2.gj.none}} / {{g2.gj.mid}} / {{g2.gj.full}} |

*TBL 11B.1 Progression. The G.2 dash falls by about one point from G.1 even though the bill is lighter, because the fuller tail and the forward engine carry a +10 N tail-drag placeholder (about −8 dash points) and the down fins are out; the mass probability rises from {{g1.mass.p_le25}} to {{mass.p_le25}}. The G.2 joint is the product of the mass and dash draws (independence assumed) and the three flame, wall and efficiency factors.*

::gen revg.g2joint | Rev G.2 (provisional) joint probability for the three mass bases and Reynolds-index losses, with and without the assumed flame, wall and efficiency factors. | revG2/out/g2_mc.json

## 11B.1a Rev G.1 definition (history)

## 11B.1a Rev G.1 definition (history)

Rev G.1 definition (the route to it is in 11B.1). Definition, hand-typed from <code>docs/revG/REV_G1.md</code> where noted:

- One JetCat P550-GH, reheat temperature 2000 K, 6 % engine rating (thrust ×1.12 in the chain, sampled 1.0 to 1.12 in the Monte-Carlo). The reheat module M6 (0.7 m duct, 0.5 mm film liner, one-shot nozzle) is 3.02 kg plus 0.30 kg relight and controller, 3.32 kg in total against 3.70 kg for the G.0 module (hand-typed from REV_G1.md).
- Wing {{g1.geom.wing_area}} (aspect ratio {{g1.geom.ar}}, span {{g1.geom.span}}), canard {{g1.geom.canard}}, fin {{g1.geom.fin}}, fuselage 2.5 m (hand-typed), tank {{g1.fuel.tank}}. Gear 1.73 kg plus chute 0.22 kg (gear PR #81 had 1.95 kg), avionics net −0.151 kg, mains moved ×1.67 m, wing at 1.6745 m (hand-typed from REV_G1.md); the gear bill group is {{g1.gear.bill}}.
- Dash target Mach 1.05 at 8 to 9 km (project-owner choice). Rev F.2 weighs {{f2.mass.total}} and cannot meet 55 lb; Rev G.0 weighed {{g0.mass.total}}.

Sections not yet rerun carry a "Rev F.2 reference" or "Awaiting Rev G.2 rerun" banner and are listed on the status page as awaiting rerun.

## 11B.2 Mass bill: F.2, G.0 and G.1 (no Rev G.2 budget file yet)

The bill is built bottom-up by the same code as 11.2 (<code>massprops/bom.py</code> with the revG blocks and levers N1 to N3, G2 to G8). The engine and installation fall from {{f2.mass.engine}} (F.2) to {{g1.mass.engine}}; fuel system and fuel rise to hold {{g1.fuel.tank}}.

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

The contingency is {{j:base:analysis/revG1_budget.json#groups.8.kg|kg|2}} and the growth allowance over it is {{g1.mass.growth}}; after growth the margin to the rule is {{g1.mass.margin}}. The bill meets 25 kg only because savings levers are booked and growth is not in it. The probability that the as-built aircraft meets 25 kg depends almost entirely on how much growth is expected, which is the subject of 11B.5.

## 11B.3 Dash probability against altitude (Rev G.1 chain)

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

The Reynolds-index loss is the single largest unbooked-versus-booked difference: without it REV_G0.md quotes 93 % at 8 km and 97 % at 9 km for Mach 1.05, which is the Rev G thread's 96 % (the earlier optimistic claim); the loss alone is worth about 20 points. The low-altitude rows of the Rev G.1 chain (T/D at M1.1, 3 km {{g1.td.h3.m1p1}}, 5 km {{g1.td.h5.m1p1}}) come from the E.6 pitch calibration and are dry-ish; they are not the dash design point.

## 11B.4 Reheat and rating theory

<b>Reheat.</b> Burning more fuel downstream of the turbine raises the nozzle total temperature <i>T<sub>t7</sub></i> at nearly constant nozzle pressure ratio. Exhaust velocity rises as <i>V<sub>e</sub> ∝ √T<sub>t7</sub></i>, and net thrust per unit airflow is

$$ \frac{F}{\dot m_a} = (1+f)V_e - V_0 + \frac{(p_e - p_0)A_e}{\dot m_a} $$

so for a fixed nozzle pressure ratio the exhaust-velocity term scales with <i>√T<sub>t7</sub></i>, and the dimensionless trend √(T<sub>t7</sub>/T<sub>t5</sub>) is plotted below [@Mattingly; @HillPeterson; @WalshFletcher]. Because <i>V<sub>0</sub></i> is large at Mach 1.05 the same rise in <i>V<sub>e</sub></i> is a larger fraction of net thrust, so reheat pays most in the dash. The costs are fuel flow several times the dry flow per unit thrust, a liner pressure loss, and the module mass (M6 3.32 kg; G.0 3.70 kg; the lighter M5 0.5 m duct would save 0.6 kg but needs burner efficiency ≥ 0.72). Real small-engine dump afterburners reach far less than ideal: the M-DOT dump afterburner on a TJ-90 is the closest published hobby-scale data point [@TJ90Reheat].

::gen revg.reheat | Left: ideal thrust ratio √(T<sub>t7</sub>/T<sub>t5</sub>) against reheat temperature for three assumed turbine-exit temperatures (illustrative, theory curve). Right: cycle reheat gain from the Rev G dash model for each dash point, before the realisation factor. | engine_survey/out/revG_mc.json; Mattingly

The Monte-Carlo samples a realisation factor on that cycle gain (triangular 0.75, 0.92, 1.08): the gain is not validated for this module, so the bench test is gate 1.

<b>Rating.</b> A turbine's thrust rises with rotor speed roughly as <i>F ∝ N^k</i> with <i>k</i> of 2.6 to 3.5 in the custom-engine study against a deck slope of 5.5 (section 25.4), at the price of higher EGT and bearing life. The 6 % rating gives ×1.12 thrust in the chain and 1.0 to 1.12 in the Monte-Carlo; it needs a controller that the vendor does not supply, and the P550 high-altitude relight and operating envelope are not stated by the vendor (REV_G0.md). That is gate 2. Water injection stays excluded (section 25.4).

## 11B.5 Reconciled mass basis: why 57 % and 30 % became 25 % (Rev G.1 bill)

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

**Why A and B are retired** (MASS_BASIS.md findings). (1) A adds 0.77 kg, which is the F.2 growth over contingency; the G.1 policy gives {{mb.growth}} ({{mb.growth}} less contingency {{mb.contingency}} is the net), so A cannot show 57 % while the headline margin is {{g1.mass.margin}}. (2) B's put-back averages {{mb.putback}}, but {{mb.putback}} less {{mb.putback_fixed}} of that comes from architecture and datasheet rows treated as coin flips (G2 engine swap −2.49 kg, G3 to G8, N1, N2, E1, H1: their uncertainty is already row sigma) and 0.11 kg from X1, the chute deletion that the requirements forbid. Fixing only the mechanism moves B to {{mb.C.p_le25}}, so B's 30 % was the accident of two errors. (3) Fuel is given no sigma beyond CALC 5 %; a mission that needs more than the tank holds shows up as dash or mission failure, not as MTOW.

The run of <code>reve_f_mc</code> on the G.1 bill (P10/P50/P80/P90 {{j:base:analysis/revG1_mc_sens.json#mtow.p10|kg|2}} / {{j:base:analysis/revG1_mc_sens.json#mtow.p50|kg|2}} / {{j:base:analysis/revG1_mc_sens.json#mtow.p80|kg|2}} / {{j:base:analysis/revG1_mc_sens.json#mtow.p90|kg|2}}, P(≤ 25 kg) {{j:base:analysis/revG1_mc_sens.json#mtow.p_le_25|pct|0}}) is basis B and is kept for its sensitivity tables, not its probability. The Rev G.0 run, for comparison, gave P50 {{g0.mass.mc_p50}} and P(≤ 25 kg) {{g0.mass.p_le25}} with the same lever-shortfall mechanism.

Sensitivity of T/D at M1.1, 4 km in the chain (base {{g1.td.base_4km}}; a dry-ish low-altitude row, not the dash point):

| Driver | low | high |
|---|---:|---:|
| Drag +/- 12 % (CFD sigma) | {{j:base:analysis/revG1_mc_sens.json#sens_td.0.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.0.hi|x|2}} |
| Net thrust -/+ 6 % (model sigma) | {{j:base:analysis/revG1_mc_sens.json#sens_td.1.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.1.hi|x|2}} |
| EGT cap 695 C | {{j:base:analysis/revG1_mc_sens.json#sens_td.2.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.2.hi|x|2}} |
| Engine installation loss | {{j:base:analysis/revG1_mc_sens.json#sens_td.3.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.3.hi|x|2}} |
| Pod and FPV fairing drag | {{j:base:analysis/revG1_mc_sens.json#sens_td.4.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.4.hi|x|2}} |
| Mass +/- 1 kg | {{j:base:analysis/revG1_mc_sens.json#sens_td.5.lo|x|2}} | {{j:base:analysis/revG1_mc_sens.json#sens_td.5.hi|x|2}} |

The engine and installation (±10 % swings the MTOW by {{j:base:analysis/revG1_mc_sens.json#sens_mtow.0.swing_mtow_kg|kg|2}}) and the fuel load dominate the mass; drag and thrust sigma dominate the dash.

## 11B.6 Honest probabilities: reviewed (booked) and claimed (Rev G.1)

Both views stay visible. The <b>optimistic claims</b> are the Rev G.0 thread's 63 to 77 % joint (stacks about 1 kg of unbooked levers and omits the Reynolds-index loss) and the Rev G.1 close-out's 43 to 52 % joint (basis A, closure-style +0.77 kg). The <b>reviewed numbers</b> use basis F and the dash at 8 km, with the Reynolds-index loss none / mid / full (hand-typed from REV_G1.md: loss factors 7/12/14 % at 8/9/10 km, ×1.3 at the full loss).

| Quantity | Reviewed (basis F) | Claimed or retired |
|---|---:|---:|
| Bill against 25 kg | {{g1.mass.total}}, margin after growth {{g1.mass.margin}} | n/a |
| P50 MTOW | {{g1.mass.mc_p50}} | {{mb.A.p50}} (basis A) |
| P(MTOW ≤ 25 kg) | {{g1.mass.p_le25}} | {{mb.A.p_le25}} (A), {{mb.B.p_le25}} (B), 63 to 77 % joint (G.0 thread) |
| P(dash) M1.05, 8 km, none / mid / full | {{g1.gd.bill.none}} / {{g1.gd.bill.mid}} / {{g1.gd.bill.full}} | 96 % without Reynolds loss (G.0 thread) |
| **Joint, G.1 bill, none / mid / full** | **{{g1.gj.bill.none}} / {{g1.gj.bill.mid}} / {{g1.gj.bill.full}}** | {{gjA.bill.none}} / {{gjA.bill.mid}} / {{gjA.bill.full}} (basis A) |
| Joint, rigid policy growth (D) | {{gjD.bill.none}} / {{gjD.bill.mid}} / {{gjD.bill.full}} | conservative bound |

::gen revg.joint | Reviewed (basis F) against optimistic (basis A) probabilities for Mach 1.05 at 8 km, mid Reynolds loss; the claimed band is hand-typed from docs/revG/REV_G0.md. Independence of the mass and dash draws is assumed. | revG2/out/mass_basis.json

**Bottom line (MASS_BASIS.md):** on the corrected basis the G.1 joint is about {{g1.gj.bill.mid}} (mid), not 43 to 52 %, and about {{gj.fins.mid}} with the structure input. Also available, from the dash file <code>engine_survey/out/revG_mc.json</code> with the Reynolds loss sampled uniformly: P(dash) M1.05 {{g.pdash.1p05.h8}} at 8 km, {{g.pdash.1p05.h9}} at 9 km, {{g.pdash.1p05.h10}} at 10 km, and Mach 1.1 {{g.pdash.1p1.h9}} at 9 km.

For comparison the Rev G altitude study (PR #91) claims P(≤ 25 kg) of {{j:inv:invention/out/rev_g.json#ladder.6.P25|pct|0}} for the dead-stick Option B on the F.2 P1000 base (P50 25.68 kg per the study ladder, claimed); that is a different route from the single-P550 vehicle.

## 11B.7 Ranked movers: what changes the joint (Rev G.1 bill)

Joint probability at Mach 1.05, 8 km, mid Reynolds loss, cumulative, basis F. Source: <code>revG2/out/mass_basis.json</code> (<code>joint_table</code>); the stale basis A is shown in brackets.

| Case (cumulative) | shift kg | MTOW P50 | P(≤ 25 kg) | P(dash) | Joint, F | [Joint, A] |
|---|---:|---:|---:|---:|---:|---:|
| G.1 bill | {{g1.gj.bill.shift}} | {{g1.gj.bill.p50}} | {{g1.gj.bill.pmass}} | {{g1.gd.bill.mid}} | {{g1.gj.bill.mid}} | [{{gjA.bill.mid}}] |
| + structure firm −0.146 (28 kPa input), fins out | {{gj.fins.shift}} | {{gj.fins.p50}} | {{gj.fins.pmass}} | {{gd.fins.mid}} | {{gj.fins.mid}} | [{{gjA.fins.mid}}] |
| + conditional shell-as-structure −0.20 | {{gj.shell.shift}} | {{gj.shell.p50}} | {{gj.shell.pmass}} | {{gd.shell.mid}} | {{gj.shell.mid}} | [{{gjA.shell.mid}}] |
| G.2 candidate: structure firm, 24-ply up-fin patch +0.104, tank 5.0 kg, no M5 | {{gj.g2cand.shift}} | {{gj.g2cand.p50}} | {{gj.g2cand.pmass}} | {{gd.g2cand.mid}} | {{gj.g2cand.mid}} | [{{gjA.g2cand.mid}}] |
| + M5 0.5 m module −0.60 (burner efficiency ≥ 0.72, unproven) | {{gj.m5.shift}} | {{gj.m5.p50}} | {{gj.m5.pmass}} | {{gd.m5.mid}} | {{gj.m5.mid}} | [{{gjA.m5.mid}}] |
| + tank 5.0 kg −0.56 | {{gj.tank50.shift}} | {{gj.tank50.p50}} | {{gj.tank50.pmass}} | {{gd.tank50.mid}} | {{gj.tank50.mid}} | [{{gjA.tank50.mid}}] |
| + tank 4.5 kg −1.12 | {{gj.tank45.shift}} | {{gj.tank45.p50}} | {{gj.tank45.pmass}} | {{gd.tank45.mid}} | {{gj.tank45.mid}} | [{{gjA.tank45.mid}}] |

::gen revg.movers | Joint probability (basis F) for each cumulative case at none, mid and full Reynolds-index loss; the black ticks are the retired basis A at mid. | revG2/out/mass_basis.json

Ranked by effect on the joint (basis F, mid): the <b>M5 short reheat module</b> (0.6 kg of a 20 % sigma row, from burner bench) is the biggest single mover; then the <b>structure input with fins out</b> (a few points); the conditional shell-as-structure; the tank cuts, which conflict with the six-DOF fuel need of 5.4 to 6.0 kg and are not credible until the close-in racetrack fuel lands. The lever tracker below is the authoritative list of what is booked, conditional and rejected (hand-typed IDs and masses from <code>docs/revG/LEVER_TRACKER.md</code>, included verbatim):

::md base:docs/revG/LEVER_TRACKER.md | lever tracker (docs/revG/LEVER_TRACKER.md, 2026-12-22 08:30Z) | 9000

## 11B.8 Gates and test plan (Rev G.1 text; G.2 in 11B.11)

1. <b>Gate 1, afterburner bench test.</b> Run the P550 with the M6 liner on a static rig: reheat thrust gain against the 0.75 to 1.08 realisation band, liner temperature, light-off reliability, fuel flow and duration. The same rig answers the M5 question (burner efficiency ≥ 0.72 on a throttled inlet). Pass: realised gain at or above 0.92 of the cycle gain with repeatable light-off. Fail: the dash probability falls toward the dry value.
2. <b>Gate 2, engine rating test.</b> Over-rate the P550 by 6 % with the vendor controller: thrust, EGT, bearing temperature, acceleration, and a relight at altitude equivalent. Pass: thrust ×1.12 at EGT within limits.
3. Then the thrust rig and drag measurements of 24 and 24A (F.2-based, awaiting rerun), the 9 km range approval, and the flight-test ladder. Weigh parts on receipt: the mass basis improves only when rows are weighed.

## 11B.9 Risks (Rev G.1 text; G.2 in 11B.11)

- Reheat gain unvalidated; duration 13 s in the six-DOF at M1.05 against a 30 s budget; two reciprocal runs need two bursts but the tank {{g1.fuel.tank}} covers one dash.
- Fuel volume: 7.08 L needed against a 4.74 L annulus; closes only with a shell bump of about 3.7 mm (+7 N drag) or the +24 mm swell (GP1, not in params; hand-typed from REV_G1.md).
- Rating needs a vendor controller; P550 high-altitude envelope unstated; 9 km flight needs range approval; a 28 kPa dynamic-pressure cap as an operating limit (G.1 dash q is 24 to 27 kPa) must be honoured by the six-DOF schedule.
- Any external item above 20 N costs about 5 points of joint probability (GX1); drag credit is chain-only: no CFD of the P550 body.
- Not rerun: 3-D CFD, FEA, flutter on the new wing (the chain gives a minimum ratio of {{g1.flutter.min}}), SAS plant, CAD master, gear stations, pitch calibration, cost and schedule.
- Chain landing: approach {{g1.app.kt}} with a 110 kt alpha-limiter floor, about 125 kt as F.2.

## 11B.10 Rev G.2 provisional (HISTORY, superseded by 11B.0): the ABM-1 afterburner and what changed

PROVISIONAL. The afterburner thread (PR #92, <code>customengine/abm/</code>, reports <code>REPORT_ABM.md</code> and <code>REPORT_ABM_R2.md</code>) took the M5 module to build-ready detail and verified each key number by two methods. Three of its choices did not survive: the 2 % bleed film does not protect the liner (film effectiveness below 0.05 beyond 0.1 m, so the wall is protected by heat capacity only); 6 mm gutters at 362 to 392 m/s lip velocity probably do not hold a flame (9 % of the sampled wake-factor bracket); and efficiency is not the problem, stability, wall heat and mass are. The ABM-1 (127 mm liner, 0.40 m burner, 18 mm gutter, fuel only to r = 57 mm so a 15 % unfueled outer layer insulates the wall, 0.5 mm IN625 heat-sink liner, 15 s burn, no film, net 2.79 kg) was the answer; round 2 chose option O6 (26 mm gutter, staged fuel) to raise the held-flame probability from 0.69 to 0.94 for +0.12 kg. Details, theory and drawings are in 6.12. What Rev G.2 changes against G.1 (hand-typed from the provisional document):

| Change | Effect (hand-typed, REV_G2_PROVISIONAL.md) |
|---|---|
| ABM-1 127 mm + O6 module replaces M6 | module 3.025 kg including engine-ECU delta, O6 and insulation |
| Fuller tail and engine 0.07 m forward | +0.05 kg; tail-drag placeholder +10 N (about 2.5 %), about −8 dash points |
| Structure: hatches and down fins out, 24-ply up-fin patch, Ti frames, shell-as-structure | net −0.12 kg (shell-as-structure −0.07 is conditional) |
| Tank 5.0 kg | six-DOF fuel Monte-Carlo, 8 km, sized at P90 |
| 28 kPa dynamic-pressure cap | SAS sideslip and fin-load limiter required |

::fig pf:customengine/abm/figs/figD1_ga.png | ABM-1 general arrangement (127 mm liner, diffuser, gutter ring, spray bars, one-shot nozzle). Rev G.2 uses the O6 option (26 mm gutter, staged fuel). | Source: customengine/abm/figs/figD1_ga.png (PR #92, afterburner thread)

The G.2 mass probabilities, from <code>revG2/out/g2_mc.json</code> (Monte-Carlo of the G.2 bill, three growth bases):

| Basis | MTOW P50 | P(MTOW ≤ 25 kg) | Joint, mass × dash (none / mid / full) | Joint with flame, wall, efficiency |
|---|---:|---:|---:|---:|
| F, lumpy growth (recommended) | {{mass.mc_p50}} | {{mass.p_le25}} | {{g2.gjmd.none}} / {{g2.gjmd.mid}} / {{g2.gjmd.full}} | {{g2.gj.none}} / {{g2.gj.mid}} / {{g2.gj.full}} |
| D, smooth policy growth | {{g2.mbD.p50}} | {{g2.mbD.p_le25}} | n/a | {{g2.gjD.none}} / {{g2.gjD.mid}} / {{g2.gjD.full}} |
| A, flat 0.77 kg (retired) | {{g2.mbA.p50}} | {{g2.mbA.p_le25}} | n/a | {{g2.gjA.none}} / {{g2.gjA.mid}} / {{g2.gjA.full}} |

*TBL 11B.10 Rev G.2 (provisional) mass and joint probabilities. The P(dash) is {{g2.gd.none}} / {{g2.gd.mid}} / {{g2.gd.full}} for no / mid / full Reynolds-index loss at Mach 1.05, 8 km. The flame ({{g2.factor.flame}}), wall ({{g2.factor.wall}}) and efficiency ({{g2.factor.eff}}) factors are assumed priors from the afterburner thread, not rig results.*

The ranked movers on the G.2 joint (mid Reynolds loss, basis F) are in the figure below. The largest are conditional lever (a 0.6 mm liner-class saving with DA15 servos), the fuel outcome (a 5.5 kg tank costs 13 points, a 4.5 kg tank gains 12), and the burner blanket if the wall test needs it.

::gen revg.g2movers | Rev G.2 (provisional): change in the joint probability (basis F, mid Reynolds loss) for each lever or placeholder outcome, from revG2/out/g2_mc.json. Positive = helps. | revG2/out/g2_mc.json

## 11B.11 Rev G.2 gates, test plan and risks (provisional text; current risks in section 21)

1. <b>Gate A, ABM-1 burner test.</b> Stability map over equivalence ratio 0.4 to 0.94 with no blow-out above 0.79 (the flame-holding factor {{g2.factor.flame}} is a prior until this passes), burner efficiency at or above 0.72 (the efficiency factor {{g2.factor.eff}}), liner skin at or below 1300 K at 15 s (wall factor {{g2.factor.wall}}), pressure ratio at or above 0.87, wall-gas probe confirming the unfueled outer layer. Programme from the afterburner thread: about $43k P50 and 14 months P50, Gate A about month 9 on the stock engine controller (see 24 and 6.12).
2. <b>Gate B, engine rating test.</b> Over-rating the P550 by 6 % with an own controller on a sacrificial engine: vibration, EGT, wheel identification. Unchanged from G.1.
3. <b>Rig and drag.</b> Clean-CFD drag of G.0/G.2 (resize credit −8.5 % is chain-only), tail drag of the fuller tail, throttled-inlet Reynolds back-to-back. The 5.0 kg tank is tied to the six-DOF fuel Monte-Carlo.
4. Risks that are new in G.2: the engine moved 0.07 m forward and the fuller tail change CG and base drag (CAD and stability thread); the tail envelope still needs about +4 to 18 mm of aft skin radius in the afterburner thread's CAD finding (ABM-1b with a blanketed nozzle 4.4 mm, the 127 mm module 18.4 mm, hand-typed from REPORT_ABM_R2.md); 3 of 24 six-DOF fuel runs did not land and about half the landings exceeded 2.13 m/s sink in wind; the SAS limiter must hold the 28 kPa cap; a stuck-open one-shot nozzle gives about 0.44 to 0.73 of the closed thrust (round 2, closed form), so no go-around at full weight.

## 11B.12 Placeholders: inputs, not results (provisional list; rc5 list in 11B.0)

PROVISIONAL. The table is copied from <code>docs/revG/REV_G2_PROVISIONAL.md</code>. Each row is a <b>placeholder</b> (an assumption standing in for a measurement or an owner's result), not a result of this design; the numbers above that depend on them will move when the owner reports.

| Item | Placeholder (not a result) | Owner / what replaces it |
|---|---|---|
| Tail drag for the ABM-1 fuller tail or engine 0.07 m forward | +10 N (about 2.5 %), −8 dash points; +0.05 kg | CFD (base drag), CAD/stability (CG) |
| Clean G.0 drag, resize credit −8.5 % (chain only) | chain drag, sigma 6 % | CFD clean G.0 vs F.2 |
| Tank 5.0 kg | nominal six-DOF 4.8 kg + 0.2; now supported by the fuel Monte-Carlo at P90 (hand-typed: P90 {{g2.fuel.p90}}, P99 {{g2.fuel.p99}}) | six-DOF fuel Monte-Carlo (size at P90, state the policy) |
| Flame holds {{g2.factor.flame}}, wall {{g2.factor.wall}}, efficiency {{g2.factor.eff}} | afterburner thread priors (log-uniform wake factor, assumed spray size) | rig stability map, throttled-inlet bench |
| Module 3.025 kg | 2.79 + ECU 0.075 + O6 0.12 + insulation 0.04 | afterburner thread; blanket +0.25 only if the wall test needs it |
| Structure net −0.12 kg, shell-as-structure −0.07 conditional | structure thread 08:46Z | module shell design; sideslip CFD (24 → 16 plies = −0.04) |
| Swell trimmed from +30 mm | not applied in params | CAD (11.2 L usable against 6.9 L needed), CFD |
| Reynolds thrust loss 7.6 % at 8 km | assumed exponent n = 0.2 | rig / literature |
| Dash chain from the G.1 run | not rerun on G.2 params (revg_mc.py needs a G.2 rerun after the chain finishes) | integration thread |

*TBL 11B.12 Placeholders.* Facts that still read the Rev G.1 file (budget groups, closure, mc_sens) are listed on the status page; the groups table in 11B.2 therefore has no G.2 column.


::open Gate 1 (afterburner bench) and gate 2 (engine rating) are untested; reheat duration, P550 altitude envelope and 9 km approval are unresolved.
::open The reconciled basis F is a working basis until rows are weighed; basis D (rigid policy growth) gives {{mb.D.p_le25}} and basis E (half growth) {{mb.E.p_le25}}. State both bounds when quoting.
