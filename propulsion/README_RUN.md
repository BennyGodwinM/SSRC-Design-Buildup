# How to run the propulsion models (PR #82, 2026-12-22)
Run all from the repo root. Needs numpy scipy matplotlib openpyxl markdown.
- Engine deck (calibrated cycle): `propulsion/p1000_deck.py` (`P1000(flow_exp, egt_cap_C, sfc, eta_c, duct=duct_revE).point(M, h)`).
- Uncertainty module for Monte-Carlo: `propulsion/weight/engine_uncertainty.py`: `from engine_uncertainty import draw; S = draw(400, seed); S["eng"][i](M, h)` -> F (N, uninstalled, unit-scaled), mf (kg/s), egt_C; multiply F by S["inst"][i]. Distributions listed in the module docstring; sfc must stay >= 0.131 kg/N/h.
- Weight/fuel/tank study: `python3 propulsion/weight/weight_calc.py; python3 propulsion/weight/build_weight.py`.
- Reheat: `python3 propulsion/reheat/reheat_calc.py; reheat_thermal.py; build_reheat.py`. `reheat_calc.wet(eng, M, h, Tt7, eta)` gives wet thrust, fuel, nozzle area ratio.
- Thrust rig and installation: `python3 propulsion/rig/rig_calc.py; build_rig.py; build_report_rig.py`.
- Lug-station temperatures: `python3 propulsion/weight/lug_temps.py`.
Handoffs: propulsion/rig/HANDOFF.md, propulsion/reheat/HANDOFF.md, propulsion/weight/HANDOFF.md. Reports in /mnt/project-files/propulsion_rig/.
