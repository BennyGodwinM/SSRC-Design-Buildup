# Assembly sequence and flight test plan (Rev F.2) — thread "Write flight test plan and assembly sequence"

Branch claude/project-thread-ekbak1, stacked on claude/project-thread-rvo7e9 (package PR #87). Everything in `flighttest_f/`.

## Deliverables (ingest into package sections 23 and 24)
- `sections/23_assembly.md` (id `assembly`, num 23A): tooling, COTS vs made, stages A1-A10, holds H1-H8, weigh-as-you-build (FIG 23.2), mass properties (CG, trifilar, pendulum), spares.
- `sections/24_flight_test.md` (id `flighttest`, num 24A): ladder G0-G10, bench/rig/GVT/gear/chute gates, taxi, first flight, wind limits, range in general terms, envelope map, flight cards, emergencies, data plan, risk register, campaign Monte-Carlo and tornado.
- Both use package directives (`::status`, `::fig base:flighttest_f/figs/...`); verified they parse with `package/lib/doc.load_section`, no missing refs. num is the string "23A"/"24A": change to ints or merge into 23/24 as the builder prefers. Existing 23/24 `::open GAP` lines are closed by these.
- `out/SSRC1_RevF2_Test_and_Assembly_Workbook.xlsx`: weigh log with GREEN/AMBER/RED formulas, risk register, MC inputs/results, tornado.
- `figs/` nine PNGs (light brand).

## Regenerate
`pip install matplotlib numpy scipy openpyxl`; from repo root `python3 flighttest_f/figs.py && python3 flighttest_f/build.py` (seconds). Templates in `templates/` hold the prose with `{{placeholders}}` from `out/results.json`; edit templates, not `sections/`. Inputs copied from branch claude/project-thread-ayqwgu (F.2) into `inputs/`.

## Caveats
- Every per-flight loss/repeat probability (mc.py STAGES), risk L/C score, gate limit, wind limit and the 0.35 flyable-days/week are ASSUMED proposals. Only P(dash) (revF2_mc.json, 4 km P_boom 92.5 %) and the bill masses are sourced.
- Wind/landing numbers, six-DOF liftoff speeds and the 37 % thrust prior are hand-typed from PR #80/#82 handoff prose (F.1), not F.2 reruns.
- Weigh stages are bill group masses (F.2 b0fae18), not part-level; part list awaits CAD. Fuel volume, engine length (0.55 vs 0.444 m) and ER-150 rating remain open items listed in 23A.10.
- Campaign MC has no common-cause failures, no seasons; 1-airframe median weeks look short only because campaigns end early.
- Structure layups/moulds are NOT duplicated (structure build thread). No outside contact (Boom) assumed anywhere. Range/airspace in general terms; Rev E flight-test PR found no known authorisation path for supersonic at 3-5 km AGL.
