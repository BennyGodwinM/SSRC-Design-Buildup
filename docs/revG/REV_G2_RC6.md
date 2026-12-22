# Rev G.2 rc6 (frozen 2026-12-22 21:45Z; successor owner thread; builds on rc5 7965e52)
rc6 is a HAND-BOOKED delta on rc5: the chain / bill has NOT been rebuilt (SSRC_REV=G2D unchanged; rc5.py with DM0 = net mass shift). Rebuild params for rc6 is the first item for the next owner. Details per item: docs/revG/LEVER_TRACKER.md (rc6 sections), MASS_BASIS.md (tank policy), CG_TRAVEL.md (stability, gear d2).

## Changes vs rc5 (kg, + is heavier)
| Item | Delta | Source / status |
|---|---|---|
| Gear + chute 1.96 -> 1.68 (d2 wing-root stowage, custom skew-axis retract + KST X10 Pro, 2.13 m/s sink, includes structure net +0.05) | -0.28 (planning: half kept, -0.14) | gear_f/gear_d2_mass_G2.json; actuator 0.08 kg per side ASSUMED, well may grow; bench test needed |
| Up-fin patch: 24-ply +0.104 -> aft-only 16-ply patch (0.9% P(fail)) with 235 mm fin | -0.104 | BUILD_STRUCTURE.md 10.14 |
| Elevon servo heat shield | +0.01 | structure |
| Fuel load 4.75 -> 5.15 kg (P80 of six-DOF MC; tank volume sized for 5.4 kg P90) | +0.40 | MASS_BASIS.md tank policy |
| Net vs rc5 bill basis | +0.026 (full gear saving) / +0.166 (half) | |
Not booked: T7 sweep (-10.3 N at 235 mm, conditional), T8 (rejected), dorsal (dropped), d2 dash drag (frontal 13.9 vs 64 cm2: credit possible, CFD running), cover drag (unbooked), aft surface (not needed), reclosable nozzle (+0.10-0.15 kg), wheel-well root bulge structure (OPEN).

## Headline (rc5.py, k 1.0 jet-on drag basis, 6% rating, M1.05/8 km, policy / audited bases)
| Case | MTOW P50 kg | P(<=25) | Joint ex-fuel | Joint incl. fuel adequacy (0.80 at the P80 load) |
|---|---|---|---|---|
| rc5 (4.75 kg, for reference) | 24.88 / 24.29 | 55 / 80% | 42 / 62% | 21 / 32% at 4.75 kg |
| rc6, full gear saving | 24.91 / 24.32 | 54 / 79% | 42 / 61% | 34 / 49% |
| rc6 PLANNING (half the gear saving) | 25.05 / 24.46 | 48 / 75% | 37 / 58% | 30 / 46% |
Dash 100% at k 1.0; at the older chain k 1.24 dash falls to 76% (6% rating), see rc5 reproduction. Flame 0.85, wall 0.99, efficiency 0.92 priors unchanged (joint = P(mass) x dash x 0.85 x 0.99 x 0.92). Fuel adequacy assumed independent of dash.

## Stability and flight (open inputs carried)
- NP: core 1.544 m; gear_d2 1.548 m (neutral; closed). Use core NP, range 1.49-1.57 m fine mesh, alpha-dependent.
- CG (hand rebook, gear down = rc5; gear up +0.008 m): with B' (planned) 1.507 / 1.582 m full / landing; margins takeoff +0.04, dash about +0.01, landing -0.04 (range -0.09..-0.01). SAS flight-critical at landing. Without B': 1.477 / 1.555 m.
- Landing: 140 kt minimal-flare concept with chute at touchdown, light turbulence, wind <= 10 m/s, strip 2,900 ft; moderate turbulence 5/11 (lateral offset), landing gear 2.13 m/s sink.
- Fin: 235 mm straight (S, booked) or 235 mm swept 45 deg (W, conditional): Cn-beta CFD at the dash 0.42 swept vs 0.58 present; six-DOF yaw-damper recheck pending. Dorsal dropped.
- Burn: liner rated 20 s (w <= 0.85); petals marginal; two burns need the reclosable nozzle.
- Dash fuel: six-DOF MC burn P50/P90/P99 4.26 / 4.92 / 5.24 kg.

## Open items (owner list for rc7)
1. d2 dash drag CFD; 2. wheel-well root bulge solid sub-model (26.7 mm, MS risk); 3. elevon servo / fin patch / well overlaps in CAD; 4. custom skew-axis retract bench build and test (actuator 0.08 kg per side assumed); 5. unlatched knuckle failure mode; 6. six-DOF yaw damper with CFD Cn-beta, rotation with d2, landing at CG 1.55-1.58 m; 7. G.2 NP on the final CAD at the fine mesh; 8. rebuild params / bill (SSRC_REV) and the chain refit on jet-on cases, R-lite in engine.py; 9. nozzle petals thermocouples (Gate A); 10. inlet band +/-30-50 N and dry acceleration Mach sweep; 11. check the 0.12 / 0.136 sponson-fairing mass is not double counted.

## Addendum 21:50Z (after the freeze commit 0a551cf): d2 wheel-well bulge (BUILD_STRUCTURE.md 10.15, unconverged shell FE)
As drawn (13 mm bulge, steep side walls) it fails around the well at the lower spar caps, front-spar web and root rib; with 30 mm lateral blends and a local cap doubler (+0.02 kg per half, 0.057 kg in the model) it passes marginally. ADD +0.04 to +0.11 kg (pair) for the local doubler and doubled root rib to the rc6 bill (not in the table above; mid +0.075 kg is about -3 joint points, so the planning joint becomes about 27 / 43% incl. fuel). OPEN STRUCTURAL RISK: wheel-well root not demonstrated; needs the solid sub-model and a cap-doubler coupon. FALLBACK: variant c (belly stowage on the existing Ti saddle, structurally simple, NP 1.541 m, gear about +0.06 kg more, 22.9 cm2 frontal, ground-run fan and cool-down). CAD is reshaping the bulge as gear_d3 (wheel forward and inboard into the thicker section, 30 mm blends).

## REBUILD 22:20Z (SSRC_REV=G2E): machine-readable rc6, supersedes the hand deltas above where they differ
Files: params/revG2E_spec.json, params/ssrc1_revG2E.json (rebuild: copy repo, `cd src; SSRC_REV=G2E python3 -m ssrc.reve build`), levers G20/G21 in src/ssrc/massprops/revf.py, revG2/cg_curve.py, revG2/out/rc6_cg_curve.{json,csv}, revG2/out/rc6_headline.json (rc5.py, SSRC_REV=G2E KN=1.0 DM0=0), revG2/out/rc6_headline_reflown_dm055.json (reflown case, DM0=0.55).
CORRECTION: the rc5 bill carries BOTH the 24-ply patch (+0.104 in G10) and the 40-ply plug (+0.12 in G17) = +0.224 kg over an 8-ply patch; rc6 removes both (G21, -0.224 +0.01 heat shield), not -0.104 as in the hand table. Gear d2 at the planning mass (G20: -0.14 kg, half the -0.28 saving) plus the well doubler +0.075 kg; fuel_kg 5.15 (U01 5.15 kg incl. 3% unusable; bladder 0.506 kg; tank volume for 5.4 kg not yet in the bladder/frames mass); 235 mm straight fin, same area. d2 dash drag: NOT booked (placeholder 0 N; CFD running; frontal 13.9 vs 64 cm2 suggests a credit). T7 sweep, T8, dorsal: not in. Chain aero geometry still 2.57 m, drag basis = rc5 jet-on CFD (409 N booked at 8 km, k 1.00).
Bill: 23.998 kg incl. 0.549 contingency (rc5 23.845); ex contingency 23.449; dry (no fuel) 18.848 kg; CG (bill, fuel centroid at the booked 1.085 m) 1.4922 m.
Headline (rc5.py, k 1.0, M1.05, 8 km, 6% rating; policy / audited): MTOW P50 25.03 / 24.42 kg, P80 26.01 / 25.13, P(<=25) 49 / 76%; dash 100%; joint ex-fuel (x 0.85 flame x 0.99 wall x 0.92 efficiency) 38 / 59% (R-lite 8%: 40 / 61%). Chain k 1.24 (older drag basis) would give dash 76%, joint about 29 / 45%.
Per attempt including fuel (P(fuel adequate at the 5.15 kg load) 0.80 from the six-DOF burn MC, assumed independent): 30 / 47%. TREATMENT OF A FUEL-SHORT FLIGHT: it is an aborted attempt that can be reflown with a corrected load, not a failed programme. Reflown at the P99 load (5.7 kg, DM0 +0.55) the ex-fuel joint is 22 / 40% (fuel adequate 0.99). Probability of a successful dash within two attempts = 0.80 x j + 0.20 x 0.99 x j2 = 35 / 55% (policy / audited) against 30 / 47% on the first attempt alone. Note the mass factor in j is a weigh-in test, not an in-flight event: an airframe that weighs over 25 kg at the scale is not flown, it is lightened or rebuilt, so the real campaign risk from mass is delay and cost, not a lost attempt; fuel-short aborts cost one sortie and about +0.15 kg per reflown refinement.
### CG curve versus fuel burn, with the real tank shape (revG2/out/rc6_cg_curve.csv): MAJOR FINDING
The bill puts the fuel at the bladder centroid 1.085 m (G.2 booking convention, ASSUMED). With the actual G.2 annulus (cadasm/g2/oml_table_G2_long.csv, wall 2.0 mm, duct 0.6 mm, boards/cells/pocket deductions 1.09 L taken out of x 0.20-0.80 m, 0.93 usable) the fuel volume is concentrated forward (the duct is small ahead of the engine face): full-tank CG is 1.400 m (gear down), 1.408 m (gear up), against the bill's 1.492 m. Burn aft-first, reserve + unusable 0.45 kg in the nose cell at x 0.30 m:
| Burn | Fuel kg | Mass kg | CG gear down | CG gear up |
|---|---|---|---|---|
| 0 | 5.15 | 24.00 | 1.3995 | 1.4078 |
| 0.3 | 3.74 | 22.59 | 1.4141 (see csv) | 1.423 |
| 0.5 | 2.80 | 21.65 | 1.443 | 1.452 |
| 0.7 | 1.86 | 20.71 | 1.484 | 1.494 |
| 0.9 | 0.92 | 19.77 | 1.539 | 1.549 |
| 1.0 | 0.45 | 19.30 | 1.573 | 1.583 |
Travel 0.173 m (full to landing), which agrees with six-DOF's 0.15 m and NOT with the 0.075-0.08 m in CG_TRAVEL.md (which assumed a tank centroid of 1.05 m). Full CG 1.40 m is 0.08 m under the 1.48 m floor (canard saturation at rotation: six-DOF trim +14.8 deg at 1.45 m, about +22 deg needed at 1.40), though the static margin is large (+0.14 m vs NP 1.544; dash CG about 1.43, +0.11 m). Landing CG 1.573 m is as before. So the NEW open item is a forward CG at takeoff, not an aft one: ballast-free levers are batteries/avionics aft (+0.02 m for 0.7 kg to x 1.15), engine group and module aft (+0.025 m per 0.07 m, the B' move already in), a larger canard (0.09-0.11 m2: floor 1.46-1.44 m, +0.08-0.15 kg), burning the nose-cell fuel first is not possible (reserve), forward burn order (forward-first) leaves the CG unchanged at takeoff. Not enough alone; needs a trade by six-DOF (takeoff at 1.40-1.44 m with canard +15 deg and elevon assist).

## 22:40Z forward-CG options (hand sensitivities on the G2E CG curve; NOT rebooked; wait for the six-DOF takeoff result)
Baseline (G2E, gear down): full 1.400 m, landing 1.573 m (0.45 kg residual), NP 1.544 m (1.49-1.57), canard floor 1.48 m. Margins NP-CG: full +0.144, landing -0.029. Sensitivities: dCG = m dx / M (M 24.0 full, 19.3 landing); travel = burn x (x_residual - x_burnable_centroid)/M, so a shift of equipment moves BOTH ends and cannot fix the landing margin; only moving fuel changes travel.
| Option | Full CG | Landing CG | Margin full / landing | Mass | Drag | Remarks |
|---|---|---|---|---|---|---|
| Baseline | 1.400 | 1.573 | +0.144 / -0.029 | | | |
| A. Forward-first burn (aft section burned last) | 1.400 | about 1.594 (residual at x about 1.2) | +0.144 / -0.05 | +0 to +0.05 kg plumbing | 0 | CG passes 1.48 by about 20% burn instead of 55% (50% burn about 1.51); worsens landing; free for climb and dash |
| B. Aft swell +8 mm radial over x 0.9-1.35 (2.1 L; 1.7 kg of fuel moves from about x 0.55 to 1.12) | +0.041 -> 1.441 | 1.573 | +0.103 / -0.029 | +0.02 kg | frontal +4.8 cm2, area-rule CFD needed (screening +1-3 N) | only lever that cuts travel; 12 mm swell +0.06 m (3.2 L, +7 cm2) |
| C. Batteries/ECU pack 0.70 kg aft x 0.45 -> 1.15 (+small avionics 0.14 kg to 1.15: +0.004) | +0.020 | +0.025 -> 1.598 | | +0.04 kg | 0 | thermal check 0.25 m from the engine face |
| D. Engine + module (8.4 kg) +0.07 m aft (fuselage 2.71 m) | +0.025 | +0.030 -> 1.603 | | +0.065 kg | +5 N | tail strike margin, B' already took the first 0.07 |
| E. Canard 0.068 -> 0.090 m2 (floor 1.46 m); 0.112 (floor 1.44) | 1.400 | 1.573 | NP forward about 0.06 (0.115 m2: 0.14) -> landing margin -0.09 | +0.08 (+0.15) kg | +2 (+5) N | lowers the floor by 0.02 (0.04); the wrong way for landing |
| F. Wing aft 0.06 m | +0.005 | +0.005 | NP +0.026 (CFD mean; chain +0.056) -> landing -0.008 | about 0 | | nose-gear load window |
| G. Ballast 0.75 kg at x 2.4 | +0.030 | +0.039 | | +0.75 kg | 0 | rejected on mass |
Cheapest combination reaching the floor without ballast: B 12 mm swell (+0.06) + C (+0.02) = full 1.48 m, landing 1.598 m; with F: landing margin -0.054 + 0.021 = -0.033 m (vs -0.029 now), mass +0.06 kg, drag +2-4 N (swell, CFD), batteries aft thermal check. Alternative without equipment moves: B 12 mm + A (forward-first burn, free) gets takeoff to 1.46 m and above 1.48 m after 20% burn at the cost of landing -0.05; or accept lowering the floor with elevon assist (six-DOF). The landing margin is the binding constraint: landing CG 1.573 m is already 0.03 m aft of NP and every equipment or engine move makes it worse; fuel moves (B) and wing aft (F) are the only ones that do not.

## 22:50Z fuel swell plus equipment candidate (CAD fuel/CG report bce3a5a, REPORT_FUEL_CG.md; hand sensitivities; NOT rebooked)
CAD confirms full-tank CG 1.400 m (fuel centroid 0.69 m). Lever: nose dry to x 0.30 / 0.50 / 0.70 m + aft swell 4.5 / 8.7 / 12.6 mm: fuel centroid 0.85 / 0.97 / 1.06 m, full CG 1.435 / 1.463 / 1.483, travel 0.139 / 0.116 / 0.101 m, skin +0.013 / 0.025 / 0.036 kg, frontal +6 / +12 / +19 cm2, landing CG +0.005 to +0.014 m (reserve moves aft with the dry nose).
Why moving dry mass forward does not close the gap: an equipment move m dx shifts the full CG by m dx / 24.0 and the landing CG by m dx / 19.3, so the DIFFERENCE (travel) changes by only 0.0101 m per kg m of forward moment. The 0.7 kg pack from x 0.45 to 0.15 is 0.21 kg m: full -0.009 m, landing -0.011 m, travel -0.002 m. To cut travel 0.03 m by equipment alone needs about 3 kg m, e.g. 1.5 kg moved 2 m forward, and nothing movable is that far aft. So fuel and equipment do not pull the ends toward each other; equipment slides the whole window, fuel changes its width.
Window arithmetic: canard floor 1.48 m and landing CG <= NP 1.544 m allow a travel of 0.064 m; swell 12.6 mm gives 0.101 m, so landing margin at full CG 1.480 is about -0.037 m, and the swell alone cannot reach zero margin.
CANDIDATE K (for six-DOF and CFD): 12.6 mm aft swell with the nose dry to 0.70 m (fuel centroid 1.06 m; full 1.483 m, landing 1.587 m) + wing 0.06 m aft (CG +0.005 both ends, NP +0.026 per CFD) + battery/ECU pack 0.7 kg 0.45 -> 0.15 m (the nose volume freed by the dry nose; thermal benefit, harness +0.02): full 1.479 m (at the floor), landing 1.581 m, NP 1.570 m (range 1.516-1.596 with the wing aft): margin -0.011 m (-0.065..+0.015). Mass about +0.036 swell skin +0.02 harness + wing frame/nose-gear load check (not priced) = +0.06 kg or more; frontal +19 cm2 (area-rule CFD needed, screening +2-4 N); the 5 m/s crosswind and nose-gear window must be rechecked with the wing aft. Smaller candidates: swell 8.7 mm + forward-first burn gets 1.463 m full, above the floor after 20% burn, landing margin -0.05 m.
Open: the landing margin stays about zero to slightly negative whatever we do, so the pitch SAS remains flight-critical at landing.

## 23:00Z CG window proposal after the six-DOF takeoff result (rc6 interim; hand sensitivities, NOT rebooked)
Six-DOF (32 draws, canard +15 deg, nose leg +60 mm): liftoff at the full-tank CG 1.400 m is 121 / 126 / 130 kt (P50/P90/P99), roll 331 / 370 ft; +10 deg canard gives 148-159 kt so +15 deg is required; no hard floor at 1.48 m; about 2.5 kt per cm of forward CG (1.44 m: 116/120/122). So: DROP the 1.48 m floor, Candidate K and the aft swell (keeps the area curve clean). Equipment sliding: moment dm = M dCG: landing CG moves 1.24 x the full CG for the same equipment move (M 19.3 vs 24.0 kg).
| Window | Equipment (kg m forward) | Wing aft | Full CG | Landing CG | NP | Landing margin | Liftoff P50/P90/P99 | Notes |
|---|---|---|---|---|---|---|---|---|
| Baseline | 0 | 0 | 1.400 | 1.573 | 1.544 | -0.029 | 121 / 126 / 130 | rc6 G2E |
| W1 slide only | 0.56 | 0 | 1.377 | 1.544 | 1.544 | 0.000 | 127 / 132 / 136 | P99 near the 135-140 kt tyre acceptance |
| W2 slide + wing 0.06 m aft | 0.35 | +0.06 | 1.390 | 1.560 | 1.570 | +0.010 | 123 / 128 / 133 | wing aft: nose-gear load, frame, crosswind rechecks; NP range 1.516-1.596 |
| W3 margin +0.024 at NP 1.544 | 1.0 | 0 | 1.357 | 1.520 | 1.544 | +0.024 | 132 / 137 / 141 | exceeds the 140 kt tyre acceptance at P99 |
Liftoff = baseline + 2.5 kt per cm of full-CG forward shift (six-DOF slope), P99 on the nose-leg +60 mm case. Forward moment sources: the 0.7 kg battery/ECU pack 0.45 -> 0.15 m = 0.21 kg m; items booked at x 1.2 (harness Y92 0.34 kg, Y95 0.232 kg) are distributed or placeholders and cannot move as a block; boards, FPV and the nose pocket already sit at x 0.2-0.5, so W1 (0.56 kg m) needs the pack plus about 0.35 kg m from avionics/harness re-routing (about 0.5 kg moved 0.7 m), W2 (0.35 kg m) is the pack plus 0.14 kg m. Recommendation: propose W2 as the planned CG window (full 1.39 m, landing 1.56 m, wing 0.06 m aft) if the wing aft passes the nose-gear and structure checks, with W1 as the no-wing-move alternative; landing margin about zero either way (SAS flight-critical), liftoff P99 133-136 kt inside the 135-140 kt tyre window only marginally. Mass: pack harness +0.02 kg; wing aft not priced.
