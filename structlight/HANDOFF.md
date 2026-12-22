# structlight handoff (2026-12-22)
Branch claude/project-thread-ygzap4 off claude/project-thread-u3c10t. Files only under `structlight/`.
- `LEVERS.md`: ranked structural mass levers with kg, risk, basis (first pass done, about 0.84-0.93 kg of the 1.2 kg target; the rest needs the down tip fins deleted, a stability decision).
- `handchecks.py` -> `out/handchecks.json`: aft tube gauge, mount ring wall, longeron caps.
Done since: FE reruns for W1 (`wing_trials.py`, run `PYTHONPATH=. python3 -m structlight.wing_trials`, 12 s per trial) and lever 5 (`fus_trials.py`: `FUS_VARIANT=lean2 PYTHONPATH=src:. python3 -m structlight.fus_trials 0.3 0.25`; afterwards `git checkout fuselage` because fus_fea overwrites the fuselage thread's lean2 outputs). Changed `wingstruct/fem.py` (optional patch xi0/xi1) and `params_ws.json` (patch xi0 0.34); wing results JSON/docs not regenerated. Proven total about 0.93 kg.
Not done (remaining): FEA reruns at the new gauges (wing patch/doubler load case, aft tube thermal, ring buckling at 2 mm), confirming bookkeeping overlaps with fin/canard/wing owners, bom.py edits (owned by the Rev F mass thread).
Run needs: scipy numpy matplotlib openpyxl, apt calculix-ccx.
