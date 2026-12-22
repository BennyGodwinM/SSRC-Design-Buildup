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

## Update 2026-12-13 (thread "Cut aft-body drag and study engine thrust", branch claude/project-thread-men1xh, stacked on PR #3 branch which already contains merged PR #4 = Rev C)
Benny approved aft-body redesign + engine-thrust study. **Rev D** (report section "Revision D", D1-D8; deck/HTML/workbook rebuilt; US units with SI in parentheses).
- **Aft-body study** (`aft_study.py` -> `analysis/aft_study.json`; axisymmetric body-fitted open-inlet CFD, ~100 s per case at f=0.35, `python3 -m ssrc.aft_study <tag> 1.1 0.35 '<json overrides>'`, overrides: nose_r, aft_taper_frac, tail_gap, wall_extra_m, aft_shape_n, length). 90 % of the Rev C aft drag (375 of 417 N at M1.1) came from the last 0.55 m closure of a shell 14 mm outboard of the engine casing. Findings: 14 -> 8 mm wall -29 %; straight taper best; engine 0.2 m forward (tail gap 0.3 m) a further -27 %: body 417 -> 235 N. Late taper start (45 % of engine length) costs +40 N: **engine tail-cone envelope still needs the vendor drawing**.
- **Adopted** (params): aft knots 0 (envelope defines aft body), `engine.wall_extra_m` 0.004, `tail_gap` 0.3, wing `x_le_root_frac` -0.14 m, install loss 0.935, `mass_model.tailpipe_kg_per_m` 1.0 (+0.2 kg), fin trimmed 0.109 -> 0.090 m2 (Cn_beta M0.3 0.31, skin 1.12 mm, 0.587 kg, 91 Hz, flutter ratio 1.30/1.44), fuel closed 3.70 kg. `design.py` gained `wall_extra_m`, `aft_shape_n`; `cfd_fuselage` table regenerated at M1.02/1.1/1.2/1.3 (f=0.5; `cfd_fuselage_table.py`).
- **3-D check** `revD_L3` (`export_cfd_body.py` -> `cad/ssrc1_cfd_revD.stl`, `cfd3d_run revD_L3 ... L3`; note the 3-D controlDict restarts the second-order phase from t=0, ~35 min total): total 861 -> 619 N, body -273 N (axisymmetric gives -182; the larger drop is NOT credited), fin 88 -> 108 N, horizontal 74 -> 84 N; both increases folded into `params.cfd_wing_tail` (fin table x1.229, other x1.075), then fin scaled to 0.09 m2 by area (not re-run in CFD).
- **Results**: mass 24.22 kg (margin 0.68 kg), CG 1.96 m (70 % L), SM 15 % at M0.3 (Rev C 10 %). T/D at 3/4/5/6 km: M1.02 1.12/1.17/1.22/1.28; M1.1 1.04/1.09/1.14/1.19; M1.2 1.01/1.05/1.10/1.15. Drag at M1.1, 3 km 1120 -> 914 N (friction 418 = 46 %, body 255, wing/tail/fin 219). Monte-Carlo (N=24, `analysis/mc_revD.json`, target M1.1): see report D6. Rev C snapshot kept in `analysis/revC_params_snapshot.json`.
- **Engine study** (`engine.py` gained reheat `ab_T`, `engine_study.py` -> `analysis/engine_study.json`): nothing larger fits the 24.9 kg cap. TJ100/TJ150 (17.1-17.6 kg) 4.7-5.3 kg over; P1000 + reheat module (1450 K, ASSUMED 2.4 kg, 0.45 m, +22 % thrust at M1.1, T/D 1.24-1.28) ~2.3 kg over; P550 + reheat cannot reach M1.02. Published micro-reheat evidence is poor (Wren MW54 flame quality; AFRL/OSU P100 study rejected it). Cycle model static EGT 842 C exceeds the 750 C data-sheet max: **thrust rig must settle this**; T4 -50 K or installation 0.90 removes the M1.1 margin at 3 km.
- **Open**: (1) refined-mesh full-aircraft CFD and a run with the trimmed fin; (2) engine tail-cone envelope + 8 mm clearance/heat shield + hot tailpipe design; (3) thrust rig (`docs/thrust_rig_test_plan.md`); (4) skin friction is now the largest term; (5) FreeCAD/XFLR5/OpenVSP still unverified; (6) FEA (`export_fea.run_all`) was not re-run for the moved wing; only the fin screen was; (7) Benny: accept Rev D aft body + fin trim, test altitude 4-5 km.
- Tooling in a fresh container: `apt-get install -y openfoam calculix-ccx`, `pip install cadquery aerosandbox pyvista markdown python-pptx playwright`. Long runs: use nohup background inside a turn, poll with sleep < 590 s.

## Update 2026-12-13 (thread "Develop canard-delta Rev E overnight", branch claude/project-thread-7fbkyc, PR #12 stacked on PR #5 branch)
Layout C (canard-delta) adopted by the coordinator per the trade study (Benny asleep; to confirm). **Rev E** lives in `params/ssrc1_revE.json` (generated by `python3 -m ssrc.reve build` from `ssrc1.json` + the REVE spec in `reve.py`; ~40 s). Run everything from `src/` with `PYTHONPATH=.`.
- Modules: `vlm.py` (planar VLM, validated 2 % vs Helmbold; ensemble-median interference), `reve.py` (RevE class = layout_trade.Layout + VLM interference + movable fuel CG), `reve_analysis.py` (SM tables, canard sweep, trim, pitch/yaw SAS, roll), `reve_eval.py` (trade-metric evaluation), `reve_perf.py` (T/D with 3-D CFD correction + level MC), `reve_sim.py` (dynamic dash MC with canard), `reve_sas_sim.py`, `reve_fea.py`, `reve_acd.py`, `export_reve.py` (STEP, OpenVSP, AVL, XFLR5, `cad/revE/geometry.json` -> `freecad/ssrc1_revE_build.FCMacro`), `export_cfd_reve.py`, `reve_figs.py`, `reve_report.py` (HTML+PDF), `reve_xlsx.py`, `reve_deck.py`. Deliverables: `docs/revE/`.
- Results: mass 24.85 kg (cap 24.9; needs new MR7 wing skin 0.55 mm; fuel-transfer 0.25 kg and elevons 0.15 kg included); canard wake: wing lift 0.80x; SM -6 % (M0.3, fuel aft) to +52 % (M1.1); landing 15 % fuel -10 % (SAS mandatory); supersonic short period ~50 rad/s, servo >= 100-150 rad/s; fin 0.11 m2 (landing Dutch roll); 3-D CFD 607 N vs Rev D 619 N (trade layout C had 560 N with fin 0.09, advantage lost to fin growth); T/D M1.1 1.06 (3 km) / 1.15 (5 km); dynamic MC P(pass) 82/92/92 % at 3/4/5 km (N=40, simple autopilot); ACD T/W margin -6.6 %.
- **Bug fixes in `stability.py`**: Cn_r and Cl_b had an extra (-1). Rev A-D lateral results (unstable DR, spiral) were artifacts; trade scores unaffected (same term in all layouts). `layout_trade.mass_rows` gained optional `elevon_kg`, `fuel_transfer_kg` spec keys (C trade results unchanged unless set); `layout_trade.evaluate(base, s, L=None)` accepts a prebuilt layout.
- Open: supersonic canard wake (VLM is subsonic; fade assumed), SAS in 6-DOF with servo model, wing FEA with engine cut-out, refined-mesh CFD of Rev E, FreeCAD/OpenVSP import verification, vendor tail-cone, thrust rig, wing-skin buckling check for MR7, ACD hand-check gap (10 %) still untraced.
- Tooling in a fresh container: `apt-get update && apt-get install -y openfoam calculix-ccx`; pip `scipy matplotlib cadquery aerosandbox pyvista openpyxl playwright python-pptx markdown`; PDF via playwright with executable_path=/opt/pw-browsers/chromium. ACD binary: `cargo build --release -j2` in constraint-optimization (5 min), `ACD_BIN=.../target/release/acd`.

## Rev E update 2026-12-13 ~12:20Z: CFD alpha=3 deg stability finding
- 3-D Euler CFD (M1.1, 3 km, alpha 3 deg; analysis/revE_cfd_alpha.json): Rev E CLa 3.03 (VLM/Munk model 4.32), neutral point 1.923 m vs model 2.241 m. Fuselage carries ~56 % of lift; supersonic wing wake factor ~0.98, so the "fade to zero" assumption holds. Body-only x_np 1.21 m.
- Stored as params cfd_pitch_cal (python3 -m ssrc.reve calibrate; note build regenerates params, so run build then calibrate). Applied M 0.9-1.05 smoothstep, held above M1.1 (ASSUMED).
- Consequences: fuel transfer abandoned (REVE fuel_policy="forward", mass 24.60 kg, margin 0.30 kg); dash SM about -4 % at 60 % fuel, -13 % at M1.05; SAS holds it (gain margin 1.6-2, Ms 4-6). Dynamic MC needed an SAS-style autopilot (alpha feedback + kq 0.10); P(M>1.02 for 5 s) 57/68/78 % at 3/4/5 km. Gust sim M1.1 rows are not valid (unstable plant); open item.
- reve_eval now computes landing at the landing CG (earlier numbers used the full-fuel CG).
- Likely applies to Rev A-D (shared body-lift model): their supersonic SM is overstated. Rev D alpha=3 CFD (revD_a3) was still running; recompute its SM with Rev D CG/MAC.

## Rev E key parameters (published 2026-12-18 for the parallel threads; source of truth is params/ssrc1_revE.json, built by `python3 -m ssrc.reve build` then `calibrate`)
| Item | Value |
|---|---|
| Fuselage length | 2.8 m; engine JetCat P1000-class x1, tail gap 0.3 m, 8 mm shell |
| Wing | delta, 0.25 m2, AR 1.6, taper 0.1, t/c 4 %, root LE at 2.041 m (73 % L), TE pinned at L - 0.04 m |
| Canard | 0.035 m2, AR 1.8, taper 0.4, LE 0.62 m, t/c 4 %, 0.46 kg with servo |
| Fin | 0.11 m2, AR 2.4, taper 0.3, t/c 4.5 %, LE 0.879 L; no horizontal tail; elevons +0.15 kg |
| Mass | 24.60 kg, cap 24.9 kg, margin 0.30 kg; fuel 3.7 kg, one forward tank at 36 % L (transfer pump deleted); dash CG (60 % fuel) 1.943 m, full-fuel CG 1.887 m, landing (15 %) 2.016 m |
| Drag (3-D Euler, M1.1, 3 km) | 607 N total: body 424, fin 110, canard 74; T/D 1.06 / 1.10 / 1.15 at 3 / 4 / 5 km |
| Pitch calibration | params.cfd_pitch_cal: M1.1 neutral point 1.923 m (model 2.241 m), CLa 3.03; faded in M0.9 to 1.05 |
| Known problem (being fixed by the Rev E integration thread) | dash static margin about -4 % at 60 % fuel; parameters above will change (canard area, fuel tank position) |
| Flutter / FEA | wing 2.55, canard 4.16, fin 1.30; wing 275 Hz at 0.55 mm skin |

## Rev E.3 (2026-12-18): layout and stability calibration status
- Layout: engine 0.2 m forward (tail gap 0.5 m, aft taper starts 45 % along engine; axisymmetric CFD 248 N, cylindrical casing at the old gap would be 544 N), inlet throat 0.05 m (`inlet.throat_len_m`), fuel centroid 1.02 m (0.364 L) with +2.5 mm shell bump on knots 0.1-0.5 L, wing root LE 1.943 m (placed for landing SM +3 %), canard 0.035 m2, doors 0.040 kg and tailpipe sleeve 0.12 kg in the bill of mass. Mass 27.2 kg full fuel (2.3 over the cap): see analysis/revE_closure.json.
- Calibration caveat: `cfd_pitch_cal` came from single-point alpha=3 CFD at 20 ms (not converged). Subtracting the alpha=0 run (revE_L3, same 20 ms) moves the neutral point from 1.923 m to 2.020 m (SM +2.9 % at 2.0066 m instead of -17 %); the 3-D CFD thread's alpha sweep gives about +36 %. The current design meets SM > 0 at the dash with the pessimistic (uncorrected) calibration, so it is safe either way; re-calibrate when the converged sweep lands (python3 -m ssrc.reve calibrate reads analysis/revE_cfd_alpha.json).
- Flutter placard adopted (from PR #24): q <= 1,775 psf (85 kPa) below 10,000 ft (about M1.09 at sea level) and Mach <= 1.3 above it; the M1.1 dash at 3-5 km (q 50-60 kPa) is inside it. Fin installed first mode must be at least 67 Hz (fin thread).

## Risk added 2026-12-18 (Rev E.7)
- **Approach speed 144 kt (stall 111 kt, touchdown 127 kt) at 15 % fuel**: low-speed RANS (M0.12) puts the landing NP at 2.026 m, i.e. landing SM about +42 % (not the +3 % design target), so trim-limited CLmax is 0.48 (was assumed 0.9). Mitigations under study (analysis/revE_wingtrade.json): wing forward 0.10-0.20 m with canard 0.045 m2 (CLmax ~0.73, approach ~115 kt), at the cost of tip-fin arm (landing Cn_beta 0.01 / -0.12), engine-face packaging, and unquantified wave drag. Decision with Benny pending. Case geometries: params/ssrc1_revE_caseA1_w-0.10_c0.045.json, ..._caseA2_w-0.20_c0.035.json.

## Rev E.6 (2026-12-19): A1 adopted by Benny
- Wing LE 1.837 m (0.10 m forward), canard 0.045 m2, tip fins moved with the wing (REVE wing_x_le_m, params/ssrc1_revE.json). CFD A1 drag 537 N vs 534 N (A0).
- Low-speed CFD anchors (M0.6 and M0.12 RANS) are ON by default in the pitch model (cfd_pitch_cal.m06/m012; SSRC_M06=0 disables). tip2 anchors are referenced to the A0 geometry (wing LE 1.9372, canard 0.035).
- Results: landing SM +27 %, CLmax 0.69, Vapp 119 kt (was 144 kt); dash SM +56 %, continuous g about 5 at 3 km; MC P(boom) 75/90/93 % at 3/4/5 km; closure best case 25.3 kg (rail) vs 25.0 kg rule. Wing-root frames +0.013 kg and the no-rudder SAS (PR #38) are not yet in the bill of mass beyond the rudder servo removal.

## Alpha limiter and 110 kt floor (SAS thread PR #38 section 8, folded in 2026-12-19)
- Low-speed RANS shows pitch-up above about 9-10 deg alpha (local SM +2..7 % below 4 deg, -10 % at 8-10, -31 % at 12-15, -112 % at 25-30; canard authority fades above 12 deg). SAS alpha limiter (nz taper 8-12 deg, canard alpha feedback above 8, elevon nose-down above 10) holds flare to 11 deg, touchdown 12.7 deg, rotation under 10.5 deg; recovery from 15 deg needs elevons.
- 1 g at 12 deg alpha needs about 110 kt, so rotation and touchdown >= 110 kt, approach about 125 kt. Landing roll about 316 m (1,036 ft) braked, no chute; takeoff roll about 39 m, 50 ft at about 85 m. See analysis/revE_landing_floor.json (distances scaled from PR #20, ASSUMED V^2 scaling).

## Mass basis (2026-12-19, PR #17 merged into the Rev E branch)
- bom.py is now the single param-driven PR #17 file. E.6 baseline bill of mass 28.46 kg (4.5 kg fuel). Closure (analysis/revE_closure.json) vs the 25.0 kg Boom rule: best case rail + L3 + L4 + L5 25.72 kg (-0.72 kg; -1.88 kg after growth); dolly + skid 25.92 kg; no launch change 27.26 kg. Compare like with like: waiver basis figures quoted without growth/contingency are not the same as the 28.4 kg full bill.

## Baseline merge 2026-12-22 (branch claude/project-thread-u3c10t)
All 12 open stacked PRs (#31 deliverables, #32 master model, #33 mfg, #34 CFD sweep, #35 canard, #37 mission, #38 SAS, #39 avionics, #41 joints, #43 wing, #45 aero model, #46 DLM flutter) merged into Rev E.6 (231f7cd). Only conflict: `.gitignore` (union kept). No analysis result was edited by hand. One command: `python3 tools/regen.py --list|--stage|--fast|--all|--check`; ownership in `docs/MODEL_MAP.md`. Rev F should branch from this branch, not from 231f7cd.

### Post-merge inconsistencies (compiled from workstream handoffs; not yet fixed, owners must rerun on the E.6 params)
1. Mass bills: `massprops/bom.py` is authoritative (E.6 baseline 28.46 kg, best rail 25.72, dolly 25.92 vs 25.0 kg rule). `src/ssrc/engine.py` still carries 12.55 kg engine vs bom 12.15; deliver/ notes a 26.77 vs 27.92 kg bill difference; mission/avionics/gear/fuselage/wing inputs are static values in bom.py (refresh when source PRs change).
2. Deliverables (report/deck/xlsx under `deliver/`, `docs/revE/`, `ssrc1e/`) were not refreshed for E.3-E.6; 11 chapters carry "E.6 CHECK" banners in `deliver/overrides.json`.
3. CFD geometry confound: `revE_mesh_L3_*` runs use pre-E.3 centre-fin params, tip-fin sweep runs use newer ones; never compare across (cfd/revE_sweep). Transonic mesh convergence unfinished (coarse CD +19 %).
4. Tip-fin family: three folders (`fin/`, `finbase/`, `fintips/`) and `params/tipfins.json`; centre fin deleted in bom/massprops but older chapters still describe centre fin 0.11 m2.
5. Wing rework (PR #43) assumes 4 Volz DA26 elevon servos (0.27 kg each); avionics (PR #39) sized elevons for +/-5 deg roll: servo class not reconciled.
6. DLM flutter (PR #46) and aeroelastics ran on Rev E.3 wing/fin; the wing PR #43 and tip-fin changes postdate it.
7. Master geometry (`geom/ssrc_master.json`) component snapshots (gear/fuel/wing) predate E.6 params; no regen check run since merge. FreeCAD/OpenVSP imports unverified.
8. `cfd_pitch_cal` is built from the older alpha=3 CFD; the CFD-sweep thread's converged derivatives are not yet fed through `ssrc.reve calibrate` (check before trusting SM).
9. Pages: workflow must copy `deliver/site` to `_site/design/` (Gantt thread owned pages.yml; status unknown).

### Regen verification (2026-12-22)
`python3 tools/regen.py --stage core` on a scratch copy of the merged tree: all 8 steps exit 0 (~18 min; reve_analysis 6 min, reve_sim 40 x 3 altitudes 10 min). `params/ssrc1_revE.json` differs from committed only at float noise (1e-15). `revE_eval/mc/results/sas_sim/closure` json changed (MC reseeding and mass inputs), so committed analysis files are stale relative to a fresh run: closure now prints 27.26 kg, margin -2.36 kg vs the 28.46 kg bom baseline above, and dash SM +56 %; `reve_sim` P(pass) at 3/4 km 0.75/0.90. Not committed; reconcile the closure vs bom mass (item 1) before regenerating committed outputs. Other stages were only smoke-checked (`--check`, entry points exist), not run.

## Rev F.1 (2026-12-22, thread "Close mass under 55 lb", branch claude/project-thread-ayqwgu, draft PR #74, base = merged Rev E.6 branch u3c10t)
**Requirements**: `docs/revF/REQUIREMENTS.md` (Boom 25 kg; retractable gear; M1.1 dash; amateur-workshop buildable; COTS first; afterburner option; keep cutting weight; US units; Monte-Carlo and sensitivity). No Boom contact; no waiver reliance (coordinator decision 2026-12-22 05:43Z).
**Status: bill 26.60 kg (58.6 lb); -2.31 kg (-5.1 lb) vs the 25.0 kg rule after growth. NOT under 55 lb.** Monte-Carlo MTOW (`docs/revF/MC_SENSITIVITY.md`, `analysis/revF_mc_sens.json`): P50 26.8 kg, P80 27.3 kg, P(MTOW <= 25 kg) = 0 %. The gap is worked down subsystem by subsystem through `docs/revF/MASS_BUDGET.md` and `docs/revF/WEIGHT_TRACKER.md` (living documents, each line has an owner).
- **Configuration**: fuselage shortened to 2.5 m only (wing 0.25 m2, canard 0.045 m2, fins 0.11 m2 as E.6, wing and canard LE scaled with length), fuel 4.5 kg, COTS gear 1.60 kg, no parachute, dry P1000 (reheat is option B), avionics belly pod. Engine length kept 0.55 m (vendor table 0.444 m unconfirmed; datasheet drawing has no length dimension, outline scales to about 0.45 m; if confirmed the fuselage can go to about 2.4 m).
- **Run**: `SSRC_REV=F` selects `params/ssrc1_revF.json` (spec `params/revF_spec.json`). Chain (about 20 min): `cd src; SSRC_REV=F PYTHONPATH=. python3 -m ssrc.reve build|calibrate; ssrc.reve_analysis; reve_eval; reve_perf; reve_sas_sim; reve_sim 40; reve_closure`. It writes `analysis/revE_*.json`: run in a scratch copy and copy out as `revF_*` (done). `ssrc.reve_f_budget`, `ssrc.reve_f_mc`, `ssrc.reve_f_ladder`, `ssrc.reve_f_resize` write docs/analysis for Rev F. The compact (wing 0.20 m2) trial is kept as `params/revFc_spec.json`, `ssrc1_revFc.json`, `analysis/revFc_*.json`: approach 149 kt, saves only 0.7 kg at 4.5 kg fuel, rejected.
- **Mass** only in `src/ssrc/massprops/bom.py` plus `massprops/revf.py` (levers, applied when params carry a `revF` block). Bill (kg): engine and install 12.95, fuel system+fuel 5.25, fuselage structure 1.87, wing/canard/tip fins 1.83, gear 1.60, avionics/servos/power/harness 1.89, joints 0.27, amateur-build allowance 0.30, contingency 0.64, parachute 0.
- **Performance (chain results; chain ran on a bill 0.21 kg lighter than the frozen one, before the FPV/21700-pack update)**: T/D at M1.1 = 1.09 / 1.14 / 1.19 at 3 / 4 / 5 km (P(T/D>=1) 71/81/88 %); dynamic MC P(boom) 82.5 / 92.5 / 92.5 %; landing: CLmax(trim) 0.58, approach 126 kt, touchdown 112 kt (same as E.6). T/D sensitivity at 4 km: drag +/-12 % gives 1.02-1.30, thrust +/-6 % 1.07-1.21, EGT cap 695 C 1.03.
- **Not re-run for F.1 (still E.6 geometry; owners rebase on params/ssrc1_revF.json)**: 3-D CFD and the pitch calibration (`cfd_pitch_cal`; dash SM from the chain is not credible), low-speed RANS anchors, FEA/flutter, gear stations (mains x 2.08 m scaled by 2.5/2.8, nose 0.30 m), CAD master, SAS plant (canard moment 8x below CFD per six-DOF PR #80), deliverables.
- **Open inputs**: six-DOF says the full mission burns about 5.4 kg (5.9 kg with reserve) vs the 4.5 kg tank: each extra kg of fuel is +1 kg MTOW and the fuel annulus holds only about 4.5 kg (5.82 L at 3 mm wall); liftoff 160-170 kt and 2,400 ft landing roll without chute (deleting the chute needs review); pod drag and the dorsal FPV fairing (+0.06 kg, DJI unit rated 40 C vs 52 C skin) are not in `revF_perf.json`.
- **Afterburner option B** (propulsion PR #82): thrust x1.30, T/D 1.09 to 1.41 at 4 km, +2.7 kg (1.92 hardware net of the 0.50 kg shroud, 0.78 fuel, +0.15 m tail gap): T/D option only, cannot pay back at the cap.

## Rev F.2 (2026-12-22, same thread/PR #74; F.1 params untouched)
Built from the six-DOF, gear, propulsion and structure inputs relayed after F.1 froze. **Bill 27.52 kg (60.7 lb); -3.29 kg (-7.3 lb) vs the 25.0 kg rule after growth. Monte-Carlo MTOW P50 27.8 kg, P80 28.4 kg, P(<=25 kg) 0 %** (`docs/revF/MC_SENSITIVITY_F2.md`, `MASS_BUDGET_F2.md`). The design got heavier than F.1 (+0.9 kg) because the evidence says F.1 could not fly its mission.
- **Run**: `SSRC_REV=F2` (spec `params/revF2_spec.json`, params `params/ssrc1_revF2.json`, results `analysis/revF2_*.json`; new levers N1-N5 in `massprops/revf.py` apply only when the spec lists them).
- **Changes vs F.1**: canard 0.068 m2 (x1.5; six-DOF liftoff 125 kt; deflection limited about 4.4 deg above 50 kPa, single DA 26, 20 deg at low q: structlight/CANARD_F2.md); fuel 5.2 kg with shell bump 5.5 mm (annulus about 6.8 L at 3 mm wall; propulsion says minimum mission 5.5 kg, six-DOF 5.0-5.4 kg: still short); mains x 1.72 m, nose x 0.30 m (gear PR #81); gear plus 0.4 m2 drag chute booked 2.09 kg (ER-200 retracts, 90 mm oleo, 0.25 kg chute): gear 1.84 + chute 0.25; hot section and mount rows -0.61 kg (propulsion PR #82); belly-pod cut-out rim caps +0.12 kg; shell bump structure +0.01 kg.
- **Chain results (E.6-based pitch calibration and CFD drag delta, so treat as model only)**: T/D at M1.1 1.09 / 1.14 / 1.19 at 3 / 4 / 5 km: identical to F.1 because `reve_perf` applies the Rev E CFD delta; the bigger canard (about +3 % dash drag per six-DOF assumption, 25 N pod/FPV fairing, +4 N bulge, +1.9 N gear bay) is NOT in it, so read 4 km T/D as about 1.10. Dynamic MC P(boom) 77.5 / 92.5 / 92.5 %. Landing: CLmax(trim) 0.74, approach 113 kt, touchdown 100 kt (the 110 kt floor from the alpha limiter still applies: approach about 125 kt).
- **Engine thrust uncertainty (propulsion PR #82 wide prior)**: dry median T/D 0.97 at M1.1, 4 km, P(T/D>=1) 37 % (deterministic model 1.09). Reheat (option B, x1.30, +2.7 kg): median 1.26, P about 98 % (sigma back-solved from their numbers, reheat sigma widened by 0.015, ASSUMED). Until the thrust rig narrows the prior, reheat is the likelier way to make M1.1 but takes MTOW to about 30 kg.
- **Chain input staleness**: the chain ran on a bill about 0.22 kg lighter than frozen (gear 1.84 kg and chute 0.25 kg were booked after it started). Pitch calibration, CFD, FEA, SAS plant, CAD master still E.6 geometry.
- **Open**: oleo stroke 40 mm vs 91 mm needed (gear thread), fuel still 0.3-0.7 kg short of the sim's need (each kg is +1 kg MTOW), pod and FPV thermal (DJI rated 40 C, 52 C skin), ER-150 at 1.75 kg opportunity pending vendor confirmation.

## Rev G.0 (2026-12-22, OPT-C; details docs/revG/REV_G0.md)
`SSRC_REV=G` (params/revG_spec.json, params/ssrc1_revG.json, analysis/revG_*.json): single P550 + 2000 K dash reheat, wing 0.20 m2, ER-150, 0.31 m2 chute, tank 5.5 kg. Bill 24.94 kg, MC P50 25.77, P(<=25) 26 %; dash M1.05 at 9 km 76 % (97 % without Reynolds loss). Code: engine.py P550RG + rating_gain, reve.py REV[0] in "FG" and engine_model, massprops/revf.py G2-G5 (applied only when listed), engine_survey/ (survey, revg_mc.py). All other threads rebase on this commit.

## Rev G.1 (2026-12-22 08:10Z, details docs/revG/REV_G1.md)
`SSRC_REV=G1`: G.0 + M6 module 3.32 kg, gear 1.73 + chute 0.22, avionics -0.151, mains 1.67. Bill 24.66 kg; MC P50 25.62 (30 % <= 25); joint at M1.05, 8 km 43-52 % (closure-style mass), 22-27 % (reve_f_mc mass). Reconcile: the two mass-sampling bases differ by lever shortfall. Open items listed in REV_G1.md and WEIGHT_TRACKER.md (GP1 fuel volume, GX1 external drag).

## Rev G.2 rc2 (2026-12-22 11:25Z, thread 'Integrate Rev G and close weight', PR #74 branch)
See docs/revG/REV_G2_RC2.md, REV_G2F_PREP.md; run SSRC_REV=G2C PYTHONPATH=src python3 revG2/rc2.py (needs PR #82 propulsion/ checked out, untracked). Open: fitted-skin CFD, fin sweep/thickness deltas, fairing, rig priors, tank vs k. Context used ~70%; successor advised if more than two rounds remain.
