# Phase 1.2: Conceptual design (revised for Boom rules)

Supersedes the first draft. Rocket assist, dive-assist and the 14 kg assumption are gone. Estimates come from `models/excel/phase1_sizing.xlsx` (live formulas; change the Inputs sheet) and `tools/sizing.py`.

## Mission profile (Boom flight)
1. Takeoff from a paved runway, gear up, climb to the test altitude.
2. Accelerate in **level or climbing** flight to M1.2 and hold ≥10 s (rules need 5 s at ≥1.0 indicated 1.02). Altitude may not fall by more than 10 m.
3. Decelerate, turn, repeat on the reciprocal heading, land, turn around the aircraft and fly again the same day.

## Propulsion options (rockets are banned)

| Option | Fit |
|---|---|
| 2 x 400 N class turbojets | Possible with a very small wing; poor takeoff margin |
| **3 x 400 N class turbojets** | **Baseline (Mid tier)**; T/D about 1.5 at M1.2 |
| 2 x 600 N class turbojets | Same thrust, fewer parts, higher cost |
| Afterburning small turbojets | Highest thrust per unit of frontal area, fuel-hungry, heat |
| Ramjet / pulsejet | Rejected: M1.2 start needs an assist, poor reliability |
| EDF | Rejected: cannot go supersonic |

Engine data are class estimates and must be replaced with datasheet and thrust-vs-Mach data in Phase 3.

## Configuration
Slender area-ruled fuselage, thin (3 to 4 percent) sharp-edged wing about 0.14 m², all-moving tail, twin-fin or single fin, buried engines with pitot or chin inlets, retractable tricycle gear. Final layout in Phase 2 through an OpenVSP trade.

## First-pass sizing at M1.2, 25 kg, 100 m, ISA

| Scenario | Installed T (N) | Drag (N) | T/D | Tier |
|---|---|---|---|---|
| A: 2 x 400 N, S 0.10 | 599 | 418 | 1.43 | Low |
| **B: 3 x 400 N, S 0.14** | 899 | 584 | 1.54 | Mid |
| C: 2 x 600 N, S 0.14 | 899 | 584 | 1.54 | Mid-High |
| D: 3 x 600 N, S 0.18 | 1348 | 751 | 1.80 | High |
| E: 2 x 400 N + AB, S 0.12 | 779 | 501 | 1.56 | Mid-High |

Under the same model, a 2 x 400 N aircraft with S = 0.14 m² has T/D of only 1.03 at M1.2, so the engine count and the wing area decide feasibility. Stall speed at 25 kg: about 163 km/h at S = 0.14 and 193 km/h at S = 0.10 (CLmax 1.4). The drag model is a placeholder (±30%) and is replaced by the Phase 2 aero model. Mach 1.02 (the rules) is reachable with large margin in all scenarios; M1.2 is what Benny chose.

## Risks

| Risk | Severity | Mitigation |
|---|---|---|
| Transonic drag rise makes the level-flight requirement fail: no dive allowed | Critical | 30 percent T/D margin; area rule; thin wing; drag model validated by CFD |
| Mach measurement uncertainty at the panel's threshold | High | Redundant air data, GPS, calibration plan |
| Flutter and divergence at q about 100 to 120 kPa | High | Phase 4 aeroelastic analysis, ground vibration test |
| Control through transonic (pitch trim, hinge moments) | High | All-moving tail, high torque actuators, SAS, altitude hold (B7) |
| Reciprocal runs need a long straight clear range and an FAA authorization | High | Site selection in Phase 5; US only |
| Sonic boom over the ground at low altitude | High | Boom assessment and range exclusion zone |
| Mass: 3 engines, fuel and gear against 25 kg | High | Mass budget (Phase 1.3 goal); target 20 kg empty+fuel margin |
| Same-day second flight: refuel, repair, turbine reliability | Medium | Quick-service design, spare consumables only |
| Funding rules (no VC or institutional money) | Medium | Personal/private crowdfunding |

## Phase 1 result
Under the Boom rules a **3-engine, 25 kg, thin-wing aircraft at about 0.14 m²** is a plausible baseline that holds M1.2 with about 50 percent thrust margin. Next, Phase 2 builds the aero model and OpenVSP geometry.
