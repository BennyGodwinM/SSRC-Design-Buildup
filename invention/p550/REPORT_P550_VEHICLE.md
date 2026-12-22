---
status: DRAFT REV A
date: 2026-12-22
---
# Rev G integrated vehicle around the single JetCat P550 + 2000 K dash reheat (working case M1.05, 8-9 km)

`SECTION 0  SUMMARY`  (code: invention/p550/, outputs invention/p550/out/, run with SSRC_REV=F2 PROP82=/tmp/p82)

1. **Vehicle check passes the easy parts.** Takeoff is trivial (T/W 2.7 dry, roll 180-200 m at 20.5 kg, liftoff 57 m/s = 111 kt with the mission model CL 0.483; the six-DOF pitch-limited liftoff of 113-119 kt applies). Climb to 8-9 km on dry thrust takes 57-67 s and burns 1.4-1.7 kg. **The pinch is the transonic acceleration**, not the climb: dry T/D at 9 km is 0.64-0.78 at M1.0-1.1, so the engine cannot reach M1.0 without reheat (agrees with engine thread). With reheat at median thrust (cycle gain x0.9, no rating) T/D at M1.1, 9 km is 1.02-1.09 on the F.2 airframe and 1.09-1.16 on the resized one.
2. **Fuel is where 20.5 kg is optimistic.** Mission burn (take-off to landing, 40 s ground idle, M1.1, 10 s dash, idle descent) is 3.5 kg at the cycle thrust and 4.6 kg at the P1000-deck-scaled thrust; acceleration time swings 16-50 s with a 10 % thrust change, so burn swings 1.2 kg (TBL 1.1). Add the unreconciled six-DOF gap (x1.0-1.3), a close-in climbing racetrack (+0.15-0.55 kg), reserve and unusable fuel (0.32 kg): tank **4.5 kg (8 km) to 5.1 kg (9 km)**, against 3.14 kg in the engine thread's first pass. The Rev F owner's 5.4-6.0 kg is 0.3-1.0 kg above mine.
3. **Resizing recovers most of it.** Chain (Aero, same code as F.2) with engine P550 (casing radius 0.087 m vs 0.117 m): drag at 9 km, M1.1 -6.4 %. Wing 0.25 -> 0.20 m2: another -2.2 % and wing row -0.22 kg; wing loading at landing stays at the F.2 value (landing mass 17.8 kg / 0.20 = 89 kg/m2 vs 22.7 / 0.25 = 91), so approach stays about the F.2 126 kt. Smaller landing mass lets ER-150 retracts (-0.34 kg) and a 0.31 m2 chute (-0.08 kg) back in (gear and chute threads must confirm).
4. **Joint probability, M1.05, 2000 K reheat, 6 % rating** (40,000 mass draws x 400 engine draws, joint computed draw by draw):

| Case | dash | MTOW P50 / P90 kg | P(<=25 kg) | **joint** | tank kg |
|---|---|---|---|---|---|
| 9 km, F.2 airframe (no resize) | 81 % | 25.74 / 27.20 | 30 % | **30 %** | 5.2 |
| 8 km, F.2 airframe | 80 % | 25.64 / 28.17 | 36 % | **35 %** | 5.4 |
| 9 km, resized (body + wing 0.20, ER-150, small chute) | 96 % | 24.54 / 27.87 | 63 % | **63 %** | 5.1 |
| **8 km, resized** | 96 % | 24.29 / 25.44 | 78 % | **77 %** | 4.45 |
| 8 km, resized, dead-stick return (no idle fuel; relight unproven) | 96 % | 23.90 / 24.97 | 91 % | **88 %** | 4.10 |
| 8 km, resized, tank +0.5 kg / +1.0 kg (Rev F owner's fuel) | 96 % | 24.84 / 25.41 | 57 % / 33 % | **56 % / 32 %** | 4.9 / 5.4 |
| 9 km, resized, tank +1.0 kg | 96 % | 25.61 | 26 % | **26 %** | 5.8 |

*TBL 0.1  M1.05 at 6 % rating. Rating 4 %: dash 92 %, joint 66 % (8 km) / 49 % (9 km). M1.1 6 % at 8 km: dash 93 %, joint 71 %; at 9 km 61 %.*

**Reading.** The engine thread's 85 % is the same family as my 77 % (8 km) once I charge a larger tank, but my dash probability is 96 % where theirs is 85 %: I credit the resized-airframe drag (-8.5 %), which they removed. That credit is **chain-model only** (no CFD of the P550 body): it is worth +15 points of dash and +33 points of joint, so it is the first thing CFD must confirm. 8 km beats 9 km on joint because the 9 km acceleration is slower (burn +0.7 kg) while dash probability is the same; 9 km only wins on engine-thread rows without a fuel penalty.
**Dash target.** M1.03 / 1.05 / 1.10 at 8 km, 6 %: dash 97 / 96 / 93 %, joint 78 / 77 / 71 % (idle return). The target moves joint by 3-6 points per step, much less than the fuel (tank) and the resize credit.

`SECTION 1  FINDING 1-2 KG`

Evaluated (joint, 8 km, M1.05, 6 %):
| Lever | Effect | Status |
|---|---|---|
| Resize: body, wing 0.20 m2 | +0.22 kg wing, drag -8.5 %, joint 35 -> 77 % | CFD + six-DOF must confirm |
| Return policy: dead-stick or relight | -0.35 kg tank, joint +11 pts | P550 relight envelope **unstated** by JetCat; Rev F owner will not credit it |
| 8 km instead of 9 km | -0.65 kg tank, +14 pts | free; reheat burner pressure higher (SECTION 2) |
| More thrust margin (8 % rating or 2100 K) | accel burn -0.25 kg per +10 % thrust (grid: kt 1.0 -> 1.1 saves 1.4 kg at 9 km) | needs the rating and liner at 2100 K; **the biggest fuel lever** |
| Reheat module 3.4 -> 2.9 kg (thin-film liner, bleed-fed) | -0.5 kg | unverified, engine thread owns |
| Tracker levers (hatch, weigh-as-built, down fin, engine length) | already counted in Rev G lever set | |
A credible 1-2 kg set that does not rely on relight: **8 km, resize, ER-150, chute, +10 % thrust margin (-0.25 to -1.0 kg)**: joint about 80 % if the tank is 4.5 kg, 55 % if it is 4.9, 30 % if it is 5.4. The fuel number, not the dash probability, now decides the joint probability. Reconcile it first with the six-DOF thread on the 8 km racetrack profile.

`SECTION 2  REHEAT PHYSICS AT 8-9 KM (independent first-principles check)`

| Item | My estimate | Comparison / uncertainty |
|---|---|---|
| Burner pressure | Cycle (ENGINES P550, calibrated 550 N): pt4 226 kPa at M1.05, 9 km (pt0 about 61 kPa x PR 3.7); turbine PR 1.9 gives pt5 about 1.1 bar; flameholder static about 0.9-1.0 bar | The engine thread says 0.85 bar; both are **above** typical afterburner altitude conditions (0.2-0.5 bar at 12-15 km), because ram compression and the small turbine keep pressure high. Favourable for stability and light-off |
| Flameholder velocity | mdot 0.575 kg/s, T 1100 K, duct 0.16 m: rho 0.30, V about 94 m/s (M 0.14) | Typical hobby/UAV AB 100-200 m/s; lower is easier to hold |
| Light-off | gas 1100 K, far above kerosene autoignition; needs spark or hot-streak; equivalence ratio 0.89 at 2000 K (thread) | Unvalidated at 0.9 bar on a hobby core: ram-air rig test required |
| Liner heat load, bare | radiation 66 kW/m2 (eps 0.08, 2000 K, wall 1100 K) + convection 92 kW/m2 (Nu 163, h 102 W/m2K) = 160 kW/m2; 0.8 mm Inconel 625 (4.05 kJ/m2 K) heats at 40 K/s, so melts in 20-30 s | Matches the engine thread's 0.3 mm to 1519 K in 20 s; so a **film-cooled or bleed-fed liner is mandatory** (bleed about 10 % of core air, costs 3-4 % thrust) |
| Film-cooled wall | eta 0.5, Tc about 450 K: T_aw about 1225 K, q about 25 kW/m2, wall equilibrium 1000-1100 K, within Inconel 625 for 45 s | eta 0.3-0.6 plausible; at 0.3 the wall reaches 1250 K: margin thin |
| Nozzle area | A_ab/A_dry = sqrt(2000/1050) x (1+f) x (pt5/pt7) = 1.38 x 1.03 x 1.14 = 1.62 (engine thread 1.59) | **Two-position (or variable) nozzle is mandatory**: with the dry area, turbine back-pressure rises about 1.6x, the turbine PR collapses and the compressor surges. Actuator failure is an engine-loss mode |
| Thrust gain | cycle 1.55-1.59 at M1.1; textbook J85 1.44 measured at sea level static, higher at M1+ (ram drag removes gross-thrust share) | Gain x0.65-1.15 sampled; second method closed-form jet gives 1.5 (engine thread) |
Uncertainty: this table is **hand calculation plus the project's generic cycle**, not CFD or rig data. Afterburner altitude relight envelope for a hobby engine is unpublished.

`SECTION 3  RESIZED VEHICLE DEFINITION (for the Rev F owner's params file)`

| Parameter | F.2 | Rev G P550 | Basis |
|---|---|---|---|
| engine.model | P1000 | P550 (+ reheat module 0.40 m, two-position nozzle) | datasheet 4.9 kg, 175 mm, 0.40 m, 0.93 kg/s |
| casing radius | 0.117 m | 0.0875 m | chain design.r_eng_casing |
| fuselage length | 2.5 m | 2.5 m (keep; tail_gap to be re-derived with the 0.8 m engine bay) | CG and stability: engine group aft mass 9.6 vs 11.35 kg, CG moves forward about 0.04 m; stability and canard size to be rechecked |
| wing.area | 0.25 m2 | 0.20 m2 (AR 1.6, taper 0.1, t/c 0.04) | approach about F.2 126 kt at landing mass 17.8 kg; MTOW wing loading 102 kg/m2 (F.2 100) |
| canard, fin | 0.068, 0.11 | unchanged | six-DOF/CFD to re-trim; canard/wing area ratio grows |
| fuel (mass_kg.fuel) | 5.2 | 4.5 (8 km) to 5.1 (9 km); stability floor needs 1.7 kg left after the transonic acceleration (binding in 12 % of draws at 8 km, 44 % at 9 km) | mission burn grid + racetrack |
| gear | ER-200 | ER-150 (-0.34 kg) | landing mass 17.8 kg; gear thread must confirm loads |
| chute | 0.40 m2 | 0.31 m2 (-0.08 kg) | stop energy scales with mass |
| mass delta vs F.2 bill 27.52 kg | | engine group -5.55, reheat module +3.4 (+0.3 relight/controller), body/wing -0.38, hal +0.19, gear/chute -0.42, tank -0.75 | |

`SECTION 4  WHAT OTHER THREADS MUST CONFIRM`

- **CFD:** drag of the P550 body at M1.05/1.1, 8-9 km (the -6.4 % credit), wing 0.20 m2 wave drag, two-position nozzle boattail and base drag with the open petals, reheat plume interference; pinch Mach 0.98-1.02 drag.
- **Six-DOF:** liftoff speed and roll at 20.5 kg, S 0.20 m2; climbing racetrack profile and the fuel reconciliation on an 8 km profile (mission model vs six-DOF gap x1.0-1.3 is unresolved); transonic acceleration time with reheat (16-50 s is a 10 % thrust effect); trim and control at q 25-30 kPa; CG shift with a lighter aft engine group.
- **Gear / chute:** ER-150 loads at 17.8-20.5 kg, approach about 126 kt, chute 0.31 m2.
- **Engine thread / rig:** reheat gain at 0.9 bar and 1100 K, light-off, nozzle actuation, 6 % rating and EGT, relight envelope above 4,500 m.
- **Rule/measurement:** two reciprocal runs means two reheat bursts with refuel; the fuel and stability floor apply to each.

`ASSUMPTIONS`  Thrust prior PR #82 (400 draws) scaled by generic-cycle P550/P1000 ratio; reheat gain realised x tri(0.65, 0.9, 1.15) of cycle gain; Reynolds-index loss U(0,1) x (7/12/14 %) x 1.3; rating thrust slope k U(2,4.5), realised U(0.5,1); drag sigma 6 %; P550 group 5.4-6.4 kg; reheat module 3.0-3.9 kg + 0.15-0.5 kg controller; levers and growth as rev_g.py; dash M1.03/1.05 burn -0.12/-0.10 kg versus M1.1 is estimated, not simulated.
