# Mass-properties model handoff (thread "Build bottom-up mass and inertia model", branch claude/project-thread-es78ts, stacked on PR #12 branch)
- Code `src/ssrc/massprops/`: `bom.py` (components, status, sources, shapes; parametric from params/ssrc1_revE.json), `model.py` (roll-up, tensor, fuel table, margin, Monte-Carlo, fuel-volume check), `xlsx.py` (workbook with live formulas), `report.py` (figures, HTML, JSON), `chapter.py` (deliver chapter `docs/massprops/chapter.json`, id `mass`). Run from `src/`: `PYTHONPATH=. python3 -m ssrc.massprops.report`.
- Outputs: `docs/massprops/SSRC1_RevE_MassProperties.{xlsx,html}`, `analysis/massprops_revE.json`.
- Other threads: edit blue cells in the workbook `Components` sheet (or `bom.py`), log in `Change log`. Workbook formulas verified vs Python to 5 digits via LibreOffice recalculation.
- Body axes: x aft from nose, y right, z up; Ixz = +sum(m x_fwd z) (tensor entry is -Ixz).
- Findings: CG 19 mm aft of Rev E handoff (1.906 vs 1.887 m launch); roll inertia 0.19 kg m2 vs legacy 1.47; maturity-weighted growth puts mass 0.49 kg over cap; fuel volume does not fit around the duct (3.6 L vs 4.6 L); engine accessories 1.2 kg ASSUMED.
- Open: weigh real parts; fuel tank location/volume owner; aft-settling fuel CG; feed CG/inertia into reve.py/stability (not done: Rev E thread owns it).
