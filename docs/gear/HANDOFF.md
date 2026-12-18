# Gear workstream handoff (branch claude/project-thread-rrsxq7, stacked on PR #12 branch claude/project-thread-7fbkyc)

Run from `src/` with `PYTHONPATH=.`: `python3 -m ssrc.gear.analyze` (all analyses, ~15 s, needs scipy, cadquery, ccx), then `python3 -m ssrc.gear.figs`, `python3 -m ssrc.gear.report`.
Inputs: `src/ssrc/gear/gear_params.json` (all ASSUMED values flagged) + live Rev E mass/aero (`ssrc.reve`). Outputs: `analysis/gear/*.json`, `params/gear.json` (published numbers for other threads), `cad/gear/` (STEP/STL), `fea/gear/` (CalculiX), `docs/gear/gear_report.html`, `gear/chapter.json`.

Findings: engine fills the 8 mm shell, so any retract gear needs external bays (3 bays, ~16 lbf / 73 N drag at M1.1, 9,800 ft); fixed gear gives T/D 0.4-0.7 and is out. Gear mass bottom-up 1.69 kg (1.12-2.51) vs 0.65 kg allowance: mass cap broken unless offsets found. Tail scrape 19.3 deg at main 2.12 m, nose 0.80 m, centerline 0.30 m above ground. Nose lifts at 82 kt (canard +/-30 deg), liftoff 111 kt, 140 ft roll; landing at 12 deg is 106 kt, 1,185 ft on brakes, 556 ft with drag chute.
Open: replace Polhamus low-speed CL with the low-speed aero thread (PR #20), CFD of bays, landing trim at 18-20 deg, mechanism design, vendor tire/brake data, mass offsets (integration thread). FreeCAD import of STEP unverified.
