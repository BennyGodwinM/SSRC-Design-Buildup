# SSRC-1 Rev E SAS simulation files
- `gain_schedule.csv`: scheduled gains, table A (safe on both CFD static-margin interpretations); `analysis/sas/gain_schedule_B.json` is table B (stiff-airframe retune, do not fly until SM is calibrated).
- `models.json` / `sas_models.mat`: closed-loop-ready linear models (SI) at 17 flight conditions: pitch (alpha,q + notch, 7.7 ms Pade delay, servo, gyro, accelerometer, nz integrator), lateral (beta,p,r,phi + chains, washout, ay filter, p integrator), gains K (u = -K x).
- Nonlinear 6-DOF: `python3 -m ssrc.sas.scenarios` (run from `src/` with PYTHONPATH=.) re-runs the nine cases; edit `CASES` in `src/ssrc/sas/scenarios.py`. Aero tables come from `ssrc.reve` through `ssrc.sas.plant`, so a new `params/ssrc1_revE.json` flows through.
- Re-design: `python3 -m ssrc.sas.robust`, `python3 -m ssrc.sas.run_design`, `python3 -m ssrc.sas.gain_table`, `python3 -m ssrc.sas.analyze`, `python3 -m ssrc.sas.figs` (about 40 min on 4 shared cores).
- Units inside files are SI; angles rad unless a key says deg.
