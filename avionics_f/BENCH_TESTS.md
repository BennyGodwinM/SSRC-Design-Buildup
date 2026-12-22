# Bench-test procedures (Rev F avionics)

## BT-01 Servo backlash
**Procedure.** Clamp servo, fit surface horn at flight ratio, dial indicator at the surface tip arm (r = 100 mm). Command 0 deg; apply +/-0.5 N m torque cycles (0.2 N m steps); record angle vs torque, backlash = width of the dead band at zero load. 5 cycles, 3 temps (0, 20, 50 C).

**Criterion.** Pass: <= 0.5 deg at the surface; goal 0.3 deg. Fail: replace with DA 26.

## BT-02 Servo stiffness
**Procedure.** Same rig; slope of angle vs torque outside the dead band, servo holding. k = T / theta.

**Criterion.** Pass: >= 35 N m/rad per elevon panel (DLM F3), >= 100 N m/rad canard goal.

## BT-03 Servo bandwidth
**Procedure.** PWM command a chirp 0.5-30 Hz, amplitude 1 deg at the surface, load inertia equal to panel (0.26e-4 kg m2 canard). Log angle by encoder at 2 kHz. Fit gain/phase; bandwidth = -3 dB point and phase at 10 Hz.

**Criterion.** Pass: -3 dB >= 60 rad/s (9.5 Hz) with phase lag < 45 deg at 10 Hz; target 150 rad/s. Also repeat at 2 deg and at 80 % rated torque.

## BT-04 Rate limit
**Procedure.** Step 3 deg under 50 % torque load; measure 10-90 % time and slew rate.

**Criterion.** Pass: >= 150 deg/s.

## BT-05 Current and thermal
**Procedure.** Hold 20 %, 50 %, 100 % of design torque for 10 min each; log current and case temperature. Measure idle current at 10, 12, 12.6 V.

**Criterion.** Pass: idle <= 0.45 A at 12 V; case <= 70 C; averages feed power budget.

## BT-06 Pack energy
**Procedure.** Discharge pack at the flight profile (43 W avg with 120 W 1 s peaks) to 3.4 V/cell; record Wh, sag and temperature.

**Criterion.** Pass: >= 33 Wh to cutoff, sag < 1.2 V at 12 A, case < 60 C.

## BT-07 Failover
**Procedure.** With flight load on, pull pack A then pack B; scope the bus.

**Criterion.** Pass: bus never below 9.5 V, FC no reset.

## BT-09 FPV power, thermal, OSD
**Procedure.** Run O4 Pro with OSD on the flight computer; log current at 12 V for 30 min inside the closed dorsal fairing at 25 C and in an oven at 50 C ambient; confirm all OSD panels render.

**Criterion.** Pass: <= 0.9 A average, case <= 40 C at 25 C ambient with 10 mm foam insulation, no shutdown at 50 C for 20 min (else add heat spreader).

## BT-10 FPV range, latency, interference
**Procedure.** Glass-to-glass latency with an LED + photodiode loop; ground range walk to 2 km, then flight test at 3, 8, 11 km slant. Run with ELRS 900, ELRS 2.4 and GNSS active; record GNSS C/N0 with and without video TX.

**Criterion.** Pass: latency <= 40 ms, link margin >= 10 dB at 11 km slant, GNSS C/N0 drop <= 3 dB-Hz.

## BT-08 GNSS and latency
**Procedure.** Static lock time; measure loop latency from IMU sample to PWM edge with a logic analyzer.

**Criterion.** Pass: latency <= 8 ms (E.4 model 7.7 ms).
