# SSRC-1: supersonic RC plane design buildup

Design of a 25 kg (55 lb) air-breathing RC aircraft for the Boom Supersonic prize, taken from conceptual design to per-component design, test and flight. Chief engineer: Benny. Units: US customary with SI in parentheses in text; model code is SI.

**Live pages:** [Program Gantt](https://bennygodwinm.github.io/SSRC-Design-Buildup/) · [Layout trade study](https://bennygodwinm.github.io/SSRC-Design-Buildup/trade/) · [Concept wiki](https://bennygodwinm.github.io/SSRC-Design-Buildup/trade/wiki/) · [Rev E design: airplane page, slides, full report](https://bennygodwinm.github.io/SSRC-Design-Buildup/design/) (published from `deliver/site/` once the deliverables pipeline, draft PR #15, is merged; until then this link 404s)

> This README has two kinds of content. The **Status snapshot** and **Schedule** sections are generated from [`gantt/data/schedule.json`](gantt/data/schedule.json) by `python3 gantt/build_readme.py`; do not edit them by hand. Everything else lives in [`gantt/README.template.md`](gantt/README.template.md). See [Keeping this up to date](#keeping-this-up-to-date).

## Status snapshot

<!-- BEGIN GENERATED:status -->
Status date **2026-12-18** (data updated 2026-12-18T09:00Z). Baseline: SSRC-1 Rev E.3 (canard-delta, layout C): single JetCat P1000-class turbojet (1100 N / 247 lbf static), L 2.8 m (9.2 ft), mass 26.9 kg at full fuel (2.0 kg over the 24.9 kg cap; 24.2 kg with jettisonable dolly + belly skid, 24.0 kg with rail launch), design point M1.1, test altitude 4-5 km (13-16 kft).

- Tasks: **28 of 60 done**, 19 in progress, 1 on hold, 11 planned, 1 cancelled. Mean completion 68 %.
- Next milestone: **2027-01-16 Configuration frozen, models verified**.

**Active now**

| ID | Task | Status | % | Owner |
|---|---|---|---|---|
| T14 | Rev D: body-fitted aft-body CFD, aft-body and fin redesign, engine study | on-hold | 90 | Claude (thread: Cut aft-body drag and study engine thrust) |
| T31 | Refined full-aircraft 3-D CFD (second order, trimmed fin) | in-progress | 50 | Claude |
| T32 | S&C model: derivatives, trim, SAS design inputs | in-progress | 60 | Claude |
| T33 | FEA rerun for all structures (wing moved, new loads) | in-progress | 45 | Claude |
| T34 | Flutter: unsteady analysis and GVT plan | in-progress | 10 | Claude |
| T38 | Six-DOF simulation and Monte-Carlo (current design) | in-progress | 30 | Claude |
| T51 | Hourly status updates to Benny | in-progress | 10 | Claude (coordinator) |
| T15 | Rev E: canard-delta configuration, wake, S&C, SAS, report | in-progress | 85 | Claude (thread: Develop canard-delta Rev E overnight) |
| W01 | Stability and control: derivatives, trim, static margin vs Mach | in-progress | 85 | Claude (Rev E S&C) |
| W02 | SAS: pitch SAS and yaw damper design, servo bandwidth | in-progress | 90 | Claude (Rev E S&C) |
| W03 | 3-D CFD of Rev E (canard-delta), second order | in-progress | 55 | Claude (CFD) |
| W05 | Parametric aero model: drag polar, lift curve, wake (fast) | in-progress | 80 | Claude (aero) |
| W07 | Inlet and nozzle: pitot inlet, duct, tail-cone envelope | in-progress | 80 | Claude (propulsion) |
| W09 | Wing structure: FEA, skins, spars, loads | in-progress | 90 | Claude (structures) |
| W10 | Canard structure: FEA, hinge moments, actuator loads | in-progress | 90 | Claude (structures) |
| W15 | Avionics: flight computer, air data redundancy, telemetry, failsafe | in-progress | 90 | Claude (systems) |
| W17 | OpenVSP master model and cross-linked parametric source | in-progress | 95 | Claude (CAD) |
| W19 | Deliverables: Rev E report, deck, workbook, HTML review | in-progress | 95 | Claude (docs) |
| W22 | Flutter verification with doublet-lattice | in-progress | 40 | Claude (structures) |
| W25 | Outboard tip fins vs centre fin: roll authority trade | in-progress | 20 | Claude (fin) |

**Decisions** (latest first)

- 2026-12-18: Pause lifted ('Restart at full swing'): 20 parallel Rev E workstreams launched. Gantt and README updated hourly. (Benny)
- 2026-12-18: Open for Benny: Rev E.3 is 2.0 kg over the mass cap (26.9 kg); mission thread needs a 4.5 kg fuel load, so dry mass must reach 20.4 kg (23.18 kg now). Choose the launch method: jettisonable dolly + belly skid (24.2 kg) or rail launch (24.0 kg), or accept further design-only recovery (25.5 kg, still 0.6 kg over). (Claude (pending Benny))
- 2026-12-18: Open for Benny: manufacturing budget option (recommended Baseline, $74.1k cash / $99k P80, 36 weeks). Needs: engine quote, whether you own an oven, CNC and printer, and which test range. (Claude (pending Benny))
- 2026-12-18: Open: elevon authority option for the roll loop (PR #39): full +/-5 deg at 85.8 kPa is +0.97 kg; recommended DA 26 + 0.10c balanced hinge (+0.228 kg, +/-5 deg to 74 kPa). Not adopted pending wing feasibility and mass. (Claude (pending Benny))
- 2026-12-13: Rev C fin accepted (Cn_beta 0.10); aft-body redesign and engine-thrust study approved. US customary units in deliverables. (Benny)
- 2026-12-13: Rev D wing/tail layout rejected; layout to be chosen by trade study using Constraint-Optimization repo. PR #5 not merged until layout settled. (Benny)
- 2026-12-13: Coordinator and threads may merge or close PRs at their discretion. (Benny)
- 2026-12-13: Trade study complete. Recommended layout C canard-delta (score 0.725 vs R 0.666). Decision PENDING from Benny. PR #5 stays unmerged until settled. (Claude (pending Benny))
- 2026-12-13: Layout C (canard-delta) adopted as Rev E, following the trade study; Benny asleep, to confirm on waking. (Coordinator (Benny overnight standing order))
- 2026-12-12: M1.1 is the design point; test at 4-5 km (13-16 kft). M1.2 stays a stretch. (Benny)
- 2026-12-12: Do not send Boom the M1.02 / rail-launch query. Assume thrust rig approved. 3-D CFD and Monte-Carlo refresh approved. (Benny)
- 2026-12-11: Target M1.2, budget a variable with options, Boom rules govern, all build methods available. (Benny)
- 2026-12-11: Approved mass reduction, CFD refinement and thrust rig plan. (Benny)
<!-- END GENERATED:status -->

## Requirements (Boom Supersonic prize)

- Maximum takeoff mass 25 kg (55 lb); modelled cap 24.9 kg (54.9 lb).
- Air-breathing propulsion; true Mach 1.0 or higher held for 5 s, level or climbing.
- Two qualifying flights the same day, on reciprocal headings.
- US persons only. Regulatory path (14 CFR 91.817/818, 55 lb line, range access) is the least resolved risk.
- Open points not confirmed with Boom: indicated M1.02 measurement protocol and rail/cradle launch legality (decision 2026-12-12: do not query Boom).

Sources: [`docs/research/`](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/2) (PR #2), compliance matrix in `docs/phase1/` (PR #1).

## Current design: SSRC-1 Rev E (canard-delta, layout C)

Rev E adopts layout C from the trade study as a full parametric design (draft [PR #12](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/12), `params/ssrc1_revE.json`). Rev E.3 (PR #12) is **2.0 kg over the 24.9 kg cap** at full fuel (26.9 kg). Design-only levers reach 25.5 kg; a jettisonable dolly with belly skid gives 24.2 kg and rail launch 24.0 kg, so the launch method is Benny's open decision. Dash static margin at M1.1 is +10 % with 60 % fuel (CFD-calibrated, pessimistic) but CFD and the model disagree (+36 % vs +2.9 %), converged CFD now gives about +35 % at M1.1, so the model is pessimistic or the CFD is optimistic and the gap is still being resolved. The mission study (PR #37) recommends a 4.5 kg fuel load, needing dry mass of 20.4 kg against 23.18 kg bottom-up, and only 58 % / 71 % of Monte-Carlo samples reach M1.1 at 4 / 5 km; the fin grew to 0.11 m2 for landing Dutch roll. A new validated vortex-lattice solver shows the canard wake cuts wing lift to about 0.80x, which the trade study had assumed was zero. Two sign errors in `stability.py` (Cn_r, Cl_b) were fixed, so the earlier "unstable Dutch roll" in Rev A to D was partly an artifact. 3-D CFD of Rev E is running; numbers below are the **Rev D** baseline it started from.

### Rev D baseline (reference)

| Item | Value |
|---|---|
| Propulsion | Single JetCat P1000-class turbojet, 1100 N (247 lbf) static |
| Length | 2.8 m (9.2 ft) |
| Mass | 24.22 kg (53.4 lb) vs 24.9 kg cap, margin 0.68 kg (1.5 lb) |
| Design point | M1.1 (decision 2026-12-12); M1.2 is a stretch needing about 5 km |
| Test altitude | 4 to 5 km (13 to 16 kft) |
| T/D at M1.1 | 1.04 at 3 km, 1.14 at 5 km (Rev D, 3 km to 6 km: 1.04 / 1.09 / 1.14 / 1.19) |
| Drag at M1.1, 3 km | 914 N (205 lbf): friction 418 N, body 255 N, wing/tail/fin 219 N |
| Fin | 0.090 m2 (0.97 ft2), 91 Hz first bending, flutter ratio 1.30 to 1.44 (screen only) |

How we got here: Rev A found T/D marginal at M1.2 and 0.65 kg over the cap. Rev B closed mass and corrected an area-rule solver error (boat-tail drag 4x low) found by CFD. Rev C adopted a thin 4.5 % t/c fin (sweep did not pay). Rev D found that 90 % of aft drag came from closing a shell 14 mm outboard of the engine casing; an 8 mm shell and the engine moved forward cut body drag from 417 N to 235 N.

**Known weak points.** Thrust and EGT are cycle-model only (model static EGT 842 C vs 750 C datasheet limit), so the thrust rig matters. Flutter is a screening estimate. Drag uncertainty is +/-15 to 25 %. FreeCAD, XFLR5 and OpenVSP exports are unverified, and DUST has not been run.

## Layout trade study (layout C adopted as Rev E)

Benny rejected the Rev D wing/tail layout and asked for the configuration to be chosen by trade study using [BennyGodwinM/Constraint-Optimization](https://github.com/bennygodwinm/constraint-optimization). Five candidates, 12 weighted criteria, 3-D Euler CFD on the finalists at M1.1, 3 km.

| Layout | Score (CFD-corrected) | 3-D drag, N (lbf) |
|---|---|---|
| **C** canard-delta | **0.725** | 560 (126) |
| D trapezoid + engine 0.5 m forward | 0.693 | 555 (125) |
| R Rev D clipped delta + aft tail | 0.666 | 619 (139) |
| A trapezoid + small tail | 0.631 | not run |
| B tailless delta | 0.585 | not run |

**Recommendation: C.** It wins 58 % of random-weight trials (95 % with the qualitative scores perturbed by +/-0.2) and every one-at-a-time weight swing. Caveats: only 3 % static margin at M0.3 (52 % at M1.1), canard downwash on the wing is assumed, A and B were not CFD-checked, and the CFD is inviscid. Layout C was adopted for Rev E on 2026-12-13 under the overnight standing order; **Benny confirms or reverses it**. It gates the engine envelope and the engine purchase. Full report: [/trade/](https://bennygodwinm.github.io/SSRC-Design-Buildup/trade/), data in [`trade/data/`](trade/data/).

## Schedule

<!-- BEGIN GENERATED:schedule -->
Interactive version: [Gantt chart](https://bennygodwinm.github.io/SSRC-Design-Buildup/). Dates after the status date are estimates.

**Milestones**

| Date | Milestone | Status |
|---|---|---|
| 2026-12-11 | Phase 1 and Rev A delivered | done |
| 2026-12-12 | Rev B: cap met, area-rule error found | done |
| 2026-12-13 | Rev C fin accepted (PR #4 merged) | done |
| 2026-12-13 | Layout C adopted for Rev E (Benny to confirm) | done |
| 2027-01-16 | Configuration frozen, models verified | planned |
| 2027-03-13 | Engine tests done: thrust margin confirmed or redesign | planned |
| 2027-05-15 | Airframe ready for flight | planned |
| 2027-06-30 | Supersonic flight attempt window closes (estimate) | planned |
| 2026-12-13 | Rev E configuration frozen (canard-delta) | done |
| 2027-01-16 | Rev E package complete (20 workstreams reviewed) | planned |

**Requirements and research**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| T01 | Phase 1: requirements and conceptual design | 2026-12-10 | 2026-12-11 | `██████████` 100 % | done | - | #1 |
| T02 | Boom Prize rules and RC supersonic research | 2026-12-10 | 2026-12-11 | `██████████` 100 % | done | - | #2 |
| T03 | Boom clarification query (M1.02 indicated, rail launch) | 2026-12-12 | 2026-12-12 | `░░░░░░░░░░` 0 % | cancelled | T02 | - |

**Design revisions (A to E)**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| T10 | Rev A: baseline parametric models, CAD, CFD/FEA setups, report | 2026-12-11 | 2026-12-11 | `██████████` 100 % | done | T01 | #1 |
| T11 | Rev B: mass closure, fin flutter margin, CFD area-rule correction | 2026-12-11 | 2026-12-12 | `██████████` 100 % | done | T10 | #3 |
| T12 | 3-D CFD and Monte-Carlo refresh | 2026-12-12 | 2026-12-12 | `██████████` 100 % | done | T11 | #3 |
| T13 | Rev C: thin unswept fin, fin CFD scan, US units | 2026-12-12 | 2026-12-13 | `██████████` 100 % | done | T12 | #4 |
| T14 | Rev D: body-fitted aft-body CFD, aft-body and fin redesign, engine study | 2026-12-13 | 2026-12-13 | `█████████░` 90 % | on-hold | T13 | #5 |
| T15 | Rev E: canard-delta configuration, wake, S&C, SAS, report | 2026-12-13 | 2026-12-14 | `████████░░` 85 % | in-progress | T23 | - |

**Configuration trade study**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| T20 | Layout critique and wing/tail alternatives sketch | 2026-12-13 | 2026-12-13 | `██████████` 100 % | done | T14 | #5 |
| T21 | Trade study setup using BennyGodwinM/Constraint-Optimization | 2026-12-13 | 2026-12-13 | `██████████` 100 % | done | T20 | #7, #9 |
| T22 | Run trade study, 3-D CFD on finalists, score layouts | 2026-12-13 | 2026-12-13 | `██████████` 100 % | done | T21 | #7, #9 |
| T23 | Benny layout decision (C canard-delta recommended) | 2026-12-13 | 2026-12-13 | `██████████` 100 % | done | T22 | - |

**Per-component design and analysis**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| T30 | Rev E: freeze configuration, rebuild parametric models | 2026-12-13 | 2026-12-13 | `██████████` 100 % | done | T23 | - |
| T31 | Refined full-aircraft 3-D CFD (second order, trimmed fin) | 2026-12-13 | 2026-12-30 | `█████░░░░░` 50 % | in-progress | T23 | - |
| T32 | S&C model: derivatives, trim, SAS design inputs | 2026-12-13 | 2027-01-09 | `██████░░░░` 60 % | in-progress | T30 | - |
| T33 | FEA rerun for all structures (wing moved, new loads) | 2026-12-13 | 2027-01-09 | `████░░░░░░` 45 % | in-progress | T30 | - |
| T34 | Flutter: unsteady analysis and GVT plan | 2026-12-13 | 2027-01-23 | `█░░░░░░░░░` 10 % | in-progress | T33 | - |
| T35 | Engine installation: tail-cone envelope, heat shield, hot tailpipe | 2026-12-20 | 2027-01-16 | `░░░░░░░░░░` 0 % | planned | T23 | - |
| T36 | Per-component drawings, interfaces and BOM | 2027-01-09 | 2027-02-20 | `░░░░░░░░░░` 0 % | planned | T32, T33, T35 | - |
| T37 | Systems: avionics, SAS, air-data redundancy, failsafe, telemetry | 2027-01-16 | 2027-02-27 | `░░░░░░░░░░` 0 % | planned | T32 | - |
| T38 | Six-DOF simulation and Monte-Carlo (current design) | 2026-12-13 | 2027-02-13 | `███░░░░░░░` 30 % | in-progress | T32, T31 | - |
| T39 | Verify FreeCAD, XFLR5 and OpenVSP model imports | 2026-12-26 | 2027-01-05 | `░░░░░░░░░░` 0 % | planned | T30 | - |

**Test, build and flight**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| T40 | Thrust rig test plan | 2026-12-11 | 2026-12-12 | `██████████` 100 % | done | T11 | #3 |
| T41 | Engine purchase and thrust rig build | 2027-01-09 | 2027-02-20 | `░░░░░░░░░░` 0 % | planned | T40, T23 | - |
| T42 | Static thrust and ram-air engine tests | 2027-02-20 | 2027-03-13 | `░░░░░░░░░░` 0 % | planned | T41 | - |
| T43 | Airframe build (printing, composites, CNC) | 2027-02-20 | 2027-04-24 | `░░░░░░░░░░` 0 % | planned | T36 | - |
| T44 | Ground vibration test and systems integration | 2027-04-24 | 2027-05-15 | `░░░░░░░░░░` 0 % | planned | T43, T34, T37 | - |
| T45 | Range access, FAA path and flight cards | 2027-01-16 | 2027-04-24 | `░░░░░░░░░░` 0 % | planned | T02 | - |
| T46 | Envelope-expansion flight test at 4-5 km | 2027-05-15 | 2027-06-30 | `░░░░░░░░░░` 0 % | planned | T44, T45, T42 | - |

**Deliverables and reviews**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| T50 | NASA NTRS-style report, deck, HTML review, workbook (per revision) | 2026-12-11 | 2026-12-13 | `██████████` 100 % | done | - | #1, #3, #4, #5 |
| T51 | Hourly status updates to Benny | 2026-12-13 | 2026-12-20 | `█░░░░░░░░░` 10 % | in-progress | - | - |
| T52 | Gantt chart on GitHub Pages | 2026-12-13 | 2026-12-13 | `██████████` 100 % | done | - | - |
| T53 | Final design report, deck and models (Rev E package) | 2027-02-20 | 2027-03-13 | `░░░░░░░░░░` 0 % | planned | T36, T38 | - |
| T54 | README: project status and schedule (generated from schedule.json) | 2026-12-13 | 2026-12-13 | `██████████` 100 % | done | T52 | - |

**Rev E parallel workstreams**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| W01 | Stability and control: derivatives, trim, static margin vs Mach | 2026-12-18 | 2027-01-09 | `████████░░` 85 % | in-progress | T30 | #12 |
| W02 | SAS: pitch SAS and yaw damper design, servo bandwidth | 2026-12-18 | 2027-01-16 | `█████████░` 90 % | in-progress | W01 | #38 |
| W03 | 3-D CFD of Rev E (canard-delta), second order | 2026-12-18 | 2027-01-02 | `██████░░░░` 55 % | in-progress | T30 | #34 |
| W04 | DUST vortex-particle model and results | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | T30 | #20 |
| W05 | Parametric aero model: drag polar, lift curve, wake (fast) | 2026-12-18 | 2027-01-02 | `████████░░` 80 % | in-progress | T30 | #30 |
| W06 | Propulsion: engine model, thrust vs Mach and altitude | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | T30 | #18 |
| W07 | Inlet and nozzle: pitot inlet, duct, tail-cone envelope | 2026-12-18 | 2027-01-16 | `████████░░` 80 % | in-progress | T30, W06 | #27 |
| W08 | Mass and CG: roll-up, margin recovery | 2026-12-18 | 2027-01-02 | `██████████` 100 % | done | T30 | #17 |
| W09 | Wing structure: FEA, skins, spars, loads | 2026-12-18 | 2027-01-09 | `█████████░` 90 % | in-progress | T30 | #26 |
| W10 | Canard structure: FEA, hinge moments, actuator loads | 2026-12-18 | 2027-01-09 | `█████████░` 90 % | in-progress | T30 | #35 |
| W11 | Fuselage structure: FEA, inlet and engine mounts | 2026-12-18 | 2027-01-16 | `██████████` 100 % | done | T30, W07 | #23 |
| W12 | Fin structure: FEA and flutter screen | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | T30 | #28 |
| W13 | Flutter: unsteady analysis for wing, canard, fin | 2026-12-18 | 2027-01-23 | `██████████` 100 % | done | W09, W10, W12 | #24 |
| W14 | Landing gear and launch: gear/skid, rail or cradle | 2026-12-18 | 2027-01-23 | `██████████` 100 % | done | T30 | #22 |
| W15 | Avionics: flight computer, air data redundancy, telemetry, failsafe | 2026-12-18 | 2027-02-06 | `█████████░` 90 % | in-progress | W02 | #21, #39 |
| W16 | Fuel system: tanks, transfer for CG, feed to engine | 2026-12-18 | 2027-01-23 | `██████████` 100 % | done | W01, W06 | #25 |
| W17 | OpenVSP master model and cross-linked parametric source | 2026-12-18 | 2027-01-09 | `██████████` 95 % | in-progress | T30 | #14, #32 |
| W18 | Test plan: thrust rig, ground tests, flight cards | 2026-12-18 | 2027-01-30 | `██████████` 100 % | done | T30 | #19 |
| W19 | Deliverables: Rev E report, deck, workbook, HTML review | 2026-12-18 | 2027-01-16 | `██████████` 95 % | in-progress | T30 | #15, #31 |
| W20 | Boom compliance: matrix, M&V protocol, 14 CFR path | 2026-12-18 | 2027-01-23 | `██████████` 100 % | done | T30 | #19 |
| W21 | Mission fuel and performance | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | W06, W08 | #37 |
| W22 | Flutter verification with doublet-lattice | 2026-12-18 | 2027-01-09 | `████░░░░░░` 40 % | in-progress | W13 | #12 |
| W23 | Structural joints and hot-zone fittings | 2026-12-18 | 2027-01-16 | `██████████` 100 % | done | W11, W09, W10, W12 | #41 |
| W24 | Manufacturing plan, costed BOM and schedule | 2026-12-18 | 2026-12-18 | `██████████` 100 % | done | W17 | #33 |
| W25 | Outboard tip fins vs centre fin: roll authority trade | 2026-12-18 | 2027-01-09 | `██░░░░░░░░` 20 % | in-progress | W12, W02 | #40 |

**Risks**

| ID | Risk | Likelihood / impact | Mitigation |
|---|---|---|---|
| R01 | Thrust-to-drag margin at M1.1 is thin | high / high | Refined CFD, test at 4-5 km, aft-body trade, thrust rig. |
| R02 | Mach target vs single-engine capability | medium / high | M1.1 design point agreed (D03). |
| R03 | Engine thrust and EGT unverified | high / high | Thrust rig and ram-air tests (T42). |
| R04 | Fin and wing flutter, structural margin | medium / high | Unsteady flutter analysis, GVT, FEA rerun. |
| R05 | Regulatory and range access | medium / high | Early range outreach; reconsider Boom query. |
| R06 | Configuration churn delays downstream work | medium / medium | Trade study first, single parameter file. |
| R07 | CAD/CFD tool exports unverified | medium / low | Verify on desktop (T39). |
| R08 | Layout C low static margin at low Mach | medium / medium | S&C model and SAS design in Rev E (T32); canard downwash CFD check. |
| R09 | Supersonic pitch dynamics need a fast servo | high / medium | Servo selection with bench frequency response; latency at or below 15 ms; trade a smaller canard. |
| R10 | Rev E mass over the cap | high / high | Benny to choose the launch method (dolly + skid or rail); otherwise further mass recovery. Earlier note says not to query Boom about rail launch. |
| R11 | Flutter needs mass balance weights | medium / medium | Balance weights (44 g/elevon panel, 105 g rudder), doublet-lattice check, GVT (T44). |
| R12 | Duct loss lowers thrust-to-drag | high / medium | Short 2.0 in throat (+21 N), rig measurement of engine-face total pressure. |
| R13 | Static margin disagrees between CFD and the Rev E model | medium / high | Converge CFD (56 ms runs, mesh study, offset-free alpha sweep), recalibrate (reve calibrate), keep SAS robust over SM -10% to +34%. |
<!-- END GENERATED:schedule -->

## Pull requests

| PR | Content | State |
|---|---|---|
| [#1](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/1) | Phase 1: requirements, concept, models, report | Open draft (unmerged base of the stack) |
| [#2](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/2) | Boom Prize requirements and references research | Open draft |
| [#3](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/3) | Rev B: mass, fin and CFD closure | Open draft |
| [#4](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/4) | Rev C: thin fin, US units | Merged into the Rev B branch 2026-12-13 |
| [#5](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/5) | Rev D: aft body and engine study | Open draft, on hold until layout settled |
| [#6](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/6), [#8](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/8) | Gantt chart and brand restyle | Merged to `main` |
| [#7](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/7), [#9](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/9) | Layout trade study report and CFD re-score | Merged to `main` |

`main` currently holds only the Pages sites (`gantt/`, `trade/`). The design package (parametric models, report, CFD/FEA setups) lives on the stacked PR branches until PRs #1 to #5 are merged.

## Deliverables

- Technical report (NTRS style), slide deck, Excel workbook and interactive HTML review per revision: project files `ssrc1/`, `ssrc1b/`, `ssrc1c/`, `ssrc1d/` (Rev A to Rev D).
- Models and code (on the PR branches): `params/ssrc1.json` is the single source of truth; `src/ssrc/*` holds engine cycle, area rule, aero, mass, stability, performance, simulation, Monte-Carlo, CAD/CFD/FEA exporters. Map in `docs/MODEL_MAP.md`; handoff in `docs/HANDOFF.md`; roadmap in `docs/ROADMAP.md`.
- Thrust rig test plan: `docs/thrust_rig_test_plan.md`.
- Layout trade study: [`trade/`](trade/).

## Repository map (on `main`)

| Path | Purpose |
|---|---|
| `gantt/` | Gantt page (`index.html`), data (`data/schedule.json`), validator, README generator |
| `trade/` | Layout trade report and concept wiki (`site/`), generator (`build/`), data (`data/`) |
| `deliver/` | Deliverables pipeline (report, deck, workbook, airplane page); `deliver/site/` is published at `/design/` (after PR #15 merges) |
| `.github/workflows/pages.yml` | Validates, checks README freshness, deploys Pages |

## Keeping this up to date

1. Edit `gantt/data/schedule.json` (progress, status, dates, decisions, risks, milestones). Set `meta.updated` and `meta.status_date`.
2. Run `python3 gantt/validate.py && python3 gantt/build_readme.py`.
3. Commit `schedule.json` and `README.md` together to `main`. The workflow fails if the README does not match the data, then redeploys the Gantt page.
4. Design numbers, the trade table and the PR table above are hand-written in `gantt/README.template.md`; update them when a revision or decision lands.

Dates after the status date are planning estimates, not commitments.
