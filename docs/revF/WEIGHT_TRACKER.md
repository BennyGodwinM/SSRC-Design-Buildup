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
