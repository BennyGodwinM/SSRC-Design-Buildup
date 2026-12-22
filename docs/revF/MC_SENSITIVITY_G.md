# SSRC-1 Rev F: Monte-Carlo MTOW and sensitivity

Method: `src/ssrc/reve_f_mc.py`. Row uncertainty from the status sigmas in `massprops/model.py` (n=40000), plus lever shortfall (a failed lever puts its saving back; p_fail L 5 %, M 25 %, H 50 %, ASSUMED). Growth allowance is held separately (1.20 kg over the flat contingency).

| MTOW | kg | lb |
|---|---:|---:|
| Nominal bill | 24.94 | 55.0 |
| P10 | 24.36 | 53.7 |
| P50 | 25.77 | 56.8 |
| P80 | 27.28 | 60.1 |
| P90 | 28.10 | 61.9 |

P(MTOW <= 25.0 kg / 55.1 lb) = **25.9 %**; P(MTOW <= 26.0 kg) = 56.6 %.

## Sensitivity of MTOW (+/-10 % of each bill group, total swing)

| Driver | base kg | swing kg |
|---|---:|---:|
| Engine and installation +/-10 % | 9.85 | 1.97 |
| Fuel load (U01) +/-10 % | 5.50 | 1.10 |
| Avionics/servos/power +/-10 % | 2.58 | 0.52 |
| Fuselage structure +/-10 % | 1.87 | 0.37 |
| Wing, canard, fins +/-10 % | 1.66 | 0.33 |
| Landing gear +/-10 % | 1.50 | 0.30 |
| Fuel system +/-10 % | 0.85 | 0.17 |
| Joints + amateur allowance +/-10 % | 0.57 | 0.11 |

## Sensitivity of T/D at M1.1, 4 km (base 1.04)

| Driver | low | high |
|---|---:|---:|
| Drag +/- 12 % (CFD sigma) | 0.93 | 1.18 |
| Net thrust -/+ 6 % (model sigma) | 0.98 | 1.10 |
| EGT cap 695 C (-14 N per 10 K, -85 N) | 0.93 | 1.04 |
| Engine install loss 0.935 -> 0.90 | 1.00 | 1.04 |
| Avionics pod + dorsal FPV fairing drag 25 N (vs 0) | 1.01 | 1.04 |
| Mass +/- 1 kg (induced drag only, ~1 % per kg) | 1.03 | 1.05 |

## Sensitivity of approach speed (base 106 kt)

| Driver | low kt | high kt |
|---|---:|---:|
| Wing area +/- 10 % | 101 | 111 |
| CLmax(trim) +/- 0.05 | 103 | 109 |
| Landing mass +/- 1 kg | 103 | 108 |

## MTOW against fuel load (six-DOF PR #80 says the full mission needs 5.4-5.9 kg; tank sized 4.5 kg)

| Fuel kg | bill MTOW kg (before growth) |
|---:|---:|
| 4.5 | 23.37 |
| 5.0 | 23.87 |
| 5.4 | 24.27 |
| 5.9 | 24.77 |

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
| G2 Rev G: single JetCat P550-GH group 5.40 kg incl. ECU/pump/starter (tab | M | -2.490 |
| G3 Rev G: ER-150 retracts (landing mass about 18 kg): gear 1.60 -> 1.50 k | M | -0.115 |
| G4 Rev G: 0.31 m2 drag chute (stop energy scales with mass) | M | -0.056 |
| G5 Rev G: booked deltas from tracker: avionics A1 +0.20 (dedicated engine | M | +0.383 |
| X1 Delete recovery parachute (0.40 kg); Boom/FAA range requirement unreso | H | -0.194 |
