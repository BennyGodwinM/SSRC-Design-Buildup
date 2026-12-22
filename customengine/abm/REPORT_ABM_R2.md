---
status: DRAFT REV A
date: 2026-12-22
---
# ABM-1 round 2: held flame by design, outer layer check, insulation, flange, nozzle states, tail envelope, mass and dash reconciliation

`SECTION 1  MASS AND DASH RECONCILIATION (answers to the Rev G owner)`

**Mass.** The 2.79 kg net already includes the 0.10 kg relight allowance and the 0.10 kg reheat controller and sensors, so a further +0.30 kg for relight and controller would double count 0.20 kg. Inside (gross P50 3.13 kg, modes sum 2.88): diffuser 0.18, liner 0.71 (0.5 mm IN625), heat shield + 6 mm blanket 0.47, gutter and struts 0.18, spray bars 0.14, igniter and spark 0.08, one-shot nozzle 0.39, fuel pump and valves 0.30, **controller and sensors 0.10**, film bleed line 0.08 (removed again below), brackets and V-bands 0.24. Net = 3.13 - 0.354 (stock tail pipe credit) + **0.10 relight** - 0.08 (film line) = 2.79. **Outside the 2.79:** the engine's own ECU replacement (new board minus the stock ECU mass that is inside the 4.9 kg engine; my estimate +0.05-0.10 kg, ASSUMED), reheat fuel and tank growth (in the owner's tank 5.5 kg), wiring to the avionics. So the owner should carry 2.79 + at most 0.10 (engine-ECU delta) = 2.9 kg, not 3.09 kg.

**Dash.** My 99 % at 9 km (97-100 % at 8-10 km) comes from the predecessor's dash function (customengine/p550_g0.py, drag and thrust tables of the revG chain) at M1.05, rating +6 % fully realised, Reynolds weight 0.5 (mid), reheat gain scale 1.11 (thrust ratio 1.61 from burner efficiency 0.89 and cold loss 1.4 %, against the reference 1.55 at 0.80 and 6 %), no film bleed (thrust x1.00). Sensitivity with the same function: the owner-like burner (0.80, 6 %, bleed 2 %) gives 97 / 98 / 99 % at 8 / 9 / 10 km; full Reynolds loss gives 88-95 %; Gate A go (0.72) gives 99 %. **So the burner numbers move the dash by only 1-2 points; the gap to the owner's 84 % at 8 km is the owner's chain (drag, thrust lapse, Reynolds treatment), not the burner.** Recommended hand-over: use my burner as inputs (reheat thrust ratio 1.59-1.61 at M1.05, 9 km; bleed 0-2 %; rating 6 %) in the owner's chain.

`SECTION 2  RAISING THE HELD-FLAME PROBABILITY BY DESIGN`

Required wake factor k (NASA-derived bracket 0.2-3.6; P hold = share of the log bracket above the requirement; baseline needs 0.49):

| Option | k required | P hold | dm (kg) | Note |
|---|---|---|---|---|
| O0 baseline: 1 gutter 18 mm, B 0.30, D 127 | 0.49 | 0.69 | +0.00 | as ABM-1 |
| O1 wide gutter 26 mm (ring dia 46, B 0.30) | 0.34 | 0.82 | +0.02 | fills the centre; less flame-spread path to the wall |
| O2 blockage 0.40, 18 mm | 0.57 | 0.64 | +0.03 | lip velocity up; pt loss up |
| O3 diffuse ahead: 150 mm bulge over 100 mm at the gutter | 0.35 | 0.81 | +0.15 | lip 143 m/s; extra liner 0.15 kg |
| O4 staged fuel: 60 % of fuel to the gutter zone (local phi x1.4) | 0.34 | 0.82 | +0.10 | second manifold + valve; outer zone leaner (efficiency -) |
| O5 can pilot: 14 mm cup, 25 % duct velocity inside, pilot phi 0.94, 1 g/s | 0.08 | 1.00 | +0.12 | pilot flame only; main flame still needs spread; sheltered velocity ASSUMED |
| O6 O1 + O4 (26 mm gutter, staged fuel) | 0.24 | 0.94 | +0.12 | combination |
| O7 O3 + O1 + O4 (bulge, 26 mm, staged) | 0.17 | 1.00 | +0.27 | most robust, +0.27 kg |
| O8 O6 + can pilot (flame kept lit) | 0.24 | 0.94 | +0.24 | pilot adds ignition source; autoignition 0.49 ms at 1216 K adds another |

*TBL 2.1 Wide gutter and staged fuel alone each give about 0.82; blockage 0.40 is worse; the diffusing bulge costs 0.15 kg for the same gain as a wide gutter (0.02 kg).* **Pick O6: 26 mm gutter (ring dia 46 mm, blockage 30 %) with staged fuel (60 % of the fuel to the gutter zone through a second manifold and valve), +0.12 kg, k required 0.24, P hold 0.94.** O7 (bulge too) reaches 1.00 for +0.27 kg, not worth it. A can pilot needs only k 0.08 for the pilot itself (sheltered velocity 25 % of the duct, ASSUMED), but it does not prove the main flame spreads; at rated temperature the autoignition delay is 0.49 ms, so a second ignition source exists about 0.06-0.1 m downstream. I keep the pilot as a rig option (Gate A step), not booked. Staged fuel makes the outer zone leaner, which costs some efficiency; the rig map decides.

`SECTION 3  UNFUELED OUTER LAYER: SECOND METHOD AND THRUST COST`

*Method 2 (radial turbulent diffusion of enthalpy, cylindrical, 40 cells, eddy diffusivity 0.01 / 0.025 / 0.075 m2/s; the pipe-turbulence estimate is about 0.025, a bluff-body wake may triple it).* Fuel confined to r <= 57 mm (80.6 % of the area) puts local phi at 1.04 and an equilibrium centre temperature of about 2277 K at eta 0.9 against 2153 K uniform. The wall-side gas temperature rise at the burner exit as a fraction of the bulk rise (effective w): 0.40, 0.63, 0.84; mean over the aft half 0.30, 0.54, 0.77. Wall peak for the 0.5 mm liner, 15 s, nominal / hot case: 1059 / 1132 K, 1145 / 1229 K, 1222 / 1315 K, all under 1400 K, so the earlier w = 0.7 (1157 K) is inside this range. **Thrust:** if the layer mixes before the nozzle there is no loss (same total enthalpy); partial mixing costs the Jensen factor on sqrt(Tt): gross thrust x0.9986-0.9998, i.e. at most -0.15 % gross (about -0.3 % net). The larger risk is efficiency at local phi 1.04, which the stand measures. Shared assumptions: both methods use the same gas-side h; the radial model ignores gutter-induced mixing.

`SECTION 4  INSULATION AND STRUCTURAL SHELL`

Steady shield temperature and mass over the module area (liner 1100 K, skin 350 K, ASSUMED k 0.12 fibre, 0.03 aerogel):

| Stack | Outer (K) | Mass (kg) | Aerogel hot face (K) |
|---|---|---|---|
| 6 mm ceramic fibre (booked) | 787 | 0.21 | 1100 (direct) |
| 12 mm ceramic fibre | 705 | 0.43 | 1100 (direct) |
| 2 mm aerogel blanket alone (k 0.03 at 600 K, rated ~920 K) | 753 | 0.11 | 1100 (direct) |
| 4 mm fibre inside + 2 mm aerogel outside | 705 | 0.25 | 968 |
| 6 mm fibre inside + 3 mm aerogel outside | 659 | 0.37 | 953 |

*TBL 4.1 Aerogel blanket is rated about 920 K.* **Decision: the structure thread's 2 mm aerogel alone fails (1100 K at its hot face, above its rating). Use 4 mm fibre inside + 2 mm aerogel outside: outer 705 K, +0.04 kg over the booked 6 mm fibre (not +0.25 kg), aerogel hot face 968 K, marginal, so use a high-temperature grade or 5 mm of fibre.** **Structural shell:** a 0.4 mm Ti shell carries about 570 N·m in bending (Donnell-type buckling, knockdown 0.3, E 90 GPa at 700 K) for 0.49 kg against 0.25 kg for the 0.2 mm heat shield alone (+0.25 kg), 0.6 mm carries 1283 N·m at 0.74 kg. The hot IN625 liner must not be counted as structure (creep at 1100 K for the whole flight). So the -0.20 kg credit is real only if the aft shell it deletes weighs more than the +0.25 kg this shell adds; I need the structure thread's design bending moment to decide.

`SECTION 5  ENGINE FLANGE AND EXHAUST CONE (published P550 dimensions)`

From the JetCat P550-PRO datasheet V1.1 (page 2 drawing, read by eye): body Ø175 mm, overall length 419 mm, mount straps at 148 and 238 mm from the front (12 mm wide, bracket height 216 / 230 mm), spinner Ø45, tail pipe 108 mm beyond its flange (flange about Ø139, pipe about Ø107, scaled, +/-5 mm), weight 4.9 kg, 26,000-83,000 rpm, EGT probe 480-750 C, mass flow 0.93 kg/s. The datasheet states the tail pipe can be removed or shortened and different nozzle lengths exist. Bolt pattern, gas-path ID at the flange and cone shape are not published; ABM-1 assumes a 104 mm gas path (ASSUMED) and a diffuser 104 to 110-127 mm over 100 mm. File: p550_flange_interface.json. **The published maximum is 83,000 rpm; the containment screen now uses it (rotor KE 2.1 kJ with the assumed wheel).**

`SECTION 6  NOZZLE STUCK OPEN`

Thrust of the wide throat (area x1.59) against the closed one at full rpm, constant flow and temperature (closed form, no re-matching of the engine, so approximate): M0.15 sea level **0.44**, M0.25 1 km 0.46, M0.5 3 km 0.53, M0.8 9 km 0.67, M1.05 9 km 0.73. For the P550 that is about 240 N at takeoff-class conditions instead of 550 N; idle thrust is a few newtons either way, so landings flown at idle are unaffected and a go-around at full weight is not possible with a stuck-open nozzle. The same failure on the way up (opening early) removes more than half the climb thrust at low altitude, hence the arm logic. A reclosable nozzle (second cable on the same servo) costs about 0.10-0.15 kg (predecessor: two-position 0.45 vs one-shot 0.30 kg) and restores dry thrust after the burn; I recommend it only if the six-DOF shows a go-around requirement. Engine-off windmilling with the wide nozzle: not modelled.

`SECTION 7  OUTER ENVELOPE IN THE G.0 TAIL (CAD finding)`

Skin radius from the two CAD points (72.6 mm at 2.05 m, 51.5 mm at 2.45 m, linear, extrapolated), engine exit 1.85 m, end 2.50 m. Required skin radius = liner radius + 0.5 + insulation 6 + 0.2 shield + gap; nozzle section 3 mm clearance only (hot petals, no blanket). Worst margin, mm (negative = pierces the skin), by insulation and gap:

| Variant | ends x (m) | burner exit Mach | booked 15 mm gap | hybrid, 5 mm gap | hybrid, 3 mm gap | k req (26 mm, staged) | wall nom / hot (K) |
|---|---|---|---|---|---|---|---|
| A as booked: D 127 const, L 0.40 | 2.47 | 0.26 | -28.4 | -18.4 | -16.4 | 0.24 | 1108 / 1237 |
| B D 127 for 0.15 m then taper to 100 | 2.47 | 0.44 | -15.2 | -5.2 | -3.2 | 0.24 | 1131 / 1257 |
| C D 115 for 0.15 m then taper to 100 | 2.47 | 0.45 | -14.9 | -4.9 | -2.9 | 0.29 | 1156 / 1279 |
| D D 110 for 0.10 m then taper to 95, L 0.35 | 2.42 | 0.52 | -9.8 | 0.2 | 2.2 | 0.32 | 1171 / 1290 |
| E D 100 constant, L 0.35 | 2.42 | 0.46 | -12.3 | -2.3 | -0.3 | 0.39 | 1186 / 1303 |

*TBL 7.1 Mach from 1-D heat addition with area change (Shapiro, gamma 1.30): no variant chokes.* **Smallest envelope that fits: variant D, ABM-1b: liner ID 110 mm over 0.10 m, tapering to 95 mm at 0.35 m burner length, nozzle 0.12 m, diffuser 0.10 m (flange 104 to 110 mm), total 0.57 m, ends at x 2.42 m (0.08 m before the fuselage end), worst margin +0.2 mm with the hybrid insulation and 5 mm gap (+2.2 mm with 3 mm).** The gutter plane is at 110 mm, so lip velocity is 274 m/s; with the 26 mm gutter and staged fuel k required is 0.32 (P hold 0.84, against 0.94 at 127 mm). ABM-1b MC: net 2.48 kg (incl. staged fuel), MTOW 24.1 kg P50, P(<= 25 kg) 0.77, dash 0.99, wall 1152 K P50 (hot 1290), efficiency P50 0.82 but **P10 0.60, below the 0.72 Gate A threshold**, joint about 0.64 (0.84 x 0.99 x 0.77). Required radius profile (radius against x for every variant) is in envelope_profiles.csv. The margin is thin: a 3-5 mm larger aft skin radius would restore the 127 mm version and the better efficiency; that is a CFD drag trade for the Rev G owner.

## Correction 2.1 (08:55Z): envelope margins

The +0.2 mm margin for ABM-1b assumed a **bare nozzle section** (petals plus 3 mm to the skin, no blanket) over the last 0.12 m. `envelope_profiles.csv` kept the blanket (11.2 mm: 4 mm fibre + 2 mm aerogel + 0.2 mm shield + 5 mm gap) there, so the two disagreed. CAD's reading is right for a blanketed nozzle: at x 2.41 m the required radius is 57.6 mm against a 53.6 mm skin (−4.0 mm). New files `out/envelope_required.csv/json` give both cases per variant.

| Variant | Blanketed nozzle, worst margin | Bare nozzle (3 mm), worst margin |
|---|---|---|
| A 127 mm | −18.4 mm | −18.4 mm |
| B | −7.0 mm | −5.2 mm |
| C | −7.0 mm | −4.9 mm |
| D = ABM-1b | −4.4 mm | +0.2 mm |
| E | −4.4 mm | −2.3 mm |

Nozzle outer radius for CAD: 49.2 mm at the exit bare (91.5 mm throat/2 + 0.5 + 3.0), 57.5 mm blanketed. A bare petal at roughly 1,500 K facing a Ti skin 3 mm away is **not verified thermally**: assume it needs a 0.2 mm radiation shield and test it. So ABM-1b needs about +4.4 mm of aft skin radius at x 2.31-2.45 m unless the nozzle is bare and proves out. The 127 mm module needs +18.4 mm (fuller tail, as the owner chose).

## Efficiency gate probability (eta >= 0.72), method A Monte Carlo, n = 600
| Variant | P10 / P50 / P90 | P(eta >= 0.72) |
|---|---|---|
| 127 mm, 0.40 m, 26 mm gutter (O6) | 0.75 / 0.90 / 0.97 | 0.92 |
| ABM-1b, mean D 102 mm, 0.35 m | 0.52 / 0.81 / 0.93 | 0.69 |
| 110 mm constant, 0.35 m (reference) | 0.59 / 0.85 / 0.94 | 0.78 |

Staged fuel (local phi 1.04) is not credited or penalised in these numbers. Spray d32 35 um and the flame-spread factor are assumed.
