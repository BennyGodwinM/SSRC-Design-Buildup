# Phase 1.2: Conceptual design

## Mission profile
1. Ground run and takeoff (about 250 m), gear up.
2. Climb and subsonic cruise to the test box at 100 to 300 m.
3. Accelerate in level flight or a shallow dive to M 1.1 to 1.2, hold 10 to 20 s.
4. Decelerate, return, descend, land with brake chute.

## Propulsion options

| Option | Thrust | Pros | Cons | Verdict |
|---|---|---|---|---|
| 1 x 220 N turbojet | about 160 N installed at dash | Cheap, simple | Cannot reach M 1.0 | Subsonic trainer only |
| **2 x 220 N turbojets (side by side or in line)** | about 330 N | Reaches about M 1.2 with a very small wing | Fuel burn, mass, two engines to manage | **Baseline** |
| 1 x 400 N class turbojet | about 300 N | Single inlet, simpler | Costly, rarer | Alternative |
| Solid rocket boost | high, short | Gets through transonic quickly | Pyrotechnic regulation, single use | Stretch or fallback |
| Ducted fan, EDF | low | Safe, cheap | Cannot go supersonic | Rejected |

## Configuration trade

| Option | Fit | Notes |
|---|---|---|
| **Tailed delta or small trapezoidal wing, slender area-ruled fuselage** | Best | Low wave drag, small area, structural stiffness, flutter margin |
| Tailless delta | Good | Simple but large trim drag and poor takeoff |
| Conventional straight wing | Poor | Thick, high wave drag |
| Swept wing, variable sweep | Overkill | Complexity and mass |

Baseline concept: slender fuselage, thin (3 to 4 percent) sharp-edged wing about 0.07 m², all-moving horizontal tail, twin vertical fins or one fin, twin engines buried and fed by side or chin pitot inlets, retractable tricycle gear.

## First-pass sizing (baseline)
Output in [sizing-output.txt](sizing-output.txt). Candidate: 14 kg, S = 0.07 m², 2 x 220 N, 100 m altitude.

| Quantity | Value |
|---|---|
| Wing loading | about 200 kg/m² (very high) |
| Thrust minus drag at M 1.0 / 1.1 / 1.2 / 1.3 | +165 / +85 / +37 / -13 N |
| Estimated max level Mach | about 1.25 |
| Dynamic pressure at M 1.2 | about 100 kPa |
| Stall speed (CLmax 1.2, flaps) | about 180 km/h |

Takeoff and landing at roughly 200 km/h with a small wing means runway length, tire rating and brake chute are real design drivers. The drag model is crude: CD0 is a placeholder referenced to wing area. Treat these numbers as plus or minus 30 percent. Phase 2 replaces them with slender-body and CFD estimates.

## Key risks

| Risk | Severity | Mitigation |
|---|---|---|
| Transonic drag rise exceeds thrust, so the plane stalls out of the dash | High | Thin wing, area ruling, drag margin of at least 30 percent, option for dive-assisted dash |
| Flutter and divergence of tail and wing at q of 100 kPa | High | Stiff thin laminates, flutter analysis in Phase 4, ground vibration test, envelope expansion |
| Control authority and hinge moments through transonic (aerodynamic center shift) | High | All-moving tail, high-torque actuators, autopilot, avionics margin |
| Link loss at 400 m/s | High | Failsafe, geofence, flight termination, out-of-range program |
| Regulations: RC speed, airspace and turbine limits, possibly licences or approvals | High | Pick the site early (R10); confirm the national rules before purchases |
| Range safety, since there is no abort once at speed | High | Remote range, spotters, exclusion zone, written test cards |
| Engine starts, fuel and heat management | Medium | Proven COTS engines, fire protection, thermal shielding |
| Aero-heating and materials | Low to medium | Fine at M 1.2, glass or carbon with high-temp resin near the nozzle |
| Cost and engine availability | Medium | R9 pending |

## Phase 1 result
A twin micro-turbojet, thin-wing, slender-body aircraft, roughly 14 kg, can plausibly reach about M 1.2. Higher Mach needs afterburners, larger engines or rocket assist.
