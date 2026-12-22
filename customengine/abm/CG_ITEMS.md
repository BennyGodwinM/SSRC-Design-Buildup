# ABM-1 R-lite component masses and centroids on G.2 · DRAFT · 2026-12-22
Exit plane x 1.85 m, module ends 2.57 m. Item masses from the build pack (`buildpack/10_MODULE_BUILD.md`) plus 0.23 kg of lines, fittings, harness, fasteners and seals that the table did not itemise. Station in m; US customary: multiply m by 3.281 for ft, kg by 2.205 for lb.
| Item | kg | x as designed (m) | x most-forward (m) | moved (m) | line/cable penalty (kg) | note |
|---|---|---|---|---|---|---|
| Flange adapter + V-band | 0.100 | 1.855 | 1.855 | 0.00 | 0.000 | fixed at the engine flange |
| Diffuser | 0.150 | 1.930 | 1.930 | 0.00 | 0.000 | fixed |
| Spray bars (6) | 0.140 | 1.974 | 1.974 | 0.00 | 0.000 | fixed at x_rel 124 mm |
| Fuel manifolds A+B | 0.100 | 1.970 | 1.970 | 0.00 | 0.000 | fixed at the bar plane |
| V-gutter ring + struts | 0.160 | 2.015 | 2.015 | 0.00 | 0.000 | fixed |
| Burner liner (0.5 mm IN625) | 0.710 | 2.200 | 2.200 | 0.00 | 0.000 | fixed |
| Nozzle petals, seals | 0.300 | 2.490 | 2.490 | 0.00 | 0.000 | fixed |
| Nozzle ring, release pin, servo | 0.120 | 2.420 | 2.420 | 0.00 | 0.000 | fixed (servo could sit 0.1 m forward on a rod: no gain) |
| Heat shield (0.2 mm Ti) | 0.220 | 2.205 | 2.205 | 0.00 | 0.000 | fixed |
| Insulation (4 mm fibre + 2 mm aerogel) | 0.250 | 2.205 | 2.205 | 0.00 | 0.000 | fixed |
| Brackets, slide mount (2 hardpoints 1.95 and 2.25 m) | 0.200 | 2.100 | 2.100 | 0.00 | 0.000 | fixed |
| Igniter plug in gutter wake | 0.020 | 2.020 | 2.020 | 0.00 | 0.000 | fixed |
| Igniter exciter (CDI) | 0.060 | 2.050 | 1.750 | 0.30 | 0.006 | 0.3 m forward; HV lead stays under 0.4 m |
| Reheat pump | 0.180 | 2.050 | 1.600 | 0.45 | 0.056 | 0.45 m forward into the engine bay beside the main pump; supply line + power cable |
| Reheat valves (2 in series) + purge valve | 0.120 | 2.000 | 1.950 | 0.05 | 0.004 | keep within 0.1 m of the manifold (dead volume, response) |
| Reheat controller board | 0.060 | 2.050 | 1.600 | 0.45 | 0.054 | 0.45 m forward; sensor cable 1.2 x length |
| Sensors (4 skin TCs, pt7 tap, position switch) | 0.040 | 2.200 | 2.200 | 0.00 | 0.000 | fixed |
| Lines, fittings, harness, fasteners, hot-gas seals (not itemised above) | 0.230 | 2.150 | 2.150 | 0.00 | 0.000 | fixed; grows 0.085 kg/m of fuel line and 0.12 kg/m of cable per metre an item is moved forward |
| Stock tail pipe + nozzle removed | -0.354 | 1.800 | 1.800 | 0.00 | 0.000 | assumed 0.054 m ahead of the exit plane (ASSUMED) |
| Relight system (starter-side igniter, valve) | 0.100 | 1.550 | 1.550 | 0.00 | 0.000 | engine bay (ASSUMED) |
| Engine controller delta (ECU replacement) | 0.050 | 1.200 | 1.200 | 0.00 | 0.000 | avionics bay (ASSUMED) |

**Module items only (3.16 kg):** centroid **x 2.153 m** as designed, **2.112 m** most-forward (41 mm forward), i.e. 6.80 kg·m of moment about x = 0.
**Net booking** (module items - stock tail pipe 0.354 kg + relight 0.10 + engine-controller delta 0.05): **2.956 kg at x 2.159 m** as designed (this is the R-lite 2.96 kg; the owner's point mass at 2.60 m put 0.44 m too far aft); most-forward: **3.076 kg at x 2.105 m**.
**Most-forward layout moves** the igniter exciter (0.06 kg, 0.30 m), reheat pump (0.18 kg, 0.45 m), controller board (0.06 kg, 0.45 m) and the valves (0.12 kg, 0.05 m). Moment saved: 0.132 kg·m. Penalty: 0.120 kg of fuel line (0.085 kg/m), pump power cable, 12-way sensor cable (0.06 kg/m) and HV lead (0.02 kg/m), placed near x 1.9 m, so it **adds** about 0.23 kg·m back. Net effect on the aircraft CG is within about ±0.03 kg·m (about 0.01 kg at a 2 m arm): **moving them forward is not worth the line mass unless the CG needs the moment relief at the avionics-bay end (the controller and exciter are cheap to move; the pump is not).**
Assumptions: stock tail pipe 0.054 m ahead of the exit plane (ASSUMED), relight at x 1.55 m and the engine controller delta at 1.20 m (both ASSUMED places), shield and insulation centroids by area-weighted length (2.205 m), nozzle petals at 2.49 m and ring/servo at 2.42 m. Masses are P50 targets, not weighed parts.
Files: `out/cg_items.csv`, `out/cg_items.json`, script `cg_items.py`.
