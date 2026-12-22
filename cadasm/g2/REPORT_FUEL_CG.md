# G.2 fuel volume, centroid by station and full-tank CG (job c)
Model: cadasm/g2/oml.py `G2(L=2.57, tail_gap=0.72)` with the study2 'long' growth, tank x 0.08 to 1.354 m (face 1.434 m minus 0.08), deductions boards 0.43 L, cells, nose pocket, 0.93 usable. Script `python3 -m cadasm.g2.fuelcg` -> out/fuelcg.json. Density 0.80 kg/L ASSUMED (5.15 kg = 6.44 L). Added-swell skin 0.9 kg/m2 ASSUMED.

## 1. Fuel by station (usable 6.87 L = 5.50 kg)
| x (m) | L | kg | centroid (m) |
|---|---|---|---|
| 0.08-0.30 | 1.17 | 0.94 | 0.193 |
| 0.30-0.50 | 1.15 | 0.92 | 0.396 |
| 0.50-0.70 | 1.13 | 0.91 | 0.599 |
| 0.70-0.90 | 1.19 | 0.95 | 0.801 |
| 0.90-1.10 | 1.23 | 0.98 | 0.997 |
| 1.10-1.354 | 1.00 | 0.80 | 1.216 |
The annulus is nearly the same volume per 0.2 m everywhere (about 1.15 L) because the duct narrows ahead of the engine face as the skin grows. Centroid of the full 6.87 L tank = 0.691 m (bill booked 1.085 m).

## 2. rc6 full-tank CG 1.400 m: CONFIRMED
Bill CG 1.4922 m with fuel at 1.085 m; 5.15 kg at the real centroid moves it by 5.15 x (xc - 1.085)/23.998. With the load filling from the nose (rc6 convention, aft burned first, 0.45 kg residual in the nose) xc = 0.652 m -> 1.3992 m (rc6 1.3995). Filling proportionally across the tank (xc 0.691) gives 1.408 m; filling the aft end first (xc 0.731) 1.416 m. So the rc6 value is the conservative end; the physical range is 1.40-1.42 m. My burn curve reproduces rc6_cg_curve.csv within 0.004 m (landing 1.570 vs 1.573).

## 3. Levers to move the full-tank CG aft by 0.04-0.08 m (dCG = fuel 5.15 kg x dxc / 24.0 kg)
Needs fuel centroid 0.84 m (+0.04) to 1.02 m (+0.08). All numbers below keep 6.87 L usable (5.4 kg P90 tank policy), fuel treated as filling the whole tank.
| Config | Tank x start | Swell over x 0.9-1.35 | Centroid | Full CG | dCG | Landing CG (0.45 kg) | Travel | Skin mass | Max radius |
|---|---|---|---|---|---|---|---|---|---|
| rc6 | 0.08 | 0 | 0.69 (nose-filled 0.65) | 1.400 | 0 | 1.570 | 0.170 | 0 | 98.6 mm |
| N1 nose 0.22 m dry | 0.30 | +4.5 mm | 0.85 | 1.435 | +0.036 | 1.575 | 0.139 | +0.013 kg | 103 mm |
| N2 nose 0.42 m dry | 0.50 | +8.7 mm | 0.97 | 1.463 | +0.064 | 1.579 | 0.116 | +0.025 kg | 107 mm |
| N3 nose 0.62 m dry | 0.70 | +12.6 mm | 1.06 | 1.483 | +0.083 | 1.584 | 0.101 | +0.036 kg | 111 mm |
Swell alone with the nose wet (8 / 12 / 15 mm) adds 2.1 / 3.3 / 4.2 L of capacity (matches the owner's 2.1 and 3.2 L) but with the whole tank loaded proportionally it moves the centroid only to 0.79 / 0.83 / 0.85 m (+0.022 / +0.029 / +0.034 m): swell without a dry nose is a weak lever, the nose must be emptied or its volume traded. A dry nose without swell cannot hold the load (x0 0.30: 5.70 L, x0 0.50: 4.55 L).
- Dry nose volume freed: 1.2 L (x 0.08-0.30) to 3.5 L (x 0.08-0.70) for avionics, nose-gear pocket, or the reserve sump (reserve 0.45 kg must then sit behind x0: +0.005 to +0.012 m on the landing CG).
- Landing CG moves aft by +0.005 / +0.009 / +0.014 m (N1-N3) so the landing margin vs NP 1.544 goes from -0.026 to -0.031 / -0.035 / -0.040 m. Fuel moves cannot fix that; only travel falls.
- Frontal area: max radius moves from 98.6 mm at x 1.30 to 103-111 mm, i.e. +6 / +12 / +19 cm2 (max section 305 cm2 -> 311-324 cm2, +2 to +6%). Needs area-rule CFD (owner's screening +1-3 N at 8 mm).
- Equipment moves (dCG = m dx / 24.0): packs + ECU 0.70 kg from x 0.45 to 1.15 m: +0.020 m (to 1.30 m: +0.025); small avionics 0.14 kg to 1.15 m: +0.004 m. They shift landing CG by +0.025 too (do not help landing margin) and need 0.3-0.6 L of the annulus at x 1.15 (a thermal check).
- Batteries/avionics at the aft end alone cannot do +0.08 m (max +0.025 m for 0.84 kg): combine N2 (+0.064) with packs (+0.02) = 1.483 m; N3 alone gives 1.483 m.
## 4. Consequences
- N2: -1.1 L nose volume used by fuel is traded for +2.3 L aft; total skin +0.025 kg, bladder cells split in two (0.02 kg plumbing, ASSUMED), x 0.50 aft fuel feed. Packs stay in the nose (no thermal issue). Full CG 1.463; reaches the 1.48 m floor with the packs aft (+0.02).
- N3: floor reached with nothing else (1.483 m), +0.04 kg skin, +19 cm2 max section, 3.5 L of nose volume free (good for avionics and the nose gear); landing CG 1.584 m.
- Fuel loaded aft first (a bladder that fills aft end first, centroid 0.73 vs 0.65 for the same 5.15 kg) is worth +0.008 m free: plumb the aft cell as the fill port.
## 5. Not done / caveats
Fuel density, bladder fold and swell skin mass ASSUMED. Swell shape is a smooth cosine-ramp growth, not a lofted body; no CFD. Burn order assumed aft first, reserve forward.
