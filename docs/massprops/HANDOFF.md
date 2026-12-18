# Mass-properties model handoff (thread "Build bottom-up mass and inertia model", branch claude/project-thread-es78ts, stacked on PR #12 branch)
- Code `src/ssrc/massprops/`: `bom.py` (components, status, sources, shapes; parametric from params/ssrc1_revE.json), `model.py` (roll-up, tensor, fuel table, margin, Monte-Carlo, fuel-volume check), `xlsx.py` (workbook with live formulas), `report.py` (figures, HTML, JSON), `chapter.py` (deliver chapter `docs/massprops/chapter.json`, id `mass`). Run from `src/`: `PYTHONPATH=. python3 -m ssrc.massprops.report`.
- Outputs: `docs/massprops/SSRC1_RevE_MassProperties.{xlsx,html}`, `analysis/massprops_revE.json`.
- Other threads: edit blue cells in the workbook `Components` sheet (or `bom.py`), log in `Change log`. Workbook formulas verified vs Python to 5 digits via LibreOffice recalculation.
- Body axes: x aft from nose, y right, z up; Ixz = +sum(m x_fwd z) (tensor entry is -Ixz).
- Findings: rebased on Rev E.3 params (PR #12 0f581b2): see analysis/massprops_revE.json (over cap by ~2.0 kg, CG ~1.74 m). Inputs PR #21,#22,#23 lean2,#25,#26 and doors/tailpipe sleeve are static in bom.py (refresh when source PRs change); fuel station from params layout.fuel_x_fwd_frac.
- Open: weigh real parts; fuel tank location/volume owner; aft-settling fuel CG; feed CG/inertia into reve.py/stability (not done: Rev E thread owns it).
