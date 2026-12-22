# Program cost and schedule handoff (2026-12-22, cost/)
Branch `claude/project-thread-5oum2l`, stacked on baseline PR #75 (`claude/project-thread-u3c10t`). Everything is in `cost/`; no other file edited.

Run from repo root (needs numpy, matplotlib, openpyxl; about 45 s for 3,000 runs per option):
`python3 cost/build_cost.py 3000` then `python3 cost/build_report.py`.
Files: `data.py` (84-line BOM with vendor, part number, source URL, date, lead time, COTS flag, status; work packages/tasks; distributions), `model.py` (cost evaluator, resource-levelled weekly scheduler, Monte-Carlo, tornado), `build_xlsx.py` (workbook with live formulas), `build_report.py` (figures, HTML chapter, chapter.json).
Outputs: `SSRC1_RevF_Cost_Schedule.html`, `SSRC1_RevF_Cost_Schedule_Workbook.xlsx`, `chapter.json` (id `cost_schedule`), `figs/`, `out/results.json`, `out/schedule.json` (Gantt feed: per option tasks with start, finish P10/P50/P80, deterministic dates, dependencies, criticality; milestones), `out/mc_*.npz`.

## Results (option D-F, dry engine, full test, 3 people x 20 h/week)
Cost P50 $208k, P80 $223k (D-F). See report Sec. 10 for shortening plans (best: lean test, one airframe, COTS assemblies, outsourcing: about $180k P50, Aug 2028 P50). Sourced share of core bill by value 14 % (18 of 86 lines).
Schedule is crew-limited (hours per week drives the date, rho -0.70); at 40 h/week each D-F finishes 2028-04. Cost drivers: CLASS price level, flight-day cost, range fee, legal fee, ASSUMED lines, engine.

## Caveats
- Only 14 % of the core bill by value is SOURCED; about 48 % ASSUMED (flight operations, engine, Volz servos, rig air supply, oven). Engine $16k is an anchor-scaled guess (P300-PRO engine only $6,842).
- Prices fetched through a cache: some stamps are 1-2 days old; several sourced items showed sold out or last items.
- Labour hours, learning factor, crash/engine-loss probabilities, usable flight days per week, lead times, and airspace/range cost are judgement. Distribution shapes are triangular.
- Rev F.1 mass is 26.60 kg vs the 25.0 kg rule; redesign time is not in the schedule. No authorization route for supersonic flight at 4-5 km AGL; T08 models agreement lead 12-60 wk but cannot model a failed route.
- Deterministic Gantt is a single expected run; read the whiskers for spread. Task start in schedule.json is the median ready time.
- Quantities (prepreg, foam) use scaled areas (Inputs sheet); rerun after PR #74/#76 params change. Workbook formula totals use modal prices and differ from MC P50 by design (Cost_Summary note).
## Next
Replace CLASS/ASSUMED rows with quotes (engine, Volz DA 15, hot tubes, air supply, range, counsel); feed `out/schedule.json` to the Gantt; add chapter to the integrated report.
