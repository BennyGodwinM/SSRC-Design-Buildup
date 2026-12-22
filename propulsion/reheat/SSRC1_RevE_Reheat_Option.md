
<span class="tag">REV A · DRAFT · 2026-12-22</span>

# SSRC-1 dash-only reheat option (P1000)

**Abstract.** Benny's new rules are buildable in an amateur shop and COTS first. A reheat module for the P1000 is feasible on those terms only as a **dash-only, 20 s device**. At M1.1 and 13,100 ft (4 km) it raises bare net thrust from 202 lbf to 263 lbf (899 to 1169 N, x1.30) at a 1550 K (2,330 F) reheat temperature and 80 % combustion efficiency, for 0.086 lb/s (0.0390 kg/s) of extra fuel: **T/D goes from 1.09 to 1.41**. Hardware adds **1.92 kg net** after it replaces the 0.50 kg dry shroud, plus 0.78 kg of fuel for 20 s, **2.7 kg in all**, against the 3.9 kg of the Rev D study. The cost is not mass alone: the module needs a **0.65 m tail gap, 0.15 m more than Rev E**, a 1.3 x larger nozzle throat in reheat, and the vendor must allow the stock nozzle to be removed.

*Everything here is a model, not a test. No commercial micro-reheat exists; efficiency, flame stability and the liner life are the three numbers the rig must produce. Mass at 25 kg is already over the rule, so this option is for the dash margin, not for the mass closure.*

## 1. What changed since the Rev D engine study
The Rev D study (`src/ssrc/engine_study.py`, `analysis/engine_study.json`) put a **P1000AB** at 1450 K, with a 2.4 kg reheat module, 1.2 kg of accessories, 0.45 m extra length and a variable nozzle assumed, for +3.6 kg and +0.35 kg of fuel; total mass 26.9 kg against the 24.9 kg cap, T/D 1.28 at M1.1 and 3 km. It did not fit the cap, so it was dropped.

| | Rev D study | This design |
|---|---|---|
| Philosophy | continuous duty, assumed cooling | **dash-only, 20 s per light-up**, heat-sink liner |
| Liner | not specified | 3 mm ceramic fibre hot face + 0.3 mm IN625 shell |
| Module mass | 3.6 kg (2.4 + 1.2 accessories) | 2.42 kg gross, 1.92 kg net of the dry shroud |
| Added length | 0.45 m | 0.15 m beyond the Rev E 0.5 m tail gap |
| Nozzle | variable, assumed | 8-petal IN625 iris, one linear actuator |
| Reheat temperature | 1450 K | 1550 K reference (1400 to 1700 K studied) |
| Basis | scaling | Rayleigh model on the calibrated deck, wall transient |

The lighter module comes from three changes: no cooling system (the ceramic hot face absorbs the heat for 20 s), reusing the shroud function as the liner, and a shorter module. Reheat still adds weight, so it still does not make the mass cap; it buys T/D. The Rev E tip-fin and canard layout already holds the M1.1 T/D around 1.09 to 1.19 dry; reheat raises that to about 1.4 for 20 s.

## 2. Performance
| Condition | Dry net lbf (N) | Wet net lbf (N), 1550 K (1400 K to 1700 K) | Ratio | Reheat fuel lb/s (kg/s), eta 0.80 (0.65 to 0.90) | SFC dry / wet lb/lbf/h | T/D dry | T/D wet |
|---|---|---|---|---|---|---|---|
| M0.9 at 9,843 ft (3 km) | 195 (869) | 246 (1093) (227 to 263) | 1.26 | 0.081 (0.0367) (0.071 to 0.101) | 1.70 / 2.53 | n/a | n/a |
| M1.02 at 9,843 ft (3 km) | 210 (933) | 269 (1199) (248 to 290) | 1.29 | 0.089 (0.0406) (0.079 to 0.112) | 1.71 / 2.52 | 1.12 | 1.44 |
| M1.1 at 9,843 ft (3 km) | 216 (963) | 284 (1265) (261 to 307) | 1.31 | 0.097 (0.0441) (0.086 to 0.121) | 1.71 / 2.54 | 1.03 | 1.35 |
| M1.2 at 9,843 ft (3 km) | 223 (994) | 304 (1352) (278 to 329) | 1.36 | 0.109 (0.0495) (0.096 to 0.136) | 1.72 / 2.56 | 0.97 | 1.33 |
| M0.9 at 13,123 ft (4 km) | 180 (800) | 226 (1005) (209 to 242) | 1.26 | 0.073 (0.0330) (0.064 to 0.091) | 1.67 / 2.49 | n/a | n/a |
| M1.02 at 13,123 ft (4 km) | 193 (861) | 248 (1101) (228 to 266) | 1.28 | 0.080 (0.0363) (0.071 to 0.100) | 1.68 / 2.48 | 1.16 | 1.49 |
| M1.1 at 13,123 ft (4 km) | 202 (899) | 263 (1169) (241 to 283) | 1.30 | 0.086 (0.0390) (0.076 to 0.107) | 1.69 / 2.48 | 1.09 | 1.41 |
| M1.2 at 13,123 ft (4 km) | 210 (933) | 281 (1251) (257 to 304) | 1.34 | 0.096 (0.0436) (0.085 to 0.120) | 1.70 / 2.50 | 1.03 | 1.38 |
| M0.9 at 16,404 ft (5 km) | 165 (736) | 208 (923) (192 to 222) | 1.26 | 0.065 (0.0296) (0.058 to 0.082) | 1.65 / 2.45 | n/a | n/a |
| M1.02 at 16,404 ft (5 km) | 177 (789) | 227 (1008) (209 to 243) | 1.28 | 0.072 (0.0325) (0.063 to 0.089) | 1.66 / 2.44 | 1.21 | 1.54 |
| M1.1 at 16,404 ft (5 km) | 186 (829) | 241 (1071) (221 to 259) | 1.29 | 0.077 (0.0347) (0.068 to 0.096) | 1.67 / 2.44 | 1.13 | 1.47 |
| M1.2 at 16,404 ft (5 km) | 196 (871) | 259 (1152) (237 to 280) | 1.32 | 0.084 (0.0383) (0.075 to 0.105) | 1.69 / 2.45 | 1.09 | 1.44 |

![FIG R1](figs/fig_r1_ratio.png)

Model: engine core state (pt5, Tt5, air flow) from the calibrated deck with Rev E duct recovery; heat addition by Rayleigh flow in a 5.51 in (140 mm) duct (Mach 0.35 at the flameholder, Mach 0.44 after); cold total-pressure loss 6 %; the nozzle opens so the turbine sees the same pt5 as dry (throat x1.32, 12.8 to 16.9 in2); exhaust expanded to ambient. Installed thrust uses the same 0.935 factor and the Rev E CFD drag. **Reference check**: M-DOT's dump afterburner on a Sundstrand TJ-90 (DTIC ADA263727) reached 1.57x at 2,650 F reheat temperature, with a 1.49 area ratio dump flameholder; flameout, not temperature, limited it. This model gives x1.40 at 1700 K (2,600 F) at M1.1, 13,100 ft, lower than the TJ-90 ratio. The two engines, ducts and loss assumptions differ (TJ-90 turbine exit about 1,630 F), so the model is not validated by this comparison; the rig is.

**Range of the key assumptions.** Thrust depends on the reheat temperature actually reached; combustion efficiency decides how much fuel it takes: at M1.1 and 13,100 ft, 0.0344 kg/s at 90 % efficiency, 0.0487 kg/s at 65 %. The duct Mach number at the flameholder is 0.35, above the 0.3 usual for stable dump flameholding; R7 on the rig tests blow-off, and 144 mm is the largest duct the radial stack allows (Mach 0.33).

## 3. Fuel
Reheat roughly doubles the fuel burn: 310 lb/h extra at M1.1 and 13,100 ft on top of the dry 342 lb/h; wet SFC about 2.48 lb/lbf/h against 1.69 dry. A 20 s dash adds **0.78 kg** (0.69 kg at 90 % efficiency); 10 s adds 0.39 kg. Reheat shortens the transonic acceleration, which saves dry fuel; that saving is not credited. The fuel bag has no room for more: the extra mass is a Rev F mass-closure item.

## 4. Hardware design (amateur-buildable, COTS first)
![FIG R3](figs/fig_r3_section.png)
**Layout.** Stock exhaust nozzle removed (vendor must confirm the P1000 nozzle/tail-cone assembly is a separate bolt-on part, and allow a replacement); 4 in conical diffuser to a 5.51 in (140 mm) duct; V-gutter flameholder at 6 in; spray bar upstream at 4.8 in; 20 in combustor; 8-petal nozzle. Total 0.65 m. Every part below is sheet metal that is rolled, TIG-welded or laser cut, or an off-the-shelf part.

**Flameholder.** Two concentric V-gutter rings, 0.6 mm IN625, 30 % blockage, held by three struts; a flat sheet pattern rolled and welded.

**Spray bar.** Two rings of 1/4 in stainless tube with 24 jets of 0.31 mm (flow 0.039 kg/s at 6 bar, Cd 0.7, 800 kg/m3), fed by one tube through the diffuser wall. Drill with a micro drill press.

**Ignition.** The gas is 1135 K at the flameholder, well above kerosene autoignition, so light-up is by **hot-streak autoignition** with no igniter; a backup glow plug in the flameholder wake is optional. This is a hypothesis for the rig to confirm.

**Liner.** Fig R2: with 3 mm of ceramic board the IN625 shell reaches 1112 K at 20 s and 1218 K at 30 s, the blanket hot face 896 K and 995 K (aerogel limit 923 K), the outer Ti skin only 362 K (192 F). A bare IN625 liner reaches 1,500 K in 10 s whatever its thickness (0.3 or 1 mm): it cannot work. Ram air cannot cool the liner: total pressure in the duct is higher than the free-stream pressure at M1.1. **Limit: 20 s per light-up**, then a rpm-idle cool-down of at least 90 s.
![FIG R2](figs/fig_r2_thermal.png)

**Nozzle.** Dry throat 4.04 in (102.6 mm); in reheat it must open about x1.32 (4.65 in dia) to hold the turbine back-pressure. A **fixed nozzle sized for reheat** would put the engine on an oversized nozzle when dry: pt5 falls about 25 %, the turbine over-expands and the ECU sees an unplanned operating point, risking overspeed and a lower dry thrust; a **fixed nozzle sized for dry** would raise turbine back-pressure about 40 % in reheat and surge the compressor. Both are rejected. The recommended nozzle is the 8-petal iris with a unison ring and one linear actuator (about 300 N), two positions only (dry, wet), set by the controller before fuel is injected and confirmed by a limit switch.

**Controls and safety.** Teensy-class controller reading the P1000 ECU (rpm, EGT), a downstream type K probe and the nozzle limit switch. Interlocks: reheat only above 90 % rpm, M above 0.85, not on the ground without the cooling fan and a 10 s limit; nozzle to wet first, then fuel; abort to dry on probe EGT above 750 C for 3 s, flameout (thrust drop), nozzle not at wet, fuel pressure fault, or 20 s elapsed. Fail-safe: normally-closed solenoid, spring-return nozzle to dry.

**COTS parts and prices (all ESTIMATE; get quotes).**

| Item | Part (COTS family) | Qty | Est. $ |
|---|---|---|---|
| Fuel pump 12 V, 3 to 4 L/min | Walbro GSL392 class in-line pump (kerosene lubricity to confirm) | 1 | 90 |
| Solenoid valve, NC | ASCO 8262 class, 24 V | 1 | 160 |
| Fuel line AN-4 PTFE + fittings | Earls / Summit | 1 | 120 |
| Spray tube 1/4 in 316 SS, 6 ft | McMaster-Carr | 1 | 40 |
| IN625 sheet 0.012 in, 12 x 36 in; 0.024 in | McMaster-Carr (nickel alloy 625 sheets; 0.063 in page read, thin gauges to confirm) | 2 | 260 |
| Ceramic fibre board, 1260 C class, 3 mm | Unifrax Duraboard / Cotronics Rescor family | 1 | 80 |
| Linear actuator 12 V, 450 N class | Actuonix P16-P | 1 | 130 |
| Controller, thermocouple amp, K probe | PJRC Teensy 4.1, MAX31856, Omega K probe | 1 | 150 |
| Hinge pins, bolts, rivets | A286 / 310 SS hardware | 1 | 60 |
| Backup glow plug (optional) | Bosch-class | 1 | 25 |
| **Total** | | | **about $1,100** |

**Fabrication.** All hot parts are 0.3 to 0.6 mm IN625 sheet: laser-cut or hand-cut with a pattern, rolled on slip rolls, TIG-welded with argon back-purge; petals are bent on a brake and hinge on 3 mm pins. No casting, no 5-axis machine, no spinning.

## 5. Effect on the airframe
* **Aft fuselage temperature.** Outer Ti skin 362 to 369 K (192 to 205 F) at 20 to 30 s, compared with 134 F in dry flight: no change to the Ti 0.4 mm and IN625 aft tube sizing. Ground runs with reheat are limited to 10 s with the fan.
* **Length and CG.** The reheat duct needs a 0.65 m tail gap: either move the engine 0.15 m forward (fuel volume was already short) or lengthen the aft body 0.15 m (+0.22 kg included above, more wetted area, no change to the boat-tail slope). Rev F decides.
* **Nozzle base.** Wet exit diameter 4.65 in (118 mm) against the 6.4 in (162 mm) OML: no base-drag penalty.
* **T/D.** M1.1 at 13,100 ft goes from 1.09 to 1.41; at M1.2 and 9,800 ft (3 km) 0.97 to 1.33. This removes the T/D risk at the M1.1 point and makes M1.2 usable, for 20 s.
* **Mass closure.** +1.92 kg hardware and +0.78 kg fuel go onto a baseline that is already above the rule (25.7 kg best case). If the dash can be done dry at 5 km, reheat is not needed; if not, it is a candidate for the Boom waiver conversation.

## 6. Mass of the option
| Item | kg | lb |
|---|---|---|
| IN625 liner shell 0.3 mm, 0.65 m (replaces 0.50 kg dry shroud) | 0.76 | 1.68 |
| Ceramic fibre hot face 3 mm x 0.5 m (400 kg/m3, ASSUMED) | 0.27 | 0.59 |
| Flameholder (2 V-gutter rings, IN625 0.6 mm) + 3 struts | 0.10 | 0.22 |
| Spray bar: 2 rings 1/4 in SS tube, 24 jets, feed tube | 0.10 | 0.22 |
| Variable nozzle: 8 IN625 petals 0.4 mm, unison ring, hinges | 0.30 | 0.66 |
| Linear actuator (Actuonix P16 class) + linkage | 0.14 | 0.31 |
| Fuel pump + solenoid + 1.5 m AN-4 line + fittings | 0.45 | 0.99 |
| Controller (Teensy-class), thermocouple amps, wiring | 0.08 | 0.18 |
| Aft body +0.15 m: Ti skin 0.4 mm, frame, blanket, foil | 0.22 | 0.49 |
| **Gross reheat hardware** | **2.42** | **5.33** |
| less dry shroud it replaces | -0.50 | -1.10 |
| **Net hardware** | **1.92** | **4.23** |
| Dash fuel, 20 s at M1.1 / 13,100 ft (eta 0.8) | 0.78 | 1.72 |
| **Option total with 20 s of fuel** | **2.70** | **5.95** |

## 7. Rig test plan (extends `docs/thrust_rig_test_plan.md` and `propulsion/rig/`)
Prerequisite: Phase A calibration, the plenum rig (Phase B) at B4/B5 with the dry shroud baseline, written vendor approval to remove the nozzle.

| Step | Test | Pass criterion | If it fails |
|---|---|---|---|
| R0 | Cold flow: pressure drop of diffuser + flameholder at 1.9 kg/s on the plenum (no fuel) | total-pressure loss under 8 % | thin gutters, reduce blockage |
| R1 | Spray pattern, bench, 6 bar, water or Jet A | 24 jets within 10 % flow; no wall wetting | redrill jets |
| R2 | Nozzle cycle, cold, 100 cycles | 0.3 s travel, stops repeatable | rebuild unison ring |
| R3 | Dry run with the new nozzle (wet-open vs dry-closed) | dry thrust within 3 % of baseline | redesign petal leakage |
| R4 | First light-up at B3 equivalent, 5 s | thrust rise at least 1.15x; engine rpm steady | change flameholder blockage, raise reheat temperature |
| R5 | Sweep Tt7 1400, 1550, 1700 K at B4 and B5, 10 s each | ratio 1.2 to 1.4; no flameout; liner under 1250 K | move to the ceramic board in a longer section |
| R6 | 20 s endurance, then 90 s cool-down, 5 cycles | liner and ceramic intact; blanket below 923 K | cut limit to 10 s |
| R7 | Blow-off map: fuel flow versus face pressure and Mach | no lean blow-off inside the flight points | shorten gap between gutters |
| R8 | Abort tests: kill reheat fuel at full wet; nozzle fails dry | no compressor surge, thrust returns in 1 s | increase nozzle speed |

Added instrumentation: 8 wall thermocouples (ceramic hot face, IN625, blanket), 2 static pressures in the duct, reheat fuel flow (turbine meter or tank scale), UV or thermocouple flame detection. Stop rules add: IN625 above 1250 K, ceramic face above 1650 K, blanket above 923 K, rpm above 105 %, thrust drop greater than 20 % in 0.3 s, EGT probe above 750 C.

**Decisions.** Efficiency below 0.65 or a flameout at B4/B5: reheat does not pay, withdraw it. Ratio above 1.2 with 20 s liner life: adopt as dash option (Rev F decision on tail gap and mass).

## 8. Open items and sources
Vendor: whether the P1000 stock nozzle can be removed or replaced; engine exit flange dimensions. Efficiency, blow-off, hot-streak ignition, ceramic board life are all assumptions. Prices are estimates.

Sources: M-DOT TJ-90 afterburner report (DTIC ADA263727, apps.dtic.mil); inlet/nozzle thermal study (`inlet_nozzle/REPORT.md`); `src/ssrc/engine_study.py` and `analysis/engine_study.json` (Rev D study); deck `propulsion/p1000_deck.py`; drag `analysis/revE_perf.json`; McMaster-Carr nickel alloy 625 sheets (mcmaster.com); JetCat P1000 datasheet (S1, S2). Rayleigh flow, nozzle and Dittus-Boelter relations are textbook (UNVERIFIED primary).
