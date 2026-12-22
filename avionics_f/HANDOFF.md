# Rev F avionics, servos and power: handoff (2026-12-22)
Branch claude/project-thread-wsu5dl (base claude/project-thread-u3c10t). Everything in `avionics_f/`; no other workstream file edited (bom.py untouched).
Run: `python3 avionics_f/src/levers.py; python3 avionics_f/src/report.py` (needs numpy, matplotlib, openpyxl; report.py imports build.py which writes workbook, WIRING/PARTS/BENCH md, figures). Data tables in `src/data.py`, model in `src/model.py`, levers/harness/power in `src/levers.py`.
Outputs: `SSRC1_RevF_Avionics_Report.html` (branded), `SSRC1_RevF_Avionics_Workbook.xlsx`, `WIRING.md`, `PARTS.md`, `BENCH_TESTS.md`, `PACKAGING.md`, `out/levers.json`, `out/packaging.json`.
## Results vs Rev E.6 Y-rows (2.178 kg)
Gross levers -1.108 kg: L1 servos to 9imod BLS-HV70KG, canard split into one per panel (-0.478), L2 packs 2x7S P28A to 2x3S1P Samsung 35E on a 12 V bus (-0.348), L2b BECs (-0.016), L3 GNSS to 2x Matek SAM-M10Q (-0.101), L4 Y05 hardware double count (-0.060), L5 elevon lead (-0.088, pending DLM rerun), L6 Cube mini carrier (-0.020), L6b +0.003. Harness bottom-up +0.361 kg gross (not in bill; Rev F mass thread books +0.16 net after P05/G11). My runs exclude engine power/starter and gear wiring, so overlap with P05/G11 is only H15 (about 0.015 kg).
## Key non-obvious findings
- Pack energy: need 29.9 Wh per pack alone (47.8 W x 25 min x 1.5); 3S1P 35E usable 33.0 Wh (margin 1.10); P28A 3S1P only 27.2 (0.91, fails). HV70 idle spec 0.4 A each dominates power (about 19 W idle for four).
- DA 15-N outboard holds only 2.2 deg at 50 kPa worst case (needs 3).
- Packaging: skin-to-duct gap 12 mm. The canard single shaft cannot cross the 82 mm duct: split to one servo per panel in side pods. Ventral pod x 0.40-0.92 m recommended (FC 24 mm proud, packs 12 mm proud, 70 mm wide), 10-22 N drag ASSUMED, CFD needed. Installed volume 380 cm3 (0.30 kg fuel equivalent if taken from the annulus).
- Wing thickness at the inboard elevon (y 0.15 m) is 16.5 mm; HV70 20 mm needs a 3.5 mm blister.
## Open
HV70 backlash/stiffness/idle current (BT-01..05); pack sag at 11 A on an 8 A cell; Cube mini-carrier and BEC masses; L5 DLM rerun; pod CFD and pack thermal; connector dash numbers (micro-D, ELRS RX part availability); Boom M&V GNSS rate; thresholds in the FMEA are ASSUMED (HIL). Reports/chapters for deliver pipeline not wired (no chapter.json).
