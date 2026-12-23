---
status: DRAFT REV A (Rev G.2 layout L, 2.57 m body)
date: 2026-12-22
---
# G.2 firm avionics set

`SECTION 1  SERVO SET AGAINST HINGE MOMENTS AT THE 28 kPa CAP`
Earlier hinge moments are at about 50 kPa, so they scale by 28/50 = 0.56; the wing is 0.20 m2 (x 0.8 against 0.25); safety factor 1.25 included below. Torque available at the surface = KST X10 Pro torque (1.13 N m at 8.4 V, 1.03 at 7.4 V; 30 x 10 x 33.5 mm, 25 g, -10 to +65 C; robu.in datasheet; stall current, backlash not listed) x lever ratio. The elevon deflection limit is only 5 deg, so a 3:1 lever needs 15 deg of servo travel.
| Surface | Need N m (SF incl.) | X10 x lever | Available | Margin |
|---|---:|---|---:|---:|
| Inboard elevon (each) | 1.99 | 1 x 3:1 | 3.39 | 1.70 |
| Outboard elevon (each) | 0.36 | 1 x 1.5:1 | 1.69 | 4.7 |
| Canard 10 deg flutter case (per panel, half of 5.4) | 2.71 | 1 x 2.8:1 | 3.16 | 1.17 |
| Canard 20 deg low q (per panel) | 2.12 | 1 x 2.8:1 | 3.16 | 1.49 (needs 56 deg servo travel) |
DA 15-N-12 (0.6 N m, 30 g, 14.6 mm thick) would also cover the outboard elevon but not the inboard one, and is 5 g heavier and does not bury in the 10.8 mm root. Gated: backlash divided by the lever, stiffness (x9 reflected), 8 V rail, -10 C limit in a cold bay.

`SECTION 2  POWER AND PACKS`
Servo idle falls from about 19 W (4 HV70 at 0.4 A, 12 V) to about 3 W (7 X10, ASSUMED 0.03 A at 8 V), so P_avg 59.6 W becomes 43.7 W and the 25 min x 1.5 need 27.6 Wh (was 37.3). Pack A 3S P42A 37.2 Wh usable (margin 1.35); pack B 3S P28A 26.0 Wh carries return-only loads. Engine pack with ground-power start and one relight: pump/ECU 17.8 + reheat pump 0.75 + nozzle 0.3 + igniter 0.2 + relight 2.06 = 21.1 Wh; 4S P28A 34.7 Wh (1.64), 3S P28A 26.0 Wh (1.23, ECU minimum voltage unverified).

`SECTION 3  HARNESS ON THE 2.57 m BODY`
Stations from CAD layout L: boards x 0.35, cells x 0.20-1.0, elevon servos x 2.15 at y 0.14, engine controller x 1.55, chute pack x 1.15, FPV x 1.10. Bottom-up from NEPP M22759/32 diameters +20 %: **0.346 kg** (was 0.356). Shorter runs to chute (2.20 to 0.85 m), FPV (1.20 to 0.75), canard and controller are offset by the 12 AWG engine feed (0.70 m, starter relight current) and the 8 V trunks staying 1.95 m. With a 16 AWG feed (relight without starter) 0.317 kg.

`SECTION 4  LEDGER AGAINST THE G.0 SET (kg, negative saves)`
See out/g2set.json. Book now: S1 five X10 servos for elevons and chute door -0.106; S6 harness -0.010; engine controller for the 8 % rating and staged valves +0.060. Gated by bench: S2 canard X10 -0.106 (BT-01 backlash, BT-03 bandwidth, flutter freeplay); S3 pack B P28A -0.079; S4 engine pack 3S -0.050; S5 flat FC + standby -0.046 (IMU independence review); S7 one 8 V buck -0.020.
