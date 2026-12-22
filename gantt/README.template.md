# SSRC-1: supersonic RC plane design buildup

> **RESTARTED** 2026-12-21 (20:00 PT) after the 2026-12-18 pause. New goal: a full, build-ready detailed design package with MTOW under 55 lb (25 kg) and plenty of margin. Wave 1 (nine workstreams, group "Rev F") is running; wave 2 (chapter reruns, manufacturing, flight test plan, report, deck, workbook, review site) is planned. Old threads stay closed; their open tasks are shown on hold. Status refreshed hourly.

Design of a 25 kg (55 lb) air-breathing RC aircraft for the Boom Supersonic prize, taken from conceptual design to per-component design, test and flight. Chief engineer: Benny. Units: US customary with SI in parentheses in text; model code is SI.

**Live pages:** [Program Gantt](https://bennygodwinm.github.io/SSRC-Design-Buildup/) · [Layout trade study](https://bennygodwinm.github.io/SSRC-Design-Buildup/trade/) · [Concept wiki](https://bennygodwinm.github.io/SSRC-Design-Buildup/trade/wiki/) · [Rev E design: airplane page, slides, full report](https://bennygodwinm.github.io/SSRC-Design-Buildup/design/) (published from `deliver/site/` once the deliverables pipeline, draft PR #15, is merged; until then this link 404s)

> This README has two kinds of content. The **Status snapshot** and **Schedule** sections are generated from [`gantt/data/schedule.json`](gantt/data/schedule.json) by `python3 gantt/build_readme.py`; do not edit them by hand. Everything else lives in [`gantt/README.template.md`](gantt/README.template.md). See [Keeping this up to date](#keeping-this-up-to-date).

## Status snapshot

<!-- BEGIN GENERATED:status -->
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
