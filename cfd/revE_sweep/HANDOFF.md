# Rev E 3-D CFD sweep: handoff

Branch `claude/project-thread-numoco`, PR #34 (stacked on the Rev E branch). Report: `REPORT.md`. Data: `results/database.json`, `results/runs.jsonl` (transonic Euler), `results/runs_lowspeed.jsonl` (40 m/s RANS).

## Method
- Transonic: OpenFOAM ESI v1912 `rhoCentralFoam` (Kurganov, vanLeer, inviscid), snappyHexMesh ~255k cells. Baselines run 56 ms; alpha/beta/control cases mapped from a baseline (`mapFields`) and run 36 ms. Alpha or beta changes need ~50 ms to converge; 16 ms restarts overestimate CL and Cm.
- Low speed: `simpleFoam` k-omega SST, 40 m/s sea level. Function objects (`forces`, `wallShearStress`) fail with a sha1 IOstream error in this build, so forces are pressure-only via pyvista.
- Moments about the nose, coefficients about x_cg 2.0066 m, Sref 0.25 m2, c 0.4835 m, b 0.6325 m.

## Warnings
- Two geometries: the old centre-fin runs (`revE_mesh_L3_*`) use pre-E.3 params; tip-fin and winner runs use the newer ones. Do not compare across them. `revE_g_M110_cnow` is the centre fin on the current geometry (528 N vs winner 534 N).
- Coarse transonic mesh gave CD 0.0427 vs medium 0.0360. Transonic mesh convergence is not finished.
- Low-speed pitch-up beyond alpha ~9-10 deg; canard authority is lost above alpha 12 deg.

## Resuming
- `jobq.py` job files `jobs*.txt` skip finished rows. `lowspeed.py`, `ls_batch.py` (canard -10 still open, resumes from the jsonl), `ls_elev.py`, `ls_meshstudy.py`.
- After a container restart background runs are lost; relaunch the queue. Raw cases live in git-ignored `cfd/openfoam/`.
- Rebuild outputs: `build_database.py` then `build_chapter.py`; figures with `lowspeed_analysis.py`, `contours.py <case> <tag> <t>`.

## Open
- Low-speed canard -10 runs; transonic mesh study on fine mesh; M1.02/M1.2 (aero-calibration thread); contours for more cases.

## Paused 2026-12-19 (Benny: pause until Wednesday)
Low-speed canard -10 batch (`ls_batch.py`) was stopped mid-run; it resumes from `results/runs_lowspeed.jsonl`. Transonic mesh study and M1.02/M1.2 not started. Per Benny, do not restart this thread on Wednesday; start a new thread from this note.
