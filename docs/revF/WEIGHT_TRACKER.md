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
