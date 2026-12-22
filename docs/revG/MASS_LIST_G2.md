# Rev G.2 rc1 ranked mass list and growth audit (2026-12-22 10:50Z; revG2/growth_audit.py)
Bill 24.07 kg (23.52 kg without the 0.556 kg legacy contingency); growth allowance by the project policy 1.69 kg (P08 module 0.454, fuel 0.25, engine 0.108, contingency 0.083 removed in MC, rest 0.80). Probabilities are my judgement (ASSUMED); kg = credible lower value minus booked.
## A. Growth allowance item by item (basis F, P(<=25 kg))
| Step | Growth kg | Row sd kg | P50 kg | P(<=25) |
|---|---:|---:|---:|---:|
| Policy table (status 2/5/10/15 %) | 1.69 | 0.68 | 25.11 | 46 % |
| Module P08 as bottom-up (sd 6 %, growth 5 %) | 1.39 | 0.36 | 24.78 | 60 % |
| + fuel is a load (sd 2 %, growth 0) | 1.14 | 0.28 | 24.53 | 72 % |
| + COTS gear rows at vendor masses (2 %) | 1.02 | 0.27 | 24.42 | 77 % |
| + avionics rows at vendor/bench (3 %) | 0.91 | 0.27 | 24.31 | 82 % |
| + engine weighed on receipt | 0.81 | 0.25 | 24.21 | 86 % |
| **Justified now** (module 10 %/10 %, fuel load, COTS gear 3 %, avionics 5 %, engine unweighed) | **1.10** | 0.36 | 24.50 | **73 %** |
Reading: 0.59 kg of the 1.69 kg is not justified today: fuel 0.25 kg (the 5.0 kg is a load set by tank policy; fuel shortfall is a mission/dash risk, not MTOW growth), module 0.15 kg (bottom-up with the afterburner thread's P10-P90 2.94-3.32 gross), COTS gear 0.12 kg, avionics 0.1 kg. I do not release more on the module: it has never been built, the ABM ranges are assumed, and this project's own history is +0.75 kg on the hot section (H1) and +2.3 kg of upward re-estimates since first closure; the justified row sigma of 0.36 kg is mostly the module (0.30 kg). Release the rest only as rows are weighed (engine -0.108 growth, module after a rig article). P(<=25 kg) is therefore 46 % on the table, 73 % on the justified-now basis; carry 73 % only if the items below are accepted as status changes, otherwise 46 %.
## B. Ranked list of mass items above 0.05 kg
| # | Item | Owner thread | Booked | Credible low | Saving kg | P | Evidence to book |
|---|---|---|---:|---:|---:|---:|---|
| 1 | Growth allowance by item (section A) | integration | 1.69 | 1.10 | 0.59 (expected value, not mass) | 0.8 | status changes recorded per row; module weighed as a rig article |
| 2 | Tank 5.0 -> 4.8 kg (fuel 0.20 + bladder/skin 0.05) | six-DOF | 5.0 | 4.8 | 0.25 | 0.5 | fuel MC with reheat cut-off at M1.05 (max Mach P50 1.14 so reheat currently overburns), 17.4 g/s flow (-0.05 to -0.1 kg), landing runs fixed (3 of 24 did not land); state policy P90 vs P50+reserve |
| 3 | All-ER-150 gear (1.67 kg vs 1.85 gear+chute) | gear | 1.85 | 1.67 | 0.18 | 0.35 | published ER-150 rating (20 kg) against 1.25 x landing weight; drop-rig test; published data only |
| 4 | Reheat module: O6 gutter -0.12 (if flame holds at 0.94 without it), ECU delta -0.05 | afterburner | 3.025 | 2.85 | 0.18 | 0.4 | rig flame stability map, ECU replacement design |
| 5 | Avionics A3: DA15/X10 servos, harness, packs | avionics | 2.46 | 2.27 low/medium, 2.14 high | 0.19-0.32 | 0.5 | bench torque and cell tests (BT-06), range tests |
| 6 | Layout Z vs L (pouch cells, buried servos, no dorsal spine) | avionics + CAD | L +0.066 | Z -0.10 vs L | 0.07 net of bump skin | 0.3 | 2C pouch cell test, heater, servo clash check (0.8 mm margin) |
| 7 | Shell-as-structure on the module (Ti aft tube deleted) | structure + afterburner | 0 | -0.07 | 0.07 | 0.5 | module shell carries 570 N m (+0.25 kg, deletes 0.35 kg tube) |
| 8 | Firewall/heat shield P06 | propulsion | 0.228 | 0.15 | 0.08 | 0.4 | thermal model with the ABM wall temps (1157 K peak, 2 mm aerogel) |
| 9 | Duplicate tail scaling: sL x 2.57/2.8 on fuselage rows (+0.05) and structure tail +0.015 | integration | +0.065 | +0.025 | **0.04 (book now)** | 1.0 | arithmetic: remove the 0.015 or the sL part; G.2 final |
| 10 | Wiring harness Y92 | avionics | 0.34 | 0.29 | 0.05 | 0.4 | harness mock-up and weigh |
| 11 | 50 mm main wheels (O2) | gear | 65 mm | 50 mm | 0.05 + 8 cm2 less frontal | 0.3 | tyre load rating test (unrated) |
| 12 | Chute 0.31 -> 0.25 m2 | gear | 0.22 | 0.18 | 0.04 | 0.3 | landing-roll MC with 0.25 m2 |
Obsolete: liner 0.6 mm (-0.4; ABM-1 is already 0.5 mm, 0.71 kg), tapered 2100 K liner is an add (+0.04 to +0.14), C-D nozzle (+0.15 not worth it), DA15 -0.2 (in item 5). Probability-weighted total of items 2-12: about 0.55 kg, plus the growth audit. Conditional adds not booked: 8 % rating (no mass), R-lite nozzle Cv +0.05.
## C. Effect on P(<=25 kg), basis F policy growth, rc1
Taking items 2, 9 now plus 4 and 6 at half weight (-0.45 kg): P50 24.7, P(<=25) about 62 %; items 2-12 all landing (-1.1 kg): about 85 %; each 0.25 kg is worth 8-11 points between 40 and 70 %.
