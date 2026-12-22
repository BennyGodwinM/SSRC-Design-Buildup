# Rev E vertical fin and rudder (workstream "Size Rev E fin structure")

Branch `claude/project-thread-nta1f9`, stacked on PR #12 (Rev E). Own folder only; no existing file was edited.
Run from the repo root with `PYTHONPATH=src`:

| Step | Command | Output |
|---|---|---|
| Sideslip CFD (M1.1, 3 km, beta 3 deg, ~30 min on 4 cores, needs `apt install openfoam`) | `python3 fin/cfd_beta.py revE_b3 3.0` | `results/cfd_beta.json` |
| Calibrate yaw model to CFD | `python3 -m fin.calibrate` | `results/calibration.json` |
| Directional sizing, crosswind, area/AR sweep | `python3 fin/sizing.py` | `results/sizing.json` |
| Loads, layup, margins, hinge moment, servo | `python3 fin/structure.py` | `results/structure.json` |
| Shell FEA: modes, installed-root sweep, cap trade (needs `ccx`) | `python3 -m fin.fea` | `results/fea.json`, `fea_installed.json` |
| Root bolts and joint stiffness | `python3 -m fin.attach` | `results/attach.json` |
| CAD (STEP/STL) | `python3 -m fin.cad` | `cad/`, `results/geometry.json` |
| Figures, chapter | `python3 -m fin.figs; python3 -m fin.build_chapter` | `figs/`, `chapter.json` |

Yaw SAS gains came from `ssrc.reve_analysis.lat_sas` (`results/yaw_sas.json`).

## Requirements used
R1 Cn_beta >= 0.10 per rad over the envelope (CFD-calibrated body term). R2 Dutch roll closed-loop zeta >= 0.3. R3 15 kt crosswind at approach with <= 50 % of rudder travel.
R4 Strength: ultimate = 1.5 x limit, margin of safety >= 0 (target 0.2 in sizing). R5 Flutter screen ratio >= 1.30 and installed first mode >= 67 Hz (Flutter thread, PR #24).
R6 Servo torque >= 2 x limit hinge moment.

## Key results
Fin 0.11 m2 (1.18 ft2) AR 2.4 kept. Dash Cn_beta 0.59 (CFD) vs 0.93 (model). Structure 0.685 kg + two servos 0.166 kg. Installed f1 >= 67 Hz needs root K >= 9.6 kN m/rad; design K >= 13 kN m/rad.
Details and every assumption: `chapter.json` (`body_md`, `open_items`). Material allowables, bolt stiffness, rudder hinge relief factors are ASSUMED.

## Outboard fins and roll authority (2026-12-18 follow-up)
Chapter `fintips/chapter.json`. Run: `python3 -m fin.tipfins` (layouts at equal Cn_beta), `python3 -m fin.tipfin_struct` (structure, flutter, mass, drag), `python3 -m fin.centre_scan`, `python3 -m fin.tip_figs` (figures + chapter). `TIPFIN_KUP=1.0 TIPFIN_OUT=tipfins_kup1.json python3 -m fin.tipfins` for the endplate-factor sensitivity.

## Baseline tip-fin system
`tipbase.py` (sizing, clearance), `tipbase_struct.py` (fin structure/mass), `tipwing_fea.py` (coupled wing+fin FE), `tipbase_report.py` (params overlay, figures, finbase/chapter.json). Overlay: `params/tipfins.json`.
