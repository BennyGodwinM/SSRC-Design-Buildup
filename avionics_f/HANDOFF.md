# Rev F avionics, servos and power: handoff (2026-12-22)
Branch claude/project-thread-wsu5dl (base claude/project-thread-u3c10t). Everything in `avionics_f/`; no other workstream file edited (bom.py untouched).
Run: `python3 avionics_f/src/levers.py; python3 avionics_f/src/report.py` (needs numpy, matplotlib, openpyxl; report.py imports build.py which writes workbook, WIRING/PARTS/BENCH md, figures). Data tables in `src/data.py`, model in `src/model.py`, levers/harness/power in `src/levers.py`.
Outputs: `SSRC1_RevF_Avionics_Report.html` (branded), `SSRC1_RevF_Avionics_Workbook.xlsx`, `WIRING.md`, `PARTS.md`, `BENCH_TESTS.md`, `PACKAGING.md`, `out/levers.json`, `out/packaging.json`.
## Results vs Rev E.6 Y-rows (2.178 kg)
Update 2026-12-22 PM (FPV, COTS-first): gross -0.916 kg incl. FPV +0.060; harness +0.378 (H22/H23 for FPV); net -0.538 kg. Packs changed to 2x3S1P Molicel P42A (21700, 70 g, 4.0 Ah, 45 A): 0.243 kg each, usable 38.9 Wh vs 36.3 Wh needed (margin 1.07; 18650 options fail with FPV). L2 saving now -0.216. Pod volume 483 cm3 (0.39 kg fuel equivalent), packs 15 mm proud. FPV: DJI O4 Air Unit Pro dorsal, camera >= 1.10 m (canard in view, 0.25 m aft of canard TE), MSP OSD + ground instruments view (avionics_f/ground/instruments.py, demo fig3), link good ~4.7 km with 10 dB derate, frequency plan in report sec 9, COTS audit sec 10 (air-data node is the one non-COTS item).
Earlier first-pass numbers (superseded where above): gross -1.108 kg: L1 servos to 9imod BLS-HV70KG, canard split into one per panel (-0.478), L2 packs 2x7S P28A to 2x3S1P (superseded: P42A, -0.216), L2b BECs (-0.016), L3 GNSS to 2x Matek SAM-M10Q (-0.101), L4 Y05 hardware double count (-0.060), L5 elevon lead (-0.088, pending DLM rerun), L6 Cube mini carrier (-0.020), L6b +0.003. Harness bottom-up +0.361 kg gross (not in bill; Rev F mass thread books +0.16 net after P05/G11). My runs exclude engine power/starter and gear wiring, so overlap with P05/G11 is only H15 (about 0.015 kg).
## Key non-obvious findings
- Pack energy (with FPV): need 36.3 Wh per pack alone (58 W x 25 min x 1.5); 3S1P P42A usable 38.9 Wh (1.07); 35E 33.0 (0.91) and P28A 27.2 fail. HV70 idle spec 0.4 A each dominates power (about 19 W idle for four).
- DA 15-N outboard holds only 2.2 deg at 50 kPa worst case (needs 3).
- Packaging: skin-to-duct gap 12 mm. The canard single shaft cannot cross the 82 mm duct: split to one servo per panel in side pods. Ventral pod x 0.40-0.92 m recommended (FC 24 mm proud, packs 12 mm proud, 70 mm wide), 10-22 N drag ASSUMED, CFD needed. Installed volume 483 cm3 (0.39 kg fuel equivalent if taken from the annulus).
- Wing thickness at the inboard elevon (y 0.15 m) is 16.5 mm; HV70 20 mm needs a 3.5 mm blister.
## Open
HV70 backlash/stiffness/idle current (BT-01..05); pack sag at 11 A on an 8 A cell; Cube mini-carrier and BEC masses; L5 DLM rerun; pod CFD and pack thermal; connector dash numbers (micro-D, ELRS RX part availability); Boom M&V GNSS rate; thresholds in the FMEA are ASSUMED (HIL). Reports/chapters for deliver pipeline not wired (no chapter.json).

## Rev F.2 update (baseline b0fae18)
Run order: levers.py, fpv.py, f2.py, figs_f2.py, build.py, report.py, report_f2.py (all in avionics_f/src).
Outputs: SSRC1_RevF2_Avionics_Update.html, PARTS_F2.md (~$4,063; ~$1,262 sourced from pages), RANGE_TESTS.md (RT-01..06), workbook sheets Parts_F2/F2_canard/F2_engine_pack/F2_mass_rows/F2_savings/Range_tests, figs fig4-fig7.
Findings: canard 0.068 m2 -> two HV70 (one per panel, 12.7 N m, -0.104 kg vs one DA 26); engine supply option D (dedicated 4S1P P42A) preferred over shared 3S bus (E2 high risk, RT-06 decides); ER-200 needs 8 V buck (not chosen); harness 0.356 kg; F.2 avionics bill rows optimistic by +0.08 (E2) to +0.20 kg (D); further savings -0.194 kg low/med risk, -0.324 incl. high risk (A1-A9).
Open: HV70 backlash/idle current, pack margin 1.04, DJI 40 C skin limit, pod drag CFD, ER-200 current, 8 V buck part.

## Rev G.0 (6e808b9): see G0_AVIONICS.md
Engine control +0.395 (net +0.095 vs booked 0.30), links -0.150, engine pack P28A -0.096: net -0.151 vs bill; further savings -0.440 (-0.570 incl. high risk). Not rebuilt: workbook, F.2 HTML, wiring figures still F.2 (add J30-J32, nozzle servo, reheat pump). Next: update fig5 wiring for controller, bench tests for controller spin-up, overspeed trip, nozzle cycles, cold soak.
G.0 package: src/g0.py writes G0_package_dims.json, fig8/fig9, workbook sheets G0_*, SSRC1_RevG0_Avionics_Update.html. Avionics cannot go inside body (net gap 6-9 mm); option A ventral pod 92x22 mm, 6:1 ramps, or option B +24 mm swell; camera blister 26 mm x 9 mm. WIRING.md/fig5 not redrawn for J30-J32.

## G.2 rc6 (07e3ac5): see G2_RC6_AVIONICS.md, G2_AVIONICS_FIRM.md, G0_package_dims.json, out/g2set.json (src/g2set.py)
Ledger: book -0.116 gross, controller +0.060, rc6 rudders +0.080, three 8 V rails +0.055: net +0.079 kg heavier booked; credible -0.106 after bench. Gates: X10 backlash/stall/PWM travel/bandwidth/-10 C, elevon bay thickness at x 2.20, fin-root blister vs no rudder, elevon pitch authority at landing (else dual canard X10 +0.060). Not rebuilt: wiring figures, workbook (still F.2/G.0), PARTS_F2.md prices.

## rc7 (daec722): rudders deleted, see G2_RC7_SAS_REQUIREMENTS.md
Net avionics vs G.0 set 0.000 kg booked, -0.186 credible, -0.282 all gates. Context of this thread is nearly full: next owner should read HANDOFF, G2_RC7_SAS_REQUIREMENTS.md, G2_RC6_AVIONICS.md, G2_AVIONICS_FIRM.md, G0_package_dims.json and run src/g2set.py. Workbook, wiring figures and PARTS md are still F.2/G.0.

## rc8 flight-code requirements (2026-12-23)
G2_RC8_SAS_REQUIREMENTS.md (Rev B draft): R1 reheat light-off M0.95, 20 s limit, expiry abort; R2 flameout abort-to-idle (8/8 vs 1/8); R3 dead-stick pattern requirements (0/8 today; six-DOF validation list in the file); R4 canard jam (22/24). No mass or parts change; thresholds ASSUMED. Source reports: sixdof_g/REPORT_RC8_SIXDOF.md (PR #132). Workbook, wiring figures and PARTS md remain F.2/G.0.
