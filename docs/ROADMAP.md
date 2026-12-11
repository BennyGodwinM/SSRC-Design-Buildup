# Roadmap

Each phase ends with a review gate. Nothing moves on until Benny signs off.

1. **Requirements and conceptual design.** Mission, target Mach, propulsion options, first-pass sizing, configuration trade, risks. Output: `docs/phase1/`.
2. **Configuration and aerodynamics.** Freeze the layout, airfoil and planform, area ruling, stability and control sizing, CFD or panel and slender-body drag estimates, transonic drag rise, trim and control-surface effectiveness.
3. **Propulsion integration.** Engine choice, inlet design (pitot vs. shock inlet), nozzle, fuel system and tank, starting and ground handling, thrust vs. Mach.
4. **Structures and thermal.** Load cases (V-n, gust, dash q), wing flutter and divergence, aero-heating, materials, hot-section isolation, mass budget.
5. **Systems and avionics.** Flight controller, actuators (high hinge moments), telemetry range, failsafes, flight termination, power, gear and brakes.
6. **Per-component detailed design.** Part-level drawings, interfaces, BOM, mass and CG roll-up, manufacturing method for each component.
7. **Build, test, flight test.** Ground runs, subsonic envelope expansion, supersonic buildup with go/no-go criteria.
