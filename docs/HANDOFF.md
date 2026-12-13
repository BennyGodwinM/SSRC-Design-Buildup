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

## Update 2026-12-11 ~16:15 UTC (thread "Close mass and drag risks on SSRC-1", branch claude/project-thread-59t3l5, stacked on PR #1)
Benny approved items 4 and 5. Done:
- **Mass**: six reductions are now in `params/ssrc1.json` (`mass_reductions`, applied in `mass.py`). Total 24.68 kg vs 24.9 kg (margin 0.22 kg, 3 % contingency thin). Fuel 4.09 kg (sized for M1.1: `mission.mach_target` now 1.1).
- **Fin**: `src/ssrc/flutter.py` (S8R composite-shell CalculiX model + NACA TN 4197 screen with 0.8 knock-down). Adopted t/c 5.5 %, 0.6 mm spar caps (params `vtail.tc`, `fin_structure`): first bending 111 Hz (baseline 88 Hz), flutter ratio 1.44 sea level / 1.60 at 3 km, fin mass 0.728 kg. Wing skin 0.66 mm (`wing_structure`), wing mode 327 Hz. Only a screen: GVT and unsteady flutter analysis still required.
- **CFD (key finding)**: the area-rule solver (`areaRule.py`, 14-term Fourier series) under-predicts bodies whose area ends with finite slope: closed equivalent body with exactly the area-rule S(x) gives 1,219 N in CFD vs 306 N. Old aft body (0.147 m bulge at 82 % L, 10 deg boat-tail) had ~1.1 kN. Axisymmetric wedge OpenFOAM cases (`export_cfd_axi.py`, driver `cfd_run.py`, `cfd_axi_study.py`, `cfd_variants.py`, `cfd_post.py`, `taylor_maccoll.py`): second-order rhoCentralFoam verified vs Taylor-Maccoll cone (2 %), open sharp-lip inlet with duct and jet, 3 meshes agree to 2 %. Revised aft body (bulge removed `nose_r[8]=0.125`, `[9]=0.10`, `engine.aft_taper_frac=0.2`) gives 0.49 kN at M1.2. `aero.py` now takes fuselage drag from `params.cfd_fuselage` (table at M1.1/1.2/1.3 from `cfd_fuselage_table.py`) and only the wing/tail increment from the area rule.
- **Performance now (3 km, mass 24.68 kg)**: T/D 1.094 / 1.018 / 0.945 at M1.02 / 1.1 / 1.2; max level Mach 1.11 (0.99 with 15 % margin). 5 km: 1.19 / 1.11 / 1.03, max 1.27. M1.2 needs about 5 km. Recommend M1.1 design point, test at 4-5 km.
- `docs/thrust_rig_test_plan.md` written. Report has a new "Revision B" section (B1-B4) after the abstract; deck, HTML review and workbook (new CFD_RevB sheet) regenerated. Figure `figures/cfd_axi.png`.
Open / next: (1) 3-D second-order CFD for wing, tail and interference (wing/tail drag still from the area rule, unverified; the 2,160 N run was first-order, blunt nose, old boat-tail); (2) additive (spillage) drag +/-170 N unconverged, duct needs longer runs or a better outlet BC; (3) engine tail-cone envelope for 6 deg aft taper needs vendor drawing; (4) Monte-Carlo (`analysis/montecarlo*.json`) is STALE (old drag): re-run; (5) AeroBuildup cross-check text in report not refreshed; (6) FreeCAD/XFLR5/OpenVSP still unverified; (7) Benny decisions: Mach commitment, Boom query, test range/altitude, thrust rig. Tooling: apt `openfoam calculix-ccx`, pip `cadquery aerosandbox pyvista markdown python-pptx playwright` (ephemeral container; reinstall). Long CFD: run in <=590 s chunks (`python3 -m ssrc.cfd_run <case> <t_end> second 500`); axisymmetric f=0.5 case takes ~4 min to 24 ms.

## Update 2026-12-12 (same thread)
Benny: M1.1 design point (test 4-5 km); do NOT send the Boom query; thrust rig assumed approved; start 3-D CFD and Monte-Carlo refresh.
- Monte-Carlo (M1.1 target, N=30, before B5): P(prize pass) 73/90/93 % at 3/4/5 km. STALE after B5.
- 3-D CFD `cfd/openfoam/ssrc1_3d_M110` (git-ignored; regenerate: `export_openfoam.make(M=1.1, stl=cad/ssrc1_cfd_equiv_sharp.stl)`, run `cfd_run.advance`, post `cfd_post3d.py`): 731 N total vs 450 N axisymmetric body => wing/tail/fin +281 N (area rule said 27 N). Fin (14 deg mid sweep, 5.5 % t/c) ~320 N by Ackeret; wing and htail swept subsonic-normal. `params.cfd_wing_tail` feeds aero.py (1/beta scaling). New T/D at 3 km: 0.88/0.82/0.80 at M1.02/1.1/1.2; M1.02 only at ~6 km. Mesh is coarse (not refined, only M1.1): first thing to check.
- NEXT: swept-fin redesign (mid-chord sweep > 34 deg, re-size Cn_beta, flutter via flutter.py, mass), re-run 3-D CFD with refinement, rerun build_all (fuel closure may diverge while M1.1 unreachable at 3 km: set test altitude first), Monte-Carlo, deck/HTML text (deck B4 slides now stale).

## Update 2026-12-13 (thread "Redesign swept fin and refine 3D CFD", branch claude/project-thread-4qlsa5, stacked on PR #3)
- Benny: "yes" to swept fin + refined 3-D CFD; wants US customary units (SI in parentheses). `src/ssrc/units.py` converts report text/tables and deck/HTML text; figures and workbook (named constants on Units sheet) are US-first. Model code stays SI.
- Findings (report "Revision C"): old 3-D split fin 145 N / horizontal 74 N / body +63 N. Fin-on-cylinder refinement (`fin_study.py`, `fin_post.py`): 12.5 mm 127.5 N, 6.25 mm 120.3 N => physical, not dissipation. Planform scan (`fin_scan.py`, `fin_trade.py`, `analysis/fin_scan.json`): sweep does NOT pay (Cn_beta floor grows area). Drag ~ area x (t/c)^2.
- Adopted Rev C fin: area 0.109 m2, AR 2.4, t/c 4.5 %, skins 1.24 mm, 0.749 kg, 82 Hz, flutter ratio 1.30 (`fin_family.py`). `design._surface` accepts `sweep_le_deg`; `stability._cla_surface` has a subsonic-edge branch (affects only swept fins).
- Full-aircraft CFD (`export_cfd_body.py`, `cfd3d_run.py`, `cfd3d_post.py`, `analysis/cfd3d_runs.json`): Rev C fin 88 N vs 143 N. CAUTION: regenerated closed body gives body drag 700 N vs 513 N from the earlier hand-made STL (aft tessellation sensitive); use differences between same-pipeline runs only. `params.cfd_wing_tail` is now component form (other_DoQ + fin_table).
- Performance Rev C (3/4/5/6 km, T/D at M1.02): 0.92/0.96/1.00/1.05; M1.1 needs ~6.5 km. Aft body ~600 N of 860 N is the main lever. Monte-Carlo `analysis/mc_revC.json` (N=30): P(pass) 40/53/60 % at 4/5/6 km.
- NOT done: refined-mesh FULL-aircraft run (`cfd3d_run revC_Lref ... Lref`, 325k cells, ~5 h on 4 cores, killed); mission fuel not re-closed (M1.1 unreachable at 3 km); body-fitted aft-body CFD; pitching/other derivatives with the new fin only via stability model.
