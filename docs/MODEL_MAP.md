# Model map (waterfall from one parameter file)

`params/ssrc1.json` is the single source. Change it, then run `python3 -m src.ssrc.build_all`.

| Layer | Module / output | Depends on |
|---|---|---|
| Geometry | `design.py` | params |
| Propulsion | `engine.py` | params |
| Aero (drag, area rule, CLalpha) | `areaRule.py`, `aero.py` | geometry, engine |
| Mass and CG | `mass.py` | geometry, params |
| Stability and control | `stability.py` | geometry, aero, mass |
| Sizing | `sizing.py` | all above |
| Performance and dash sim | `performance.py`, `sim.py` | aero, engine, mass |
| Error model | `montecarlo.py` (analysis/montecarlo.json) | performance |
| CAD | `export_cad.py` -> cad/*.step, `freecad/ssrc1_build.FCMacro` (untested in FreeCAD) | geometry |
| FEA | `export_fea.py` -> fea/*.inp (CalculiX), analysis/fea_results.json | geometry, mass |
| CFD | `export_openfoam.py` (rhoCentralFoam, M1.2), `export_dust.py` (M0.3) | CAD/STL, geometry |
| Cross-checks | `export_asb.py` -> AVL, XFLR5 xml, OpenVSP script | geometry |
| Workbook | `build_excel.py` -> models/excel/SSRC1_Design_Workbook.xlsx | all JSON |
| Rev D aft-body study (body-fitted axisymmetric CFD) | `aft_study.py` -> analysis/aft_study.json; `cfd_fuselage_table.py` -> params cfd_fuselage | params (fuselage, engine.tail_gap, wall_extra_m, aft_shape_n) |
| Rev D engine study (reheat, larger engines) | `engine.py` (ab_T), `engine_study.py` -> analysis/engine_study.json | engine, mass, performance |
| Rev D results, text, figures | `revD_results.py` -> analysis/revD_results.json, `revD_text.py`, `figures_revD.py` | all above |
| Report, deck, HTML | `build_report.py`, `build_deck.py` | all |

Not verified: FreeCAD macro, XFLR5/OpenVSP import (no binaries available here).
