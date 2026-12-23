# SSRC-1 Rev F.2 closure study: the best path to 25 kg and its probability

Basis: F.2 bill (frozen b0fae18, 27.52 kg nominal, MC P50 27.6-27.8 kg on the status-weighted basis), `src/ssrc/reve_f_closure2.py` (`analysis/revF2_closure2.json`), `analysis/engine_study.json`. Success probabilities below are my judgement (ASSUMED), not data.

## 1. Where the mass goes (F.2, kg / lb)
Engine and installation 12.34 / 27.2 (45 %), fuel system and fuel 6.02 / 13.3 (22 %), gear 1.84 / 4.1, avionics 2.00 / 4.4, wing-canard-fins 1.97, fuselage 1.88, chute 0.25, joints 0.27, amateur allowance 0.30, contingency/growth 0.65-0.77. Engine plus fuel are two thirds of the aircraft.
Cost of each requirement or decision against the cheapest alternative (kg): retractable gear vs rail launch with belly skid **1.5** (1.84 vs about 0.35 skid + 0.15 lug); COTS gear premium (ER-200 over ER-150) 0.34; drag chute 0.25; FPV (unit, 21700 packs, dorsal fairing) 0.21; fuel 5.2 vs the 3.7-3.9 kg burn of the mission thread 1.3-1.5 (reserve, idle, sim profile); growth allowance 0.77; amateur-workshop allowance 0.30; pod rim caps 0.12; larger canard for liftoff 0.14 plus its dash drag.

## 2. Mission and fuel (kg saved, if achieved)
Engine shutdown for the glide 0.75 (needs an airstart; propulsion PR #82); idle 60 s to 30 s and reserve to 0.10 kg 0.30 (mission ladder L3 0.25); better sim profile 0.20 (six-DOF PR #80 says the full mission burns 5.4 kg, so even the 5.2 kg tank is 0.2-0.7 kg short today); higher dash altitude (5 km) trims climb fuel but adds nothing to the tank volume. Takeoff at reduced fuel is not possible: the mission needs the fuel for the first flight and refuelling is between flights.

## 3. Engines (dash probability and MTOW; engine_study masses re-based on the F.2 bill by difference)
| Engine | MTOW (kg) | T/D M1.1 4 km (model) | T/D M1.02 4 / 5 km | Dash probability |
|---|---:|---:|---|---|
| P1000 dry | 27.6 | 1.09 (median 0.97 with the propulsion wide prior) | 1.17 / 1.22 | 37 % P(T/D>=1) at M1.1, 4 km |
| P1000 + reheat (x1.30, +2.7 kg) | 30.3 | 1.33 | 1.42 / 1.48 | about 98 % |
| P550 + reheat, airframe scaled 0.74 in frontal area | 22.3 | 0.84 | 0.89 / 0.93 | about 0 %: M1.02 does not close even at 5 km |
A smaller JetCat with dash-only reheat lands 2.7 kg under the cap with margin on paper, but its T/D is below 1 at every Mach and altitude in the study (thrust short by 10-16 % at M1.02, 5 km); it would need about 7 km test altitude or a stronger reheat than anything modelled. Nothing between P550 (550 N) and P1000 (1,100 N) exists in the JetCat line; the PBS TJ100/TJ150 weigh 17 kg. So a lighter engine does not exist today for this dash.

## 4. Mass spiral
Each kg removed from the dry bill removes about 0.1 kg of fuel (mission thread: dry 23.2 kg, 3.9 kg burn) and about 0.02 kg of gear/structure load: use a factor 1.12 on any saving. It is small because 66 % of the mass (engine, fuel) does not scale with the rest of the airframe. A P550 airframe is the only case where the spiral is large (22.3 kg above), and it fails the dash.

## 5. Growth allowance policy
Current allowance (massprops GROWTH): VENDOR 2 %, CALC 5 %, EST 10 %, ASSUMED 15 % of each row, 0.77 kg over the flat contingency. As rows are weighed it should collapse toward 2 %: about 0.3 kg (60 % probability) is recoverable once the structure, avionics and gear rows are weighed. Rule: no row counts as closed until a weight is recorded against it.

## 6. Best path to 25 kg and its probability
Stack of next levers (all in `analysis/revF2_closure2.json`, with source and probability): ER-150 gear 0.34 (35 %), glide shutdown 0.75 (40 %), reserve policy 0.30 (50 %), down fins 0.15 (40 %), hatches 0.17 (50 %), weigh-as-built growth 0.30 (60 %), engine length 0.10 (50 %), drop FPV 0.21 (50 %), pod rim 0.12 (60 %), profile 0.20 (30 %). **If every one succeeds MTOW is 25.0 kg: exactly the cap, no margin. With the stated probabilities MTOW P50 is 26.5 kg, P80 27.0 kg, P(<=25.0 kg) about 1 %, P(<=26 kg) about 24 %.** Expected saving 1.2 kg.
**What stays above 25 kg if nothing structural changes**: about 2.5 kg (5.5 lb) at P50 (27.5 kg now, 26.5 kg with the next levers).
**Recommendation**: (1) the engine and the retract requirement are the only large lines left: retractable gear costs 1.5 kg over a skid and the P1000 sets 11 kg, so no combination of subsystem trimming reaches 25 kg with margin. (2) Pursue the lever stack above anyway, because it also lowers risk (weighed rows, a real fuel figure). (3) Close the largest unknowns with cheap tests first: weigh the engine, vendor confirmation of ER-150 rating and engine length, a glide-shutdown airstart test on the rig. (4) A compliant 25 kg aircraft needs either a thrust-matched engine lighter than the P1000 that does not exist, or a change of requirement (skid/rail launch, chute and FPV removed): these decisions are Benny's; the numbers above are what they cost.
