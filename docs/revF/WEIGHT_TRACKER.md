# SSRC-1 Rev F weight-reduction tracker

Rows are bill rows or levers. kg = saving against the E.6 bill (negative = adds mass). Status: ADOPTED (in bom.py via massprops/revf.py), PROPOSED, REJECTED. Owner = thread or role. Risk L/M/H: H needs a bench test, vendor statement or waiver.

| ID | Lever | kg | Risk | Owner | Status | Gate |
|---|---|---:|---|---|---|---|
| S1 | Tip-fin root patch from 34 % chord | 0.124 | L | structure | ADOPTED | FE proven |
| S2 | Tip-fin doubler double count | 0.12 | L | structure | ADOPTED | code check |
| S3 | Canard bottom-up vs 6 kg/m2 rule | 0.11 | M | structure/canard | ADOPTED | canard thread confirm |
| S5 | Tip-fin hardware, no rudder horns | 0.13 | M | structure | ADOPTED | |
| S7 | Mount ring 0.6 mm, longeron caps | 0.10 | M | structure | ADOPTED | 0.6 mm Ti ring needs machine shop (R4 +0.03) |
| S8 | Paint/fastener allowance 0.25 | 0.10 | M | structure | ADOPTED | weigh as built |
| S9 | Up-fin skin 1.2 mm | 0.06 | M | structure/aeroelastics | ADOPTED | GVT |
| AM | Amateur-build allowance (face cloth, aft tube, bladders) | -0.30 | M | structure | ADOPTED | structlight/DFM.md |
| V1 | Packs 2x Samsung 35E 3S (33 Wh) | 0.348 | M | avionics | ADOPTED | bench test BT-06 |
| V2 | Lighter GNSS pair | 0.101 | M | avionics | ADOPTED | |
| V3 | Y05 hardware double count | 0.06 | M | avionics | ADOPTED | |
| V4 | BECs and carrier | 0.036 | M | avionics | ADOPTED | |
| V5 | HV70 servos (canard, inboard elevons) | 0.478 | H | avionics | ADOPTED | bench test; fallback DA 26 +0.478 |
| E1 | Engine at data-sheet 11.00 kg | 0.35 | M | propulsion | ADOPTED | weigh on receipt |
| E2 | Share engine battery with avionics | 0.25 | M | avionics/propulsion | ADOPTED | |
| E3 | Oil premixed in fuel, no oil system | 0.10 | M | propulsion | ADOPTED | vendor confirm |
| G1 | COTS retractable gear 1.60 kg (was 1.69): 3x JP ER-150, COTS brake wheels | 0.09 | M | gear | ADOPTED | PR #81 range 1.21-2.08; ER-150 rating 20 kg vs 22.9 kg landing mass, vendor confirm |
| H1 | Hot section re-estimate | -0.75 | M | propulsion | ADOPTED | PR #82 says about 1.5 kg total, shroud 0.50 kg: may recover about 0.2 |
| X1 | Delete recovery parachute | 0.40 | H | gear/range safety | ADOPTED | no-chute touchdown 122 kt, 1,482 ft (PR #81) |
| C1 | Fuselage 2.5 m only (F.1; compact wing 0.20 m2 rejected: approach 149 kt) | about 0.4 | M | Rev F | ADOPTED | CFD/FEA rerun on new geometry |
| V6 | FPV unit + dorsal fairing (avionics PR #78 update) and larger 21700 packs | -0.21 | M | avionics | ADOPTED | DJI 40 C rating vs 52 C skin |
| P1 | Verify engine length (0.55 m modelled, 0.444 m vendor table) | open (about 0.1 m fuselage) | M | propulsion | PROPOSED | datasheet drawing has no length dimension |
| T1 | Delete down tip fins | 0.15 (-37 N drag) | H | SAS/stability | PROPOSED | SAS chain; sets tail-scrape angle |
| T2 | Delete engine-bay side hatches | 0.17 | M | structure | PROPOSED | engine access by splitting joints |
| T3 | Fuselage 0.28 m shorter via 444 mm engine | open | M | Rev F | PROPOSED | P1 |
| T4 | Reheat module: allows lower dry thrust margin or heavier mass | n/a | M | propulsion | OPTION | PR #82 numbers |

## Rev F.2 changes (see HANDOFF.md)
| ID | Change | kg | Owner | Status |
|---|---|---:|---|---|
| N1 | Hot section and mount rows 1.80 -> 1.19 kg | 0.61 | propulsion | ADOPTED in F.2 |
| N2 | 0.4 m2 drag chute kept (0.25 kg) | -0.25 | gear | ADOPTED (landing-roll evidence: 100 % within 1,500 ft vs 62 %) |
| N3 | Belly-pod cut-out rim caps | -0.12 | structure | ADOPTED |
| N4 | Fuel shell bump structure | -0.01 | structure | ADOPTED |
| N5 | Gear: ER-200 retracts + 90 mm oleo (1.84 kg, gear+chute 2.09) | -0.24 vs 1.60 | gear | ADOPTED; ER-150 1.75 kg opportunity, vendor confirm |
| F.2 canard | 0.045 -> 0.068 m2 | -0.14 (bom rule) | structure/SAS | ADOPTED; liftoff 125 kt |
| F.2 fuel | 4.5 -> 5.2 kg | -0.7 | mission/sim | ADOPTED; still short of sim need |

## Engine survey and avionics inputs (2026-12-22, branch claude/project-thread-j9q780)
| ID | Change | kg | Owner | Status |
|---|---|---:|---|---|
| S1 | Engine survey (engine_survey/ENGINE_SURVEY.md): no alternative engine closes 25 kg with P(dash) > 80 %; P1000 stays the dry choice | 0 | propulsion | CLOSED: no saving available |
| A1 | Avionics rows optimistic: dedicated 4S1P P42A engine pack (FPV +0.060, chute-door servo +0.030, BECs to 0.024, harness 0.356); shared 3S bus +0.08 only, high risk | +0.20 (book) | avionics PR #78 6ae69a9 | BOOKED until bench test RT-06 |
| A2 | Canard 0.068 m2: two HV70 servos, one per panel, replace single DA 26 (12.7 N m; DA 26 fails 6 and 10 deg cases) | -0.104 | coordinator decision | ADOPTED, HV70 bench gate |
| A3 | Further avionics savings low/medium risk (-0.194), incl. high risk (-0.324) | -0.194 | avionics | PROPOSED |
Net booked vs F.2 bill: +0.20 - 0.104 = +0.096 kg (about 27.62 kg nominal). Benny 2026-12-22: keep all requirements; flag over-weight, cut as parts are weighed.
| O1 | Canard back to 0.045 m2 if six-DOF liftoff MC (rotation from ~50 kt, 113-116 kt liftoff, PR #80) and low-speed CFD confirm; also removes the added dash drag | -0.14 (bom rule) | structure/SAS/sixdof | OPPORTUNITY for Rev F.3; F.2 unchanged until both threads report |
F.3 collect list: CFD drag totals, ER-150 confirmation, avionics A1-A3, structure deltas, O1, then re-run Monte-Carlo and sensitivity.
| S2 | Structure deltas (PR #76 c96bb24): canard bearings/housings +0.068 (2x SKF 6000 per panel), fin angle channel + wrap strap +0.023, slip-joint 5-ply doubler +0.006 | +0.097 | structure | BOOKED for F.3 |
Operating requirement (structure/propulsion): ground-run fan >= 25 m/s and 60 s starter cool-down are mandatory. Net booked vs F.2 bill now +0.096 + 0.097 = +0.193 kg (about 27.71 kg, 61.1 lb) before opportunity O1 (-0.14) and A3 (-0.194).

## Rev F.3 option rows (2026-12-22; baseline stays F.2 until six-DOF profile and low-speed canard CFD report)
| ID | Option | MTOW (P50) | Dash P(T/D>=1) | Owner | Status |
|---|---|---|---|---|---|
| OPT-A | P1000 at 8 km, dead-stick return (Rev G v2 PR #91; relight saving cut to 0.45 kg at 2 km; links +0.19 kg) | 25.68 kg, P(<=25) 11 % (Rev G v2) | 100 % dry at 8 km (survey_alt: 88/97/100 % at 6/7/8 km) | invention/sixdof | OPTION; needs six-DOF profile, range approval (26,000 ft, VLOS), airstart rig test |
| OPT-B | Twin PBS TJ40-G1 at 9 km + dash augmentation | 23.05 kg (Rev G v2) vs 24.29 kg survey (F.2 bill, no glide shutdown, no lever stack): difference 1.24 kg = shutdown, levers, tank resize | 62 % dry at 9 km Rev G (51 % survey); needs augmentation | invention/engine | OPTION; PBS is OEM/defence sale (quote), twin install, engine-out asymmetry, 850 N static |
Dead-stick landing requirement for the landing Monte-Carlo (six-DOF thread): no go-around, so the touchdown point must be hit from a no-thrust glide (approach L/D with gear down and chute not deployed, steeper than the 126 kt powered approach); dispersion from wind, winds aloft at 8-9 km and energy state at the 2 km relight point; gear extension, chute deploy and brakes must work from battery only; require P(touchdown within runway with 1,500 ft margin) >= 99 % including a 1.2 s gear-extension delay, and a fall-back policy if relight succeeds (power-on approach allowed). Boom 'own control and power' wording applies to ground; clarify nothing with Boom (Benny's rule).

## Six-DOF results booked for F.3 (PR #80 on F.2, relayed 2026-12-22 07:27Z)
5.2 kg tank about 0.3 kg short with reserve at 4 km (lands with 0.25 kg vs 0.54 kg reserve); dash at 5 km runs out. Dash P(T/D>=1) 15/34/61 % at 3/4/5 km (matches survey 16/35/61). Liftoff with early rotation: canard 0.068 m2 P10/P50/P90 98/119/147 kt, 267 ft P50; canard 0.045 m2 123/139/160 kt (so canard stays 0.068 in F.3: O1 withdrawn, about 20 kt). No tail strikes. Landing: sink P90 1.91 m/s (93 % under 2.13); chute roll P99 552 ft; no chute 64 % within 1,500 ft. Failure cases: 6 of 20 depart.
## OPT-C (customengine PR #92): single JetCat P550 + 2000 K dash reheat + 4 % rpm rating
Independent reproduction (engine_survey ALT=1, tags P550x1+RH_*): with their assumptions (x1.55 reheat, +10 % rating thrust, 20 s reheat) MTOW 21.7 kg (F.2 bill, no shutdown/levers; theirs 20.5) and dash 73/85/93 % at 8/9/10 km (theirs 76/85/89): reproduced. Reheat on 45 s: 22.7 kg; two dashes (reciprocal runs) 24.5 kg, dash 72/87/95 %. Without rating: 25/46/63 %. Reheat gain x1.3 instead of x1.55: 5/13/27 %. Slim-fuselage credit (-8 % drag): 94/98/99 %.

## OPT-C mission fuel check vs six-DOF reconciliation (07:37Z; estimate, not a six-DOF run)
Six-DOF basis: mission-model 3.3-3.5 kg omitted return idle burn (about 230 s at 7.3 g/s = 1.7 kg for the P1000) and full-thrust climb; first 8 km flights on F.2 with 4.1 kg: dash easy (M1.39), powered return 6 km short, dead-stick not demonstrated, max out-range 30-37 km. So the 4.1 kg tank of OPT-A / Rev G is optimistic until a close-in profile and return are flown.
OPT-C (P550, ~21-22 kg): idle ~half of P1000 per second (about 3.7 g/s, scaled by rated thrust) -> return idle about 0.85-0.95 kg; climb to 9 km on 550 N dry about 1.1-1.2 kg (customengine energy estimate, 62-68 s); other power phases about 1.7 kg (P1000 3.3 kg x 0.8 mass x 1.13 SFC ratio x partial); reheat 0.035 kg/s x 45 s = 1.6 kg (x2 dashes 3.2 kg); reserve + ground idle 0.9 kg. Total about 5.4-6.0 kg one dash, 7.0-7.6 kg two dashes; engine-group row 6.18 kg (one dash, 45 s) in survey stands. With the engine thread's bottom-up reheat module 3.4 kg (mine 1.25) the F.2-bill MTOW is about 25.1 kg (one dash, no levers), which agrees with their P50 24.1 only after the Rev G lever stack (about 1 kg): OPT-C margin is about 1 kg, not 4.5 kg. Fuel volume no longer limits (annulus ~6 L needed); stability floor 1.7 kg at crossing unchecked for P550 CG.

## Rev G baseline candidate = OPT-C (Benny 2026-12-22 07:37Z: dash target Mach 1.05)
Definition: single JetCat P550-GH, 2000 K dash reheat (module 3.4 kg bottom-up, customengine PR #92), 6 % rpm rating, M1.05 dash at 9 km (29,500 ft), one dash per flight, 30 s reheat budget, powered return, F.2 airframe until the Rev G vehicle resize reports. F.2 (P1000, 27.52 kg) stays the P1000 reference.
Survey reproduction (ALT=1, tags P550x1+RH_G*, F.2 bill + 3.4 kg module + 5.65 kg fuel, no levers, no body credit): MTOW 24.53 kg (about 23.5 kg after Rev G levers). P(T/D>=1) at M1.05 for 6/7/8/9/10 km: with 6 % rating (+15 % thrust) 70/83/96/98/100 %; 4 % rating 42/67/86/93/97 %; no rating 13/29/46/64/81 %; reheat gain x1.40 with 6 % rating 19/42/67/81/88 %. Slim-fuselage credit (-8 % drag) adds 5-20 points. At M1.1 with 6 % rating: 41/69/88/95/97 %.
Open before freezing a Rev G params file: vehicle resize (Rev G thread), reheat bench test, rating/ECU, P550 high-altitude envelope (no JetCat statement), CG and stability floor, six-DOF profile with powered return, range approval for 9 km.

## Rev G.1 collection (started 08:00Z; G.0 frozen 6e808b9, bill 24.94 kg)
| ID | Change | kg | Owner | Status |
|---|---|---:|---|---|
| GA1 | Avionics G.0 (avionics_f/G0_AVIONICS.md, PR #78): engine controller package +0.395 vs 0.30 booked in P08 (+0.095; check reheat pump not double counted with the module row; stock ECU removal -0.10 assumed), 15 km racetrack links replace 20 km booking -0.150, engine pack 4S1P P28A -0.096 | -0.151 net | avionics | BOOK in G.1 (replaces part of G5 +0.19 links) |
| GA2 | Further avionics low/medium risk | -0.194 | avionics | PROPOSED |
| GA3 | Further avionics high risk | -0.130 | avionics | PROPOSED (about -0.44 available, -0.57 with high risk) |
Waiting for: structure, gear, engine thread (module mass, reheat pump double count) and Rev G thread G.0 savings; CFD resize drag. Then G.1 params, rerun chain, MC (revg_mc.py, reve_f_mc).
| GG1 | Gear + chute G.0 (gear_f, PR #81): 1.95 kg nominal (P50 2.02) incl. 0.22 kg chute: mains ER-200, nose ER-150; stations nose 0.34 m, mains 1.67 m, H 0.33 m; chute roll 600-660 ft. G.0 bill carries gear 1.50 + chute 0.19 = 1.69 kg (chute already separate), so correction is +0.26 kg (not +0.45). All-ER-150 1.77 kg stays an opportunity (takeoff weight 1.25 x its 20 kg rating) | +0.26 | gear | BOOK in G.1 (replaces G3 gear 1.50 and G4 chute) |
| GX1 | External-item drag (CFD): blunt gear blisters up to +1,700 N at M1.1; G.0 chain drag (D 357 N at 9 km M1.05) has none of it. The dash hinges on fairing fineness (4-5:1 ramps) or internal stowage; CFD runs clean G.0 vs clean F.2 first. Any external item with drag above about 20 N costs about 5 points of dash | risk | CFD/gear/avionics | OPEN, dash-critical |
| GP1 | Packaging (avionics G0_package_dims, gear_fairings_G0, 08:05Z): fuel volume need 7.08 L for 5.5 kg (6.875 L + 3 % ullage) vs annulus 4.74 L at 3 mm wall (chain volume_check, no shell bump): short 2.3 L (33 %; avionics counts 5.5 L free). Closes with the +24 mm axisymmetric swell over x 0.15-1.10 m (+5.8 L, 10.5 L total) or a ~3.7 mm shell bump (about +7 N) if the avionics pod stays. Swell raises forward cross-section about 40 %: it can cancel the resize drag credit (-6.4 %), so CFD must compare swell vs ventral pod before G.1 chooses; skin +0.05 kg assumed by avionics, my estimate +0.13 kg (circumference +18 % over 38 % of length) | +0.05..+0.13 (swell) / +0.01 (bump) | CFD/avionics | OPEN, G.1 carries swell candidate |
| GP2 | Gear fairings 5:1 on mains +0.10 kg; nose folds into pod: gear+chute about 2.0 kg (G7 books 1.95) | +0.05..+0.10 | gear | OPEN |
