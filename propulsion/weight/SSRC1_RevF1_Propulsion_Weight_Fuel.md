
<span class="tag">REV F.1 · DRAFT · 2026-12-22</span>

# SSRC-1 Rev F.1 propulsion: weight, fuel and engine uncertainty

**Abstract.** The engine group is 12.95 kg for an 11 kg engine, and the data sheet says the 11 kg already includes ECU, pumps, solenoids, filter and starter, so no accessory is counted twice (the 0.35 kg gap to JetCat's 2024 table, 11.35 kg, is a weigh-on-receipt item). **The only real saving is in the installation rows: replacing the seven hot-section and mount rows (1.80 kg) with the bottom-up design of PR #82 (1.19 kg) saves 0.61 kg**, which more than cancels the +0.75 kg H01 estimate the Rev F tracker took. **Fuel is the larger problem.** The sim's idle flow of 7.3 g/s is exactly the vendor's 550 mL/min, so the assumption is right; idle time is 244 s, which costs 1.79 kg. Idle fuel falls with altitude, worth 0.17 kg. A 5.5 kg liquid load (5.3 kg fuel + 0.2 kg oil premix) closes the minimum mission, and **needs 7.1 L; the annulus on the F.1 fuselage holds 4.2 L, which is not even enough for the 4.5 kg in the bill (6.0 L).** Closing it takes a 5 to 5.5 mm shell bump (about +10 N drag) or a shorter idle pattern. The Monte-Carlo says the thrust model is optimistic: at M1.1 and 13,100 ft the median T/D is 0.96 and P(T/D >= 1) is 37 %, against a deterministic 1.09.

## 1. Engine group, itemised (Rev F.1 bill)
| ID | Row | kg | Basis |
|---|---|---|---|
| P01 | JetCat P1000-PRO incl. ECU, pumps, solenoids, filter, starter | 11.000 | VENDOR |
| P04 | Engine-side relief valve and short fuel lines | 0.050 | EST |
| P05 | Engine wiring (external) | 0.100 | EST |
| P06 | Firewall / heat shield (Ti foil + ceramic) | 0.300 | ASSUMED |
| P07 | Nozzle shell (hollow Ti) | 0.350 | ASSUMED |
| T02 | Engine mount rings x2 (Ti) | 0.140 | CALC |
| T03 | Mount tabs / flexures | 0.060 | CALC |
| T09 | Ti radiation foil + purge hardware | 0.090 | CALC |
| T91 | Tailpipe sleeve (10 mm blanket) | 0.107 | EST |
| H01 | Hot-section increment (pipe 0.3+0.2, blanket 0.09, midpoint) | 0.750 | EST |
| | **Bill total (matches 12.95)** | **12.947** | |

**Vendor mass.** JetCat Basic Technical Information (2023-01-02) p.7: "engine weight with accessories 11 kg"; datasheet V1.2: about 11,000 g; JetCat PRO Engines 2024 table: 11,350 g with the length 444 mm "incl. starter motor". The ECU, dual fuel pumps, three solenoids, filter, spark ignition and starter-generator are listed as integrated in the datasheet, so **P01 contains them and nothing on the bill repeats them** (P04 and P05 are external lines and wiring; the engine battery P02 and oil system P03 are already deleted by levers E2 and E3). Lever E1 sets 11.00 kg; if the unit weighs 11.35 kg, the group gains 0.35 kg back. Mass at receipt is a Monte-Carlo input: triangular 10.9 / 11.0 / 11.6 kg.

**Bottom-up replacement of the hot-section and mount rows** (PR #82 design, mount rings re-sized to 1 mm wall at 64 MPa band stress, foil kept at the bill's 0.05 mm Ti):
| Bottom-up item | kg | Replaces |
|---|---|---|
| Mount: 2 split Ti rings 1 mm x 20 mm + 4 tabs + A286 bolts | 0.20 | T02+T03 |
| Firewall: Ti 0.4 mm annulus + stiffener | 0.10 | P06 |
| Jet shroud IN625 0.3 mm, ID 125 mm, 0.5 m | 0.50 | P07 + part of H01 |
| Blanket 4 mm aerogel over casing and shroud (CAD) | 0.30 | T91 + part of H01 |
| Ti foil 0.05 mm over casing | 0.09 | T09 |
| **Total** | **1.19** | bill rows 1.80 kg |

New engine group: **12.34 kg** (from 12.95 kg), a saving of **0.61 kg**. The tracker's lever H1 (-0.75 kg for the hot-section re-estimate) should become -0.14 kg. Two caveats: (1) Ti 0.4 mm + IN625 0.4 mm outer aft tube (about 0.62 kg for 0.5 m) is a fuselage row (skin slices incl. aft tube spread): check it carries 0.6 kg for the aft 0.5 m, not 0.2 kg; if the bill carries only 0.2 kg there, the net saving shrinks by up to 0.4 kg. (2) The vendor casing drawing is still missing; the clamp and shroud sizes assume the casing is 234 mm and the stock nozzle can be removed or fitted with a shroud.

**Other ideas looked at, and why they do not move the number.** No lighter COTS turbojet delivers 1,000 N (P550 and P400 are 550 and 400 N; PBS TJ100 is 1.2 kN at 17 kg); deleting the firewall ceramic saves 0.05 kg but is the fire barrier; a 0.2 mm shroud saves 0.17 kg but is not weldable by hand reliably; two-ring clamp to a single ring saves 0.07 kg and loses the moment arm. The engine battery share (E2) needs a check: the engine starts at 25 A peak, 220 W for 30 s [JetCat 2023 p.8]; the shared 21700 packs must deliver that at 3S without sagging below 10 V.

## 2. Fuel: idle and part-power flow against vendor data
JetCat data: idle fuel **550 mL/min (0.440 kg/min = 7.3 g/s)**, 2,900 mL/min at maximum (2024 table and Basic Technical Information) or 3,200 mL/min (datasheet V1.2); idle thrust 45 N, rpm 19,000, spool 5 s each way; typical start 35 s; restart 25 s after running; start-fuel volume not stated; data at 15 C, 1013 mbar; Jet A-1 with 3 to 5 % oil, and the sources do not say whether the oil is inside the flow figures. The sim (PR #80) uses 7.3 g/s and the deck SFC of 0.136 kg/N/h (3,200 mL/min), so **both match the vendor**. Three differences remain:

1. **Idle flow falls with altitude.** The vendor figure is sea level. At 13,100 ft the face pressure is about 0.75 of sea level, and the controller holds rpm, so flow drops roughly with face pressure and the square root of temperature. Using the sim's own trajectory:
| Segment | Time s | Mean idle flow factor | Constant 7.3 g/s kg | With altitude kg |
|---|---|---|---|---|
| return, level 4 km M0.62 | 38 | 0.77 | 0.28 | 0.22 |
| descent 4 km to 859 m | 83 | 0.84 | 0.61 | 0.51 |
| final 859 m to flare | 97 | 0.99 | 0.71 | 0.70 |
| flare, rollout, ground | 26 | 1.00 | 0.19 | 0.19 |
| **Total** | **244** | | **1.79** | **1.62** |

Saving 0.17 kg. (ASSUMED scaling; the rig measures it at B-points with the controller at idle.)
2. **Maximum flow is 9 % lower in two JetCat documents** (2,900 against 3,200 mL/min). The deck cannot reproduce the lower SFC (0.127 kg/N/h) at all with its calibration (the turbine efficiency reaches its bound near 0.131); if it is right the power-phase burn (2.74 kg) falls 0.26 kg. Not credited.
3. **Oil.** If the oil is premixed and carried in the same tank, a 5.4 kg fuel burn needs about 0.22 kg more liquid at 4 %.

Mission burn by phase (sim baseline, 4 km, 12 s dash):
| Phase | Burn kg |
|---|---|
| Ground start + 30 s idle (performance.py) | 0.34 |
| Rotate to climb out | 0.10 |
| Climb to 3,960 m and accelerate to M1.0+ | 2.13 |
| Dash 12 s | 0.50 |
| Decel | 0.12 |
| Return and descent idle/part power | 1.49 |
| Final approach | 0.74 |
| Flare, rollout | 0.19 |

Best landed burn 5.39 kg (PR #80) less the 0.17 kg altitude effect is 5.22 kg, plus a 0.10 kg reserve = 5.32 kg of fuel, plus 4 % oil = **5.53 kg liquid, about 5.5 kg**. A reserve of 60 s idle (0.44 kg) lifts that to 5.96 kg.
![FIG W2](figs/fig_w2_tornado_fuel.png)

**What the rig must measure for fuel:** (a) idle fuel flow at ambient, then at B-run face pressures with the ECU at idle (the altitude scaling), (b) fuel flow at 30, 50, 70, 85, 100 % rpm (a part-power SFC curve, not the two end points), (c) start fuel quantity and the cool-down fuel and time, (d) whether the quoted flows include the oil, (e) the idle thrust and drag effect in flight, and (f) the in-flight restart time and altitude. These are added to Phase A steps A1 to A3 and B8 of `propulsion/rig/`.

**Ways to need less fuel.** Idle time is the lever: 60 s less idle in the pattern saves 0.4 kg; **shutting the engine down for the glide (about 120 s) and airstarting for landing saves about 0.75 kg**, but it needs the airstart envelope (JetCat lists air restart, with no limits given; 25 s after previous operation) and a go-around plan: risk H, rig test Q7.

## 3. Tank volume on the 2.5 m fuselage for 5.5 kg
Requirement: 5.5 kg liquid at 0.80 kg/L plus 3 % ullage = **7.4 L** (4.5 kg needs 6.0 L).
![FIG W4](figs/fig_w4_tank.png)
| Option | Volume L | Liquid kg | Cost | Verdict |
|---|---|---|---|---|
| Annulus x 0.3-1.3 m, 3 mm wall (as built, engine face 1.45 m) | 4.18 | 3.1 | none | does not hold even the 4.5 kg bill load |
| Shell bump +2 mm | 5.43 | 4.1 | +4 N | holds the 4.5 kg bill load only with the wall at 3 mm |
| Shell bump +4 mm | 6.71 | 5.0 | +8 N | 5.2 kg |
| **Shell bump +5.3 mm** | **7.1** | **5.5** | **+10.5 N, T/D -0.013** | **closes 5.5 kg** |
| Shell bump +6 mm | 8.01 | 6.0 | +12 N | closes 5.5 kg and a 60 s reserve |
| Bag wall 3 to 2 mm (thin bag, no CFRP lid) | +0.6 | +0.45 | 0.08 kg less lids | helps; amateur-buildable only with welded TPU |
| Diffuser half-angle 2.4 to 2.8 deg | about +1 to 3 | +0.8 to 2.3 | -1.2 % duct recovery (about -10 N) | only if RANS separation is checked at F.1 geometry |
| Wing tank (0.25 m2, 4 % t/c) | about 1.2 usable of 3.4 | +0.9 | wet-wing seals, spar cuts | rejected: leak risk, small |
| Longer fuselage | about 0.06 per 0.1 m | negligible | | the duct fills the body: length does not help |
Drag per mm of bump over 1 m of body is scaled from the fuel/thermal result (+6 N for +2.25 mm over 1.3 m); treat as an estimate. Recommended: **+5.3 mm bump, or 4 mm plus shutdown-glide (5.5 kg to 4.75 kg)**. The F.1 compaction (engine face at 1.45 m) is what removed the volume: in Rev E.3 the bag reached x = 1.6 m.

## 4. Uncertainty distributions for the performance Monte-Carlo
Module: `propulsion/weight/engine_uncertainty.py` (`draw(n, seed)` returns sampled deck parameters and engine callables; samples for M1.1, 4 km in `out/samples.csv`).

| Parameter | Distribution | Basis |
|---|---|---|
| Compressor flow exponent | U(1.15, 1.6) | deck ensemble; rig Q3 |
| Compressor efficiency | U(0.70, 0.78) | deck ensemble |
| Static SFC | U(0.131, 0.140) kg/N/h | datasheet 0.136; 0.127 not reachable by the deck |
| Probe EGT limit | 720 C (p 0.4), 750 C (p 0.6) | 2024 table 480-720 C; datasheet 480-750 C |
| EGT offset vs calibrated | N(0, 20) K, clipped +-45 | unmeasured, rig Q2 |
| Installation factor | N(0.935, 0.025), 0.86-0.98 | duct loss 2.0-4.6 % |
| Unit thrust vs rated | N(0.975, 0.015) | AIAA P140-RX test 136-139 N vs 142 N rated |
| Idle fuel flow | U(0.85, 1.10) x 550 mL/min | ASSUMED |
| Oil premix | U(3, 5) % | JetCat 2024 table |
| Engine mass | triangular 10.9 / 11.0 / 11.6 kg | datasheet vs 2024 table |
| CFD drag | N(1, 0.06) | ASSUMED |

n = 400 decks per condition (solver failures under 3 %, dropped):
| Condition | Thrust x bare, P10 / P50 / P90 | Installed thrust lbf (N) P50 | T/D P10 / P50 / P90 | P(T/D >= 1) | P(T/D >= 1.05) |
|---|---|---|---|---|---|
| M1.02 at 9,843 ft (3.0 km) | 0.80 / 0.89 / 0.96 | 174 (775) | 0.88 / 0.99 / 1.11 | 47 % | 30 % |
| M1.02 at 13,123 ft (4.0 km) | 0.84 / 0.91 / 0.97 | 164 (732) | 0.95 / 1.06 / 1.17 | 78 % | 57 % |
| M1.02 at 16,404 ft (5.0 km) | 0.87 / 0.93 / 0.98 | 154 (685) | 1.02 / 1.13 / 1.23 | 94 % | 81 % |
| M1.1 at 9,843 ft (3.0 km) | 0.78 / 0.88 / 0.97 | 177 (789) | 0.79 / 0.91 / 1.02 | 15 % | 6 % |
| M1.1 at 13,123 ft (4.0 km) | 0.80 / 0.89 / 0.96 | 168 (747) | 0.85 / 0.96 / 1.07 | 37 % | 17 % |
| M1.1 at 16,404 ft (5.0 km) | 0.84 / 0.91 / 0.97 | 158 (702) | 0.92 / 1.03 / 1.14 | 64 % | 41 % |
| M1.2 at 9,843 ft (3.0 km) | 0.74 / 0.86 / 0.98 | 179 (798) | 0.71 / 0.84 / 0.98 | 6 % | 2 % |
| M1.2 at 13,123 ft (4.0 km) | 0.77 / 0.87 / 0.98 | 171 (761) | 0.78 / 0.90 / 1.03 | 17 % | 7 % |
| M1.2 at 16,404 ft (5.0 km) | 0.79 / 0.89 / 0.97 | 162 (722) | 0.85 / 0.97 / 1.08 | 37 % | 19 % |

![FIG W3](figs/fig_w3_mc_td.png)
**Reading it.** The median thrust is 8 to 14 % below the bare deterministic value because the baseline sits at the optimistic end of the flow-exponent range (1.2 in a 1.15 to 1.6 prior) and the EGT limit and unit scatter only subtract. With the exponent at 1.3 or less (the rig result that the model assumes) P(T/D >= 1) at M1.1 and 13,100 ft is 67 %. The prior is wide and ASSUMED, so the **median T/D of 0.96 is a statement about what is unknown, not about what is likely**; Phase B measurements collapse it. It does mean the dash margin cannot be shown without either the rig or the reheat option (PR #82, T/D 1.41).

## 5. Sensitivity of T/D (one at a time)
![FIG W1](figs/fig_w1_tornado_td.png)
The compressor flow exponent dominates (-0.20), then CFD drag (-0.06 to +0.07), installation factor, the EGT limit and offset (together -0.05 each), and unit thrust. SFC matters because the deck ties it to the EGT offset: a lower SFC lowers the calibrated offset to 82 K and with it the thrust at the limit.

## 6. Numbers for the mass owner
| Item | kg | Note |
|---|---:|---|
| Engine group, bill | 12.95 | |
| Engine group, bottom-up | 12.34 | saving 0.61; H1 becomes -0.14 |
| Engine mass risk | +0.35 / +0.6 | if unit is 11.35 / 11.6 kg |
| Fuel load, minimum mission | 5.5 (liquid) | 5.3 fuel + 0.2 oil; bill has 4.5, so +1.0 kg MTOW |
| Fuel load with 60 s idle reserve | 5.96 | |
| If glide shutdown adopted | 4.75 | needs airstart |
| Tank bump for 5.5 kg | +5.3 mm shell | +10.5 N drag; fuel system bag +0.05 kg |

The net propulsion effect on MTOW is about **+0.4 kg**: -0.61 kg (hot section) + 1.0 kg (fuel 4.5 to 5.5). The mass owner should expect the airplane to end near 27.0 kg unless the idle-time or glide-shutdown levers are accepted.

## 7. Open items and sources
Vendor casing drawing; weigh-on-receipt; rig fuel measurements (Sec. 2); the Rev F.1 shell-bump drag by CFD; airstart envelope. Sources: JetCat Basic Technical Information 2023-01-02 and datasheet V1.2 (hepf.com mirrors), JetCat PRO Engines 2024 table (jetcat.de); Rev F.1 bill (`docs/revF/MASS_BUDGET.md`, tracker, branch `claude/project-thread-ayqwgu`); six-DOF fuel study (`analysis/sixdof/fuel_study.json`, PR #80); fuel/thermal handoff; PR #82 rig and reheat packages; AIAA P140-RX test (`propulsion/SOURCES.md` S4).
