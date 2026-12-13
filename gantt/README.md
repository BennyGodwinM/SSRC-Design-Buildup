# SSRC-1 Gantt chart

Live site: https://bennygodwinm.github.io/SSRC-Design-Buildup/

All content comes from one file, `gantt/data/schedule.json`. The page (`gantt/index.html`) reads it in the browser, so updating the chart means editing that JSON only.

## How to update
1. Edit `gantt/data/schedule.json`:
   - Task progress: change `percent`, `status` (`done`, `in-progress`, `planned`, `on-hold`, `cancelled`), `start`/`end` (ISO dates), `notes`, `pr` (PR numbers), `deliverables` (repo paths or full URLs).
   - New task: add an object to `tasks` with a unique `id`, a `group`, and `deps` (ids of predecessors).
   - New decision, milestone, risk: append to `decisions`, `milestones`, `risks`. Tasks reference them by id.
   - Set `meta.updated` and `meta.status_date` (the red "today" line).
2. Run `python3 gantt/validate.py` (checks ids, dates, dependencies, cycles), then `python3 gantt/build_readme.py` to regenerate the root `README.md` status and schedule sections. Commit both files; CI fails if the README is stale.
3. Commit to `main`. The workflow `.github/workflows/pages.yml` validates and redeploys on every push that touches `gantt/`.

Dates after the status date are planning estimates. A task marked `done` must be 100 %.
