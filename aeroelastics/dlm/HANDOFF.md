# DLM flutter workstream handoff (2026-12-18, thread "Verify flutter with doublet-lattice", branch claude/project-thread-f6ucmm, stacked on PR #12 branch)

Report `REPORT_DLM.md`, chapter `chapter.json` (id `flutter_dlm`), GVT detail `GVT_PLAN_DLM.md`, figures `figs/`, results `analysis/aeroelastics/dlm_results*.json`.

Run (from `aeroelastics/dlm/`, needs numpy scipy matplotlib; set OMP_NUM_THREADS=1 and run parts in parallel, about 3 to 4 min per case with the 16-box wing lattice):
`validate.py`; `run_dlm.py PART NPARTS` (+ `rerun_k0.py`), `run_dlm2.py` (sweeps, piston bridge), `run_dlm3.py ARM` (avionics elevon), `run_dlm4.py` (servo mass), `run_dlm5.py` (tracks), `run_dlm6.py PART 4` (16-box flap cases), `run_dlm7.py PART 4` (Rev E.3 wing + split panels + tip fins), `run_dlm8.py` (tip-fin sensitivity), `run_dlm9.py` (ply study); `figs.py`; `build_chapter.py`. Parts are merged by hand into `dlm_results.json`, `dlm_results7.json`, ... (see git history of this folder for the merge snippets).

Files: `dlm_core.py` kernel and lattice, `flutter.py` System and p-k, `modes.py` FE-calibrated surfaces, `wing_rework.py` PR #43 wing and ply scaling, `tipfin.py` tip-fin coupling.

Non-obvious:
- A 10-box lattice under-resolves the flap hinge moment; use 16 boxes for anything that depends on hinge arm.
- Margin = sqrt(density multiplier); 0.55 means unstable at the lowest scanned density (0.3), "none" = stable to 80x.
- Free flap (k = 0) with hinge arm 0.3 or less diverges aerodynamically (negative hinge stiffness); a zero-frequency root needs the threshold floor in `rho_scale_crit`.
- Two flaps on one panel need distinct DOF names (`_flap(name=...)`); the p-k tracker excludes claimed roots (earlier duplicate-branch bug).
- Tip-fin model: fin is a rigid body fitted to the wing along its root chord (rigid_root=True; the pointwise-slope version overstated fin inertia, see REPORT erratum; run_dlm10.py reconciles with PR #40). Planar kernel only, no wing-fin interference; the "fin aerodynamics only, mass off" case is a spurious 2.2 kHz flutter.
- Do not use results for Mach 0.95 to 1.05 or flap buzz (outside the method).
Open: FE-coupled tip-fin model and interference, wing engine cut-out FE, CFD-coupled transonic check, servo stiffness data.
