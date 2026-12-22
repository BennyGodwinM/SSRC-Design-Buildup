# ABM-1 R-lite build pack (G.2 layout) · DRAFT · 2026-12-22
Layout (confirmed 10:27Z): engine exit plane x 1.85 m, diffuser 0.15 m, burner 0.40 m (Ø127 untapered), nozzle 0.17 m, module ends x 2.57 m. CAD adds 2 mm tail-skin radius over x 2.05-2.45 m as build tolerance (drawn clearance on the flat is 0.0 mm against the G.2 long OML table, +2.0 mm after that change). Configuration: 2000 K reheat, O6 (26 mm gutter + staged fuel), 8 % rating for the dash seconds (Gate B), Cv 0.99 nozzle; fallback 2100 K with tapered liner.
| File | Content |
|---|---|
| `10_MODULE_BUILD.md` | parts, dimensions, materials, gauges, assembly sequence, inspection |
| `20_RIG_BUILD.md` | throttled-inlet stand, plate sizes, channel list, calibration, what the stand cannot show |
| `30_GATE_A.md` | burner test matrix, data reduction, pass/amber/fail |
| `40_GATE_B.md` | stepped rating on the sacrificial engine, containment, proof test |
| `50_CONTROLLER.md` | reheat and rating controller requirements updated for R-lite |
| `60_BOM.csv` | rig + module bill of materials with price basis |
| `70_NOZZLE_CV_TEST.md` | low-cost cold-flow test that can prove the nozzle Cv at the flight pressure ratio (the stand cannot) |
Drawings: `figG1_g2_tail.png`, `figG2_details.png`, `../out/g2_profiles.csv`, `../out/geometry.json`. Verification: `../REPORT_ABM.md`, `../REPORT_ABM_R2.md`, `../REPORT_ABM_R3.md`.
**Status of numbers:** dimensions are design values; materials, gauges and prices are catalogue-class unless a line says "published". No vendor was contacted. Unproven items are listed at the end of each document. All dimensions in mm (inches in brackets where useful).
