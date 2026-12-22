# cfd/converge: how to run a CFD case (written 2026-12-22 for the "Cut transonic drag" thread and later)

Branch claude/project-thread-12vjot (PR #86), based on the baseline PR #75 branch. Everything is driven from `cfd/converge/` (run with `cd cfd/converge`).
Setup in a fresh container: `apt-get update; apt-get install -y openfoam calculix-ccx; pip install scipy matplotlib cadquery aerosandbox pyvista openpyxl`. OpenFOAM is ESI v1912; `source /usr/share/openfoam/etc/bashrc` (the scripts do it). 4 cores assumed (`sweep.NP`).

## Geometry from STL
- `ext_geom.build(params.json, out.stl, items, body_csv=None)` builds a closed STL (body axes: x aft, y right, z up, nose at x = 0). Body = inlet-subtracted EQUIVALENT body (area = OML minus inlet capture; no flow through the inlet, so no spillage/additive drag), jet not modelled except an optional solid plume stand-in (item `plume`: 47 mm radius growing to 55 mm over 0.6 m, ASSUMED).
- Params: `params/ssrc1_revG.json` (G.0), `ssrc1_revG2long.json` (2.57 m), `ssrc1_revF2.json`. Items: `pod fpv gear nose chute bprime bprime15 bprime20 aprime gear2 fpv2 tailA/Aj/B/Bj/R bodyonly bm_smooth bm_smoothwaist`; CAD G.2 items (with `body_csv=/mnt/project-files/cadasm/g2/area_curve_G2_long.csv`): `cad_wing cad_canard cad_fin cad_spine cad_nose cad_gear cad_chute gearJ plume swfin:<sweep_deg>` and thickness `cad_wing:t0.75`.
- To add your own shape: write a function in `ext_geom.py` that returns a cadquery solid, add its name to `CFG` in `run.py`.

## Mesh and run (one command per case)
- Medium mesh = snappyHexMesh dx0 0.10 (surface cell 12.5 mm, about 250k cells); coarse 0.14, fine 0.0714 (about 690k). Family ratio 1.4.
- Baseline from impulsive start (about 70 min on 4 free cores for 56 ms): `python3 run.py --params P --tag T --alt 9000 [--body-csv X.csv] abase clean 1.05`
- Variant (geometry change, mapped from the clean baseline of the same tag or `--base-tag`; 36 ms, about 35 min): `... fmap <cfg> 1.05 0`
- Attitude or Mach change on the same mesh: `... arest clean <M> <M_from> [alpha_deg] [beta_deg]` (`--alt` target altitude, `--src-alt` source altitude).
- Results append to `results/runs.jsonl` (CD, CL, Cm about x 2.0066 m, last 5 write times with spread). Drag N = CD x q x 0.25 m2 (Sref is fixed at 0.25 m2 in `sweep.py`, also for 0.20 m2 wings).
- `split.py <case> <params> <alt> <M>` gives pressure drag by component and by x. `gci.py` Celik GCI on coarse/medium/fine rows. `area_plot.py` area distribution vs Sears-Haack.
- Axisymmetric: `axi_body.py` (see /mnt/project-files/cfd/README_axi.md).
- Do not run two OpenFOAM jobs on the same 4 cores: MPI busy-waiting makes both slower than sequential.
- Background jobs die with the session container; scripts resume where they can (`done()` checks runs.jsonl).

## Results so far (Euler pressure drag, medium mesh, M1.05, 9 km, q 23.7 kPa) in `results/`
See REPORT notes in the PR; clean F.2 303 N, clean G.0 288 N. Friction is added from the chain: `Aero.friction_DA` (G.0 145 N, F.2 180 N).
