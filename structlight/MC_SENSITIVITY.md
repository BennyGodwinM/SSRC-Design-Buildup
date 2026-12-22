# Margin-of-safety sensitivity and Monte-Carlo, structure (Rev F.1), 2026-12-22

Method: CalculiX static ultimate FE of the Rev F.1 wing (`wingstruct`, patch trim S1: patch from 34 % chord) rerun for each perturbation (12 s per run, `structlight/mc_sens.py`, `out/mc_sens.json`); a log-linear response surface fitted to those runs is sampled 20,000 times. Governing margin: tip-fin root patch, FIN+LC2 (+6 g M1.1 with fin loads). MS is measured against the knocked-down allowable (T700 knock-down 0.55 already inside), so MS < 0 here means the design allowable is exceeded, not that the wing breaks.

## Gauge sensitivity (FE, S1 design)
| Change | MS fin case | MS non-fin | Wing mass per half (kg) |
|---|---|---|---|
| Baseline (8 patch plies) | +0.11 | +1.36 | 0.2389 |
| Patch 7 plies | +0.08 | +1.34 | 0.2347 |
| Patch 9 plies | +0.14 | +1.39 | 0.2431 |
| Patch 10 plies | +0.17 | +1.40 | 0.2473 |
| Ply thickness +5 % | +0.17 | +1.46 | 0.2496 |
Each patch ply moves MS by about 0.03 and mass by 0.0042 kg per half (0.008 kg per aircraft). The unrefined baseline (patch from 10 % chord) is +0.12 at 0.2649 kg per half: the trim loses 0.01 MS and saves 0.026 kg per half.

## Load and allowable sensitivity (FE)
| Change | MS fin case | MS non-fin |
|---|---|---|
| Wing load +10 % | +0.11 | +1.15 |
| Fin load +20 % | -0.09 | +1.36 |
| Allowable -10 % | 0.00 | +1.13 |
Elasticity of FI: fin load 1.07, allowable -1.00, ply thickness -1.09, wing load -0.08 (the wing lift partly offsets the fin moment in the fin cases). The fin side load is the only load that matters for the governing margin.

## Monte-Carlo (N = 20,000; lognormal wing load sigma 8 %, fin load sigma 20 %, ply thickness sigma 3 %, allowable sigma 8 %)
| | S1 patch (34 % chord) | Old patch (10 % chord) |
|---|---|---|
| MS mean / P5 / P50 / P95 | +0.13 / -0.25 / +0.11 / +0.61 | +0.15 / -0.24 / +0.12 / +0.62 |
| P(MS < 0) | 33 % | 31 % |
| MS change per 1 sigma: fin load / allowable / ply t / wing load | -0.20 / -0.09 / +0.04 / +0.01 | same |
Reading: the margin is thin by design (+0.11) and the fin side load (CFD-derived, sigma 20 % ASSUMED) dominates 75 % of the spread. The trim costs 2 percentage points of P(MS<0) and saves 0.05 kg per aircraft; adding patch plies buys little (+0.03 MS per 0.008 kg). To move P(MS<0) below 10 % the fin load uncertainty must come down (refined fin CFD, sideslip tunnel or flight data) or the patch extended to 12+ plies (+0.03 kg); coupons (X1) will replace the 0.55 knock-down.

## Fuselage hot tubes (hand, `handchecks_F1.json`, shifted to the 2.5 m fuselage)
Ti Z5 0.3 mm: strength MS +94, buckling MS +10 (0.25 mm +5.4, 0.2 mm +2.1); Inconel Z6 0.3 mm buckling MS +242. Thermal membrane stress (FE, E geometry) is gauge independent (147 vs 149 MPa). Sensitivity: buckling MS falls about 2.1x per 0.05 mm of Ti gauge below 0.3 mm, so 0.3 mm leaves a factor 3-4 against an unknown dent or weld distortion knock-down; do not go thinner.
The fuselage FE (`fus_fea`) does not run on the 2.5 m geometry (CalculiX gen3dnor degenerate shell at the tail, node 1825); FE results quoted for the aft tube are from the 2.8 m geometry and the analytic checks on the 2.5 m zones agree in direction (buckling factor of the LC1 buckling case 14.6 on E.6; zone shift on F.1 not verified by FE).
