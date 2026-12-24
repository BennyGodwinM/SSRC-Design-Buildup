# SSRC-1: supersonic RC plane design buildup

> **RESTARTED** 2026-12-21 (20:00 PT) after the 2026-12-18 pause. New goal: a full, build-ready detailed design package with MTOW under 55 lb (25 kg) and plenty of margin. Wave 1 (nine workstreams, group "Rev F") is running; wave 2 (chapter reruns, manufacturing, flight test plan, report, deck, workbook, review site) is planned. Old threads stay closed; their open tasks are shown on hold. Status refreshed hourly.

Design of a 25 kg (55 lb) air-breathing RC aircraft for the Boom Supersonic prize, taken from conceptual design to per-component design, test and flight. Chief engineer: Benny. Units: US customary with SI in parentheses in text; model code is SI.

**Live pages:** [Program Gantt](https://bennygodwinm.github.io/SSRC-Design-Buildup/) · [Layout trade study](https://bennygodwinm.github.io/SSRC-Design-Buildup/trade/) · [Concept wiki](https://bennygodwinm.github.io/SSRC-Design-Buildup/trade/wiki/) · [Rev E design: airplane page, slides, full report](https://bennygodwinm.github.io/SSRC-Design-Buildup/design/) (published from `deliver/site/` once the deliverables pipeline, draft PR #15, is merged; until then this link 404s)

> This README has two kinds of content. The **Status snapshot** and **Schedule** sections are generated from [`gantt/data/schedule.json`](gantt/data/schedule.json) by `python3 gantt/build_readme.py`; do not edit them by hand. Everything else lives in [`gantt/README.template.md`](gantt/README.template.md). See [Keeping this up to date](#keeping-this-up-to-date).

## Status snapshot

<!-- BEGIN GENERATED:status -->
Status date **2026-12-24** (data updated 2026-12-24T06:15Z). Baseline: SSRC-1 Rev E.6 (Rev F integration now closing mass; was Rev E.4) (canard-delta, layout C, up/down tip fin pairs, 5 km / ~50 kPa dash limit): single JetCat P1000-class turbojet (1100 N / 247 lbf static), L 2.8 m (9.2 ft), mass 28.46 kg Rev E.6 baseline (25.72 kg best case with rail launch and levers L3-L5, 25.92 kg with dolly + skid) vs the 25.0 kg Boom rule and our 24.9 kg target, design point M1.1, test altitude 4-5 km (13-16 kft).

- Tasks: **48 of 100 done**, 9 in progress, 16 on hold, 20 planned, 7 cancelled. Mean completion 66 %.
- Next milestone: **2026-12-30 Rev F mass closed under 55 lb with margin (estimate)**.

**Active now**

| ID | Task | Status | % | Owner |
|---|---|---|---|---|
| T14 | Rev D: body-fitted aft-body CFD, aft-body and fin redesign, engine study | on-hold | 90 | Claude (thread: Cut aft-body drag and study engine thrust) |
| T31 | Refined full-aircraft 3-D CFD (second order, trimmed fin) | on-hold | 50 | Claude |
| T32 | S&C model: derivatives, trim, SAS design inputs | on-hold | 60 | Claude |
| T33 | FEA rerun for all structures (wing moved, new loads) | on-hold | 45 | Claude |
| T34 | Flutter: unsteady analysis and GVT plan | on-hold | 10 | Claude |
| T38 | Six-DOF simulation and Monte-Carlo (current design) | on-hold | 30 | Claude |
| T51 | Hourly status updates to Benny | in-progress | 10 | Claude (coordinator) |
| T15 | Rev E: canard-delta configuration, wake, S&C, SAS, report | on-hold | 85 | Claude (thread: Develop canard-delta Rev E overnight) |
| W03 | 3-D CFD of Rev E (canard-delta), second order | on-hold | 97 | Claude (CFD) |
| W05 | Parametric aero model: drag polar, lift curve, wake (fast) | on-hold | 85 | Claude (aero) |
| W07 | Inlet and nozzle: pitot inlet, duct, tail-cone envelope | on-hold | 80 | Claude (propulsion) |
| W09 | Wing structure: FEA, skins, spars, loads | on-hold | 90 | Claude (structures) |
| W15 | Avionics: flight computer, air data redundancy, telemetry, failsafe | on-hold | 90 | Claude (systems) |
| W17 | OpenVSP master model and cross-linked parametric source | on-hold | 95 | Claude (CAD) |
| W19 | Deliverables: Rev E report, deck, workbook, HTML review | on-hold | 95 | Claude (docs) |
| W25 | Outboard tip fins vs centre fin: roll authority trade | on-hold | 95 | Claude (fin) |
| W26 | Rev E.4 integration: tip-fin baseline, dash limit, chapter rebuild | on-hold | 85 | Claude (Rev E integration) |
| F03 | Lighten wing, fuselage and joints | in-progress | 90 | Claude (structures) |
| F09 | Design thrust rig and engine tests | in-progress | 75 | Claude (propulsion) |
| F12 | Flight test plan | in-progress | 60 | Claude (flight test) |
| F17 | Assemble detailed design package (HTML master and sub-sections, NTRS-style report, sectioned deck) | in-progress | 92 | Claude (documentation) |
| F19 | Architecture-level mass closure study | in-progress | 5 | Claude (mass) |
| F20 | Design custom lightweight engine | in-progress | 88 | Claude (concept) |
| F22 | Rev G.0 parameters and analysis chain | in-progress | 92 | Claude (Rev G) |
| F28 | Low-speed CFD of the gear fairing, flare retune, dead-stick pattern | in-progress | 40 | Claude (CFD and flight dynamics) |

**Decisions** (latest first)

- 2026-12-23: rc8 rebooked on measured CFD: wing-root gear under teardrop fairing d3h3 (+18.4 N CFD, +25 N booked). Belly stowage dropped (fallback only). rc8 becomes final when d3h4 and the true-skin CFD land. (Coordinator)
- 2026-12-23: rc8 booked on wing-root gear under enclosing teardrop fairing gear_d3h4 at +46 N measured (d3h3 +18.4 N did not enclose pedestal and housing). Shape refinement continues (d3h5, d3h6). (Coordinator)
- 2026-12-23: Rev G.2 rc8 FINAL (PR #121): wing-root main gear under d3h6 teardrop fairing (+12.6 N true-skin CFD, +20 N booked), bill 23.151 kg, belly gear dropped. (Coordinator)
- 2026-12-23: Program estimate on rc8 (PR #136, option G-F, team of 3 at 20 h/week): cost $305k P50 / $340k P80; Boom attempt flown or programme end 2031-01-16 P50 / 2032-01-09 P80; Gate A 2028-03-01, Gate B 2028-06-22. Gantt program bars refreshed. Estimates only. (Cost thread)
- 2026-12-23: Landing shortfall from the gear fairing is recovered by a 5 deg trailing-edge-down elevon reflex on final and flare (41/48 in limits, draft PR #145); SAS requirement R5 added. rc8 low-speed CFD final (PR #144). (Coordinator)
- 2026-12-22: Benny: finish line is build-ready (answer "yes"); find a way under 55 lb with plenty of margin rather than carry a pending waiver; hourly updates. (Benny)
- 2026-12-22: Program estimate (PR #84, option D-F, team of 3 at 20 h/week): cost P50 $209k, P80 $224k; Boom attempt complete P50 2029-06-16, P80 2029-12-24. Lean dry option D-L: $148k, P50 2028-12-19. Reheat adds about $9k and 8 weeks. Estimates only; 58% of the core bill is assumed. (Cost thread)
- 2026-12-22: Provisional Rev G.2 is the working baseline (e540b34): P550 plus 127 mm dash afterburner, bill 23.82 kg, MTOW P50 24.85 kg, dash M1.05 at 8 km. (Coordinator)
- 2026-12-22: Rev G.2 rc1 is the working baseline (47aba85): fuselage 2.57 m, bill 24.07 kg, MTOW P50 25.11 kg. Supersedes the provisional G.2 (e540b34). (Coordinator)
- 2026-12-22: Dash criterion defined from the six-DOF: at least 5 s above M1.02 within a 20 s afterburner burn lit from M0.9 at 8 km. Design-chain drag recalibrated to CFD; thrust model corrected upward. (Coordinator)
- 2026-12-22: Rev G.2 rc2c is the working baseline: CFD-calibrated drag, afterburner R-lite (2.96 kg, 20 s burn from M0.9), dash at 8 km, tank 4.9 kg, gear plus chute 1.94 kg, MTOW P50 24.80 kg (24.20 kg audited). (Coordinator)
- 2026-12-22: Rev G.2 rc4 is the current candidate; drag, dash and joint figures marked under review pending the G.2 reheat-on and dry-jet CFD (rc5 decision). (Coordinator)
- 2026-12-22: rc5 will be built on the corrected G.2 reheat-on CFD drag (226 N pressure drag at M1.05, 8 km). CG and low-speed trim layout (nose reserve sump, aft-first emptying, battery aft, canard 0.079 m2; about +0.08 kg) proposed, not yet booked. (Coordinator)
- 2026-12-22: Rev G.2 rc5 is frozen at 7965e52 (docs/revG/REV_G2_RC5.md): bill 23.85 kg, MTOW P50 24.88 kg (24.29 kg audited), dash 98-100 %, joint 42 % / 62 %. Package republished on rc5. (Coordinator)
- 2026-12-22: Owner thread for the Rev G integration replaced by "Integrate Rev G.2 rc6 and close weight"; rc6 in work. Thin surfaces rejected by structure; up-fin plug rejected; 45 deg fin sweep conditional. (Coordinator)
- 2026-12-22: Landing concept: 72 m/s (140 kt) minimal-flare approach with chute on touchdown. rc6: 235 mm straight up fin with wide patch (+0.044 kg) booked; yaw damper required. (Coordinator)
- 2026-12-22: rc6 freeze held until a main-gear fairing shape with an acceptable neutral point exists (four alternatives, gear_a to gear_d, under low-speed CFD). (Coordinator)
- 2026-12-22: Main gear: modified wing-root gear "d2" chosen (neutral point 1.54-1.56 m, aft surface no longer needed). Custom skew-axis retract unit to be developed; first-flight crosswind limit 5 m/s. (Coordinator)
- 2026-12-22: Rev G.2 rc6 frozen (07e3ac5, SSRC_REV=G2E): bill 23.998 kg, MTOW P50 25.03 kg (24.42 kg audited). Main gear gear_d3 wing-root stowage, 1.68 kg with chute. Cost on rc6 $299k P50 / $336k P80. (Coordinator)
- 2026-12-22: Baseline is rc6.1 (7fde814, G2E): bill 24.14 kg, gear gear_d3b. Weight recovery for rc7 passed to new thread "Recover weight for Rev G.2 rc7". (Coordinator)
- 2026-12-22: Rev G.2 rc7 frozen (f0333e1, draft PR #114): bill 23.133 kg (51.0 lb), fuel 4.90 kg, P(<=25 kg) 77 % / 94 %. Wheel well accepted conditionally (12-ply doubler, 3-coupon test gate). (Coordinator)
- 2026-12-22: rc7 head daec722: rudders deleted (elevon-differential yaw damper); gear pivot structure +0.134 kg; bill 23.153 kg. Package regenerated and live on rc7 (PR #118). (Coordinator)
- 2026-12-22: Gear stowage rule for rc8: adopt belly gear_c if its dash drag is <= +40 N and better than wing-root. Fairing drag is now the top risk (R39). (Coordinator)
- 2026-12-22: rc8 provisional on draft PR #121 with belly main gear gear_c (+40.4 N dash drag); stowage choice held until the six-DOF drag sets land (about 07:30Z). (Coordinator)
- 2026-12-22: rc8 main-gear stowage open again: belly +40.4 N withdrawn (fairing did not enclose the wheels); wing-root is the working geometry. Benny turned the hourly chat notes off; the Gantt and README updates continue. (Coordinator)
- 2026-12-22: rc8 booked provisionally on wing-root gear with enclosing teardrop fairing gear_d3h3 (+36 N drag booked, +0.06 kg). Belly is the fallback: flip only if true-skin d3h3 exceeds about +55 N or its fit fails at structure. (Coordinator)
- 2026-12-21: Pause lifted early by Benny: full speed, as many threads as needed; new threads only (old ones stay closed). Goal: full detailed, build-ready design package. (Benny)
- 2026-12-21: Benny: landing gear must be retractable. Rail, dolly and skid launch options dropped; gear task is now lightest retractable gear. (Benny)
- 2026-12-21: Design must be manufacturable in amateur workshops. (Benny)
- 2026-12-21: Always prioritise COTS parts. (Benny)
- 2026-12-21: Include an afterburner (reheat) option; dry P1000 is baseline, reheat is option B. (Benny)
- 2026-12-21: FPV with an instruments view. (Benny)
- 2026-12-21: Final deliverable needs cost and program-time estimates for a team of 3, with Monte-Carlo and sensitivity analysis where appropriate. (Benny)
- 2026-12-21: Keep cutting weight as the design matures; do not contact Boom for a waiver. (Benny)
- 2026-12-21: Rev F.1 is the frozen baseline (a7795f5, PR #74): fuselage 2.5 m, wing 0.25 m2, COTS retractable gear 1.6 kg, belly-pod avionics plus FPV, bill 26.60 kg. (Coordinator)
- 2026-12-21: Deliverables: HTML with master and sub-sections; NTRS-style NASA release for the detailed design; comprehensive slide deck in sections if large; full detail including theory; plenty of pictures. (Benny)
- 2026-12-21: Rev F.2 is the frozen baseline (b0fae18, PR #74): bill 27.52 kg, canard 0.068 m2, fuel 5.2 kg, 0.4 m2 drag chute, ER-200 retracts with 90 mm oleos. (Coordinator)
- 2026-12-21: Drag chute carried. 8-ply fin patch kept, fin load to be fixed by CFD. Pod cut-out rim caps added. Single canard servo, deflection-limited. (Coordinator)
- 2026-12-21: Cost baseline: team of 3 at 20 h/week each, $208k P50, Boom attempt June 2029 P50 (PR #84). (Coordinator)
- 2026-12-21: Keep all requirements (retractable gear, drag chute, FPV) and finish Rev F at the honest weight with the 55 lb overage flagged. Then get innovative, even a custom engine design, and verify and validate analytically (Rev G concept). (Benny)
- 2026-12-21: Dash target is Mach 1.05 (replaces M1.1) for the small-engine high-altitude design. Rev G baseline candidate is OPT-C (one JetCat P550, 2000 K dash reheat, 6 % rpm rating, dash at 8-9 km, wing 0.20 m2, MTOW about 23.7 kg P50). (Benny)
- 2026-12-18: Pause lifted ('Restart at full swing'): 20 parallel Rev E workstreams launched. Gantt and README updated hourly. (Benny)
- 2026-12-18: WITHDRAWN 2026-12-18: launch method alone cannot close the mass cap (replaced by D14). (Claude (withdrawn))
- 2026-12-18: Open for Benny: manufacturing budget option (recommended Baseline, $74.1k cash / $99k P80, 36 weeks). Needs: engine quote, whether you own an oven, CNC and printer, and which test range. (Claude (pending Benny))
- 2026-12-18: Decided by integration (PR #12, 1147963): elevon panels are 38% balanced pivoting panels on DA 26, limited to 2.7-3.6 deg; baseline now uses up/down tip fin pairs plus a 5 km / about 50 kPa dash limit (PR #40). (Rev E integration)
- 2026-12-18: DECIDED 2026-12-18 10:13 PT by Benny: check the Boom rule and seek a waiver; design continues at about 25.5 kg. Benny SENT the PR #57 mass-cap email to Boom on 2026-12-18 (about 15:45 PT); awaiting Boom reply. Design continues at about 25.5 kg meanwhile. (Benny)
- 2026-12-18: Rev E.5: no-rudder baseline adopted; yaw handled by the elevon SAS (bfa9889 on the PR #12 branch). (Rev E integration)
- 2026-12-18: DECIDED by Benny: pause all work until Wednesday 2026-12-23. On Wednesday pick up the pace and start only NEW threads, not old ones. Hourly Gantt/README refresh stopped; resumes then. (Benny)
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

Rev E adopts layout C from the trade study as a full parametric design (draft [PR #12](https://github.com/BennyGodwinM/SSRC-Design-Buildup/pull/12), `params/ssrc1_revE.json`). Rev E.6 (PR #12, PR #17 bill of mass) baseline is 28.46 kg with no launch change or levers; the like-for-like best case is 25.72 kg (rail launch plus levers L3-L5) before growth, 26.88 kg after, against the 25.0 kg rule. Earlier Rev E.5 figures below are superseded. Boom rule 3.1 sets 25 kg inclusive of fuel and gear; our target is 24.9 kg. The best case is 25.24 kg with rail launch and 25.44 kg with dolly and skid; about 0.26 kg of cheap levers would reach about 24.98 kg. The cap cannot close by launch method alone (best case about 25.3 to 25.5 kg), so Benny decided on 2026-12-18 to check the Boom rule and seek a waiver, with design continuing at about 25.5 kg; Benny sent the PR #57 mass-cap email to Boom on 2026-12-18; awaiting their reply. The converged CFD calibration is adopted (dash static margin about +63 %; the earlier +2.9 % came from unconverged runs). The mission study (PR #37) recommends a 4.5 kg fuel load, needing dry mass of 20.4 kg against 23.18 kg bottom-up, and only 58 % / 71 % of Monte-Carlo samples reach M1.1 at 4 / 5 km; the fin grew to 0.11 m2 for landing Dutch roll. A new validated vortex-lattice solver shows the canard wake cuts wing lift to about 0.80x, which the trade study had assumed was zero. Two sign errors in `stability.py` (Cn_r, Cl_b) were fixed, so the earlier "unstable Dutch roll" in Rev A to D was partly an artifact. 3-D CFD of Rev E is running; numbers below are the **Rev D** baseline it started from.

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
| 2026-12-13 | Rev E configuration frozen (canard-delta) | done |
| 2026-12-21 | Rev F.1 baseline frozen (a7795f5, 26.60 kg bill) | done |
| 2026-12-21 | Rev F.2 baseline frozen (b0fae18, 27.52 kg bill) | done |
| 2026-12-22 | Rev G.2 provisional frozen (e540b34, 23.82 kg bill) | done |
| 2026-12-22 | Rev G.2 rc1 frozen (47aba85, 24.07 kg bill) | done |
| 2026-12-22 | Rev G.2 rc2c frozen (docs/revG/REV_G2_RC2.md) | done |
| 2026-12-22 | Rev G.2 rc5 frozen (7965e52, 23.85 kg bill) | done |
| 2026-12-22 | Rev G.2 rc6 frozen (07e3ac5, 23.998 kg bill) | done |
| 2026-12-22 | Rev G.2 rc7 frozen (f0333e1, 23.133 kg bill) | done |
| 2026-12-23 | Rev G.2 rc8 FINAL (PR #121, 23.151 kg bill) | done |
| 2026-12-30 | Rev F mass closed under 55 lb with margin (estimate) | planned |
| 2027-01-16 | Configuration frozen, models verified | planned |
| 2027-01-16 | Rev E package complete (superseded by Rev F package, M12) | planned |
| 2027-01-16 | Rev F build-ready package complete (estimate) | planned |
| 2027-03-13 | Engine tests done: thrust margin confirmed or redesign [superseded by Rev F program estimate] | cancelled |
| 2027-03-13 | Design release (drawings, BOM, POs) (P50 estimate; P80 2027-04-01) | planned |
| 2027-05-15 | Airframe ready for flight [superseded by Rev F program estimate] | cancelled |
| 2027-06-30 | Supersonic flight attempt window closes (estimate) [superseded by Rev F program estimate] | cancelled |
| 2027-07-05 | Engine on hand (P50 estimate; P80 2027-08-06) | planned |
| 2027-08-09 | Rig Phase A complete, engine accepted (P50 estimate; P80 2027-09-16) | planned |
| 2028-03-01 | Gate A: burner bench decision (P50 estimate; P80 2028-09-05) | planned |
| 2028-06-22 | Gate B: rating test decision (P50 estimate; P80 2028-12-23) | planned |
| 2029-06-13 | Airframe structures proof-tested (P50 estimate; P80 2030-01-25) | planned |
| 2029-12-26 | Ground tests complete, aircraft ready (P50 estimate; P80 2030-09-29) | planned |
| 2031-01-16 | Boom attempt flown or program ended (P50 estimate; P80 2032-01-09) | planned |
| 2031-03-11 | Flight campaign through dash build-up (S0-S7) (P50 estimate; P80 2032-01-22) | planned |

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
| T15 | Rev E: canard-delta configuration, wake, S&C, SAS, report | 2026-12-13 | 2026-12-14 | `████████░░` 85 % | on-hold | T23 | - |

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
| T31 | Refined full-aircraft 3-D CFD (second order, trimmed fin) | 2026-12-13 | 2026-12-30 | `█████░░░░░` 50 % | on-hold | T23 | - |
| T32 | S&C model: derivatives, trim, SAS design inputs | 2026-12-13 | 2027-01-09 | `██████░░░░` 60 % | on-hold | T30 | - |
| T33 | FEA rerun for all structures (wing moved, new loads) | 2026-12-13 | 2027-01-09 | `████░░░░░░` 45 % | on-hold | T30 | - |
| T34 | Flutter: unsteady analysis and GVT plan | 2026-12-13 | 2027-01-23 | `█░░░░░░░░░` 10 % | on-hold | T33 | - |
| T35 | Engine installation: tail-cone envelope, heat shield, hot tailpipe | 2026-12-20 | 2027-01-16 | `░░░░░░░░░░` 0 % | planned | T23 | - |
| T36 | Per-component drawings, interfaces and BOM | 2027-01-09 | 2027-02-20 | `░░░░░░░░░░` 0 % | planned | T32, T33, T35 | - |
| T37 | Systems: avionics, SAS, air-data redundancy, failsafe, telemetry | 2027-01-16 | 2027-02-27 | `░░░░░░░░░░` 0 % | planned | T32 | - |
| T38 | Six-DOF simulation and Monte-Carlo (current design) | 2026-12-13 | 2027-02-13 | `███░░░░░░░` 30 % | on-hold | T32, T31 | - |
| T39 | Verify FreeCAD, XFLR5 and OpenVSP model imports | 2026-12-26 | 2027-01-05 | `░░░░░░░░░░` 0 % | planned | T30 | - |

**Test, build and flight**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| T40 | Thrust rig test plan | 2026-12-11 | 2026-12-12 | `██████████` 100 % | done | T11 | #3 |
| T41 | Engine purchase and thrust rig build | 2027-01-09 | 2027-02-20 | `░░░░░░░░░░` 0 % | cancelled | T40, T23 | - |
| T42 | Static thrust and ram-air engine tests | 2027-02-20 | 2027-03-13 | `░░░░░░░░░░` 0 % | cancelled | T41 | - |
| T43 | Airframe build (printing, composites, CNC) | 2027-02-20 | 2027-04-24 | `░░░░░░░░░░` 0 % | cancelled | T36 | - |
| T44 | Ground vibration test and systems integration | 2027-04-24 | 2027-05-15 | `░░░░░░░░░░` 0 % | cancelled | T43, T34, T37 | - |
| T45 | Range access, FAA path and flight cards | 2027-01-16 | 2027-04-24 | `░░░░░░░░░░` 0 % | cancelled | T02 | - |
| T46 | Envelope-expansion flight test at 4-5 km | 2027-05-15 | 2027-06-30 | `░░░░░░░░░░` 0 % | cancelled | T44, T45, T42 | - |

**Deliverables and reviews**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| T50 | NASA NTRS-style report, deck, HTML review, workbook (per revision) | 2026-12-11 | 2026-12-13 | `██████████` 100 % | done | - | #1, #3, #4, #5 |
| T51 | Hourly status updates to Benny | 2026-12-13 | 2027-06-30 | `█░░░░░░░░░` 10 % | in-progress | - | - |
| T52 | Gantt chart on GitHub Pages | 2026-12-13 | 2026-12-13 | `██████████` 100 % | done | - | - |
| T53 | Final design report, deck and models (Rev E package) | 2027-02-20 | 2027-03-13 | `░░░░░░░░░░` 0 % | planned | T36, T38 | - |
| T54 | README: project status and schedule (generated from schedule.json) | 2026-12-13 | 2026-12-13 | `██████████` 100 % | done | T52 | - |

**Rev E parallel workstreams**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| W01 | Stability and control: derivatives, trim, static margin vs Mach | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | T30 | #12 |
| W02 | SAS: pitch SAS and yaw damper design, servo bandwidth | 2026-12-18 | 2027-01-16 | `██████████` 100 % | done | W01 | #38 |
| W03 | 3-D CFD of Rev E (canard-delta), second order | 2026-12-18 | 2027-01-02 | `██████████` 97 % | on-hold | T30 | #34 |
| W04 | DUST vortex-particle model and results | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | T30 | #20 |
| W05 | Parametric aero model: drag polar, lift curve, wake (fast) | 2026-12-18 | 2027-01-02 | `████████░░` 85 % | on-hold | T30 | #30, #45 |
| W06 | Propulsion: engine model, thrust vs Mach and altitude | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | T30 | #18 |
| W07 | Inlet and nozzle: pitot inlet, duct, tail-cone envelope | 2026-12-18 | 2027-01-16 | `████████░░` 80 % | on-hold | T30, W06 | #27 |
| W08 | Mass and CG: roll-up, margin recovery | 2026-12-18 | 2027-01-02 | `██████████` 100 % | done | T30 | #17 |
| W09 | Wing structure: FEA, skins, spars, loads | 2026-12-18 | 2027-01-09 | `█████████░` 90 % | on-hold | T30 | #26, #43 |
| W10 | Canard structure: FEA, hinge moments, actuator loads | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | T30 | #35 |
| W11 | Fuselage structure: FEA, inlet and engine mounts | 2026-12-18 | 2027-01-16 | `██████████` 100 % | done | T30, W07 | #23 |
| W12 | Fin structure: FEA and flutter screen | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | T30 | #28 |
| W13 | Flutter: unsteady analysis for wing, canard, fin | 2026-12-18 | 2027-01-23 | `██████████` 100 % | done | W09, W10, W12 | #24 |
| W14 | Landing gear and launch: gear/skid, rail or cradle | 2026-12-18 | 2027-01-23 | `██████████` 100 % | done | T30 | #22 |
| W15 | Avionics: flight computer, air data redundancy, telemetry, failsafe | 2026-12-18 | 2027-02-06 | `█████████░` 90 % | on-hold | W02 | #21, #39 |
| W16 | Fuel system: tanks, transfer for CG, feed to engine | 2026-12-18 | 2027-01-23 | `██████████` 100 % | done | W01, W06 | #25 |
| W17 | OpenVSP master model and cross-linked parametric source | 2026-12-18 | 2027-01-09 | `██████████` 95 % | on-hold | T30 | #14, #32 |
| W18 | Test plan: thrust rig, ground tests, flight cards | 2026-12-18 | 2027-01-30 | `██████████` 100 % | done | T30 | #19 |
| W19 | Deliverables: Rev E report, deck, workbook, HTML review | 2026-12-18 | 2027-01-16 | `██████████` 95 % | on-hold | T30 | #15, #31 |
| W20 | Boom compliance: matrix, M&V protocol, 14 CFR path | 2026-12-18 | 2027-01-23 | `██████████` 100 % | done | T30 | #19 |
| W21 | Mission fuel and performance | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | W06, W08 | #37 |
| W22 | Flutter verification with doublet-lattice | 2026-12-18 | 2027-01-09 | `██████████` 100 % | done | W13 | #46 |
| W23 | Structural joints and hot-zone fittings | 2026-12-18 | 2027-01-16 | `██████████` 100 % | done | W11, W09, W10, W12 | #41 |
| W24 | Manufacturing plan, costed BOM and schedule | 2026-12-18 | 2026-12-18 | `██████████` 100 % | done | W17 | #33 |
| W25 | Outboard tip fins vs centre fin: roll authority trade | 2026-12-18 | 2027-01-09 | `██████████` 95 % | on-hold | W12, W02 | #40 |
| W26 | Rev E.4 integration: tip-fin baseline, dash limit, chapter rebuild | 2026-12-18 | 2026-12-20 | `████████░░` 85 % | on-hold | W25, W15, W09 | #12 |
| W27 | Boom mass-cap clarification memo and draft waiver request | 2026-12-18 | 2026-12-18 | `██████████` 100 % | done | W20, W08 | #57 |

**Rev F: build-ready package (restart 2026-12-21)**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| F01 | Close mass under 55 lb as Rev F integration | 2026-12-21 | 2026-12-26 | `██████████` 100 % | done | - | #74, #114, #121 |
| F02 | Merge workstreams into one baseline | 2026-12-21 | 2026-12-24 | `██████████` 100 % | done | - | #75 |
| F03 | Lighten wing, fuselage and joints | 2026-12-21 | 2026-12-26 | `█████████░` 90 % | in-progress | F01 | #76 |
| F04 | Lighten avionics, servos and power | 2026-12-21 | 2026-12-26 | `██████████` 100 % | done | F01 | #78 |
| F05 | Design lightest retractable landing gear | 2026-12-21 | 2026-12-26 | `██████████` 100 % | done | F01 | #76, #81, #96, #121, #123, #124, #133 |
| F06 | Converge transonic and low-speed CFD | 2026-12-21 | 2026-12-30 | `██████████` 100 % | done | - | #91, #92, #95, #96 |
| F07 | Build six-DOF flight simulation | 2026-12-21 | 2026-12-31 | `██████████` 100 % | done | F06 | #80, #132, #134, #145 |
| F08 | Build CAD assembly and drawing set | 2026-12-21 | 2027-01-02 | `██████████` 100 % | done | F02 | #77 |
| F09 | Design thrust rig and engine tests | 2026-12-21 | 2026-12-28 | `████████░░` 75 % | in-progress | - | #82, #92 |
| F10 | Chapter reruns on the frozen Rev F | 2026-12-31 | 2027-01-06 | `░░░░░░░░░░` 0 % | planned | F01, F02, F03, F04, F05, F06 | - |
| F11 | Manufacturing and build procedures | 2027-01-02 | 2027-01-09 | `░░░░░░░░░░` 0 % | planned | F08, F10 | - |
| F12 | Flight test plan | 2027-01-02 | 2027-01-09 | `██████░░░░` 60 % | in-progress | F07, F09, F10 | #89 |
| F13 | Integrated report (NTRS style) | 2027-01-06 | 2027-01-13 | `██░░░░░░░░` 25 % | planned | F10, F16 | #87 |
| F14 | Design review deck | 2027-01-09 | 2027-01-14 | `██░░░░░░░░` 25 % | planned | F13 | #87 |
| F15 | Workbook and interactive review site | 2027-01-09 | 2027-01-16 | `░░░░░░░░░░` 0 % | planned | F13, F11, F12 | - |
| F16 | Estimate program cost and schedule (team of 3) | 2026-12-21 | 2027-01-09 | `██████████` 100 % | done | F01 | #84, #136 |
| F17 | Assemble detailed design package (HTML master and sub-sections, NTRS-style report, sectioned deck) | 2026-12-21 | 2027-01-16 | `█████████░` 92 % | in-progress | F01 | #87, #101, #104, #106, #118 |
| F18 | Run low-speed canard and takeoff CFD | 2026-12-22 | 2026-12-31 | `██████████` 100 % | done | F06 | #95 |
| F19 | Architecture-level mass closure study | 2026-12-22 | 2026-12-31 | `░░░░░░░░░░` 5 % | in-progress | F01 | - |
| F20 | Design custom lightweight engine | 2026-12-21 | 2027-01-09 | `█████████░` 88 % | in-progress | F01, F09 | #92 |
| F21 | Invent ways to hit 55 lb (Rev G concept) | 2026-12-21 | 2027-01-09 | `██████████` 100 % | done | F01 | #91 |
| F22 | Rev G.0 parameters and analysis chain | 2026-12-22 | 2027-01-09 | `█████████░` 92 % | in-progress | F21 | #77, #96 |
| F23 | Fly high-altitude dash and return | 2026-12-22 | 2027-01-09 | `██████████` 100 % | done | F07, F21 | - |
| F24 | Cut transonic drag with CFD experiments | 2026-12-22 | 2027-01-02 | `██████████` 100 % | done | F06 | #100 |
| F25 | Prove wing-root wheel well structure | 2026-12-22 | 2027-01-09 | `██████████` 100 % | done | F05, F03 | #76, #115 |
| F26 | Check gear pivot and fin-zone structure | 2026-12-22 | 2027-01-09 | `██████████` 100 % | done | F25 | #76, #117 |
| F27 | Check belly gear structure and mechanism | 2026-12-23 | 2027-01-09 | `██████████` 100 % | done | F05 | #123, #124 |
| F28 | Low-speed CFD of the gear fairing, flare retune, dead-stick pattern | 2026-12-22 | 2027-01-09 | `████░░░░░░` 40 % | in-progress | F01, F07 | #144, #145 |

**Program estimate: build and test (ESTIMATE, PR #136, rc8, team of 3 at 20 h/week, option G-F: full test, 2 airframes)**

| ID | Task | Start | End | Progress | Status | Depends on | PRs |
|---|---|---|---|---|---|---|---|
| P-WP1 | Design release (estimate) | 2026-12-28 | 2027-03-13 | `░░░░░░░░░░` 0 % | planned | F01 | #136 |
| P-WP2 | Procurement (estimate) | 2027-03-15 | 2027-07-05 | `░░░░░░░░░░` 0 % | planned | P-WP1 | #136 |
| P-WP3 | Regulatory (estimate) | 2027-01-11 | 2027-10-25 | `░░░░░░░░░░` 0 % | planned | P-WP1 | #136 |
| P-WP4 | Tooling (estimate) | 2027-03-15 | 2028-06-18 | `░░░░░░░░░░` 0 % | planned | P-WP1, P-WP2 | #136 |
| P-WP5 | Thrust rig (estimate) | 2027-04-26 | 2027-08-09 | `░░░░░░░░░░` 0 % | planned | P-WP2 | #136 |
| P-WP6 | P550 dash reheat (estimate) | 2027-08-13 | 2028-06-22 | `░░░░░░░░░░` 0 % | planned | P-WP2, P-WP5 | #136 |
| P-WP7 | Airframe build (estimate) | 2028-08-14 | 2029-06-19 | `░░░░░░░░░░` 0 % | planned | P-WP2, P-WP4, P-WP6 | #136 |
| P-WP8 | Systems (estimate) | 2027-05-10 | 2029-09-04 | `░░░░░░░░░░` 0 % | planned | P-WP2, P-WP7 | #136 |
| P-WP9 | Ground test (estimate) | 2028-06-19 | 2029-12-26 | `░░░░░░░░░░` 0 % | planned | P-WP3, P-WP4, P-WP5, P-WP6, P-WP7, P-WP8 | #136 |
| P-WP10 | Flight test (estimate) | 2029-12-28 | 2031-05-16 | `░░░░░░░░░░` 0 % | planned | P-WP9 | #136 |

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
| R10 | Rev E mass over the cap | high / high | Decided (D14): check the Boom rule and seek a waiver; design continues at about 25.5 kg. Benny to send the PR #57 draft. Further mass recovery continues in parallel. Waiver email sent by Benny 2026-12-18; awaiting Boom reply. |
| R11 | Flutter needs mass balance weights | medium / medium | Balance weights (44 g/elevon panel, 105 g rudder), doublet-lattice check, GVT (T44). |
| R12 | Duct loss lowers thrust-to-drag | high / medium | Short 2.0 in throat (+21 N), rig measurement of engine-face total pressure. |
| R13 | Static margin calibration (closed) | low / low | Keep SAS robust over the SM family; re-check after the full CFD sweep. |
| R14 | Tip-fin drag and weak roll hold at dash | medium / medium | Thin fins to 3.5% t/c (CFD check pending), second elevon servo, corrected CFD tip-fin baseline. |
| R15 | Directional stability and rudder (closed) | low / low | Keep SAS yaw margins in the Rev E.5 chain. |
| R16 | Canard lift at dash far below the model | medium / medium | Canard run on the winner geometry, re-calibrate aero model, re-run trim and roll. |
| R17 | Landing static margin: model vs CFD (now believed about +42%) | medium / medium | Low-Mach CFD (M0.6, M0.3) alpha sweep on the winner geometry; then re-calibrate and consider moving the wing aft or shrinking the canard. |
| R18 | Landing approach speed about 144 kt at +42% static margin | high / medium | Wing-forward trade (case A1, planform translated forward, fins move with it) is in work to cut the margin; check Cn_beta/SAS closure and wave drag on the shifted geometry before adopting. |
| R19 | Concurrent-environment limit (about six) paces wave 1 | high / medium | Sequence by critical path (mass closure first), free slots as threads finish. |
| R20 | Mission fuel 5.5 kg needed vs 4.5 kg tank | high / high | Repackage tank in layout study; trim mission profile. |
| R21 | Liftoff about 160 kt | high / high | Takeoff study in six-DOF (F07); rotation and flap options. |
| R22 | Landing roll 1,500-2,400 ft without chute | medium / high | Brake and runway length study; chute option. |
| R23 | MTOW 3.6 lb over the 55 lb rule | low / high | Continue weight cuts (F01, F03, F04); no Boom waiver contact. |
| R24 | ER-150 retracts rated 20 kg vs 22.9 kg landing mass | medium / medium | Gear loads review in F05; stronger COTS or reduced landing mass. |
| R25 | Dry engine dash probability only 37 % | high / high | Thrust rig (F09), reheat option B, architecture mass study (F19). |
| R26 | Engine-bay skin 258-341 C in still air | high / medium | Ground-run cooling fan is mandatory (F09, F12). |
| R27 | Thin structural margins: fin bond, canard bearing, slip joint | medium / high | Finish structure checks (F03); proof tests. |
| R28 | Reheat gain and 6 % rpm rating unmeasured | high / high | Gate A burner bench test and Gate B rating test (PR #92). |
| R29 | P550 wheel burst margin unknown | medium / high | Gate B rating test; vendor consultation; containment. |
| R30 | Rev G resize drag saving unconfirmed | high / high | CFD at Rev G geometry, M1.05 (F06). |
| R31 | Landing from high altitude not reliable in the sim | medium / high | Dash-and-return study (F23). |
| R32 | Flight above 18,000 ft needs a range and 20 km links | high / high | Range access and FAA path (T45); link design in avionics. |
| R33 | Joint dash, mass and fuel probability 30-47 % per attempt on rc6 | medium / high | Book drag cuts after structure pricing (F24); rc6 successor; thrust rig and Gate A and B tests (R28). |
| R34 | Touchdown speed and strip length without chute | high / medium | Range and site selection (T45); chute carried. |
| R35 | Canard saturates near alpha 12 on landing trim | medium / medium | Checked in the six-DOF (F07); alpha limiter and 14 deg limiter. |
| R36 | Main-gear fairing neutral-point shift (fix found: gear d2) | low / medium | Model d2 in CAD, run dash drag CFD; rc6 waits on both. Aft surface no longer needed. |
| R37 | Custom skew-axis retract unit is a new development item | medium / medium | Three-coupon proof test as a gate (F25); belly stowage fallback. |
| R38 | ABM-1 tail growth not yet in skin or CFD (+10 N placeholder) | low / medium | Add ABM-1 tail growth to skin and CFD in the next rerun. |
| R39 | Gear fairing dash drag (low: d3h6 +12.6 N true-skin CFD, +20 N booked) | low / medium | Finish cross-checks; low-speed CFD of the fairing; belly c2 kept as fallback only. |
| R40 | MR1 fuel-side skim leak | medium / medium | Leak coupon test before MR1 installation (F03, mfg plan). |
| R41 | Engine loss at dash and reheat flameout: autopilot cannot recover | medium / high | New flight-code requirements (reheat light-off at about M0.95, flameout and engine-out handling); rerun in six-DOF. |
| R42 | Elevon reflex servo and hinge load at 8 deg; moderate turbulence no-fly | medium / medium | Check servo/hinge loads (avionics and structure); define operating limits in the flight test plan; design the dead-stick pattern (F28). |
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
