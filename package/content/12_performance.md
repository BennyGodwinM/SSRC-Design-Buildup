---
id: performance
num: 12
title: Performance: thrust-to-drag at Mach 1.05, 8 to 9 km, and the dash probability
group: Flight
status: draft
basis: mixed
blurb: Excess thrust and T/D for the P550 with reheat and a 6 % rating, the altitude argument, the Rev G.1 dash Monte-Carlo (none, mid and full Reynolds loss), sensitivity, joint probability with the mass rule, boom-rule duty and approach speed.
links: [mass, gear, propulsion, revg]
reqs: [R3]
---
::key Dash drag, 8 km, Mach 1.05, booked / expected / band top | {{rc5.drag8}} / {{rc5.drag8exp}} / {{rc5.drag8top}}
::key P(dash), 6 % rating / R-lite, mid Reynolds, k 1.0 | {{rc5.dash.a.mid}} / {{rc5.dash.b.mid}}
::key Joint with mass and burner priors, policy / audited | {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}}
::key Chain drag, 8 km (rc2c recalibration, withdrawn) | {{g2c.D8}}
::status Rev G.2 rc7 (drag basis carried from rc5): with the CAD jet-on 3-D Euler drag the Mach 1.05 dash at 8 km has probability {{rc5.dash.a.mid}} at the booked drag (k 1.0) and {{rc5.dash.k11.a.mid}} at k 1.1; the joint with the mass rule and the burner priors is {{rc5.joint.k10.a.mid.pol}} (policy growth) and {{rc5.joint.k10.a.mid.aud}} (audited). The theory in 12.1 to 12.3 stands. The rc2c to rc4 dash figures (31 to 63 %) used a chain recalibrated to CFD that contained closed-base suction, and 12.5 to 12.10 are earlier G.1 and G.2-provisional analyses on the old chain, kept as labelled history.

## 12.0 Rev G.2 rc7: the drag story and the dash probability

<b>What was found.</b> The first 3-D Euler runs of the clean airframe at Mach 1.05, 9 km gave {{g2c.drag_g0}} for Rev G.0 and {{g2c.drag_f2}} for Rev F.2, against {{g2c.drag_oldchain}} in the fast chain (whose body wave drag came from a stale Rev D table, 103 N against 215 N in CFD). The chain was recalibrated with a x{{g2c.drag_scale}} factor (rc2), which raised the chain drag to {{g2c.D9}} at 9 km and {{g2c.D8}} at 8 km and cut the dash probability for every revision.

<b>What the review found next.</b> A second CFD thread traced 163.7 N of the 383.6 N pressure drag on a CAD G.2 case to the flat end cap of the plume stand-in solid, an artefact, and part of the G.0 and F.2 totals was closed-base suction too (G.0 restated 279 N, F.2 303 N). The calibration was therefore withdrawn. Rev G.2 rc5 took the drag from the CAD jet-on CFD instead, and rc7 keeps that basis.

<b>rc5 drag buildup (8 km, Mach 1.05), carried into rc7 with +10 N for the ABM-1 tail growth that the CFD skin lacks; a jet-on rerun on the CAD skin (with gear D3) is pending.</b> Airframe pressure drag from CFD with the jet exhaust modelled: 213 N booked, 200 N expected (band ±30 to 50 N for nose and inlet); chain friction 166 N; externals 30 N (spine 15, main-gear fairing 15, chute 0.5). Total {{rc5.drag8}} booked (k 1.00), {{rc5.drag8exp}} expected (k 0.96), {{rc5.drag8top}} at the top of the band (k 1.12). The dry acceleration case (227 + 166 + 30 = 424 N) is k 1.03 (source: docs/revG/REV_G2_RC5.md).

<b>Method of the dash probability (unchanged).</b> P(dash) is the fraction of Monte-Carlo draws in which thrust over drag clears the break-even drag factor from the six-DOF (at least 5 s above Mach 1.02 within the 20 s burn): k<sub>BE</sub> = {{rc4.kBE}} for the 6 % rating and 1.40 (assumed) for R-lite. Thrust draws combine the engine deck, cycle ratio, reheat realisation (triangular 0.75, 0.92, 1.08), the rating law, a Reynolds-index loss and the R-lite adds; drag is scaled by N(1, 0.06). The joint multiplies by P(MTOW ≤ 25 kg) and by flame 0.85, wall 0.99 and efficiency 0.92 (rig priors).

| Case (8 km, mid Reynolds; joint on the rc7 mass, ex-fuel) | Dash | Joint policy / audited |
|---|---|---|
| 6 % rating, k 1.00 (booked) | {{rc5.dash.k10.a.mid}} | {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}} |
| 6 % rating, k 1.10 | {{rc5.dash.k11.a.mid}} | {{rc5.joint.k11.a.mid.pol}} / {{rc5.joint.k11.a.mid.aud}} |
| 6 % rating, k 1.24 (old chain clean, bound) | {{rc5.dash.k124.a.mid}} | {{rc5.joint.k124.a.mid.pol}} / {{rc5.joint.k124.a.mid.aud}} |
| R-lite, k 1.00 | {{rc5.dash.k10.b.mid}} | {{rc5.joint.k10.b.mid.pol}} / {{rc5.joint.k10.b.mid.aud}} |
| R-lite, k 1.24 | {{rc5.dash.k124.b.mid}} | {{rc5.joint.k124.b.mid.pol}} / {{rc5.joint.k124.b.mid.aud}} |

<b>History, superseded.</b> rc2c, static T/D on the recalibrated chain, 8 km mid Reynolds: 6 % rating {{g2c.dash.a.h8.mid}}, R-lite {{g2c.dash.b.h8.mid}}; rc4 six-DOF criterion on the same chain: {{rc4.dash.a.mid}} and {{rc4.dash.b.mid}}.

<b>Still open.</b> Nose and inlet band, flow-through inlet case, Mach sweep for dry acceleration through Mach 1.0, fitted-skin CFD, fairing 15 N, 9 km (not run on rc5), R-lite break-even. Drag-reduction experiments (thread "Cut transonic drag with CFD experiments", /mnt/project-files/cfd_dragcut/): one baseline run exists (Euler pressure drag 384 N on the CAD G.2 geometry including the artefact cap); variants are pending (section 5).

## 12.1 Governing relation

For steady level flight at constant Mach the aircraft can hold the dash only if the net thrust available T exceeds the total drag D. The acceleration along the flight path follows from

$$ \frac{dV}{dt} = \frac{g}{W}\left(T - D\right) $$

so T/D above one is a direct measure of how fast the vehicle accelerates through the transonic drag rise, and the margin above one is what remains to climb, turn, or tolerate engine and drag uncertainty. Two properties of the rules shape the use of that relation (rule text from the Boom prize page, quoted by the customengine report and listed in the references [@BoomRules]): the true Mach must be at least 1.0 for five continuous seconds, and the acceleration from Mach 0.8 through 1.0 must be level or climbing with altitude falling no more than 10 m below the phase peak. The second condition removes the dive: 10 m of height is worth about 98 J/kg against about 26.2 kJ/kg of kinetic energy between Mach 0.8 and 1.1 at 9 km, under 0.4 % (hand-typed from REPORT_P550_PRELIM.md section 1), so the energy has to come from thrust. The Rev G design point is Mach 1.05, chosen so that the 2σ measurement margin above 1.0 is cleared by every method (6.8); Mach 1.02 is the accept line and Mach 1.10 the stretch point.

## 12.2 Altitude scaling of T/D

At fixed Mach the dynamic pressure is q = ½ γ p M², so the drag D = q S C<sub>D</sub> is proportional to static pressure p at fixed C<sub>D</sub>. Net turbine thrust follows density to a power n below one, T ∝ (ρ/ρ₀)<sup>n</sup>, with n of 0.7 to 0.8 [@Mattingly; @WalshFletcher]; reheat leaves the lapse in the same family because the burner entry state follows the engine. Hence

$$ \frac{T}{D} \propto \frac{(\rho/\rho_0)^{n}}{p/p_0}. $$

In the troposphere p ∝ θ<sup>5.256</sup> and ρ ∝ θ<sup>4.256</sup> (θ the temperature ratio, [@USStdAtm1976]), so T/D ∝ θ<sup>4.256 n − 5.256</sup>, which for n = 0.75 is θ<sup>−2.06</sup>: the ratio rises as the air cools, i.e. with height, as long as the engine still breathes normally. Two effects stop it. The compressor loses Reynolds index (6.3), which reduces thrust by 4 to 17 % between 8 and 10 km for the P550, and the reheat gain at the burner entry state drifts. With the physical Reynolds loss, T/D is nearly flat from 7 to 10 km (the invention close-out gives about 1.18 to 1.20 at exponent 0.2 with the cycle thrust), which is why the Rev G.1 dash probability at 10 km is no better than at 8 km.

::gen p550.alt_lapse | Thrust (deck columns) and static pressure at Mach 1.05 relative to sea level against altitude: the gap between the pressure line and the thrust lines is the T/D gain. | ceng:customengine/decks/p550_thrust_fuel.csv (PR #92), ISA

## 12.3 Drag buildup

Drag is the sum of zero-lift drag and lift-dependent drag. At supersonic Mach number the zero-lift drag splits into skin friction, wave drag from volume and lift, base drag and installation items (gear bay, avionics pod, fairing):

$$ C_D = C_{D,f} + C_{D,w} + C_{D,base} + C_{D,inst} + C_{D,i}, \qquad C_{D,i} = \frac{C_L^2}{\pi e A\!R} $$

Wave drag of the slender body follows the supersonic area rule: for a body of revolution of length l with cross-section area distribution S(x), slender-body theory gives

$$ D_w = -\frac{\rho V^2}{4\pi}\int_0^l\!\!\int_0^l S''(x)\,S''(\xi)\,\ln|x-\xi|\,dx\,d\xi $$

[@Sears; @Haack]. The practical consequence is that the area distribution must be smooth. In the project history a truncated Fourier model of this integral under-predicted boat-tail drag by a factor of four; CFD tables, not the closed form, are the authority. For lift-dependent drag at low aspect ratio the Jones slender-wing result bounds the lift-curve slope C<sub>Lα</sub> ≈ (π/2) A\!R [@Jones].

**Where the Rev G.1 drag comes from.** It is the Rev G.1 chain (the Rev E aerodynamics code with the P550 casing and the 0.20 m² wing), with a CFD increment for tip fins and the chain's own aero deltas ({{j:base:analysis/revG1_perf.json#cfd.dN|N|0}} of CFD drag change in the chain file). The smaller P550 casing is worth about 6.4 % in drag at 9 km and Mach 1.1 and the 0.20 m² wing another 2.2 % (invention thread, REPORT_P550_VEHICLE.md section 0, hand-typed), but this credit is chain-only: no CFD of the P550 body, the Rev G wing or the reheat nozzle plume exists (CFD on Rev G is still running). The drag is therefore a model with a sampled 6 % sigma in the Rev G Monte-Carlo (the earlier Rev F set used 12 %).

## 12.4 Inputs and method

- **Thrust.** The customengine P550 deck (0.5 × the calibrated P1000 deck, installation 0.935, reheat 2000 K ratio from the PR #82 reheat model, rating thrust × (1+n)<sup>3.0</sup>) as used by the dash Monte-Carlo, with the chain value of 1.12 for the 6 % rating (6.6). The Rev G.1 deterministic point at Mach 1.05 and 8 km is {{j:base:engine_survey/out/revG_mc.json#dash.1.05_8000.T_det|N|0}} thrust against {{j:base:engine_survey/out/revG_mc.json#dash.1.05_8000.D_det|N|0}} drag.
- **Drag.** Rev G.1 chain, 6 % sigma, plus the optional bookable reductions (down tip fins −2.1 % drag, REPORT_P550_CLOSEOUT.md).
- **Mass.** The dash mass {{mass.dash}} (G.1 bill minus the fuel burned to the dash, {{mass.total}} at take-off).
- **Monte-Carlo.** <code>engine_survey/revg_mc.py</code>, 400 engine draws; reheat gain realised triangular (0.75, 0.92, 1.08) of the cycle gain; a compressor Reynolds-index loss uniform between 0 and 1 times 7, 12 and 14 % at 8, 9 and 10 km, all × 1.3 (hand-typed from REV_G0.md); the mass is drawn on basis F (6.9 and section 11B.5).

::gen p550.lapse | Installed thrust against Mach at 8 and 9 km: the deck columns and the Rev G.1 deterministic drag at the three Mach numbers (left to right: M1.02, 1.05, 1.10). | ceng:customengine/decks/p550_thrust_fuel.csv; engine_survey/out/revG_mc.json

## 12.5 Results with uncertainty

::gen p550.td_mach | Left: deterministic T/D (solid), sampled median (dashed) and P10 (dotted) against Mach at 8, 9 and 10 km. Right: P(T/D ≥ 1) against Mach. Rev G.1 bill, Reynolds loss sampled. | engine_survey/out/revG_mc.json

| Dash Mach | 8 km | 9 km | 10 km |
|---|---:|---:|---:|
| M1.02 P(T/D ≥ 1) | {{g.pdash.1p02.h8}} | {{g.pdash.1p02.h9}} | {{g.pdash.1p02.h10}} |
| M1.05 P(T/D ≥ 1) | {{g.pdash.1p05.h8}} | {{g.pdash.1p05.h9}} | {{g.pdash.1p05.h10}} |
| M1.10 P(T/D ≥ 1) | {{g.pdash.1p1.h8}} | {{g.pdash.1p1.h9}} | {{g.pdash.1p1.h10}} |
| M1.05 median T/D | {{g.td50.1p05.h8}} | {{g.td50.1p05.h9}} | {{g.td50.1p05.h10}} |
| M1.05 P10 of T/D | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_8000.td_p10|x|2}} | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_9000.td_p10|x|2}} | {{j:base:engine_survey/out/revG_mc.json#dash.1.05_10000.td_p10|x|2}} |
| M1.05 joint, with this file's basis A mass (retired) | {{g.joint.1p05.h8}} | {{g.joint.1p05.h9}} | {{g.joint.1p05.h10}} |
| M1.05 joint, booked (basis F mass) | {{g.jointbooked.1p05.h8}} | {{g.jointbooked.1p05.h9}} | {{g.jointbooked.1p05.h10}} |

The probability does not rise with altitude between 8 and 9 km: the drag benefit is offset by the Reynolds loss and by the reheat gain, so 8 km is the preferred altitude because it also burns less fuel (section 15). Mach 1.05 against Mach 1.02 costs {{g.pdash.1p02.h8}} to {{g.pdash.1p05.h8}} at 8 km, which is the price of the measurement margin.

**Reynolds weight and the variants.** The booked bill with the Reynolds loss at no, mid and full weight, and with each booked or conditional change, gives the Mach 1.05, 8 km probabilities below (mass-basis file revG2/out/mass_basis.json, basis F, Reynolds none / mid / full):

| Case | Mass shift, kg | P(dash) none / mid / full | Joint with P(MTOW ≤ 25 kg) none / mid / full |
|---|---:|---|---|
| G.1 bill | {{gj.bill.shift}} | {{gd.bill.none}} / {{gd.bill.mid}} / {{gd.bill.full}} | {{gj.bill.none}} / {{gj.bill.mid}} / {{gj.bill.full}} |
| + structure firm, down fins out | {{gj.fins.shift}} | {{gd.fins.none}} / {{gd.fins.mid}} / {{gd.fins.full}} | {{gj.fins.none}} / {{gj.fins.mid}} / {{gj.fins.full}} |
| + M5 short reheat module (unproven) | {{gj.m5.shift}} | {{gd.m5.none}} / {{gd.m5.mid}} / {{gd.m5.full}} | {{gj.m5.none}} / {{gj.m5.mid}} / {{gj.m5.full}} |
| + tank 5.0 kg | {{gj.tank50.shift}} | {{gd.tank50.none}} / {{gd.tank50.mid}} / {{gd.tank50.full}} | {{gj.tank50.none}} / {{gj.tank50.mid}} / {{gj.tank50.full}} |
| + tank 4.5 kg | {{gj.tank45.shift}} | {{gd.tank45.none}} / {{gd.tank45.mid}} / {{gd.tank45.full}} | {{gj.tank45.none}} / {{gj.tank45.mid}} / {{gj.tank45.full}} |

::gen p550.variants | The same variants from the dash file (basis A mass in its joint panel): P(dash) and joint at Mach 1.05, 8 km for none, mid and full Reynolds weight. | engine_survey/out/revG_mc.json (variants)

The dash probability itself changes only where the thrust or drag changes (the fins-out case: drag −2.1 %); the mass-only variants move the joint, not the dash. The joint multiplies P(dash) by P(MTOW ≤ 25 kg) as independent draws (the fuel-burn correlation with thrust is small, REPORT_P550_CLOSEOUT.md section 3).

## 12.6 Sensitivity

The ranking of what moves the dash probability comes from two sets. The customengine preliminary design (Monte-Carlo at Mach 1.1, so levels differ, order is what carries over) gives, relative to the nominal {{j:ceng:customengine/out/p550.json#sens.nominal.9000|pct|0}} at 9 km:

::gen p550.sens | One-at-a-time change of P(dash) at 8 and 9 km (preliminary design, Mach 1.1) for film-bleed thrust loss, reheat gain scale, partial rating, drag and Reynolds loss. | ceng:customengine/out/p550.json (sens)

| Driver (customengine, 9 km, M1.1) | P(dash) |
|---|---:|
| nominal | {{j:ceng:customengine/out/p550.json#sens.nominal.9000|pct|0}} |
| film bleed costs 3 % of thrust | {{j:ceng:customengine/out/p550.json#sens.film bleed -3 % thrust.9000|pct|0}} |
| reheat gain × 0.85 | {{j:ceng:customengine/out/p550.json#sens.reheat gain x0.85.9000|pct|0}} |
| reheat gain × 0.70 | {{j:ceng:customengine/out/p550.json#sens.reheat gain x0.7.9000|pct|0}} |
| rating only half realised | {{j:ceng:customengine/out/p550.json#sens.rating only 50 % realised.9000|pct|0}} |
| drag + 10 % | {{j:ceng:customengine/out/p550.json#sens.drag +10 %.9000|pct|0}} |
| Reynolds loss none / full | {{j:ceng:customengine/out/p550.json#sens.Reynolds loss none.9000|pct|0}} / {{j:ceng:customengine/out/p550.json#sens.Reynolds loss full.9000|pct|0}} |

Drag and the reheat gain move the probability most, the realised rating next, and the Reynolds weight changes the Rev G.1 answer by about {{gd.bill.none}} against {{gd.bill.full}} at 8 km. The chain's one-at-a-time sensitivity at its 4 km, Mach 1.1 row (analysis/revG1_mc_sens.json, a low-altitude row of the chain, not the dash design point) agrees on the order: drag ±12 % (the CFD sigma of the earlier chain) swings T/D by {{j:base:analysis/revG1_mc_sens.json#sens_td.0.swing|x|2}}, the thrust model sigma by {{j:base:analysis/revG1_mc_sens.json#sens_td.1.swing|x|2}}, the EGT cap of 695 °C by {{j:base:analysis/revG1_mc_sens.json#sens_td.2.swing|x|2}}.

::gen p550.g1_sens | Left: T/D drivers at the Rev G.1 chain's 4 km, Mach 1.1 row. Right: MTOW swing for ±10 % on each bill row (the fuel and engine rows dominate). | analysis/revG1_mc_sens.json

**Reheat-gain, rating and Reynolds thresholds.** The customengine de-risk map (6.9) converts the two bench measurements into the joint probability; it shows that at gain scale 0.9 with a full 6 % rating the joint falls from the model value of {{j:ceng:customengine/out/p550d.json#joint_M105_9km.1.0.0.06|pct|0}} to {{j:ceng:customengine/out/p550d.json#joint_M105_9km.0.9.0.06|pct|0}}, and that with no rating even a gain scale of 1.2 gives only {{j:ceng:customengine/out/p550d.json#joint_M105_9km.1.2.0.0|pct|0}}.

## 12.7 Comparison: Rev F.2 dry P1000 and the chain's low-altitude rows

The Rev F.2 baseline closed the Mach 1.1 dash on a dry P1000-PRO with a thin margin, at 3 to 6 km, with a P(T/D ≥ 1) of {{f2.pr.h4.m1p1}} at Mach 1.1 and 4 km (model-nominal thrust with CFD drag scatter) against {{j:prop:propulsion/weight/out/weight.json#mc.4000_1.1.P_TD_ge_1|pct|0}} for the wide pre-rig thrust prior, and the six-DOF boom-pass Monte-Carlo gave 64, 75 and 100 % at 3, 4, 5 km. The chain files of Rev G.1 still carry rows at those altitudes, evaluated from the E.6 pitch calibration; REV_G0.md calls them "dry-ish" and not the dash design point. They are shown for comparison only.

| Altitude, Mach | Rev G.1 chain T/D (CFD drag) | Rev F.2 T/D |
|---|---:|---:|
| 3 km, M1.1 | {{td.h3.m1p1}} | {{f2.td.h3.m1p1}} |
| 4 km, M1.1 | {{td.h4.m1p1}} | {{f2.td.h4.m1p1}} |
| 5 km, M1.1 | {{td.h5.m1p1}} | {{f2.td.h5.m1p1}} |
| 6 km, M1.1 | {{td.h6.m1p1}} | {{f2.td.h6.m1p1}} |

::gen perf.td | [Rev F.2 reference, P1000] T/D from the F.2 drag (CFD where available, solid) and the analytic model (dashed) against altitude. | analysis/revF2_perf.json
::gen perf.thrust_drag | [Rev F.2 reference, P1000] Thrust (solid) and CFD drag (dashed) in lbf against Mach at four altitudes. | analysis/revF2_perf.json

## 12.8 Approach speed

Approach speed follows from the stall speed V<sub>s</sub> at the trimmed maximum lift coefficient:

$$ V_s = \sqrt{\frac{2W}{\rho S C_{L,max}}}, \qquad V_{app} = 1.3\,V_s $$

[@Raymer]. With the 0.20 m² wing and a trimmed C<sub>L,max</sub> of {{land.clmax}} (landing CG at 15 % fuel, canard-limited) the stall speed is {{land.vs}} and the approach {{land.vapp}} in the Rev G.1 chain. REV_G0.md adds that the 110 kt alpha-limiter floor puts the practical approach at about 125 kt, the same as Rev F.2 ({{f2.land.vapp}} in its chain), because the wing loading at landing stays near 90 kg/m² (landing mass of about 18 kg on 0.20 m² against 91 kg/m² for F.2). The chain's sensitivity: wing area ±10 % moves the approach by {{j:base:analysis/revG1_mc_sens.json#sens_approach.0.swing|x|1}} kt, C<sub>L,max</sub> ±0.05 by {{j:base:analysis/revG1_mc_sens.json#sens_approach.1.swing|x|1}} kt and the landing mass ±1 kg by {{j:base:analysis/revG1_mc_sens.json#sens_approach.2.swing|x|1}} kt.

## 12.10 Rev G.2 provisional (HISTORY, superseded by 12.0): T/D and dash probability

PROVISIONAL. The chain file <code>analysis/revG2_perf.json</code> (run <code>SSRC_REV=G2</code>, dash mass {{g2.mass.dash}}) re-evaluates thrust and drag at 3 to 6 km for the G.2 vehicle with CFD-based drag (the CFD delta for the up-fin-only configuration, tip-fin pairs −30 N). It does <i>not</i> contain 8 km rows; the 8 km dash probability comes from <code>revG2/out/g2_mc.json</code> (a rerun of the dash model on the G.2 bill with a +10 N tail-drag placeholder). The G.2 numbers are therefore: dash at Mach 1.05, 8 km, P(T/D ≥ 1) = {{g2.gd.none}} / {{g2.gd.mid}} / {{g2.gd.full}} for none / mid / full Reynolds-index loss, joint with the mass rule {{g2.gjmd.none}} / {{g2.gjmd.mid}} / {{g2.gjmd.full}} and with the assumed flame, wall and efficiency factors {{g2.gj.none}} / {{g2.gj.mid}} / {{g2.gj.full}}. Against G.1 ({{g1.gd.bill.none}} / {{g1.gd.bill.mid}} / {{g1.gd.bill.full}}) the dash drops about one point at mid: the lighter bill and the removed down fins help, the fuller tail and forward engine cost about 8 points through the +10 N placeholder.

| Altitude, Mach | Rev G.1 T/D (CFD drag) | Rev G.2 T/D (CFD drag) | Rev G.2 thrust | Rev G.2 CFD drag | Rev G.2 P(T/D ≥ 1) |
|---|---:|---:|---:|---:|---:|
| 3 km, M1.02 | {{g1.td.h3.m1p02}} | {{g2.td.h3.m1p02}} | {{g2.T.h3.m1p02}} | {{g2.D.h3.m1p02}} | {{g2.pr.h3.m1p02}} |
| 3 km, M1.1 | {{g1.td.h3.m1p1}} | {{g2.td.h3.m1p1}} | {{g2.T.h3.m1p1}} | {{g2.D.h3.m1p1}} | {{g2.pr.h3.m1p1}} |
| 4 km, M1.1 | {{g1.td.h4.m1p1}} | {{g2.td.h4.m1p1}} | {{g2.T.h4.m1p1}} | {{g2.D.h4.m1p1}} | {{g2.pr.h4.m1p1}} |
| 5 km, M1.1 | {{g1.td.h5.m1p1}} | {{g2.td.h5.m1p1}} | {{g2.T.h5.m1p1}} | {{g2.D.h5.m1p1}} | {{g2.pr.h5.m1p1}} |
| 6 km, M1.1 | {{g1.td.h6.m1p1}} | {{g2.td.h6.m1p1}} | {{g2.T.h6.m1p1}} | {{g2.D.h6.m1p1}} | {{g2.pr.h6.m1p1}} |

*TBL 12.10 Chain rows at 3 to 6 km for G.1 and G.2. These are the "dry-ish" low-altitude rows of the chain (E.6 pitch calibration), not the dash design point, which is Mach 1.05 at 8 km.*

::gen revg.g2td | Chain T/D (left, CFD-based drag) and P(T/D ≥ 1) (right) at 3 to 6 km for three Mach numbers: Rev G.1 (dashed) against Rev G.2 provisional (solid). | analysis/revG1_perf.json; analysis/revG2_perf.json

Theory note: the dash condition is <i>T/D ≥ 1</i> at the dash Mach number, with the drag evaluated at the dash mass (bill minus the burnt fuel, {{g2.mass.dash}} here) and the dynamic pressure capped at {{g2.qcap}} (hand-typed operating limit): at Mach 1.05 and 8 km, <i>q = ½γpM²</i> is about 24 to 27 kPa, so the cap leaves little room, and the SAS limiter must hold it in gusts. What is still open for G.2: clean-CFD drag of the G.2 body, the tail-drag placeholder, the Reynolds exponent, and the dash Monte-Carlo rerun on the G.2 parameters.

## 12.9 Open items and source conflicts

::open Awaiting hardware and CFD. Every dash number is a model. No bench test of the reheat gain, the rating or the Reynolds loss has run; the drag has no CFD of the P550 body, the Rev G wing or the nozzle plume (CFD on Rev G is still running), and the thrust deck is a 0.5 scaling of the P1000 deck. When CFD returns, replace the chain drag in revg_mc.py and rerun.
::open Conflict, P(dash): the customengine reports give 96 to 99 % (mid, 6 %, 2000 K), the invention close-out 77 % (8 km, G.0 Reynolds weight), the Rev G.0 freeze 77 / 76 / 82 % at 8 / 9 / 10 km (M1.05) and the Rev G.1 file {{g.pdash.1p05.h8}} / {{g.pdash.1p05.h9}} / {{g.pdash.1p05.h10}}. They differ by the Reynolds weight, the drag and mass models and the realised reheat gain, not by an error in one of them; the package quotes the Rev G.1 file with all three weights.
::open Stale block: analysis/revG1_mc_sens.json still holds the Rev F.2 P1000 dry-versus-reheat block (dry median {{g.dry_p50}}, 37 % dry against 98 % with reheat); it is not the Rev G dash probability. The Rev G number is engine_survey/out/revG_mc.json.
::open The chain's low-altitude rows (3 to 6 km) in analysis/revG1_perf.json come from the E.6 pitch calibration and are not the dash design point; the stability and trim at the dash (static margin about +70 % at the dash in REV_G1.md) are in section 8 and are also not yet rerun on the Rev G geometry.
::open Duty: the dash needs reheat for about 13 to 15 s in the six-DOF (section 16) against a 18 to 30 s hardware budget; two reciprocal passes need two bursts and the booked tank covers one (section 15).
::open Landing approach: {{land.vapp}} in the chain against about 125 kt with the alpha-limiter floor; the six-DOF landing is not yet stabilised on the Rev G vehicle (section 16).
