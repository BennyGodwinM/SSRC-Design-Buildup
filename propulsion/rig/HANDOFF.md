# Thrust rig and engine installation handoff (2026-12-22, propulsion/rig/)
Branch `claude/project-thread-8chx8u`, stacked on baseline PR #75 (`claude/project-thread-u3c10t`). Only `propulsion/rig/` is new; nothing else edited (bom.py untouched).

Run (repo root): `python3 propulsion/rig/rig_calc.py; python3 propulsion/rig/build_rig.py; python3 propulsion/rig/build_report_rig.py` (about 1 min; needs numpy scipy matplotlib openpyxl markdown).
Outputs: `SSRC1_RevE_Rig_and_Installation.html|md` (report with procedures, thresholds), `SSRC1_RevE_Rig_Workbook.xlsx` (parts list with formulas, data sheets A and B, decision thresholds, uncertainty), `figs/` (PNG+PDF drawings), `out/rig.json`, `out/costs.json`.

## Key results
- Stand: linear guides + 2 x Loadstar RAS1-500S in parallel, 162 Hz, 0.16 % uncertainty (1.8 N), cells 25 % loaded static, 37 % at B7.
- Aft Rev E tube is NOT the tail pipe. Jet needs a 0.5 m IN625 0.3 mm shroud, ID 125 mm, sized to the ideal fully expanded plume (111 mm max). A constant-area pipe near throat size would choke the engine nozzle. Shroud 0.50 kg. Hot section about 1.5 kg total, 0.6-0.9 kg above the bill rows (coordinator was told).
- Choked throat from deck: 4.04 in (102.6 mm), static NPR 1.84. Repo CAD jet radius 56 mm; measure the real exit (step A0).
- Thresholds (M1.1, 13,100 ft): T/D reaches 1.00 at -7.9 % net thrust or at a 695 C probe EGT cap; 1.4 N per K of EGT cap.
- Costs: Phase A $9.3k excl. engine (+25 % contingency), Phase B $15.1k + $32k for 130 kW air. Only 2 of 35 prices come from a vendor page.

## Caveats / open
- Engine length 0.55 m in Rev E CAD vs 444 mm in JetCat 2024 table; vendor drawing pages are images and could not be read. Clamp mount (friction, mu 0.2) is a hypothesis until the drawing shows casing wall and mount pads.
- Cell deflection, guide friction and HIWIN C rating are catalogue-style assumptions. Prices ESTIMATE except Loadstar and LabJack.
- Air supply for plenum points above B5 not sourced. Not yet tested: FreeCAD/STEP import (drawings are matplotlib PDFs, not CAD).
- This deck run uses Rev E duct recovery, so T/D differs slightly from analysis tables elsewhere.
