# Six-DOF sim handoff (thread "Build six-DOF flight simulation", branch claude/project-thread-l8rgy8)
Status 2026-12-22 ~05:00Z: paused mid-build at coordinator request. Base merged: PR #75 branch (claude/project-thread-u3c10t). Run from src/ with PYTHONPATH=.

## Code (src/ssrc/sixdof/)
- vehicle.py: builds sixdof/vehicle_db.json from params/ssrc1_revE.json (hash-cached, `python3 -m ssrc.sixdof.vehicle`, ~80 s): mass/CG/inertia vs fuel, derivatives vs Mach (ssrc.sas.plant), CFD anchors (lateral M1.1, canard Cm_d 0.33/rad, elevon CL_de/Cm_de), drag polar CD(M,CL), low-speed RANS nonlinearity, gear geometry, sigma table.
- aero.py (Veh, forces; CG-shifted Cm and Cn_b; stability-axis rotation of lateral moments), env.py (ISA, wind, Dryden), sim.py (quaternion RK4 at 400 Hz, gear/skid contact, engine from mission/p1000 tables with spool lag, servos with limits/delay/faults, sensors), ctrl.py (SAS + Hold test controller), mission.py (autopilot: takeoff to landing), analysis.py (linearise, modes, Middlebrook loop margins from the nonlinear sim), latdesign.py (lateral gains designed on the sim linearisation -> sixdof/lat_design.json), scenarios.py (groups mission, margins, response; writes analysis/sixdof/).
- Speed: about 0.2 ms per step; full mission about 60 s wall.

## Findings so far
- Linearised sim matches the SAS plant (short period, Dutch roll) at M0.6-1.2. Low speed differs because the sim rotates lateral moments through alpha (stability axes).
- Plant canard Cm_d at M1.1 is about 8x too small vs CFD (0.039 vs 0.33 /rad); with plant value level trim needs canard beyond its torque limit. Sim uses CFD value.
- SAS lateral gains were designed for M0.28 landing, but approach is 125 kt (M0.19): the old gains diverge. New gains in lat_design.json. Elevon-only yaw damper reaches zeta 0.45 at M1.1 in the sim linearisation (SAS thread said it adds nothing); default ON in ctrl (dash_yaw flag).
- Mission with 4.5 kg tank does NOT close landing: fuel gone about 0.2 kg before final (idle 7.3 g/s, 150 s return). With 1.35x fuel (what-if) it lands: touchdown 67 m/s, sink 2.5 m/s, 1.4 m off centreline, roll about 800 m (brakes only). Mass 26.6 kg at 60% fuel gives T/D about 1.0 at M1.1 3 km.
- Loop margins tool validated vs linear PM (dash pitch PM about 75 deg vs 77).

## TODO
1. Run scenarios groups (mission, margins done once, response) and failures (gyro loss, servo jam, flameout) and Monte-Carlo (not written yet); analysis/sixdof is not committed.
2. Tests (tests/test_sixdof.py), report, interactive HTML (benny-brand skill), US units with SI in parentheses.
3. Re-run vehicle.py after Rev F params land; tune flare/brake; tidy mission fuel profile.
