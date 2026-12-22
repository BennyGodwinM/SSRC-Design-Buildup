---
id: exec
num: 0
title: Executive status
group: Overview
status: draft
blurb: One page for the chief engineer: what analysis supports, what is unproven and which test proves it, the ranked risks, and the revision of every number. Rev G.2 rc4 (mass) with the drag, dash and joint numbers under review.
links: [overview, revg, risks, performance]
reqs: [R1, R3]
---
::key Baseline | Rev G.2 rc4 (F.2 is the reference)
::key MTOW bill ex-C01, P50 / P(≤ 25 kg), policy growth | {{mass.total}}, {{mass.mc_p50}} / {{mass.p_le25}}
::key Same, audited growth | {{g2c.aud.p50}} / {{g2c.aud.p_le25}}
::key Dash and joint probability | UNDER REVIEW (rc5)
::key Cost P50 / P80, end P50 (G.0 bill; dash odds predate CFD) | $285k / $316k, July 2030
::status Rev G.2 is a candidate, not a closed design. The airframe mass has been brought to {{mass.total}} ex-C01 with every requirement kept (retractable gear, chute, FPV, COTS first, buildable in an amateur workshop); on the project growth policy it has a {{mass.p_le25}} chance of meeting 25 kg, and {{g2c.aud.p_le25}} on the audited growth basis. Whether it can reach Mach 1.05 at 8 km is not known: the drag basis is under review (closed-base suction found in part of the 3-D Euler CFD), the corrected dash and joint probabilities are awaited as rc5, and two engine test gates stand between the design and a flying aircraft. Revisions: mass rc4; afterburner, gear, avionics, structure and six-DOF rc2c; CAD drawing set G.0 (G.2 is a fit study only); cost priced on the G.0 bill.

## 0.1 What is supported by analysis

| Claim | Evidence | Revision |
|---|---|---|
| Bill {{mass.total}} ex-C01; P50 {{mass.mc_p50}} (policy) / {{g2c.aud.p50}} (audited) | bottom-up bill, Monte-Carlo with lumpy growth (section 11B.0) | rc4 |
| One P550 plus R-lite afterburner module {{g2c.module}} fits the 2.57 m body (tail growth a few mm) | afterburner thread analysis, two-method verification, CAD fit study (sections 6, 17) | rc2c |
| Gear plus chute {{g2c.gear_chute}}, retractable aft-fold mains, 135 kt touchdown design | gear thread, six-DOF landing runs (section 13) | rc2c |
| Tank {{g2c.tank}} covers the 20 s-burn mission (extrapolated to k 1.24) | six-DOF fuel runs (sections 15, 16) | rc4 |
| Structure carries the 28 kPa dynamic-pressure cap with a 24-ply up-fin patch, given a SAS sideslip limiter | structure thread (section 9) | rc2c |
| Avionics firm set, net −0.056 kg, FPV with instruments view | avionics thread (section 14) | rc2c |
| Canard 0.068 m² gives 2.7 times the authority of 0.045 m² and saturates past about 10° | low-speed CFD, PR #95 (section 5) | F.2 / G.0 geometry |

## 0.2 What is unproven, and which test proves it

| Unproven | Why it matters | Proving test | Section |
|---|---|---|---|
| Drag at Mach 1.05, 8 km and the dash probability | decides whether the dash is possible; corrected numbers due as rc5 | corrected CFD (G.0, F.2, G.2 reheat-on), drag-cut variants, then flight | 5, 12.0 |
| Burner efficiency, flame holding and liner wall (priors 0.92, 0.85, 0.99) | the reheat gain is the dash | Gate A: afterburner bench with throttled inlet | 6, 20 |
| 6 % engine rating (8 % for the dash seconds) and P550 high-altitude envelope | thrust margin at 8 km | Gate B: rating test on a sacrificial P550 with own controller | 6, 20 |
| R-lite nozzle Cv credit (+8 N) | part of the R-lite gain | cold-flow nozzle Cv test | 20 |
| Mass at 25 kg | legal compliance | weigh-as-you-build with hold points; engine weighed on receipt | 11, 23A |
| Landing with a failed chute (strip about 2,100 ft) and go-around at 25 m | test-site requirement | drop rig, taxi tests, flight ladder | 13, 24A |
| Flutter, SAS margins and stability on the G.2 geometry | no G.2 rerun exists | DLM and GVT, SAS rerun on the G.2 plant | 8, 10 |
| Fuel at k 1.24 and 100-run fuel Monte-Carlo | tank and mass | six-DOF Monte-Carlo, flight data | 15, 16 |
| Airspace route for supersonic flight at altitude | no route is assumed | not a test; a regulatory path | 21 |

## 0.3 Ranked risks (likelihood × impact, rc2c scoring)

| Rank | ID | Risk | Score |
|---|---|---|---|
| 1 | R01 | MTOW above the 25.0 kg rule | 20 |
| 2 | R03 | Dash not achieved | 20 |
| 3 | R04 | Drag recovery undemonstrated; drag basis under review | 20 |
| 4 | R13 | No airspace route for supersonic flight | 20 |
| 5 | R20 | Gate B rating (6 %, 8 %) not cleared | 16 |
| 6 | R06 | Landing energy and strip length | 16 |
| 7 | R16 | Airframe or engine loss in test | 16 |
| 8 | R08 | Failure departure | 15 |
| 9 | R19 | Gate A failure, including light-off at Mach 0.9 | 15 |
| 10 | R02 | Fuel exceeds tank | 12 |

The full register with mitigations, owners and evidence is section 21; the scores are judgement and await the project owner's review.

## 0.4 Slots awaiting Rev G.2 rc5

| Item | Value |
|---|---|
| Clean drag, Mach 1.05, 8 km / 9 km | {{rc5.drag8}} / {{rc5.drag9}} |
| P(dash), 6 % rating / R-lite | {{rc5.dash.a.mid}} / {{rc5.dash.b.mid}} |
| Joint with mass, flame, wall, efficiency | {{rc5.joint.a.mid}} / {{rc5.joint.b.mid}} |

Indicative values from the coordinator (2026-12-22 15:11Z), NOT booked, to be replaced by rc5: with the jet exhaust modelled, dash drag at Mach 1.05, 8 km is about 396 N expected and 409 N booked, against 510 N from the earlier recalibration; dash probability 96 to 100 %; joint probability 41 to 46 % on policy growth and 61 to 65 % on audited growth at the 6 % rating.

## 0.5 Reading guide

Every section's banner names the revision its numbers come from. Sections marked "Rev F.2 reference" describe the P1000 design; "awaiting Rev G.2 rerun" sections carry Rev G.0 or G.1 results. The status page lists every one. The package is published on GitHub Pages with these under-review banners on the drag, dash and joint figures (project owner decision, 2026-12-22).
