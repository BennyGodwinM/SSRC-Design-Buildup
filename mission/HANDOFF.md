# Mission fuel and performance workstream handoff (2026-12-18)
Branch claude/project-thread-vtes9i, stacked on the PR #12 branch (claude/project-thread-7fbkyc). Own folder `mission/`, chapter id `mission`.

Run (repo root; needs numpy scipy matplotlib openpyxl): `python3 mission/mission_model.py --rebuild` (thrust/drag tables), `PYTHONPATH=src python3 mission/sm_table.py` (after deleting out/sm_table.npz), then `python3 mission/study.py && python3 mission/extra.py && python3 mission/report.py && python3 mission/build_docs.py` (~15 min). `sm_table.py` caches the static-margin table (delete out/sm_table.npz after `ssrc.reve calibrate` or params changes).

## Findings
- Baseline (4 km, M1.1, 10 s dash, 90 s ground idle): burn 3.94 kg (8.7 lb); 2.45 kg burned before the dash; idle phases (ground + descent) are 43 % of fuel because P1000 idle is 550 ml/min = 7.3 g/s.
- Minimum load (reserve B = 0.10 kg + 60 s idle): 4.5 kg at 5 km, 4.9 kg at 4 km (straight out, glide back); 4.25 / 4.5 kg with an idealised orbit climb. 3.3 kg and 3.7 kg infeasible (all lean measures together: 3.75 kg).
- Stability floor: fuel on board at the transonic crossing must be >= 1.70 kg (46 % of 3.7 kg) with the committed (pessimistic) cfd_pitch_cal; +5 pts SM cuts the load floor to 3.4 kg. Mission fuel binds first.
- Mass cap: load 4.5 kg needs dry <= 20.4 kg vs 23.18 kg modelled: the Rev E thread must cut about 2.8 kg more (or choose lean ops).
- T/D risk dominates: MC (thrust 6 %, drag 12 %) reaches M1.1 in 58 % (4 km) / 71 % (5 km) of cases; T/D at M1.1 is only 1.04 (4 km) / 1.09 (5 km); M1.15+ at 4 km is not reachable.
## Not modelled / caveats
Idle airflow scaling and ram drag (ASSUMED), canard/elevon trim drag, turn cost of a racetrack route (orbit climb is idealised), engine-off windmill drag, wind, ISA offset, flutter placard. JetCat envelope stops at M0.9.
