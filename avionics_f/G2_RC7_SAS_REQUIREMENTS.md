---
status: DRAFT REV A (Rev G.2 rc7, daec722)
date: 2026-12-22
---
# rc7: avionics set and SAS requirements list

`1  CHANGES`
Rudder servos, levers, fin wiring and fin-root blister deleted (R1, -0.080 kg; removes about 4 cm2 of frontal area and the 3.39 N m servo set). Yaw damping by elevon differential. One X10 per canard panel stays. Mass ledger (G2_AVIONICS_FIRM.md + G2_RC6_AVIONICS.md, out/g2set.json): book -0.116 gross, controller +0.060, separate 8 V rails +0.055: net **0.000 kg** (a 0.001 kg saving, i.e. none); credible after bench (canard X10, pack B P28A, no engine 3S pack or flat FC) -0.186; all gates -0.282. Power: P_avg 45.0 W (rudders -0.5 W), 25 min x 1.5 + gear = 29.4 Wh vs 37.2 Wh on pack A (1.27). Parts: no rudder X10 (7 flight X10 plus 2 gear X10: elevon 4, canard 2, chute door 1).

`2  SAS REQUIREMENTS (flight-critical at landing, CG 0.03-0.05 m aft of NP, sideslip <= 4 deg at 28 kPa)`
Sensing
- S1 Pitch, roll and yaw rate: 6 gyro sources (2 flat FCs = 4 IMUs, 2 CAN gyros), 2oo3 median, disagreement flag > 3 deg/s for 30 ms; IMU 1 kHz, filtered at 80 Hz.
- S2 Sideslip estimate (no beta vane): beta_est = a_y m / (q S Cy_beta) blended with yaw rate (complementary filter, 1 s time constant). At 4 deg and 28 kPa the side force is about 0.5 g (Cy_beta -0.35 per rad ASSUMED; CFD gives Cn_beta 0.41 per rad for the 235 mm fin, Cy_beta must come with it), so an 0.01 g accelerometer noise resolves 0.07 deg. Needs q from the two air-data nodes (2oo2, fall back to GNSS ground speed + baro).
- S3 Alpha (AOA_SSA) for the 8-12 deg limiter; nz from the accelerometers.
- S4 Canard panel angle: AS5600 encoder on each shaft (H10, already in the harness), 12-bit, 1 kHz read.
Control
- C1 Loop rate 400 Hz (SCHED_LOOP_RATE), sensor-to-servo-command <= 8 ms, total delay incl. servo lag <= 40 ms (22 deg phase at 2.5 Hz crossover); unstable pole at landing about 3 rad/s (ASSUMED from the SAS thread; time to double 0.3 s).
- C2 Yaw damper by elevon differential: feedback yaw rate and roll rate, with the sideslip limiter at 4 deg; gain scheduled on q (dutch-roll damping from six-DOF: 0.10 dash, 0.05-0.06 approach: the approach damping is low, so the loop must be verified at 3.2 kPa with the elevon rate limit).
- C3 Control allocation: four elevons share pitch, roll and yaw inside the 5 deg dash limit (1.99 N m hinge moment per inboard surface at 28 kPa with SF); at 140 kt the limit is raised to +-15 deg (lever 2:1 or two X10 per surface). Rate limit of the X10 (about 600 deg/s unloaded) is not binding; hinge-moment saturation is.
Failure management
- F1 Canard jam detection: |command - encoder| > 2 deg for > 50 ms AND the other panel tracking (rules out a common command fault); detection <= 100 ms. Reaction: drive the healthy panel to the jammed angle (keep symmetry, no roll couple), cut nz feedback to 30 %, move pitch SAS to elevon-only, announce on telemetry (STATUSTEXT, FAIL=canard). Test with the rc6_canfail.json cases (six-DOF) and an iron-bird jam injection (hold the horn).
- F2 Servo failure elsewhere: elevon servo loss: the opposite surface and the other three share (needs the six-DOF check of landing authority); chute-door servo loss: fall back to the pyro release.
- F3 Rail failure: flight 8 V rail is two bucks diode-OR from the two packs; the gear rail is separate and is shed first.
- F4 FC failure: standby FC takes over on heartbeat loss in <= 20 ms (FTS board arbitrates); the second FC must run the same SAS code with the same gains (shared parameter file); single-IMU boards are cross-checked by the CAN gyros.
- F5 Link loss: ELRS failsafe -> auto-level and a return profile; the SAS keeps running without the radio.
Verification
- V1 BT-01/02/03 on the X10 set (backlash <= 0.5 deg at the surface, stiffness, bandwidth >= 10 Hz at 3 deg with hinge load), BT-01b PWM travel of the canard X10 (56 of 60 deg).
- V2 Hardware-in-the-loop: the six-DOF model driving the real FC and servos, with the landing CG case (NP+0.03/+0.05 m), 28 kPa sideslip case and the canard-jam case.
- V3 Latency measurement with a scope on IMU interrupt to servo PWM edge (target <= 8 ms).

`3  OPEN`
Cy_beta (side force) from CFD; elevon-pitch authority at landing for F1 (SAS thread); X10 stall current/backlash/travel/bandwidth; approach damping 0.05-0.06 margin.
