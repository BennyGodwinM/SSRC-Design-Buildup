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
