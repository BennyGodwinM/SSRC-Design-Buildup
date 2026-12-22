# Rev G concept (thread "Invent ways to hit 55 lb") handoff, 2026-12-22
Branch claude/project-thread-4s2e0y, base claude/project-thread-ayqwgu (Rev F.2, b0fae18). Everything in `invention/`; plus `mission/mission_model_hi.py` (copy of mission_model.py with tables to 10 km).
Report: `invention/SSRC1_RevG_Concept_Report.html` (also /mnt/project-files/invention/). Numbers: `invention/out/*.json`.

## Run (repo root; needs numpy scipy matplotlib)
PR #82 `propulsion/` is needed (p1000_deck, engine_uncertainty): `git archive origin/claude/project-thread-8chx8u propulsion | tar -x -C /tmp/p82; ln -s $PWD/src /tmp/p82/src; ln -s $PWD/analysis /tmp/p82/analysis`, then
`export SSRC_REV=F2 PROP82=/tmp/p82`; `python3 invention/dash_alt.py; python3 invention/rev_g.py; python3 invention/engine_alt.py; python3 invention/engine_spec.py; python3 invention/validate.py; python3 invention/figs.py; python3 invention/build_report.py`
(engine_alt reads invention/out/Clist_from_engine_survey.py, a copy of the candidate list in engine_survey/survey_calc.py). rev_g.py must run before engine_alt/engine_spec/figs. All run in under 2 min.

## Findings
- Dash altitude is the lever: P(T/D>=1, M1.1) 34 % (4 km) -> 98 % (7 km) -> 100 % (8 km), wide thrust prior; 95 % at 8 km with drag +10 %, 54 % with thrust -10 % and drag +10 %. Deck lapse within 3 % of rho^0.7; chain drag equals p ratio (a Re correction may add 3-6 %).
- Engine-off glide is only feasible from >= ~6 km (range 25-32 km from 7-9 km vs 15-18 km flown; 12 km vs 13 km at 4 km). Saves about 0.9 kg idle fuel; tank 5.20 -> 4.10 kg with ground idle 40 s and 30 s reserve.
- Rev G (P1000, all requirements): MTOW P50 25.78 kg (56.8 lb), P80 26.28, P(<=25.0) 8 %. Needs 0.78 kg more for P50, 1.28 for P80. Engine group -1 kg: 69 %; -2 kg: 99 %.
- Engine spec: at M1.1, 80 % dash needs 938/888/850 N static at 8/9/10 km. Bare engine <= 10.3 kg (P50), 9.8 (P80), 9.6 (P90) for MTOW 25.0.
- 2 x JetCat P550 (COTS): MTOW P50 25.6 kg, dash 78/91 % at 8/9 km. 2 x TJ40: 23.2 kg, 41/62 %.
- Rejected with analysis: dive/zoom-dive (rule 3.4), 10 m slack (dM 0.001), fin deletion + TVC (Munk pole 20-26 rad/s), EDF boost, structural batteries, denser fuel, assists (rule 3.1/3.2).
## Caveats
Lever probabilities and ranges (Table 6.1) are my judgement. Mission model burn (3.3-3.5 kg) vs six-DOF need (5.0-5.4 kg) unreconciled (~1.3 kg): baseline uses six-DOF. Mission model ignores M_climb/q_max knobs (profile fixed), so minimum-fuel climb is untested. Stability floor (1.7 kg fuel at crossing) is tight with a 4.1 kg tank. Mattingly/Raymer lapse and Munk factors are textbook, not retrieved; JetCat relight procedure not retrieved. mission/out/tables_hi.npz is a cache (not committed).
