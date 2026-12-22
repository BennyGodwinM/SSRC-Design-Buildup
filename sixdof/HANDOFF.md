# Six-DOF sim handoff (Rev F) — thread "Build six-DOF flight simulation", PR #80

Run from `src/` with `PYTHONPATH=.`. Code `src/ssrc/sixdof/` (vehicle, aero, env, sim, ctrl, mission, analysis, latdesign, scenarios, report), tests `tests/test_sixdof.py` (8 pass).
Regenerate: delete `sixdof/vehicle_db.json` if params OR gear_f/out/geom_f.json change (gear is NOT in the hash; ~80 s), `python3 -m ssrc.sixdof.latdesign 0.16 0.19 0.25 0.35 0.45 0.6 0.8 0.95 1.1 1.2`, `python3 -m ssrc.sixdof.scenarios mission margins response fuel failures mc field` (~25 min), `python3 -m ssrc.sixdof.report`.
Outputs: analysis/sixdof/*.json, sixdof/SSRC1_RevF_SixDOF_Report.html (+figs/).

## Findings that do not close
1. 4.5 kg tank cannot fly the full mission: best landed burn 5.39 kg (5.9 kg with 0.10 kg + 60 s idle reserve). Idle time on the 180 deg return/approach (~230 s) is the gap to the mission thread's 3.94 kg.
2. Liftoff is pitch-authority limited: ~160-170 kt, 500-700 ft, vs 112 kt / 143 ft in gear PR. Mains 0.36 m behind CG, canard torque-limited.
3. Landing roll no chute with brakes 2,400 ft at 125 kt approach; slower approach hits alpha limiter/tail scrape.
4. T/D ~1.0 at M1.1 3 km at 26.6 kg; MC P(>=5 s above M1.02) 64/75/100 % at 3/4/5 km.
5. SAS plant canard Cm_delta 8x below CFD (sim uses CFD). Old lateral gains invalid at approach.
6. Yaw (Kr) term destabilises the nonlinear loop above M0.4 -> off there (lat_design.json redesigned incl. 1.35x fuel what-if). Dash DR zeta only 0.14-0.2 open loop.
7. Failures: pitch gyro loss, frozen alpha vane (approach), flameout at approach/dash start, roll gyro loss at dash, elevon hardover at dash all depart; no FDI modelled.
8. Landing MC: only 29 % inside limits (sink ok 81 %, offset 33 %): autopilot has no wind drift correction. Moderate turbulence + 20 kt wind lands at 7 m/s sink.

## Open / assumed
Servo bandwidth 100 rad/s, spool lags, sensor noise, Cl/Cn at M>1.1, alpha table fade M0.3-0.9 are ASSUMED. Autopilot is a harness. The 1.35x fuel runs extrapolate mass/CG linearly (what-if only).
