---
status: DRAFT REV A (Rev G.0, 6e808b9)
date: 2026-12-22
---
# SSRC-1 Rev G.0 avionics, engine control and links

`SECTION 1  MASS AND POWER DELTAS (kg, ASSUMED masses are COTS-class estimates; no engine data exists on the P550 ECU)`

| # | Item | kg | Note |
|---|---|---:|---|
| C1 | Own engine controller: engine board + reheat board + driver/ESC board, case, connectors | +0.100 | STM32/Teensy-class COTS boards, 1 kHz log |
| C2 | Stock ECU removed (assumed inside P01 5.40) | -0.100 | UNVERIFIED mass; stock unit is locked anyway |
| C3 | Reheat fuel pump (brushless, ~1.3 L/min, ~60 W for 45 s) + shut-off valve + bleed valve | +0.135 | module row P08 3.70 has spray bar but no pump (ASSUMED); confirm with propulsion |
| C4 | Reheat igniter: 2 plugs + exciter (redundant) | +0.060 | 10 W pulsed |
| C5 | Two-position nozzle actuator: 1 x HV70 on cool side, pushrod, return spring to dry | +0.115 | 6.4 N m at 40 mm arm = 160 N; gas load ASSUMED, spring fails to dry |
| C6 | Sensors: duct + fuel pressure, 2 EGT amps, burn-through, rpm pick-up conditioning, overspeed comparator + relay | +0.045 | hard-wired trip outside software |
| C7 | High-temp wiring (PTFE/glass, 25 mm standoff from liner) | +0.040 | liner shell up to 700 K |
| | **Engine control subtotal** | **+0.395** | booked in P08 as 0.30 "relight/controller": **net +0.095 vs bill** |
| L1 | Links: 20 km kit (G5 booked +0.19) replaced by 15 km racetrack kit: insulated pack bay only | -0.150 | ELRS 900 MHz +32 dB at 15 km; O4 + 14 dBi patch tracker about +5 dB after 5 dB derate; drop 1.3 GHz VTX (it would need +0.08 kg cells) |
| E1 | Engine pack 4S1P P28A (34.7 Wh usable) instead of P42A (0.224 vs 0.320 kg) | -0.096 | need 27.3 Wh (see sec 2), margin 1.27 |
| | **Net avionics/engine-control vs G.0 bill** | **-0.151** | |

`SECTION 2  POWER AND RELIGHT ENERGY`
Engine pack (dedicated, isolated from avionics): P550 pump/ECU ~28.5 W (0.55 x the P1000 ASSUMED 51.8 W) x 25 min x 1.5 = 17.8 Wh; start 2.1 Wh; reheat pump 0.75 Wh; nozzle 0.3 Wh; igniter 0.2 Wh; **3 relights reserved 6.2 Wh** (25 A x 14.8 V x 20 s each, ASSUMED; the engine has no generator, so all of it comes from this pack). Total 27.3 Wh against 34.7 Wh usable. Avionics packs unchanged: 37.3 Wh need vs 38.9 usable (margin 1.04); no heater and no VTX added. Glide with engine off: avionics only, ~60 W.
Cold: skin recovery temperature at M1.05, 9 km is about +8 C, so cold soak (-43 C ISA) happens only in descent/glide. 10 mm foam/aerogel around packs (UA ~0.04 W/K, 240 J/K per pack) loses about 9 K in 25 min from 20 C: no heater needed if packs are pre-warmed to 15 C. O4 (min -10 C), HV70 grease and P28A below -20 C need a freezer/dry-ice bench test.

`SECTION 3  CONTROLLER INTERFACE`
FC to controller: throttle PWM, reheat-arm discrete (armed only above M0.80, expires after 45 s), engine kill (FTS). Controller to FC: UART MAVLink NAMED_VALUE_FLOAT (RPM, EGT, REHEAT, FUELP) to the ground instruments view. Controller owns rpm/EGT limits, +6 % rating schedule, nozzle, spark, valves; independent comparator on the rpm pulse chain cuts fuel valve and pump relay at overspeed. Connectors J30 (engine sensors, 12 pin), J31 (pump/valves/spark, 10 pin), J32 (nozzle servo, 3 pin). Open: P550 stock sensors/pump drivable by aftermarket controller (decided by the first bench spin-up).

`SECTION 4  LINKS (racetrack within 15 km, 9 km altitude)`
Control: ELRS 900 MHz 1 W, +32 dB margin; telemetry on the same link; 2.4 GHz ELRS stays as backup. Video: DJI O4 15 km claim; stock ground antenna -1 dB free-space at 15 km, so use the tracker + 14 dBi patch (ArduPilot antenna tracker, ground-only mass). If video is lost the ground view falls back to a synthetic instruments view from telemetry.

`SECTION 5  PACKAGING`
Casing 178.6 mm is smaller than the P1000 envelope, so duct/skin gap grows; pod x 0.40-0.92 m and canard panel servos unchanged. Keep nozzle servo, FC and packs forward of the 0.65 m reheat liner; wing 0.20 m2 cuts elevon hinge torque by 20 % (4.43 to about 3.5 N m, HV70 holds) but thickness at the servo needs a CAD check.

`SECTION 6  SAVINGS STILL OPEN (from F.2 list, plus G.0)`
Low/medium risk -0.194 kg (A1 lead -0.088, A2 backup pack P28A -0.079, A3, A6, A9). High risk -0.130 more (A4 delete outboard servos -0.080, A5 lighter FC -0.050). New G.0: E1 -0.096, L1 -0.150 (taken above). Total further, excluding C and A4/A5: **-0.440 kg vs bill; -0.570 incl. high risk**. The 1.14 kg gap is not closed by avionics alone.
