# SSRC-1 Rev F: Monte-Carlo MTOW and sensitivity

Method: `src/ssrc/reve_f_mc.py`. Row uncertainty from the status sigmas in `massprops/model.py` (n=40000), plus lever shortfall (a failed lever puts its saving back; p_fail L 5 %, M 25 %, H 50 %, ASSUMED). Growth allowance is held separately (0.72 kg over the flat contingency).

| MTOW | kg | lb |
|---|---:|---:|
| Nominal bill | 26.60 | 58.6 |
| P10 | 26.14 | 57.6 |
| P50 | 26.82 | 59.1 |
| P80 | 27.29 | 60.2 |
| P90 | 27.53 | 60.7 |

P(MTOW <= 25.0 kg / 55.1 lb) = **0.0 %**; P(MTOW <= 26.0 kg) = 6.1 %.

## Sensitivity of MTOW (+/-10 % of each bill group, total swing)

| Driver | base kg | swing kg |
|---|---:|---:|
| Engine and installation +/-10 % | 12.95 | 2.59 |
| Fuel load (U01) +/-10 % | 4.50 | 0.90 |
| Avionics/servos/power +/-10 % | 1.89 | 0.38 |
| Fuselage structure +/-10 % | 1.87 | 0.37 |
| Wing, canard, fins +/-10 % | 1.83 | 0.37 |
| Landing gear +/-10 % | 1.60 | 0.32 |
| Fuel system +/-10 % | 0.75 | 0.15 |
| Joints + amateur allowance +/-10 % | 0.57 | 0.11 |

## Sensitivity of T/D at M1.1, 4 km (base 1.14)

| Driver | low | high |
|---|---:|---:|
| Drag +/- 12 % (CFD sigma) | 1.02 | 1.30 |
| Net thrust -/+ 6 % (model sigma) | 1.07 | 1.21 |
| EGT cap 695 C (-14 N per 10 K, -85 N) | 1.03 | 1.14 |
| Engine install loss 0.935 -> 0.90 | 1.10 | 1.14 |
| Avionics pod + dorsal FPV fairing drag 25 N (vs 0) | 1.11 | 1.14 |
| Mass +/- 1 kg (induced drag only, ~1 % per kg) | 1.13 | 1.15 |

## Sensitivity of approach speed (base 126 kt)

| Driver | low kt | high kt |
|---|---:|---:|
| Wing area +/- 10 % | 121 | 133 |
| CLmax(trim) +/- 0.05 | 121 | 132 |
| Landing mass +/- 1 kg | 124 | 129 |

## MTOW against fuel load (six-DOF PR #80 says the full mission needs 5.4-5.9 kg; tank sized 4.5 kg)

| Fuel kg | bill MTOW kg (before growth) |
|---:|---:|
| 4.5 | 25.95 |
| 5.0 | 26.45 |
| 5.4 | 26.85 |
| 5.9 | 27.35 |

## Lever realisation (sequential saving, kg)

| Lever | risk | kg |
|---|---|---:|
| S1 Tip-fin root patch starts at 34 % chord (FE-proven, structlight W1) | L | -0.124 |
| S2 Tip-fin wing doubler counted twice (fin mass vs wing S24) | L | -0.120 |
| S3 Canard bottom-up vs 6 kg/m2 rule (S25 0.27 -> 0.16) | M | -0.110 |
| S5 Tip-fin hardware 0.060 -> 0.035 kg, rudder horns deleted | M | -0.130 |
| S7 Mount-ring wall 0.6 mm, longeron caps 6x1.8 | M | -0.100 |
| S8 Paint/fastener allowance 0.35 -> 0.25 | M | -0.100 |
| S9 Up-fin skin 1.5 -> 1.2 mm (GVT needed) | M | -0.060 |
| V1 Packs to larger 21700 cells for FPV load (avionics PR #78 update: net  | M | -0.198 |
| V2 Lighter GNSS pair | M | -0.101 |
| V3 Y05 hardware double-count with S30/S25 | M | -0.060 |
| V4 BECs and carrier | M | -0.036 |
| V5 Servos to HV70 class, one per canard panel and inboard elevons (-0.478 | H | -0.478 |
| E1 Engine at data-sheet 11.00 kg (bom 11.35) | M | -0.350 |
| E2 Share engine battery with avionics (P02 -> +0.20 kg on pack) | M | -0.250 |
| E3 Oil premixed in fuel: delete P03 (vendor to confirm) | M | -0.100 |
| G1 COTS-first retractable gear planning value 1.60 kg (PR #81: 3x JP Hobb | M | -0.090 |
| AM Amateur-workshop allowance: bought TPU bladders, outsourced welded aft | M | +0.300 |
| H1 Hot section re-estimate: gas pipe + Ti/IN625 skin + 4 mm blanket (prop | M | +0.750 |
| X1 Delete recovery parachute (0.40 kg); Boom/FAA range requirement unreso | H | -0.400 |
