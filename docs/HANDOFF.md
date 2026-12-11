# SSRC-1 handoff (written 2026-12-11 ~08:45 UTC, thread "Define supersonic RC plane conceptual design")

## Goal and rules
Initial design of a supersonic RC plane for the **Boom Supersonic prize** (25 kg MTOW, air-breathing, true M>=1.0 for 5 s level/climbing, two flights same day, reciprocal headings, US persons). Benny (chief engineer) chose target **M1.2**, budget as a variable, all build methods. He wants: NTRS-style report, deck, Excel, OpenVSP/XFLR5/AVL/AeroSandbox models, CFD (OpenFOAM, DUST) with results, FreeCAD + FEA, parametric S&C and aero models, interactive HTML review, all citing sources, all driven from ONE parameter file. Context budget: keep each session < 300k tokens, hand off here.

## Single source of truth
`params/ssrc1.json` -> `src/ssrc/*` (Python package, run with `python3 -m ssrc.<module>` from `src/` or `python3 -m src.ssrc.<module>` from the repo root). Everything below is regenerated from it.

| Module | Purpose |
|---|---|
| `engine.py` | single-spool turbojet cycle model, calibrated to datasheet static point (JetCat P300/P400/P550/P1000, PBS TJ100) |
| `areaRule.py` | Mach-cut area-rule wave drag (Fourier/Ward), validated vs Sears-Haack |
| `design.py` | parametric geometry (fuselage radius knots, wing/tails, duct, inlet capture area) |
| `aero.py` | drag buildup (friction + wave + base + induced), lift slopes |
| `mass.py` | component mass/CG/inertia |
| `stability.py` | derivatives vs Mach, trim, hinge moment, 6-DOF linear modes |
| `sizing.py`, `opt.py` | empennage/wing-position sizing; fuselage optimisation (opt.py is exploratory, results hand-frozen into params) |
| `performance.py` | max level Mach vs altitude, acceleration run, mission fuel |
| `sim.py`, `montecarlo.py` | 3-DOF dash sim with altitude hold; Monte-Carlo error model |
| `export_cad.py` (CadQuery STEP/STL), `export_asb.py` (OpenVSP script/XFLR5/AVL + AeroSandbox cross-check), `export_openfoam.py`, `export_fea.py` (CalculiX), `build_excel.py`, `figures.py` | generators |

## Frozen baseline (SSRC-1)
Single JetCat P1000-class turbojet (1100 N static), nose pitot inlet, L = 2.8 m, clipped-delta wing 0.17 m^2, all-moving tail 0.112 m^2, single fin 0.124 m^2 (AR 2.18), rail/cradle launch + belly skid (Option B), test altitude 3,000 m. Model results: max level Mach 1.31 at 3 km (1.16 with a 15 % margin); T/D at M1.2 = 1.12, at M1.1 = 1.24; mass **25.55 kg vs 24.9 kg cap (-0.65 kg)**, candidates worth +1.2 kg listed on the Mass sheet; fuel 3.75 kg; supersonic needs ~12 km straight track.

## Honest caveats to carry forward
- Drag/thrust/derivatives are first-order models (+/-15-25 %). AeroSandbox AeroBuildup disagrees strongly supersonically (CD0 ~2x, CLalpha ~0.5x); we count inlet capture area as removed from the wave-drag area, which AeroBuildup does not. Report both.
- Engine thrust vs Mach/altitude is cycle-model only; no hobby-turbojet flight data exist. Altitude benefit is a model prediction.
- Boom's M&V protocol (1.02 indicated) is unverified; rail-launch cradle legality unverified (Boom must confirm).
- Regulatory path (14 CFR 91.817/818, 55 lb line, range access) is the least-resolved risk. Research in `docs/research/`.
- Fin flutter risk (first bending 64 Hz at 3.5 % t/c; baseline now 4.5 %); SAS mandatory (pitch/yaw damping ~0.1 transonic).
- DUST was NOT run unless noted in the report (needs build from source; see report Sec. on CFD).

## Next steps
1. Phase 3 engine/inlet: ram-air engine test, inlet CFD, thrust-vs-Mach measurement; resolve AeroBuildup vs area-rule drag gap with a body-with-inlet CFD.
2. Phase 4: flutter analysis with unsteady aero, GVT plan, mass reduction to close -0.65 kg.
3. Phase 5: SAS design, air-data redundancy, range/FAA plan.
4. Phase 6: per-component drawings, BOM; Phase 7 test cards.

## Update 2026-12-11 ~10:20 UTC
- Done: report PDF (docs/report), deck (docs/deck), HTML review (docs/review, artifact published), workbook rebuilt, MC merged (1-2 km N=40, 3-4 km N=24), docs/MODEL_MAP.md.
- OpenFOAM M1.2 (first-order, 10 ms, forces via foamToVTK+pyvista in analysis/cfd_results.json): 2164 N vs 345 N area-rule. Upper bound (blunt equivalent nose, first-order, coarse), NOT validation; top open aero risk. Next: sharp-lip open-inlet body, second-order (vanLeer hit FPE), refinement study.
- Background jobs die when the turn ends: run long jobs in foreground (timeout <= 590 s) and restart from latest time.
- Not verified: FreeCAD macro, XFLR5/OpenVSP imports, 3D render (no GL).

## Approved next work (Benny, 2026-12-11 14:13 UTC)
Items 4 and 5 approved; items 1-3 (Mach commitment, Boom query, test range) still open, carry M1.1 as baseline.
1. Mass reduction: apply the 1.2 kg candidate list (workbook Mass sheet) to reach <=24.9 kg; redesign fin for flutter margin (82 Hz, 57 mm tip at 4.5% tc), re-run FEA.
2. CFD refinement: sharp-lip open-inlet body (not the blunt inlet-subtracted equivalent), second-order scheme (vanLeer FPE: try smaller CFL/ limiter/ finer mesh), mesh refinement study; compare to 345 N area-rule. Run in foreground chunks (<=590 s), restart from latest time; forces via foamToVTK + pyvista (function-object forces failed in postProcess).
3. Plan a thrust-rig test (engine thrust/mass flow vs inlet conditions) before engine purchase: write test plan doc in docs/.
