---
status: DRAFT REV B
date: 2026-12-22
---
# SSRC-1 engine ranking for the Rev G high-altitude dash (v2)

`SECTION 0  SUMMARY`

Basis: Rev G (PR #91): dash at 7-10 km, engine-off glide, 4.1 kg tank class, baseline MTOW distribution P50 25.78 kg with every lever (P(<= 25 kg) 8 %). I swapped only the engine group, tank and thrust. All numbers use the 400-draw engine prior of PR #82, Rev F.2 chain drag from PR #91, and the 1.12 mass spiral.

**Result.** The dash stops being the problem at altitude; mass is. Three routes get under 25 kg with a dash probability above 80 % at 9 km:

1. **COTS JetCat P550 + 2000 K dash-only reheat + 4 % rpm dash rating: 45.3 lb (20.53 kg), 100 % of mass draws under 25 kg, dash 76 / 85 / 89 % at 8 / 9 / 10 km.** 4.5 kg under the cap. The weak point is the rating: without it dash is 34 % at 9 km, with 2 % it is 59 %. Needs our own controller and EGT limit +55 K for the dash. $93k, 17 mo (P90 23).
2. **Twin PBS TJ40-G1 + 1400 K reheat: 24.41 kg nominal, 71 % under 25 kg, dash 87 / 92 / 95 %.** No rating needed, but PBS publishes M0.8 / 9,000 m, start only below 4,500 m and M0.35, and no price or private-sale terms. $67k, 11 mo (P90 15) plus engine price (unknown).
3. **Custom 0.85-scale core + 4 % rating: 23.62 kg, dash 95 % at 9 km** but $294k, 64 mo (P90 93): only if nothing COTS survives.

The lightened P1000 does not close: stock Rev G P1000 is 25.78 kg with 9 % under the cap; every gram I could justify for a lite P1000 is 0.2 kg (range 0-0.5) beyond the Rev G levers (the start motor stays, because in-flight relight needs it), giving 25.55 kg. The P1000 uprate is a margin item only (dash already 99 %).

**Corrections to round 1.** (a) My round-1 model used a Reynolds-index thrust loss only through the deck calibration; here I add it explicitly (it costs 7 % thrust at 8 km, 11-15 % at 9-10 km on the P1000 deck; sampled between none and full). (b) The PR #74 survey formula credits a slimmer fuselage with 8 % less drag for a smaller engine; I removed that credit, which is why single P550 and Nike numbers are lower than a first pass. With the credit (needs a fuselage redesign) the P550 route reaches 90 % at only 2 % rating.

![map](figs/figR1_map.png)

`SECTION 1  RESULTS`

## 1. Ranking table

`TBL 1.1  Rev G, mass in lb (kg), P80 in kg; dash probability at Mach 1.1, 7 / 8 / 9 / 10 km; joint = P(mass <= 25 kg) x P(dash 9 km)`

| Id | Concept | MTOW | P80 kg | P(<=25 kg) | P(dash) 7 / 8 / 9 / 10 km | M1.02 9 km | Joint | Cost, time (P50) |
|---|---|---|---|---|---|---|---|---|
| G0 | P1000 stock (Rev G baseline) | 56.8 (25.78) | 26.58 | 9 % | 97 / 98 / 99 / 99 | 100 | 9 % | none |
| G1 | P1000 lite (incremental -0.2 kg beyond Rev G levers) | 56.3 (25.55) | 26.33 | 17 % | 97 / 98 / 99 / 99 | 100 | 17 % | $22k, 4 mo |
| G2 | P1000 + 4 % uprate (margin item) | 56.8 (25.78) | 26.58 | 9 % | 100 / 100 / 100 / 100 | 100 | 9 % | $37k, 17 mo (P90 23) |
| G3 | AMT Nike single | 53.1 (24.07) | 24.80 | 88 % | 1 / 3 / 8 / 14 | 21 | 7 % | quote |
| G3r1550 | AMT Nike + 1550 K dash reheat | 57.5 (26.10) | 26.93 | 3 % | 82 / 87 / 91 / 94 | 96 | 2 % | $67k, 11 mo (P90 15) |
| G4 | 2 x PBS TJ40-G1 | 50.2 (22.76) | 23.46 | 100 % | 6 / 14 / 25 / 38 | 47 | 25 % | quote |
| G4b | 2 x PBS TJ40-G1 + 4 % rating | 50.2 (22.76) | 23.46 | 100 % | 55 / 64 / 76 / 85 | 91 | 76 % | own controller |
| G4d | 2 x PBS TJ40-G1 + 6 % rating | 50.2 (22.76) | 23.46 | 100 % | 79 / 87 / 91 / 94 | 98 | 91 % | own controller |
| G4r1300 | 2 x PBS TJ40-G1 + 1300 K reheat | 53.4 (24.23) | 24.98 | 80 % | 61 / 67 / 77 / 85 | 89 | 62 % | $67k, 11 mo (P90 15) |
| G4r1400 | 2 x PBS TJ40-G1 + 1400 K reheat | 53.8 (24.41) | 25.17 | 71 % | 84 / 87 / 92 / 95 | 97 | 65 % | $67k, 11 mo (P90 15) |
| G5 | 2 x JetCat P550 | 56.3 (25.54) | 26.33 | 19 % | 47 / 60 / 72 / 82 | 88 | 14 % | COTS |
| G6_2000_0 | JetCat P550 + 2000 K dash reheat | 45.3 (20.53) | 21.22 | 100 % | 18 / 23 / 34 / 45 | 51 | 34 % | $68k, 11 mo (P90 15) |
| G6_2000_2 | JetCat P550 + 2000 K dash reheat + 2 % rating | 45.3 (20.53) | 21.22 | 100 % | 44 / 51 / 59 / 69 | 76 | 59 % | $93k, 17 mo (P90 23) |
| G6_2000_4 | JetCat P550 + 2000 K dash reheat + 4 % rating | 45.3 (20.53) | 21.22 | 100 % | 73 / 76 / 85 / 89 | 91 | 85 % | $93k, 17 mo (P90 23) |
| G6x | JetCat P550 + 2000 K reheat + 2 % rating, slim-fuselage credit (-8 % drag) | 45.3 (20.53) | 21.22 | 100 % | 80 / 85 / 90 / 92 | 95 | 90 % | needs fuselage redesign |
| C80r | Custom 0.80-scale core + 4 % rating | 50.5 (22.91) | 23.63 | 100 % | 66 / 76 / 86 / 89 | 94 | 86 % | $294k, 64 mo (P90 93) |
| C85r | Custom 0.85-scale core + 4 % rating | 52.1 (23.62) | 24.36 | 96 % | 89 / 93 / 95 / 98 | 99 | 92 % | $294k, 64 mo (P90 93) |
| C62h | Custom 0.62-scale core + 1800 K reheat | 49.8 (22.59) | 23.34 | 100 % | 74 / 77 / 86 / 90 | 93 | 86 % | $294k, 64 mo (P90 93) |

Why the single P550 with reheat beats the twin TJ40: both give about 850 N of dry-equivalent thrust, but the P550 route needs one engine (installation 0.92 kg against 1.5 kg), one ECU and one fuel system, and a 2000 K reheat gives x1.55 against x1.3 at 1400 K. Same reheat on the twin pushes it over the cap (25.83 kg).

## 2. Twin TJ40 specifics (requested)

| Item | Finding | Source / status |
|---|---|---|
| Thrust, mass | 395-425 N, 3.40 kg (G1) / 3.80 kg (G2) bare, 147 mm diameter, 304 / 373 mm long, SFC 0.147 kg/N/h, TBO 50 h | PBS brochure 24-01 |
| Envelope | **Max 9,000 m and Mach 0.8**, ambient -50/+50 C; start to 4,500 m and Mach 0.35; ground or in-flight restart; start under 7 s | PBS brochure 24-01. Mach 1.1 at 9 km is outside the published envelope in Mach; 10 km is outside in altitude |
| Relight | In-flight restart is a published feature, but only below 4,500 m and Mach 0.35 (about 220 kt true): the glide must be slower and lower than for a JetCat (6,000 m, 150 m/s) | PBS; JetCat P1000 datasheet |
| Availability, price | PBS pages and brochure give no price, order terms or export statement; the survey classes it OEM/defence quote. Whether a private US buyer can buy two is **unknown**, and I did not contact PBS | Published information only |
| Installation | Two 147 mm engines side by side: bifurcated nose inlet, two tail pipes, twin nozzles or a shared reheat. Body-width drag from the survey formula is +0 to 1.5 % at this size (fuselage radius 0.162 m already clears the pair); I applied no credit and no penalty | engine_survey method |
| Engine-out | Lateral offset about 0.08 m: at 9 km a failed engine leaves a yaw moment of about 0.08 m x 230 N = 18 N m, and the surviving engine cannot dash (T/D about 0.5). Needs yaw authority from the tip fins or elevons (SAS thread PR #38; not re-run) and a dash abort rule | Estimate, ASSUMED geometry |
| Mass | G1 pair 6.8 kg + 1.0 kg ECUs/pumps; the G2 with starter-generator is 0.8 kg heavier | PBS; ASSUMED accessories |

## 3. High-altitude operability (the engine, then the combustor)

`TBL 3.1  P1000 deck, median draw, full power; vendor-rated condition M0.9 at 10,000 m for reference`

| Condition | p3, kPa | T4 / Tt2 | rpm fraction | Corrected speed | Reynolds index | EGT-limited | Combustor loading vs sea-level static | vs vendor-rated M0.9, 10 km |
|---|---|---|---|---|---|---|---|---|
| M0.9, 10000 m | 189 | 4.88 | 1.000 | 1.054 | 0.47 | 30 % | 1.93 | 1.00 |
| M1.1, 4000 m | 436 | 3.76 | 1.000 | 0.941 | 1.06 | 19 % | 0.82 | 0.42 |
| M1.1, 7000 m | 313 | 4.21 | 1.000 | 0.978 | 0.77 | 36 % | 1.15 | 0.59 |
| M1.1, 8000 m | 279 | 4.36 | 1.000 | 0.991 | 0.69 | 51 % | 1.29 | 0.67 |
| M1.1, 9000 m | 246 | 4.50 | 0.997 | 1.002 | 0.61 | 58 % | 1.46 | 0.76 |
| M1.1, 10000 m | 218 | 4.62 | 0.997 | 1.017 | 0.54 | 56 % | 1.65 | 0.85 |
| M1.02, 9000 m | 232 | 4.62 | 0.997 | 1.016 | 0.58 | 55 % | 1.57 | 0.82 |

Reading: sea-level static has p3 399 kPa and T4/Tt2 4.51. At M1.1 and 9 km the engine runs at T4/Tt2 4.50 (the same working line as sea-level static), compressor discharge pressure 246 kPa (30 % above the vendor-rated M0.9, 10 km point at 189 kPa), and a combustor loading parameter 24 % below that vendor-rated point (Lefebvre form m / (p3^1.75 exp(T3/300)); lower is more stable). So combustor stability at M1.1, 8-10 km is inside what the vendor already rates, because ram pressure at M1.1 exceeds that at M0.9. The corrected speed reaches 1.00-1.02 (surge margin is not in the deck: the T4/Tt2 match above is the argument, not a measurement). The Reynolds index falls to 0.54-0.69, which is lower than sea level by 30-45 %: efficiencies drop, and the engine becomes EGT-limited in more than half the draws. The reheat flameholder sits at about 0.85 bar static (pt5 is 3.3 times ambient at M1.1 at any altitude) and 1,130 K, so flame holding is not pressure-starved; its combustion efficiency at altitude is not validated.

**Relight.** Engine-off glide needs a restart. JetCat P1000: start to 6,000 m and 150 m/s (datasheet V1.2); P550: no limit stated; TJ40: 4,500 m and 0.35 Mach. The glide must descend through those limits and slow to about 290 kt true (JetCat) or about 220 kt true at 4,500 m (TJ40, Mach 0.35) before the relight. Fuel and oil: Jet A at -44 C ambient at 9 km: ram heating holds the skin near +4 C at M1.1, but the glide at M0.5-0.8 cools it; the tank is a large thermal mass for a 30-minute flight (not modelled).

## 4. Independent lapse check

`TBL 4.1  Thrust at Mach 1.1 relative to 4 km, three methods; drag from the Rev F.2 chain`

| Altitude | PR #82 deck | Deck + Reynolds index | Generic cycle (src/ssrc/engine.py) | Density^0.7 | Drag chain | Reynolds index |
|---|---|---|---|---|---|---|
| 4 km | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.06 |
| 6 km | 0.874 | 0.874 | 0.849 | 0.859 | 0.766 | 0.86 |
| 7 km | 0.816 | 0.816 | 0.779 | 0.794 | 0.668 | 0.77 |
| 8 km | 0.756 | 0.704 | 0.713 | 0.733 | 0.579 | 0.69 |
| 9 km | 0.691 | 0.615 | 0.649 | 0.674 | 0.501 | 0.61 |
| 10 km | 0.623 | 0.528 | 0.590 | 0.619 | 0.432 | 0.54 |

The generic cycle, which shares no calibration with the deck, sits between the deck without and with the Reynolds correction (within 3-6 % of the deck at 8-10 km); density^0.7 agrees with the deck to 2-3 %. Drag follows the static pressure ratio to 0.2 %. So the margin that makes altitude work (drag falls 50 % from 4 to 9 km, thrust 31-38 %) is robust to the lapse model; the Reynolds correction moves the best route's dash probability by +11 / -30 points between none and full (Table 5.1).

![lapse](figs/figR2_lapse.png)

## 5. Sensitivity, cost and schedule for the best route

`TBL 5.1  P550 + 2000 K reheat + 4 % rating: change in MTOW (lb) and dash probability at 9 km (points)`

| Factor (low / high) | MTOW, lb | P(dash 9 km), points |
|---|---|---|
| Reheat thrust gain x0.7 / x1.2 | +0.00 / +0.00 | -48 / +12 |
| Drag x1.10 / x0.90 | +0.00 / +0.00 | -38 / +14 |
| Installed thrust x0.93 / x1.07 | +0.00 / +0.00 | -30 / +12 |
| Reynolds-index loss: none / full extrapolation | +0.00 / +0.00 | +11 / -30 |
| Engine-group mass x1.15 / x0.90 | +2.68 / -1.79 | +0 / +0 |
| Cruise fuel 3.14 -> 3.8 / 2.8 kg | +2.09 / -1.08 | +0 / +0 |
| Rating thrust slope k 2.0 / 4.5 | +0.00 / +0.00 | -19 / +9 |
| Rating gain realised 50 % / 100 % | +0.00 / +0.00 | -26 / +0 |
| Mass spiral 1.25 / 1.05 | -1.34 / +0.72 | +0 / +0 |
| Dash duration 40 s / 12 s | +1.18 / -0.47 | +0 / +0 |
| Drag sigma 0.10 / 0.03 | +0.00 / +0.00 | -6 / +4 |

![tornado](figs/figR3_tornado.png)

![p550](figs/figR4_p550.png)

`TBL 5.2  Programme cost and time, team of 3 x 20 h/week x 75 % productive, 5,000 draws`

| Programme | Person-hours P50 | Cost P50 (P10-P90) | Months P50 (P10-P90) |
|---|---|---|---|
| P550 + dash reheat (no rating) | 1,834 | $68k ($50-92k) | 11 (8-15) |
| P550 + dash reheat + 2-4 % rating | 3,010 | $93k ($69-124k) | 17 (12-23) |
| Nike or 2xTJ40 + 1400 K reheat | 1,815 | $67k ($49-92k) | 11 (8-15) |
| P1000 stock + lite | 596 | $22k ($16-30k) | 4 (3-6) |
| Custom 0.85 core + rating | 12,036 | $294k ($201-423k) | 64 (44-93) |

Task sizes are ASSUMED triangular ranges; engine and hardware prices are placeholders because no vendor was asked. The P550 route includes a high-altitude test preparation task (250-900 h) for a ram-air rig at 0.62 bar, 277 K inlet.

## 6. Recommendation and open items

**Recommend route 1 for the engine decision** (P550 + dash reheat + rating) with route 2 as the hedge if the rating controller proves unwelcome and TJ40 can be bought; both are far cheaper than a custom core and both land 0.6-4.5 kg under the cap. The single biggest uncertainty is the reheat thrust gain (x0.7 costs 41 points of dash) followed by the drag at 9 km (+10 % costs 34 points), so the first tests are a P550 plus reheat on the plenum rig and a drag check of the aft body with the new nozzle ratio.

Does not close or is unverified: (1) the reheat gain is -8 % (J85) to -25 % (TJ-90) against the model, and at altitude the combustion efficiency of a 0.85 bar, 1,130 K flameholder is unvalidated; (2) the 4 % rating needs +55 K EGT and 4 % rpm on a COTS engine whose ECU is locked; (3) P550 high-altitude envelope is not stated by JetCat (P1000: M0.9, 10,000 m); (4) six-DOF takeoff and climb were not re-run: an energy-height estimate gives P550 at 21 kg a 62-68 s climb to 8-9 km burning 1.1-1.2 kg (P1000 at 25.5 kg: 23-25 s, 0.9-1.0 kg), included in the fuel model only through the SFC ratio; (5) twin TJ40 purchase is unverified and engine-out yaw authority has not been checked; (6) fuel volume is no longer limiting with the smaller engine (annulus about 50 L per metre against 6 L needed); (7) a slimmer fuselage around a P550 is an unmodelled upside (-8 % drag gives 90 % dash at only 2 % rating).

## 7. Sources
PBS brochure 24-01 (TJ40 envelope); JetCat P1000 datasheet V1.2 and P550 datasheet V1.1 (via docs/research); PR #82 deck and reheat model; PR #91 drag, mass baseline and fuel model; Garrett, Wikipedia J85 and Water injection (round 1); this folder's out/revg_study.json.
