# 10 · Module build (ABM-1, G.2 layout) · DRAFT
## 1. Dimensions (mm; x_rel from the engine flange plane, fuselage station = 1850 + x_rel)
| Section | x_rel | Inner Ø | Notes |
|---|---|---|---|
| Flange / V-band to P550 tail | 0 | 104 (ASSUMED gas path; confirm on the engine) | tail pipe shortened to the flange per datasheet |
| Diffuser | 0-150 | 104 -> 127 | half-angle 4.4 deg, 0.5 mm IN625, 6 longitudinal rib strips optional |
| Gutter plane | 150 | 127 | V-gutter ring mean Ø70, 26 mm wide, 30 % blockage, 3 struts at 120 deg |
| Burner | 150-550 | 127 | 0.5 mm IN625, one TIG seam; spray bars 26 mm upstream of the gutter (x_rel 124) |
| Nozzle | 550-720 | 127 -> 90 | 8 petals, half-angle 6.2 deg; wet throat Ø90 +-2 %, dry (closed) throat Ø72.5 |
| Insulation stack | all | OD +11.2 on radius | 4 mm ceramic fibre, 2 mm aerogel (high-temperature grade), 0.2 mm Ti shield, 5 mm gap (2 mm more with CAD tolerance); nozzle section blanketed by default, bare is a rig-gated -0.04 kg option |
Fallback 2100 K liner (only if the 8 % rating or Cv 0.99 fails): 0.5 mm to x_rel 350, 0.6 to 400, 0.7 to 520, 0.8 mm to 550 (ring sections welded; +0.14 kg at a 1400 K hot limit, +0.04 kg at 1450 K).
## 2. Parts list
| # | Part | Qty | Material, gauge, process | Mass target kg |
|---|---|---|---|---|
| M1 | Flange adapter + V-band | 1 | IN625 or 321 SS, machined ring, 4 mm | 0.10 |
| M2 | Diffuser | 1 | IN625 0.4 mm sheet, rolled cone, 1 seam | 0.15 |
| M3 | Burner liner | 1 | IN625 0.5 mm, rolled cylinder, TIG seam, dye-penetrant checked | 0.71 (all liner, P50) |
| M4 | V-gutter ring + 3 struts | 1 | IN625 1.0 mm, bent and TIG-welded | 0.16 |
| M5 | Spray bars | 6 | 316 SS tube OD 3.2 x 0.4; 5 orifices each, laser-drilled | 0.14 |
| M6 | Fuel manifold A (core) + manifold B (gutter zone) | 1+1 | 316 SS tube and fittings; B only with staging | 0.10 |
| M7 | Nozzle petals + ring + pin release | 8 | IN625 0.5 mm petals, overlapped edges with fibre seal strip, throat stops | 0.42 |
| M8 | Igniter (spark plug in the gutter wake, CDI) | 2 (1 after Gate A) | RC-engine class | 0.08 |
| M9 | Heat shield | 1 | Ti-6Al-4V 0.2 mm, rolled | 0.22 |
| M10 | Insulation | 1 set | fibre 4 mm + aerogel 2 mm | 0.25 |
| M11 | Brackets and slide mount | 1 set | 2 mm Ti, 2 hardpoints | 0.20 |
| M12 | Reheat pump, 2 valves in series, purge valve | 1 | COTS | 0.30 |
| M13 | Controller + sensors (4 skin TCs, pt7 tap, position switch) | 1 | own board | 0.10 |
| Total (net after engine tail removal 0.354, relight 0.10, ECU delta 0.05) | | | | about 3.00 (2.96 unconditional lightest, 2.80 with rig-gated items) |
Orifices: bars at 60 deg intervals; orifice radii 10.4, 20.7, 31.1, 41.5, 51.8 mm from the axis. Staged version: orifices at r 31.1 and 41.5 mm (gutter zone) are 0.28 mm and fed by manifold B (about 57 % of the fuel); the other three are 0.20 mm and fed by manifold A. Unstaged: all 0.20 mm. Fuel reaches only r <= 57 mm (outer annulus unfuelled).
## 3. Assembly sequence
1. Cut and roll M2, M3; TIG seams with argon back-purge; dye-penetrant and weigh. 2. Laser-drill orifices in M5 (service), flow-test each bar at 5 bar with water: flow within +-5 % of the mean. 3. Bend and weld M4; fit-check inside M3 (gutter plane x_rel 150). 4. Tack the gutter struts to the liner with slotted tabs (allow thermal growth). 5. Install bars at x_rel 124 through the liner with compression fittings and ceramic ferrules; leak test 20 bar water. 6. Form and fit nozzle petals M7 on the ring; set throat stops to Ø90 +-1; cycle the release pin 50 times. 7. Mount igniter(s) in the wake, 2 mm gap. 8. Fit TC wells at x_rel 250, 350, 450, 520, 545 (2 azimuth); route through the shield. 9. Wrap M10 and shield M9; check radial build 11.2 mm (+2 mm tolerance). 10. Fit brackets and the V-band; weigh the assembled module and record against the table. 11. Pressure-test the assembled liner to 0.5 bar internal (burner pressure is 1.2 bar absolute) and leak-check seams.
## 4. Inspection (record on the build sheet)
Weight within 5 % of table; liner roundness within 1 mm; throat Ø90 +-2 % (go/no-go gauge); bar flow +-5 %; nozzle release 50 of 50; igniter spark visible at 10 bar ambient; no seam crack under dye penetrant.
## 5. Unproven or assumed
Flange gas-path Ø104 and V-band interface (unpublished); orifice laser drilling at 0.20 mm and 0.28 mm in 0.4 mm tube; gauge-step joints; Cv 0.99 petal seal; aerogel hot-face temperature (968 K) against its rating; bare nozzle option; 0.0 mm clearance on the flat before the CAD tolerance.
