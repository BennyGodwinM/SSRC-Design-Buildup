---
status: DRAFT REV A
date: 2026-12-22
---
# Round 3: mission fuel, early measurements, what M1.05 / 8 km no longer needs

`SECTION 0  SUMMARY`  (code invention/p550/{fuel_levers,meas,round3}.py, outputs out/; PR #91)

**Updated joint (M1.05, 8 km, G.0 + coordinator's new inputs: reheat module 2.36 kg for an 18 s burn, gear + chute 2.0 kg, 30 mm body swell):**

| Case | MTOW P50 kg | P(<=25) | dash | **joint** |
|---|---|---|---|---|
| G.0 as frozen | 25.77 | 26 % | 77 % | **20 %** |
| + analysed levers + analytic fuel levers, minus gear/chute +0.5 and swell skin 0.1 | 25.22 | 43 % | 84 % | **36 %** |
| + conditional: lighter reheat module (-1.34), servos (-0.2), fin skins (-0.05) | 23.63 | 77 % | 84 % | **65 %** |
| same, if the module stays 3.7 kg (short-duct burner efficiency fails) | 24.82 | 55 % | 84 % | **46 %** |

Dash falls from 85 % to 84 % (15 mm swell radius) or 81 % (30 mm radius: chain drag +0.8 % / +1.7 %). Joint with a 30 mm radius swell is 3 points lower. Mass CDF: owner's G.0 quantiles shifted by the booked saving (same method as the close-out).

`SECTION 1  FUEL`  Baseline P550 mission at M1.05, 8 km, dry 19.4 kg, thrust x1.06: burn **3.13 kg** (ground 0.20, roll 0.28, climb 1.55, accel 0.29, dash 0.33, decel 0.06, descent 0.42; 40 s ground, 56 s climb, 132 s idle descent). G.0 tank 5.5 kg; my mission model and the six-DOF still differ by about 1.7 kg (unreconciled).

| Lever | Derivation | Saving | Verdict |
|---|---|---|---|
| Start at threshold (ground idle 40 -> 10 s; tow or push to the runway, ground power) | 30 s x 3-4 g/s idle (JetCat P550 datasheet 300 ml/min) | 0.10 kg | **Book**. Rule check: 3.1 says the aircraft "takes off ... under its own control and power": a tow to the threshold before start is not stated either way; **not verified with Boom (no contact)** |
| Dash 10 s -> 8 s (5 s hold + 3 s margin) | mission re-run | 0.06 | Book (rule needs 5 s) |
| Landing reserve 60 s -> 30 s idle | 4 g/s x 30 s | 0.12 | Book if the owner accepts 30 s |
| Pattern 30 -> 15 s | mission | 0.06 | Not booked (go-around policy) |
| Real idle flow at altitude (flow follows airflow, x0.6 of sea-level 4 g/s) | mission with idle scale 0.6 | 0.12-0.24 | Hold 0.15, rig must measure idle fuel at 0.4 bar |
| **Energy-height climb** (minimum fuel per metre of energy height, altitude never decreasing, q <= 45 kPa): climb slowly (M0.2 -> 0.75 at 0-6 km), then accelerate at 8 km, reheat lit only from M0.975 | grid of P550 tables, dm/dE = mf/Ps; fuel to reach 8 km M1.05 from liftoff 1.42 kg in 75 s (reheat 10 s) vs the mission's 1.84 kg (M0.8 climb + level acceleration); robust to thrust level: saving 0.39 / 0.42 / 0.43 kg at kt 1.0 / 1.06 / 1.12 (kt 0.94: no path, Ps < 1 m/s near M1.0) | 0.42 ideal, **book 0.30** after turns and pull-up | Book. Six-DOF must fly the schedule |
| **Reheat-assisted climb** | the search picks dry below M0.975 everywhere (wet fuel per energy height is higher) | none | Rejected: reheat is only for the last 10 s of the acceleration, which also shortens the liner heating to about 10-15 s |
| Shutdown at 8 km, relight at 6 km | idle fuel above 6 km is 0.046 kg (40 s: the descent is fast because the glide picks the best Mach to reach the field) | 0.05 | **Reject** (relight risk for 50 g); likewise dead-stick saves at most the idle 0.42 kg and loses go-around power |
| 8 km instead of 9 km | G.0 is a 9 km mission; round-1 grid -0.66 kg, booked 0.3 | 0.30 | Book once six-DOF reruns |
Total analytic fuel items booked: 0.88 kg (+0.15 conditional).

`SECTION 2  MEASUREMENTS (value of information)`  Row-level model on the G.0 bill (VENDOR 3 %, CALC 4 % + 6 % common, EST 15 %, ASSUMED 25 %, reheat module 12 %, tank-fill 0.45 kg): bill sigma 0.73 kg of the owner's 1.46 kg; the remainder is growth, lever shortfall and unknowns. The module row alone is 0.44 kg of that 0.73.

| Measurement | sigma after | Joint at all-conditional levers (was 52 %) |
|---|---|---|
| Weigh the engine and COTS on receipt | 0.72 | 52 % (COTS rows are 3 % of 5.8 kg: almost no information) |
| + layup coupons (areal density, 6 specimens) | 0.67 | 52 % |
| + reconcile fuel (six-DOF on the 8 km profile) | 0.49 | 53 % |
| + build and weigh the reheat module | 0.28 | 53 % |
| + weigh every part as built | 0.21, remainder cut to 35 % | 58 % |
**Key point: measurements do not raise the probability by themselves; they remove spread around the median.** While the median is above 25 kg (G.0, 25.77) a narrower spread lowers P(<=25) (26 -> 10 %); only at a median below 25 kg (23.6-24.5 with the levers) does a narrower spread help (+6 points). What moves the number is the **mean**: the fuel reconciliation (5.5 vs 4.5 kg, 8-10 points per 0.5 kg) and the reheat module build (3.7 vs 2.36 kg, 19 points). So the early tests are decision gates: (1) reheat module + liner on the rig and weighed (1.3 kg swing, 19 joint points), (2) six-DOF fuel on the 8 km racetrack with the energy-height schedule, (3) engine weight and idle fuel at altitude, (4) coupons.

`SECTION 3  WHAT M1.05 / 8 KM NO LONGER NEEDS`  (from the G.0 bill rows)
| Item | Basis | Saving | Status |
|---|---|---|---|
| Down tip fins S37/S38 | close-out | 0.15 kg, -2.1 % drag | SAS thread |
| Side hatches J02 + T04 share | close-out | 0.12 | CAD |
| Elevon lead mass balance Y07L/R 0.088 kg | flutter dynamic pressure halves at dash q (24 vs 52 kPa); needs the descent/climb q cap (28 kPa) and the elevon flutter case | 0.09 | Conditional: structure thread flutter rerun |
| Servos DA26 -> DA15-N (Y01a, Y02a, Y04) | hinge moment halves | 0.20 | Avionics torque check |
| Fin skins | flutter ratio 1.14 -> about 2.5 | 0.05 | Strength recheck |
| Relight hardware | no shutdown/relight in the mission | engine thread's relight hardware | Delete (reject relight) |
| Reheat duty | 10-15 s of reheat, not 45 s | module 3.7 -> 2.36 kg (engine thread) | Rig test of short-duct burner efficiency |
| Body swell for avionics (+30 mm) | costs +0.8-1.7 % drag; avionics could instead sit in the 0.8 m engine bay or the nose without a swell | -0.7 to -1.5 % T/D | Question the swell: a localised bulge in the existing 0.081-0.108 m radius zone costs less than an axisymmetric swell |
Not removable: fin area (set by low-speed Cn_beta and landing), canard area (control power per unit area is lower at low q, trim 2.5 deg vs 1.4 deg), brakes (chute-failure stop 13,300 ft), tank bladder (scales with fuel).

`CAVEATS`  Point-mass mission and energy-height method (instantaneous transitions); P550 idle fuel at altitude scaled, not measured; thrust levels per the project's cycle (reheat gain x0.92, rating x1.06); mass CDF is the owner's, shifted not recomputed; levers and conditional items not independent of each other in practice.
