# 50 · Engine and reheat controller requirements, R-lite update · DRAFT
Base: `REPORT_ABM.md` section 4 (C1-C9). Changes for R-lite and the G.2 layout:
| ID | Requirement |
|---|---|
| C3 | Rating: N100 = 83,000 rpm; rating 8 % (89,600 rpm) allowed only while reheat is on, for at most 12 s per flight (hold 8-10 s planned), then back to 100 %; 6 % rating allowed for 60 s. Independent hardware overspeed trip 109 % (90,500 rpm) |
| C5 | Sequence: arm at altitude; rating ramp +1.5 s; nozzle release; reheat valve open at about 50 % fuel with spark (15 % does not hold at M0.9; see R3.5); confirm light (pt7 rise > 5 % or Tt7 rise > 200 K within 0.5 s); ramp to schedule in 2 s; manifold B (gutter zone) opens with A, 57 % of the fuel to B; terminate at 15 s, liner skin 1350 K, rpm or EGT trip; purge 2 s |
| C10 | Late outer-layer fuelling (fallback only): outer manifold opens at 10 s into the burn |
| C11 | Hold the rating only while the six-DOF dash window is open; the dash timer starts at Mach 1.0 indicated and is logged |
| C12 | Fail-safe: any trip drops the rating first, then reheat fuel, then nozzle stays as is |
Interfaces: nozzle position switch, pump rpm, 2 valve states, 4 liner TCs, pt7, EGT, N, vibration; telemetry to the avionics bus (see `avionics_f/G0_AVIONICS.md`). Stuck-open one-shot nozzle: idle unaffected, thrust 0.44-0.73 of closed (takeoff to M1.05 dash), no full-weight go-around.

| C13 | Rating schedule: 6 % from light-off (about M0.9) for the burn (20-25 s), 8 % only for the dash window (about 10 s) |
