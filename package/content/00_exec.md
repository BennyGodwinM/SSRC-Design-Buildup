---
id: exec
num: 0
title: Executive status
group: Overview
status: draft
blurb: One page for the chief engineer: what analysis supports, what is unproven and which test proves it, the ranked risks, and the revision of every number. Rev G.2 rc5 with the CAD jet-on CFD drag basis.
links: [overview, revg, risks, performance]
reqs: [R1, R3]
---
::key Baseline | Rev G.2 rc5 (F.2 is the reference)
::key MTOW bill, incl. C01 {{g2c.c01}} held | {{rc5.bill_c01}} (ex-C01 {{mass.total}})
::key MTOW P50 / P(≤ 25 kg), policy growth | {{mass.mc_p50}} / {{mass.p_le25}}
::key MTOW P50 / P(≤ 25 kg), audited growth | {{g2c.aud.p50}} / {{g2c.aud.p_le25}}
::key Dash drag 8 km, Mach 1.05, booked / expected | {{rc5.drag8}} / {{rc5.drag8exp}}
::key P(dash), 6 % rating, mid Reynolds | {{rc5.dash.a.mid}} (k 1.1: {{rc5.dash.k11.a.mid}})
::key Joint, policy / audited growth | {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}}
::status Rev G.2 rc5 is a candidate, not a closed design. With every requirement kept (retractable gear, chute, FPV, COTS first, buildable in an amateur workshop) the bill is {{rc5.bill_c01}} including the 0.55 kg contingency, with a {{mass.p_le25}} chance of meeting 25 kg on the project growth policy and {{g2c.aud.p_le25}} on the audited growth basis. Dash drag at Mach 1.05, 8 km is {{rc5.drag8}} booked from CAD jet-on 3-D Euler CFD (earlier chain recalibration said {{g2c.D8}}; that basis was withdrawn after closed-base suction was found in the earlier CFD). On that basis the six-DOF dash criterion is met in {{rc5.dash.a.mid}} of Monte-Carlo draws at k 1.0 ({{rc5.dash.k11.a.mid}} at k 1.1) and the joint with the mass rule and the rig priors (flame 0.85, wall 0.99, efficiency 0.92) is {{rc5.joint.k10.a.mid.pol}} policy / {{rc5.joint.k10.a.mid.aud}} audited. The joint is capped by mass and by the unmeasured burner priors, not by drag. Two engine test gates (afterburner bench, 6 % engine rating) stand between the design and a flying aircraft, landing is an open risk (13 of 24 runs inside limits), and the drag still carries a plus or minus 30 to 50 N inlet and nose band. Revisions: rc5 for mass, drag, dash and CG; subsystem detail mostly rc2c; CAD drawing set G.0 (G.2 is a fit study); cost priced on the G.0 bill.

## 0.1 What is supported by analysis

| Claim | Evidence | Revision |
|---|---|---|
| Bill {{rc5.bill_c01}} incl. C01; P50 {{mass.mc_p50}} (policy) / {{g2c.aud.p50}} (audited) | bottom-up bill, Monte-Carlo with lumpy growth (section 11B.0) | rc5 |
| Dash drag {{rc5.drag8}} booked (k 1.00), {{rc5.drag8exp}} expected, top of band {{rc5.drag8top}} | CAD jet-on 3-D Euler CFD plus chain friction plus externals; six-DOF 9.0 to 10 s above Mach 1.02 at k 1.0 to 1.1 | rc5 |
| One P550 plus R-lite module {{g2c.module}} fits the body (layout B', engine and module 0.07 m aft) | afterburner thread analysis, CAD fit study (sections 6, 17) | rc2c, B' in rc5 |
| Gear plus chute {{g2c.gear_chute}}, retractable aft-fold mains, nose leg +60 mm | gear thread, six-DOF takeoff (liftoff 118 kt) | rc5 |
| Tank {{g2c.tank}} covers the 20 s-burn mission (burn 4.1 to 4.3 kg at k 1.0 to 1.1) | six-DOF runs, all landed (sections 15, 16) | rc5 |
| CG 1.507 m full, 1.582 m landing (travel 0.075 m), SAS carries 8 % chord unstable | rc5 mass properties (11B.0) | rc5 |
| Structure carries the 28 kPa cap with a 24-ply up-fin patch, given a SAS sideslip limiter | structure thread (section 9) | rc2c |
| Canard 0.068 m² gives 2.7 times the authority of 0.045 m² and saturates past about 10° | low-speed CFD, PR #95 (section 5) | F.2 / G.0 geometry |

## 0.2 What is unproven, and which test proves it

| Unproven | Why it matters | Proving test | Section |
|---|---|---|---|
| Burner efficiency, flame holding and liner wall (priors 0.92, 0.85, 0.99) | the reheat gain and 23 points of the joint | Gate A: afterburner bench with throttled inlet | 6, 20 |
| 6 % engine rating (8 % for the dash seconds) and P550 high-altitude envelope | thrust margin at 8 km | Gate B: rating test on a sacrificial P550 with own controller | 6, 20 |
| Drag band: nose and inlet plus or minus 30 to 50 N; fairing, spine and tail placeholders | fuel and the k above 1.1 downside | flow-through inlet CFD, fitted-skin CFD, drag-cut variants, then flight | 5, 12 |
| Mass at 25 kg | legal compliance | weigh-as-you-build with hold points; engine weighed on receipt | 11, 23A |
| Landing: 13 of 24 runs inside limits, flare law broken on ground-effect tables; failed-chute strip about 2,100 ft | safety and test-site requirement | flare retune in six-DOF, drop rig, taxi tests, flight ladder | 13, 16, 24A |
| Fuel Monte-Carlo (P90 about 5.05 kg against the 4.75 kg tank) | tank and mass | six-DOF Monte-Carlo after the flare retune, flight data | 15, 16 |
| R-lite nozzle Cv credit (+8 N); R-lite break-even k 1.40 assumed | part of the R-lite gain | cold-flow nozzle Cv test | 20 |
| Flutter, SAS margins and stability on the G.2 geometry; up-fin sweep not booked | no G.2 rerun exists | DLM and GVT, SAS rerun on the G.2 plant | 8, 10 |
| Airspace route for supersonic flight at altitude | no route is assumed | not a test; a regulatory path | 21 |

## 0.3 Ranked risks (likelihood × impact, rc2c scoring)

| Rank | ID | Risk | Score |
|---|---|---|---|
| 1 | R01 | MTOW above the 25.0 kg rule | 20 |
| 2 | R03 | Dash not achieved | 20 |
| 3 | R04 | Drag above the rc5 booking (nose and inlet band ±30 to 50 N); scored at rc2c, not re-scored | 20 |
| 4 | R13 | No airspace route for supersonic flight | 20 |
| 5 | R20 | Gate B rating (6 %, 8 %) not cleared | 16 |
| 6 | R06 | Landing energy and strip length | 16 |
| 7 | R16 | Airframe or engine loss in test | 16 |
| 8 | R08 | Failure departure | 15 |
| 9 | R19 | Gate A failure, including light-off at Mach 0.9 | 15 |
| 10 | R02 | Fuel exceeds tank | 12 |

The full register with mitigations, owners and evidence is section 21; the scores are judgement and await the project owner's review.

## 0.4 Revision notes

Dash probability cases from rc5 (8 km, mid Reynolds, flame 0.85, wall 0.99, efficiency 0.92):

| Case | Dash | Joint policy / audited |
|---|---|---|
| 6 % rating, k 1.00 (booked) | {{rc5.dash.k10.a.mid}} | {{rc5.joint.k10.a.mid.pol}} / {{rc5.joint.k10.a.mid.aud}} |
| 6 % rating, k 1.10 | {{rc5.dash.k11.a.mid}} | {{rc5.joint.k11.a.mid.pol}} / {{rc5.joint.k11.a.mid.aud}} |
| 6 % rating, k 1.24 (old chain clean, bound) | {{rc5.dash.k124.a.mid}} | {{rc5.joint.k124.a.mid.pol}} / {{rc5.joint.k124.a.mid.aud}} |
| R-lite, k 1.00 | {{rc5.dash.k10.b.mid}} | {{rc5.joint.k10.b.mid.pol}} / {{rc5.joint.k10.b.mid.aud}} |
| R-lite, k 1.24 | {{rc5.dash.k124.b.mid}} | {{rc5.joint.k124.b.mid.pol}} / {{rc5.joint.k124.b.mid.aud}} |

Superseded by rc5: the rc2c to rc4 dash and joint tables (31 to 63 % dash) rested on a chain recalibrated to CFD that contained closed-base suction; they remain in sections 11B, 12 and others as labelled history.

## 0.5 Reading guide

Every section's banner names the revision its numbers come from. Sections marked "Rev F.2 reference" describe the P1000 design; "awaiting Rev G.2 rerun" sections carry Rev G.0 or G.1 results; sections that quote rc2c to rc4 dash figures say they are superseded by rc5 (section 12.0). The status page lists every one. The package is published on GitHub Pages (project owner decision, 2026-12-22).
