# Model map (Rev E baseline, merged 2026-12-22)

One command regenerates everything: `python3 tools/regen.py --list | --stage <name> | --fast | --all | --check`
(stages, commands and heavy flags are in `tools/regen.py`; commands come from each workstream's HANDOFF.md).
CI-style smoke check (no outputs written): `python3 tools/regen.py --check`.

## Source of truth and order
1. `params/ssrc1.json` (Rev A-D base) + the REVE spec in `src/ssrc/reve.py` -> `python3 -m ssrc.reve build` writes **`params/ssrc1_revE.json`**; `calibrate` adds `cfd_pitch_cal`. Build regenerates the file, so always build then calibrate.
2. Every other stage reads `params/ssrc1_revE.json`; stage `core` must run first. Mass: `src/ssrc/massprops/bom.py` is the only bill (do not copy it). Geometry for CAD/OpenVSP/FreeCAD: `geom/ssrc_master.json` (`src/ssrc/master/`, spec `docs/master/INTERFACE.md`).

## Ownership by workstream (folder / script / outputs / doc)
| Workstream | Folder, entry point | Outputs | Notes |
|---|---|---|---|
| Rev E core (VLM, S&C, perf, MC, closure) | `src/ssrc/reve*.py`, `vlm.py` | `analysis/revE_*.json`, `docs/revE/` | stage `core`; `reve_report/xlsx/deck` build the Rev E deliverables |
| Mass, CG, inertia | `src/ssrc/massprops/` | `massprops/`, `docs/massprops/`, `analysis/massprops_revE.json` | `docs/massprops/HANDOFF.md` |
| Master geometry / OpenVSP / FreeCAD | `src/ssrc/master/`, `geom/`, `freecad/` | `geom/ssrc_master.json` | `ssrc.master.check_regen` |
| Fast aero model | `src/ssrc/aerofast/`, `tests/aerofast/` | `docs/aerofast/` | PR #45 |
| 3-D CFD sweep | `cfd/revE_sweep/` | `cfd/revE_sweep/*` | heavy; feeds `analysis/revE_cfd_alpha.json` -> calibrate |
| Low-speed CFD / DUST | `src/ssrc/lowspeed/`, `lowspeed/` | `analysis/lowspeed/` | `lowspeed/HANDOFF.md` |
| SAS / flight control | `src/ssrc/sas/` | `sas/`, `docs/sas/` | `docs/sas/HANDOFF.md` |
| Aeroelastics (quasi-steady) | `aeroelastics/` | `analysis/aeroelastics/` | |
| Aeroelastics (DLM) | `aeroelastics/dlm/` | `REPORT_DLM.md`, `chapter.json` | PR #46 |
| Fin / tip fins | `fin/`, `finbase/`, `fintips/` | `params/tipfins.json` | `fin/HANDOFF.md` |
| Wing structure + FEA | `wingstruct/` | `wingstruct/out/`, `chapter.json` | heavy modal sweep |
| Canard structure/actuation | `src/ssrc/canard_act/`, `canard/` | `analysis/canard/` | |
| Fuselage structure | `fuselage/`, `src/ssrc/fus_*.py` | `fuselage/data/` | |
| Joints / hot-zone FEA | `joints/` | `joints/*` | heavy (ccx) |
| Inlet / nozzle | `inlet_nozzle/` | drawings IN-01..03, report | |
| Fuel and thermal | `fuel_thermal/` | `analysis/{fuel,thermal}*.json` | |
| Landing gear / takeoff | `src/ssrc/gear/`, `gear/` | `gear/` | |
| Propulsion (P1000 deck, rig plan) | `propulsion/` | `p1000_deck.xlsx`, rig plan | |
| Avionics | `avionics/` | `avionics/out/` | |
| Mission fuel/performance | `mission/` | `mission/*` | |
| Manufacturing / BOM cost | `mfg/` | `mfg/*` | |
| Flight test + compliance | `flighttest/` | `flighttest/*` | |
| Layout trade study | `trade/`, `src/ssrc/layout_trade.py` | `trade/` | Constraint-Optimization repo is the optimizer |
| Boom requirements/mass-cap memo | `docs/research/`, `docs/boom_mass_cap/` | memo | |
| Deliverables (report/deck/xlsx/HTML) | `deliver/` (PR #31 ingest), `docs/revE/` | `deliver/*` | chapters flagged "E.6 CHECK" need owner reruns |

## Legacy Rev A-D waterfall (still valid for `params/ssrc1.json`)
`python3 -m src.ssrc.build_all`: `design.py` -> `engine.py` -> `areaRule.py`, `aero.py` -> `mass.py` -> `stability.py` -> `sizing.py` -> `performance.py`, `sim.py` -> `montecarlo.py`; exports `export_cad/fea/openfoam/dust/asb.py`; `build_excel.py`, `build_report.py`, `build_deck.py`. Rev D studies: `aft_study.py`, `engine_study.py`, `revD_results.py`.

Not verified: FreeCAD macros, XFLR5/OpenVSP import where no binary was available (see docs/master/HANDOFF.md).
