# SSRC-1 Rev F: Monte-Carlo MTOW and sensitivity

Method: `src/ssrc/reve_f_mc.py`. Row uncertainty from the status sigmas in `massprops/model.py` (n=40000), plus lever shortfall (a failed lever puts its saving back; p_fail L 5 %, M 25 %, H 50 %, ASSUMED). Growth allowance is held separately (0.77 kg over the flat contingency).

| MTOW | kg | lb |
|---|---:|---:|
| Nominal bill | 27.52 | 60.7 |
| P10 | 27.10 | 59.7 |
| P50 | 27.84 | 61.4 |
| P80 | 28.35 | 62.5 |
| P90 | 28.64 | 63.1 |

P(MTOW <= 25.0 kg / 55.1 lb) = **0.0 %**; P(MTOW <= 26.0 kg) = 0.1 %.

## Sensitivity of MTOW (+/-10 % of each bill group, total swing)

| Driver | base kg | swing kg |
|---|---:|---:|
| Engine and installation +/-10 % | 12.34 | 2.47 |
| Fuel load (U01) +/-10 % | 5.20 | 1.04 |
| Avionics/servos/power +/-10 % | 2.25 | 0.45 |
| Wing, canard, fins +/-10 % | 1.97 | 0.39 |
| Fuselage structure +/-10 % | 1.88 | 0.38 |
| Landing gear +/-10 % | 1.84 | 0.37 |
| Fuel system +/-10 % | 0.82 | 0.16 |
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

## Sensitivity of approach speed (base 113 kt)

| Driver | low kt | high kt |
|---|---:|---:|
| Wing area +/- 10 % | 107 | 119 |
| CLmax(trim) +/- 0.05 | 109 | 117 |
| Landing mass +/- 1 kg | 110 | 115 |

## MTOW against fuel load (six-DOF PR #80 says the full mission needs 5.4-5.9 kg; tank sized 4.5 kg)

| Fuel kg | bill MTOW kg (before growth) |
|---:|---:|
| 4.5 | 26.17 |
| 5.0 | 26.67 |
| 5.4 | 27.07 |
| 5.9 | 27.57 |

## Dash probability at M1.1, 4 km: dry vs reheat (propulsion thread wide-prior thrust uncertainty)

| Engine | median T/D | P(T/D >= 1) | MTOW cost |
|---|---:|---:|---:|
| Dry P1000 (deterministic model says 1.09) | 0.97 | 37 % | 0 |
| P1000 + reheat module (x1.30) | 1.26 | 98 % | +2.7 kg |

Sigma (log) back-solved from the propulsion numbers (median 0.97, P=37 %): 0.092; reheat sigma widened by 0.015 (ASSUMED). Until the thrust rig narrows the prior, reheat is the likelier way to make M1.1 but costs 2.7 kg against a rule already exceeded.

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
| N2 F.2: 0.4 m2 drag chute kept, 0.25 kg installation (six-DOF PR #80 land | M | -0.150 |
| N3 F.2: belly-pod cut-out CFRP rim caps and end frames +0.12 kg (structli | M | +0.120 |
| N4 F.2: 5.5 mm fuel shell bump +0.01 kg structure | M | +0.010 |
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
| N1 F.2: hot section and mount rows 1.80 -> 1.19 kg (propulsion PR #82): H | M | -0.610 |
| N5 F.2: gear PR #81 ER-200 retracts + 90 mm custom oleo struts + smaller  | M | +0.240 |
| X1 Delete recovery parachute (0.40 kg); Boom/FAA range requirement unreso | H | -0.250 |
