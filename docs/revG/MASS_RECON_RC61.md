# rc6.1 mass reconciliation and recovery list (2026-12-22 23:10Z; bill G2E 24.137 kg incl. contingency, dry 18.987; CAD part set 170 parts, cadasm/g2/part_set/model.json, REPORT_G2_PART_SET.md on the PR #96 branch)
Basis: CAD solid 13.25 kg vs bill 15.02 kg for the same groups (-1.77 kg); 3.27 kg of bill rows have no geometry; CAD + undrawn 16.52 kg vs bill dry 18.29 kg (rc6, before G22). CAD solids exclude adhesive, bonding, core adhesive, potting, cut-outs, paint and fittings, so CAD is a LOWER bound for each part (typically +10 to +25% for bonded CFRP assemblies); a gap is NOT padding unless it exceeds that.
## Group table (kg; CAD - bill, + = bill under-books)
| Group | CAD | Bill | Delta | Class |
|---|---|---|---|---|
| Fuselage shells, hatches, frames | 1.804 | 1.196 | +0.608 | BILL UNDER (CAD heavier; 0.6 kg real: zone masses re-derived from the sizing thread, frames and bulkheads drawn with real thickness; the bill, 2.5 m scaling, is the weak figure) |
| Inlet lip ring, duct liner, stiffeners | 0.408 | 0.172 | +0.236 | BILL UNDER (liner as drawn heavier than T08/S21/T10 rows) |
| Landing gear | 1.450 | 1.161 | +0.289 | BILL UNDER (d3 is a drawn mechanism; gear thread 1.66-1.81 kg all-in vs the 1.82 kg bill figure incl. structure; overlap not double counted in this table) |
| Blanket, foil, tail pipe, firewall, nozzle | 1.826 | 3.403 | -1.577 | MOSTLY REAL UNDRAWN (module items without geometry: manifolds 0.10, pump 0.18, valves 0.12, CDI 0.06, controller 0.06, sensors 0.04, lines/fittings 0.23, brackets 0.20, heat shield 0.22, igniter 0.02, relight 0.10, ECU delta 0.05 = 1.38 kg; plus H01 0.106 and T91 0.081 possibly double counted) |
| Wing panels/elevons/ribs/spars | 0.223 | 0.509 | -0.286 | ALLOWANCE (cores, bonding, 2 pivoting panels per side with foam; CAD parts only) |
| Wing root frames | 0.041 | 0.197 | -0.156 | ALLOWANCE (frames not all drawn) |
| Canard | 0.065 | 0.238 | -0.173 | ALLOWANCE (shaft, bearings, hinge, bond) |
| Tip fins | 0.204 | 0.458 | -0.254 | ALLOWANCE + STALE (down fins 0.122 still in S37/S38, netted by G10 -0.15) |
| Avionics, servos, power (envelopes) | 1.290 | 1.511 | -0.221 | ALLOWANCE (cell holders, wiring, potting) |
| Fuel bladders and bulkheads | 0.486 | 0.586 | -0.100 | ALLOWANCE (seams, fittings) |
| Mount rings, tabs | 0.013 | 0.152 | -0.139 | DOUBTFUL (CAD mounts incomplete; T02+T03 0.152) |
| Engine, blow-in doors | 5.44 | 5.44 | 0 | |
Sum of the under-booked groups +1.13 kg, over-booked -2.90 kg, net -1.77 kg. The honest reading: about 1.4 kg of the module gap is real undrawn parts (not savings), and the CAD parts are lower bounds elsewhere, so the 2.5 kg gap does not hide 2.5 kg of padding. The bill is probably UNDER-booked in shells (+0.6), inlet (+0.24) and gear (+0.29): rc6.1 risk on the upside is about +1.1 kg until the part-set masses are rolled into the bill (not done, ASSUMED stays the bill basis).
Double counts already removed this round: fin patch (-0.224), gear units (ER-200 mains replaced by custom actuators), fuel centroid (CG, not mass). Contingency C01 (0.549 kg) is NOT in the Monte-Carlo (rc5.py drops C01), so cutting it changes the bill, not P(<=25); the growth policy (mean 1.69 kg policy, 1.10 audited; P08 0.44, fuel 0.26 (already zero in the audited basis), P01 0.11) is what drives P(<=25).
## Recovery candidates (UNVERIFIED, none booked). kg on the bill, effect on P(<=25)
| # | Item | kg | Verification needed | Risk |
|---|---|---|---|---|
| R1 | Fuel load calibrated to measured burn (5.15 P80 -> about 4.97 after 2-3 flights, spread +/-5%) | -0.18 | six-DOF burn calibrated on flight data; flights 1-3 | low, only after flight data |
| R2 | Delete elevon lead balance Y07L/R (0.088): servo direct drive on the hinge axis, foil shield | -0.088 | DLM flutter on G.2 (aeroelastics/dlm) with actuator stiffness, GVT plan | medium (flutter) |
| R3 | T91 tailpipe sleeve 0.081 for the old 0.5 m tailpipe (ABM-1 has own insulation 0.25 + shield 0.22) | -0.081 | ABM thread confirms no residual stock pipe | low |
| R4 | H01 hot-section increment 0.106 (pipe 0.3+0.2, blanket 0.09: P1000-era) double counts the module insulation/shield and the stock tail pipe credit | -0.106 | ABM/propulsion thread item list | low-medium |
| R5 | Y94 pod cut-out rim caps/end frames 0.12 (ventral pod gone in layout L; CAD has board bay in annulus) | -0.12 | CAD/structure confirm what frames remain | low |
| R6 | Battery sizing: 29.7 Wh needed vs 37.2 Wh available: 7.5 Wh surplus, keep 10% reserve: cut about 15% of Y06 (0.504) | -0.075 | avionics bench capacity and sag tests, BT-05 | medium (power) |
| R7 | Harness Y92 0.34 -> 0.29 (avionics 'credible after bench') | -0.05 | harness mock-up and weigh (BT-06) | low |
| R8 | Consolidate module heat shield 0.22 + insulation 0.25 + blanket (CAD 0.19, 12 mm planned 0.38): single hybrid layer | -0.15 | thermal run on the module, Gate A rig | medium (liner/skin temperature) |
| R9 | Gear d3 all-in 1.81 vs booked 1.895 (G20 planning) | -0.085 | coupon test, gear thread mass | medium (well strength) |
Sum -0.935 kg. Not counted: the growth policy: replacing ASSUMED rows by weighed parts cuts mean growth (P08 ASSUMED 15% = 0.44 kg; a bench-weighed module at 2% growth -0.38 kg of policy growth, no bill change) and is the largest lever on P(<=25) after the fuel row; needs the Gate A rig module weight.
## Headline if the candidates land (rc5.py, k 1.0, 6% rating; policy / audited)
| Case | P(<=25) | Joint ex-fuel | Per attempt incl. fuel (x0.80) |
|---|---|---|---|
| rc6.1 now | 43 / 70% | 33 / 54% | 27 / 43% |
| Half the list (-0.47 kg) | 60 / 85% | 47 / 66% | 38 / 53% |
| All nine (-0.94 kg) | 75 / 93% | 58 / 72% | 46 / 58% |
VERIFIED savings today: 0.00 kg (each needs the check listed). Mass drift risk the other way (+1.1 kg if the CAD shell, inlet and gear masses replace the bill rows) is not in these numbers.
