# Phase 1.1: Requirements and assumptions

Items marked **[ASSUMED]** were not given by Benny and are open for correction. Items marked **[OPEN]** need an answer before Phase 2.

| ID | Requirement | Value | Status |
|---|---|---|---|
| R1 | Goal | Uncrewed RC aircraft that reaches supersonic flight in level flight | Given |
| R2 | Target Mach | Baseline **M 1.1 to 1.2** dash, stretch M 1.3 (see sizing; M 1.5 is not realistic on small turbojets) | [ASSUMED] |
| R3 | Propulsion | Kerosene micro-turbojet(s), 200 N class | [ASSUMED] |
| R4 | Launch and recovery | Wheeled runway takeoff, 300 m or more of smooth hard runway, belly or gear landing with brake chute | [ASSUMED] |
| R5 | Max takeoff mass | 14 kg or less | [ASSUMED] |
| R6 | Flight duration | 6 to 8 min total, supersonic dash of 10 to 20 s | [ASSUMED] |
| R7 | Control | Pilot RC link plus autopilot assist (stabilization, envelope protection), telemetry | [ASSUMED] |
| R8 | Reusability | Reusable, belly-landable | [ASSUMED] |
| R9 | Budget | Unknown | [OPEN] |
| R10 | Flying site and country | Unknown. Controls the legal path and range safety | [OPEN] |
| R11 | Build capability | Unknown (3D printing, composites, CNC, foam-core?) | [OPEN] |

## Why M 1.1 to 1.2 and not higher

Drag rises roughly with q = 0.5 ρ V². A single 220 N engine cannot even reach M 1.0 at sea level with any realistic airframe. See [sizing-output.txt](sizing-output.txt), reproduced by `tools/sizing.py`. M 1.5 would need roughly 3 to 4 times the thrust, which means afterburning or a much larger vehicle.
