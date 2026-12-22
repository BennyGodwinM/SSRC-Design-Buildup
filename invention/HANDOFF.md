# Rev G concept (thread "Invent ways to hit 55 lb") handoff, 2026-12-22
Branch claude/project-thread-4s2e0y, base claude/project-thread-ayqwgu (Rev F.2, b0fae18). Everything in `invention/`; plus `mission/mission_model_hi.py` (copy of mission_model.py with tables to 10 km).
Report: `invention/SSRC1_RevG_Concept_Report.html` (also /mnt/project-files/invention/). Numbers: `invention/out/*.json`.

## Run (repo root; needs numpy scipy matplotlib)
PR #82 `propulsion/` is needed (p1000_deck, engine_uncertainty): `git archive origin/claude/project-thread-8chx8u propulsion | tar -x -C /tmp/p82; ln -s $PWD/src /tmp/p82/src; ln -s $PWD/analysis /tmp/p82/analysis`, then
`export SSRC_REV=F2 PROP82=/tmp/p82`; `python3 invention/dash_alt.py; python3 invention/dash_mach.py; python3 invention/rev_g.py; python3 invention/engine_alt.py; python3 invention/engine_spec.py; python3 invention/validate.py; python3 invention/joint.py; python3 invention/figs.py; python3 invention/build_report.py`
(engine_alt reads invention/out/Clist_from_engine_survey.py, a copy of the candidate list in engine_survey/survey_calc.py). rev_g.py must run before engine_alt/engine_spec/figs. All run in under 2 min.

## Findings (v2, after Rev F owner review; v1 numbers superseded)
- Dash altitude is the lever: P(T/D>=1, M1.1) 32 % (4 km), 87 % (6 km), 99 % (7 km), 100 % (8 km), wide thrust prior; 99 % at 8 km with drag +6 %. Main chain reproduces T/D 1.09/1.19/1.30 at 4/6/8 km.
- Relight policy: relight at 2 km saves 0.45 kg of idle fuel (v1 said 0.88: its idle time after relight was inconsistent with the 17.5 m/s sink); 3 km or higher saves nothing. Dead-stick (never relit) saves 1.2 kg. Glide from 7-9 km reaches 25-32 km vs 15-18 km flown; from 4 km it fails.
- Rev G (P1000, all requirements, review-corrected levers, tracker levers counted once): relight A: tank 4.6 kg, MTOW P50 26.68 kg, P(<=25) 0 %; dead-stick B: tank 3.73 kg, P50 25.68, P(<=25) 11 %. Gap to P50 25.0: 1.7 kg (A), 0.7 kg (B).
- Joint P(mass<=25 & dash) (Table 5.3 / out/joint.json): P1000 8 km dead-stick 11 %; + M1.05 19 %; + uprate 6 km M1.05 27 %; thrust-matched 888 N / 8.9 kg engine at 9 km 80 %; 2 x TJ40 (OEM) 62 %; 2 x JetCat P550 19 %.
- Engine spec: bare engine <= 9.4 kg (relight) / 10.4 kg (dead-stick) for MTOW P50 25.0; 80 % dash needs 938/888/850 N static at 8/9/10 km.
- Second pass: dash Mach target (M1.03-1.05) worth 0.2-0.3 kg fuel and 4-5 % thrust (rule reading unverified); uprate k 1.12 (inferred from PR #92) lets the dash stay at 6 km; fuselage -0.2 m rejected (-0.10 kg, +11 % drag); low q at 8 km: control power x0.58, trim 2.5 deg, n_max 14 g; +0.19 kg high-altitude link/cold package carried.
- Removed after review: wheel-brake deletion, engine-casing-as-structure. Rejected with analysis: dive/zoom-dive, 10 m slack, fin deletion + TVC, EDF boost, structural batteries, denser fuel, assists.
## Caveats
Lever probabilities and ranges are my judgement. Mission model burn (3.3-3.5 kg) vs six-DOF need (5.0-5.4 kg) unreconciled (~1.3 kg): baseline uses six-DOF. Mission model ignores M_climb/q_max knobs. Stability floor (1.7 kg fuel at crossing) is below the floor with the dead-stick tank. Fuel for non-P1000 engines is SFC-scaled only (idle scales with core size: not modelled). Lapse and Munk factors are textbook, not retrieved; JetCat relight data not retrieved (reviewer quotes 6,000 m / 150 m/s). mission/out/tables_hi.npz is a cache (not committed). New scripts: dash_mach.py, joint.py (run after rev_g, engine_alt, dash_mach).

## Rounds 3-8 (P550 vehicle, drag shaping), see invention/p550/
Reports: REPORT_P550_{VEHICLE,CLOSEOUT,ROUND3,DRAG,BODY,INTERFERENCE,O1}.md and PROPOSAL_G2_SHAPING.md (latest, Euler-calibrated). Tools: `p550/` (prop550, mission550, closeout dash MC), `p550/areaRule.py` + `bodyopt.py` (axisymmetric von Karman, SM smoothing: SM25 matches axisym Euler, deltas x0.38), `p550/mc/` (Mach-cut on the 3-D OML STLs in /mnt/project-files/cadasm/g2/oml3d/long; needs pip trimesh manifold3d shapely networkx; `bodyfwd.py` CAD-frame optimiser with gear fairing). Needs worktree /tmp/gwt of origin/claude/project-thread-ayqwgu (src imports) and SSRC_REV=G2. Outputs `p550/out/`, tables in /mnt/project-files/invention/p550/bodyopt/. Open: Euler of 3-D E1 (fin sweep), E2 (thickness), 2.7 m body; the linear theory gives wing/fin ~0 N but CFD 73 N (nonlinear).
