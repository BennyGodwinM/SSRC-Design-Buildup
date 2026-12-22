# structlight handoff (2026-12-22)
Branch claude/project-thread-ygzap4 off claude/project-thread-u3c10t. Files only under `structlight/`.
- `LEVERS.md`: ranked structural mass levers with kg, risk, basis (first pass done, about 0.84-0.93 kg of the 1.2 kg target; the rest needs the down tip fins deleted, a stability decision).
- `handchecks.py` -> `out/handchecks.json`: aft tube gauge, mount ring wall, longeron caps.
Done since: FE reruns for W1 (`wing_trials.py`, run `PYTHONPATH=. python3 -m structlight.wing_trials`, 12 s per trial) and lever 5 (`fus_trials.py`: `FUS_VARIANT=lean2 PYTHONPATH=src:. python3 -m structlight.fus_trials 0.3 0.25`; afterwards `git checkout fuselage` because fus_fea overwrites the fuselage thread's lean2 outputs). Changed `wingstruct/fem.py` (optional patch xi0/xi1) and `params_ws.json` (patch xi0 0.34); wing results JSON/docs not regenerated. Proven total about 0.93 kg.
Not done (remaining): FEA reruns at the new gauges (wing patch/doubler load case, aft tube thermal, ring buckling at 2 mm), confirming bookkeeping overlaps with fin/canard/wing owners, bom.py edits (owned by the Rev F mass thread).
Run needs: scipy numpy matplotlib openpyxl, apt calculix-ccx.

## Rev F.1 update (2026-12-22)
Merged Rev F.1 (PR #74 branch). Wing FE on F.1 via `SSRC_REV=F PYTHONPATH=src:. python3 -m structlight.wing_trials`/`mc_sens` (fixed fin load reference in `wingstruct/fem.py`, new key `x_wing_ref_m` in params_ws.json). `fus_fea` does not mesh the 2.5 m fuselage (gen3dnor node 1825): next step is to fix tail radius or zone end for F. `structlight/fusF.py` shifts the lean2 zones for hand checks. MC and sensitivity: `MC_SENSITIVITY.md`. COTS review: `DFM.md`. Remember `git checkout fuselage wingstruct/out/lc2_fields.json` after runs.

## F.1 follow-ups (2026-12-22 late)
`fus_fea.py` edited: sliver-station filter in `Mesh`, `M.pod` cut-out and `M.rim` caps in `write_deck`, AL7075 material. `structlight/fus_f1.py` runs the F.1 fuselage set (`WING_FRAME=3x20 PYTHONPATH=src:. python3 -m structlight.fus_f1 rim=16x4`; then `git checkout fuselage`). Patch sizing and reliability in MC_SENSITIVITY.md. Canard F.2: CANARD_F2.md. Not done: joints FE on F.1 (joints/ code not rerun), solid fin-fitting model, pod rim sizing with the pod thread.

## Next work for a fresh thread (coordinator decisions 2026-12-22 06:23Z)
Decisions: keep 8 patch plies and fix the fin load; rim caps (16x4 mm CFRP plus end frames) for the pod cut-out; deflection-limited single DA 26 for the 0.068 m2 canard (about 4.4 deg above 50 kPa).
To do, in order:
1. Solid-element fin fitting model (tip fin root on the wing slot: 4 M3 per slot edge, 7075 angles, patch) to replace the single-node fin load introduction in `wingstruct/fem.py fin_loads`; then re-evaluate FIN+LC2/LC3/LC8 and the P(MS<0) study (`structlight/mc_sens.py`). F.1 sideslip CFD from the CFD thread gives the fin load.
2. Rerun joints FE on F.1 (`joints/` per joints/HANDOFF.md: hatch, slip, unit, hinge, build_docs; the hot joint moves to x about 2.2 m, wing lug and fin fitting positions follow the wing LE 1.64 m; mains now on the wing-root frames).
3. Build-ready structural content for the package thread: layup schedules per part (wing 6-ply [45,-45,0,0,-45,45] + patch, fins, canard, fuselage sandwich zones, duct, frames), tooling and mould approach for amateur workshops (see structlight/DFM.md), bonding and fastener callouts, proof-test and inspection steps per part, with figures (benny-brand skill; units US customary with SI in parentheses).
Context note: this thread is near its 300k budget; start a fresh thread from this file and PR #76.

## Thread 3 (2026-12-22, Rev F.2) — fin fitting, joints, build content
Branch same (claude/project-thread-ygzap4, PR #76), F.2 (b0fae18) merged. Run with `SSRC_REV=F2`.
- `structlight/finfit.py` (`python3 -m structlight.finfit bond|bolts <mesh mm> <rib mm>`, ~1 min, env FF_Y1/FF_PY1/FF_NOLOAD/FF_TAG): C3D8I solid sub-model of the fin fitting with displacement boundaries from the global shell. Bonded angles: all hardware FI <= 0.22; bolts-only: rib/patch FI ~3. Skin hot spot (FI 1.5 behind the fin) is a boundary artefact (persists with zero fin load), so the shell (MS +0.11, P(MS<0) 33 %) stays the margin basis. Results `out/finfit_*F2_*.json`.
- `mc_sens` rerun on F2: unchanged (33 %). Joints: `HATCH_LOADS=structlight/out/zone_loads_F2.json python3 -m joints.hatch side`, `SLIP_N_FLUX=26.8e3 python3 -m joints.slip` done (slip hot-case bolt zone MS +0.08, was +0.19). Not rerun: wing-lug unit stack (needs lug temperature, rear spar frame now x 2.09 m in the engine bay), fin saddle obsolete.
- `structbuild/`: `BUILD_STRUCTURE.md` (report-ready sections 1-8), `SSRC1_RevF2_Structure_Build.html` (`python3 -m structbuild.build_html`), `figs.py` (figures), `canard_stub.py` (two-HV70 stub shaft/bearing sizing: 61800 bearing fails on the outer position at the 32 mm annulus, needs C0 >= 830 N).
- Open: sideslip CFD fin load, coupon allowables, lug temperature, proof of adhesive on the fin angles, 6000-class bearing C0 (unverified).
- Clean after FE runs: `git checkout fuselage wingstruct/out/lc2_fields.json`; fea dirs are gitignored.

### Follow-ups closed (2026-12-22 07:10Z)
`structbuild/followups.py` -> `out/followups.json`: canard bearing SKF 6000 (C0 1.96 kN, RS listing; +0.068 kg), fin angle channel + 3-ply wrap strap (MS +0.30 with 0.5 peel factor; +0.023 kg), slip joint: the 716-762 MPa bolt-zone value is a point-tie singularity; real thin item is the BMI doubler bearing (MS +0.02) -> 5-ply doubler (MS +0.27, +6 g). Wing-lug unit stack rerun with `UNIT_FAX_SCALE=1.13 UNIT_FLAT_SCALE=1.03 python3 -m joints.unit wing` (stresses +3-8 %, lug T 123 C unchanged). BUILD_STRUCTURE.md Sec. 9 = ground-run fan and cool-down requirement (propulsion lug_temps.json).

## Thread 3, Rev G.0 pass (08:15Z)
Files: fus_g.py, fusG.py, g_fin_trials.py, g_fin_q28.py, g_skin_q28.py, structbuild/aft_thermal_G.py; BUILD_STRUCTURE.md Sec. 10. Findings: fin case fails at old q (−0.55), +0.16 at 28 kPa up-fin only; pod corner radius ≥10 mm; Ti frames at hot module; blanket 2 mm; savings table TBL 10.3 (net −0.35 kg conditional). Open: G.0 sideslip CFD load, fin MC rerun at 28 kPa, canard/elevon servo downsizing, module-shell-as-structure with engine thread, rebuild figures with SSRC_REV=G. After FE runs: git checkout fuselage wingstruct/out/lc2_fields.json.

## Thread 3, G.2 updates (to 21:50Z)
BUILD_STRUCTURE.md 10.8-10.16: fin 235 mm + aft-only 16-ply patch (xi0 0.34, y0 0.15) MS +0.61, P 0.9 %; plug rejected (finfit_g.py); thin surfaces dropped; gear d2/d3 wheel well: shell FE not converged (g_well_shell*.py, g_well_d3.py), needs a solid sub-model with the real bulge; pivot x 1.74 needs a 360-degree external belt; servo aft of x 2.17. fem.py has an optional g.zoff (lower-only bulge). Wing-load term in MC still unwired (n_pos does not reach FIN cases). Always `git checkout fuselage wingstruct/out/lc2_fields.json` after FE.

## Thread 3 close-out items (21:55Z, successor please read)
- Gear d3 well (10.16, 10.17): shell FE cannot resolve the 56 mm well and does not converge on refinement (g_well_d3m.py adds ribs at every station); no probability claimed; conservative 12-ply lower-skin doubler (+0.056 kg) plus a 3-coupon bending test specified; fallback c.
- Remaining build-instruction work: rebuild structbuild figures and HTML on Rev G.2 (`SSRC_REV=G` structbuild.figs, build_html still F2 content), merge sections 10.x into the numbered build sections, rerun the wing flutter (DLM) on G (not done; 1B 171 Hz, 1T 255 Hz in the shell model), fix the unwired wing-load term in the fin Monte-Carlo (n_pos/ult does not reach FIN cases), solid sub-model of the well (finfit_g.py is the template), canard servo downsizing at the 28 kPa cap, module-shell-as-structure with the engine thread (credit −0.07 kg only).
- Booked structure mass deltas since G.0 (kg, both wings unless noted): hatches −0.17, down fins −0.15, module shell −0.07, slip doubler −0.006, Ti frames +0.08, aerogel +0.09, corner doubler +0.01, tank skin 3-ply +0.07, tail +0.015, doublers +0.03, fin patch 16-ply aft-only 0.00 (vs 8-ply), gear d3 +0.20.

## Thread 4 (2026-12-22 22:10-23:10Z): wheel well and pivot
Read `structlight/WELL_FE_REPORT.md` first. New: `wellfe.py` (converging gmsh+ccx wing root model, verdict ACCEPT CONDITIONAL for d3 with 12-ply doubler + rim, LC5 MS +0.18; rib 1 move/notch), `pivotfe.py`, `pivot_hand.py` (saddle footprint >= 100 x 80 mm). Setup: `apt-get install calculix-ccx libglu1-mesa`; `pip install gmsh numpy scipy`.
Not done (Job 3 and open): hat pedestal bending + deformable hat model, band ovalisation check; fin-zone disagreement (my FI 1.3-1.4 at x 2.18 y 0.19 vs global 0.62; rerun finfit_g/finfit on rc6); wing-load term in fin MC; flutter on G; merge 10.x; figures/HTML rebuild on G.2; booked mass deltas (doubler 12+rim 0.049 kg both sides vs 0.056 booked; 18 plies +0.039). Clean after FE: `git checkout fuselage wingstruct/out/lc2_fields.json` (fea dirs gitignored).

## Thread 5 (2026-12-22 23:00-): fin zone, pivot, hinge 1
Read `structlight/FIN_PIVOT_REPORT.md` (copy /mnt/project-files/structure_pivot/). Done: Job 1 (wellfe fin-zone 1.3-1.4 is a load-introduction artefact; solid fitting 0.15-0.24, global 0.58; no mass; SAS beta <= ~4 deg needed), Job 2 (`pivotfe2.py`: saddle 100x80 Ti 1.5 mm, pedestal 50x40, band must be >= 1.2x25 mm; saddle corner not proven; servo-stall cap not deterministic, P(fail) table, bench torque test), Job 3 (hand: lug plate). Not done: coupon/test plan insert, BUILD_STRUCTURE merge of 10.x, flutter on G, fin MC wing-load term, figures/HTML on G.2. Env additions: wellfe WF_SWEEP/WF_FINBAND/WF_FINEDGE, finfit_g FF_ARM/FF_PYA0/FF_CAPN. After FE: `git checkout fuselage wingstruct/out/lc2_fields.json`.
