# Phase 1.1: Requirements and compliance matrix

Governing rules: the **Boom Supersonic amateur supersonic RC prize** ([boomsupersonic.com/prize](https://boomsupersonic.com/prize)), as summarised from the public page on 2026-12-11. **Chief engineer action: confirm against the official rules and the referenced Measurement & Verification Protocol before Phase 2 is frozen.** Benny's design choices: target true Mach 1.2, budget as a variable with tiers, all build methods available.

## A. Boom rule requirements (hard, drive everything)

| ID | Rule | Design consequence |
|---|---|---|
| B1 | Fixed wing, MTOW ≤ 25 kg incl. fuel and gear | Mass budget cap, fuel is part of it |
| B2 | Air-breathing only (turbojet, turbofan, ramjet, pulsejet, EDF, combinations). **No rockets, onboard oxidizer, stored high-pressure gas, steam injection** | Rocket boost removed; no dive-assist |
| B3 | Liquid fuel (nitromethane allowed) or gaseous hydrogen; no solid propellants | Kerosene baseline |
| B4 | Live remote pilot with continuous command and immediate abort. Autopilot and SAS allowed | Pilot-in-loop envelope; no autonomous-only |
| B5 | Two qualifying flights, same airframe, same day, sunrise to sunset, witnessed | Fast turnaround, refuel and minor repairs only. Engine, wing, fuselage, empennage, flight computer swaps not allowed |
| B6 | Each flight: true Mach 1.0 under own thrust, ≥5 s, **level or climbing** | Thrust must exceed drag at M>1; no dive or zoom acceleration |
| B7 | Altitude from M0.8 through supersonic segment: no net loss, never >10 m below peak | Autopilot altitude hold needed through transonic |
| B8 | Supersonic runs on reciprocal headings ±10° of 180° | Needs a long straight run both ways (see risk R-RANGE) |
| B9 | Mach verified net of uncertainty; protocol nominally indicated ≥1.02. Pitot-static air data or GPS plus atmosphere; raw data to panel | Redundant air-data and GPS logging requirement |
| B10 | Controlled landing in designated area, then second flight | Landing gear and brakes sized for repeat use |
| B11 | Team builds majority of the airframe. No kits, commercial airframes, or target-drone/missile derivatives. COTS engines, servos, avionics ok | Own airframe design (this project) |
| B12 | Eligibility: US persons, no VC/corporate/government money, every member builds | Site in the US. Funding must stay personal or private crowdfunding |
| B13 | Entrant responsible for FAA approvals, safety and indemnity; 30-day scheduling notice to Boom | Regulatory path in Phase 5/7 |

## B. Benny's design decisions

| ID | Item | Value |
|---|---|---|
| D1 | Target true Mach, level flight | **1.2** (about 0.18 margin over Boom's 1.02 to cover heat, unsteady air, and drag error) |
| D2 | Budget | Variable, with Low / Mid / High tiers (Section C) |
| D3 | Build methods | 3D printing, composites, CNC all available |
| D4 | Deliverable depth | Detailed report, Excel estimates, OpenVSP models, aero model, S&C model, simulation files. Benny reviews as chief engineer |

## C. Budget tiers (variable)

Price figures to be filled in with quotes in Phase 3. Tier changes only the engine and avionics set; the airframe stays common.

| Tier | Propulsion | Wing | Notes |
|---|---|---|---|
| Low | 2 x 400 N class turbojets | 0.10 m² | Thinnest margin on takeoff speed (about 190 km/h stall) |
| Mid | 3 x 400 N class, or 2 x 600 N class | 0.14 m² | Baseline |
| High | 3 x 600 N class, or afterburning | 0.12 to 0.18 m² | Most thrust margin, heavier fuel and cooling |

## D. Derived requirements (ASSUMED, to review)

| ID | Requirement | Value |
|---|---|---|
| D5 | Thrust/drag ratio at M1.2, level | ≥1.3 (drag model is ±30%) |
| D6 | Supersonic dwell | ≥10 s each way (Boom needs 5 s) |
| D7 | Takeoff / landing | Paved runway, ≥600 m, brake chute optional |
| D8 | Air data | Dual pitot-static plus GPS, logged at ≥100 Hz |
| D9 | Open | Flying site: needs a straight run of about 10 km, plus FAA authorization and sonic-boom assessment |
