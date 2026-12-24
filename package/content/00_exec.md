---
id: exec
num: 0
title: Executive status
group: Overview
status: draft
blurb: One page for the chief engineer: what analysis supports, what is unproven and which test proves it, the ranked risks, and the revision of every number. Rev G.2 rc8 with the CAD jet-on CFD drag basis.
links: [overview, revg, risks, performance]
reqs: [R1, R3]
---
::key Baseline | Rev G.2 rc8 (F.2 is the reference)
::key MTOW bill, incl. C01 (ex-C01) | {{rc5.bill_c01}} ({{mass.total}})
::key MTOW P50 / P(≤ 25 kg), policy growth | {{mass.mc_p50}} / {{mass.p_le25}}
::key MTOW P50 / P(≤ 25 kg), audited growth | {{g2c.aud.p50}} / {{g2c.aud.p_le25}}
::key Dash drag 8 km, Mach 1.05, booked | {{rc5.drag8}} (+10 N tail carried) plus {{rc8.gear_drag_book}} for the d3h6 gear fairing (CFD {{rc8.gear_drag_cfd}})
::key P(dash), 6 % rating, mid Reynolds | {{rc5.dash.a.mid}} (k 1.1: {{rc5.dash.k11.a.mid}})
::key Joint ex-fuel, policy / audited | {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}}
::key Per attempt incl. fuel adequacy 0.90, policy / audited | {{rc7.attempt.pol}} / {{rc7.attempt.aud}}
::status Rev G.2 rc8 is a candidate, not a closed design. With every requirement kept (retractable wing-root gear, chute, FPV, COTS first, buildable in an amateur workshop) the bill is {{rc5.bill_c01}} including the contingency, with a {{mass.p_le25}} chance of meeting 25 kg on the project growth policy and {{g2c.aud.p_le25}} on the audited growth basis. Dash drag at Mach 1.05, 8 km is {{rc5.drag8}} booked from CAD jet-on 3-D Euler CFD (plus 10 N carried for the ABM-1 tail growth the CFD skin lacks); the dash criterion is met in {{rc5.dash.a.mid}} of draws at k 1.0 ({{rc5.dash.k11.a.mid}} at k 1.1). The joint with the mass rule and the burner rig priors (flame 0.85, wall 0.99, efficiency 0.92) is {{rc5.joint.k10.a.mid.pol}} policy / {{rc5.joint.k10.a.mid.aud}} audited, and {{rc7.attempt.pol}} / {{rc7.attempt.aud}} per attempt once fuel adequacy (prior 0.90) is included. The mass recovery since rc5 is mostly bookkeeping verified against datasheets and CAD (engine 5.0 kg, aft skin gauge), and one item can reverse it: if the P550 engine group is the GL variant (+0.305 kg) P(≤ 25 kg) falls by about 10 points. Two engine test gates (afterburner bench, 6 % rating) stand between the design and a flying aircraft; the landing CG sits 0.03 to 0.05 m aft of the neutral point, so the SAS is flight-critical. Revisions: rc7 for mass, CG, fuel and per-attempt odds; drag and dash on the rc5 CFD basis; subsystem detail rc6 to rc7; CAD is a G.2 part set (170 parts, 141 sheets) still being revised; cost priced on rc7 ($299k P50). Rev G.2 rc8 (final, 2026-12-23) differs from rc7 by the main-gear stowage: a wing-root teardrop fairing (d3h6) measured at +{{rc8.gear_drag_cfd}} on the true skin and booked at +{{rc8.gear_drag_book}}; the odds are the same as rc7 to rounding, but the fairing also loses lift (section 11C), the low-speed flare is recovered in simulation by a 5° elevon reflex (flight code R5, not yet built), and a dead-core dash failure has no landing pattern yet.

## 0.1 What is supported by analysis

| Claim | Evidence | Revision |
|---|---|---|
| Bill {{rc5.bill_c01}} incl. C01; P50 {{mass.mc_p50}} (policy) / {{g2c.aud.p50}} (audited) | bottom-up bill with verified recovery G23, Monte-Carlo with lumpy growth (section 11B.0) | rc7 |
| Dash drag {{rc5.drag8}} booked; dash criterion met with 9.5 to 10 s above Mach 1.02 at k 1.0 to 1.1 | CAD jet-on 3-D Euler CFD plus chain friction plus externals; six-DOF | rc5 drag, rc6 six-DOF |
| One P550 plus R-lite module {{g2c.module}} fits the body | afterburner thread analysis, CAD fit (sections 6, 17) | rc2c to rc7 |
| Wing-root gear under the d3h6 teardrop fairing: +{{rc8.gear_drag_cfd}} CFD on the true skin, booked +{{rc8.gear_drag_book}}; dash 24 of 24 with the fairing lift loss in the sim (trim drag {{rc8.trim_drag}}); gear plus chute {{g2c.gear_chute}} (rc7 booking, rebooked +0.025 kg in rc8) | CFD ranking, CAD part set, six-DOF rc8 (sections 11C, 13, 16) | rc8 |
| Fuel load {{g2c.tank}} (light-air burn P90 4.31 kg + 0.45 kg reserve + 3 % unusable) | six-DOF Monte-Carlo, 60 runs, 59 hold Mach 1.02 for 5 s (sections 15, 16) | rc7 |
| Structure carries the 28 kPa cap; wheel-well doubler 12 plies plus rim, MS +0.18 | structure thread, well FE (section 9) | rc6 / rc7 |
| Canard 0.068 m² gives 2.7 times the authority of 0.045 m²; neutral point 1.544 m (core), 1.556 m (gear D3) | low-speed CFD, PR #95 (section 5, 7) | G.2 low-speed |

## 0.2 What is unproven, and which test proves it

| Unproven | Why it matters | Proving test | Section |
|---|---|---|---|
| Burner efficiency, flame holding and liner wall (priors 0.92, 0.85, 0.99) | the reheat gain and about 23 points of the joint | Gate A: afterburner bench with throttled inlet | 6, 20 |
| 6 % engine rating (8 % for the dash seconds) and P550 high-altitude envelope | thrust margin at 8 km | Gate B: rating test on a sacrificial P550 with own controller | 6, 20 |
| Engine group mass 5.00 kg (datasheet 4.9 kg; GL variant +0.305 kg) | about 10 points of P(≤ 25 kg) | weigh on receipt | 11, 23A |
| Aft metal skin re-gauge (Ti 0.30 mm / IN625 0.25 mm, 0.484 kg vs 1.024 kg drawn) | +0.54 kg if CAD keeps 0.40 mm | CAD re-gauge, shell test | 9, 17 |
| Fairing lift loss at landing speed: CL {{rc8.dCL_ls}}, Cm +{{rc8.dCm_ls}} at alpha 6° (126 kt, final CFD, PR #144); landing inside limits 28/48 as is, 35/48 with no fairing, **41/48 with a 5° trailing-edge-down elevon reflex** (sink P90 3.80 / 1.40 / 1.08 m/s, PR #145) | reflex flight code and HIL, servo and hinge load at 8°, wheel-down shape, moderate turbulence (still no-fly: 12/24) | 11C, 16 |
| Dead-core failure at the dash: 0 of 8 land with the current guidance (flameout abort-to-idle 8 of 8 land) | purpose-built dead-stick pattern in flight code, six-DOF validation list (PR #134) | 8, 11C, 16 |
| Gear structure: 830 N lateral proof at the axle, joint stiffness above 40 N/mm, 1.0 kN lug pull, pedestal 50 x 50 x 8, 3-coupon well test | structure proof tests (T19 family, section 9) | 9, 11C |
| GL engine variant (+0.305 kg) and MR1 duct skim leak (+0.11 kg) are not in the bill; the CAD bill (23.209 kg) still carries rc6-era inputs | weigh the engine; leak coupon; CAD bill reconciliation | 11, 11C, 17 |
| Drag: nose and inlet band ±30 to 50 N, +10 N tail growth, gear D3 fairings | fuel and the k above 1.1 downside | jet-on CFD on the CAD skin, drag-cut variants, flight | 5, 12 |
| Landing CG about 0.03 to 0.05 m aft of the neutral point; SAS bandwidth | safety | bench BT-03, six-DOF with SAS, taxi and flight ladder | 7, 8, 24A |
| Wheel-well doubler and gear stowage | structure and gear | 3-coupon test, drop rig | 9, 13 |
| Failed-chute strip about 2,900 ft at the 140 kt concept (derivation open); go-around at 25 m | test-site requirement | six-DOF, drop rig, flight ladder | 13, 24A |
| R-lite nozzle Cv credit (+8 N); R-lite break-even k 1.40 assumed | part of the R-lite gain | cold-flow nozzle Cv test | 20 |
| Flutter and SAS margins on the G.2 geometry; fin planform (235 mm vs 292 mm) | no G.2 rerun | DLM and GVT, SAS rerun on the G.2 plant | 8, 10 |
| Airspace route for supersonic flight at altitude | no route is assumed | not a test; a regulatory path | 21 |

## 0.3 Ranked risks (likelihood × impact, rc7 scoring)

| Rank | ID | Risk | Score |
|---|---|---|---|
| 1 | R13 | No airspace route for supersonic flight | 20 |
| 2 | R20 | Gate B rating (6 %, 8 %) not cleared | 16 |
| 3 | R16 | Airframe or engine loss in test | 16 |
| 4 | R01 | MTOW above the 25.0 kg rule | 15 |
| 5 | R25 | Landing CG aft of neutral point; SAS flight-critical | 15 |
| 6 | R19 | Gate A failure, including light-off at Mach 0.9 | 15 |
| 7 | R08 | Failure departure | 15 |
| 8 | R04 | Drag above the rc8 booking (rerun on CAD skin with tail growth) | 12 |
| 9 | R06 | Landing energy and strip length | 12 |
| 10 | R07 | SAS plant mismatch | 12 |

The full register (28 risks) with mitigations, owners and evidence is section 21; the scores are judgement and await the project owner's review.

## 0.4 Dash and joint cases

Dash probability cases (8 km, mid Reynolds, flame 0.85, wall 0.99, efficiency 0.92). The dash column comes from the rc5 drag sweep (k 1.00 is the rc7 headline file); the joint multiplies it by the mass probabilities. The booked row is the rc8 figure (d3h6, +{{rc8.gear_drag_book}} booked); the other rows come from the rc7 drag sweep files without the gear fairing and show sensitivity only.

| Case | Dash | Joint ex-fuel policy / audited |
|---|---|---|
| 6 % rating, k 1.00 (booked) | {{rc5.dash.k10.a.mid}} | {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}} |
| 6 % rating, k 1.10 | {{rc5.dash.k11.a.mid}} | {{rc5.joint.k11.a.mid.pol}} / {{rc5.joint.k11.a.mid.aud}} |
| 6 % rating, k 1.24 (old chain clean, bound) | {{rc5.dash.k124.a.mid}} | {{rc5.joint.k124.a.mid.pol}} / {{rc5.joint.k124.a.mid.aud}} |
| R-lite, k 1.00 | {{rc5.dash.k10.b.mid}} | {{rc5.joint.k10.b.mid.pol}} / {{rc5.joint.k10.b.mid.aud}} |
| R-lite, k 1.24 | {{rc5.dash.k124.b.mid}} | {{rc5.joint.k124.b.mid.pol}} / {{rc5.joint.k124.b.mid.aud}} |

Superseded: the rc2c to rc4 dash and joint tables (31 to 63 % dash) rested on a chain recalibrated to CFD that contained closed-base suction; they remain in sections 11B, 12 and others as labelled history.

## 0.5 Reading guide

Every section's banner names the revision its numbers come from. Sections marked "Rev F.2 reference" describe the P1000 design; "awaiting Rev G.2 rerun" sections carry Rev G.0 or G.1 results; sections that quote rc2c to rc4 dash figures say they are superseded. The status page lists every one. The package is published on GitHub Pages (project owner decision, 2026-12-22).
