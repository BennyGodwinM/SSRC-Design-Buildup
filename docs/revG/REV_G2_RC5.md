# Rev G.2 rc5 (16:30Z) — SSRC_REV=G2D, params/ssrc1_revG2D.json, revG2/rc5.py -> revG2/out/rc5_*.json
rc4 + G18 (module net 2.96 kg at x 2.16 m) + G19 (planned layout B': engine, module, firewall, chute 0.07 m aft, fuselage mass +0.065 kg, nose sump +0.02, gear plus chute 1.96 kg, tank annulus extended aft, centroid 1.085 m) + tank 4.75 kg. Aero geometry stays 2.57 m in the chain (B' drag neutral ASSUMED). The drag basis is the CAD jet-on CFD (below), not the chain.

## Result
Bill (incl. C01 0.55 kg contingency) 23.85 kg (52.6 lb). CG full 1.507 m, landing 1.582 m with the reserve in the nose sump (1.600 m if the reserve stays in the tank): travel 0.075 m, a little aft of the 1.55-1.58 landing target, stable-side limit 8% chord unstable carried by the SAS.
MTOW: policy F P50 24.88 kg, P(<=25) 55%; audited P50 24.29 kg, 80% (R-lite 57% / 82%).
Dash drag, 8 km M1.05 jet-on: CFD airframe pressure 213 N booked / 200 N expected (band +/-30-50 N for nose and inlet) + 166 N friction + 30 N externals (spine 15, fairing 15, chute 0.5): 409 N booked = k 1.00, 396 N expected = k 0.96, band top 459 N = k 1.12. Dry acceleration 227 + 166 + 30 = 424 N = k 1.03. Six-DOF (8 km, 20 s, light-off M0.9, cut at M1.06): k 1.0: 6% rating 9.5 s above M1.02, R-lite 9.0 s, burn 4.19 / 4.14 kg; k 1.1: 10.0 / 9.5 s, burn 4.27 / 4.19 kg; all landed.
| Case (8 km, mid Reynolds, flame 0.85, wall 0.99, eff 0.92) | Dash | Joint policy / audited |
|---|---|---|
| 6% rating, k 1.00 | 100% | 42 / 62% |
| 6% rating, k 1.10 | 98% | 41 / 61% |
| 6% rating, k 1.10, tank +0.3 kg (fuel P90) | 98% | 33 / 53% |
| 6% rating, k 1.24 (old chain clean, bound) | 76% | 32 / 47% |
| R-lite (k_BE 1.40), k 1.0 / 1.1 | 100% | 44 / 64% |
| R-lite, k 1.24 | 93% | 41 / 59% |
Reynolds full gives the same at k <= 1.1 (dash >= 96%). The joint is capped by mass (55-57% policy, 80-82% audited) and the rig priors (0.77: flame 0.85 x wall 0.99 x efficiency 0.92).

## Ranked movers (joint, policy basis)
1. Rig priors: flame 0.85 -> 1.0 would be +7 points (to 0.92); efficiency gate certain +3.
2. Tank 4.75 -> P90 5.05 kg: -9 points; tank -0.2 kg would be about +6.
3. Growth audit (1.67 -> 1.10 kg): +20 points (audited basis), the largest single item.
4. Weight levers still open: dorsal fin (-0.15 kg, about +5 points), liner 0.6 mm and DA15 servos (-0.6 kg conditional).
5. Drag: the dash no longer limits at k <= 1.1; drag matters through fuel (about 1.5 kg per unit k) and the k 1.24+ downside.

## Placeholders / open
Fuel Monte-Carlo (P90 caveat) behind the flare retune; landing: 13 of 24 inside limits, flare law broken on the ground-effect tables (open risk, touchdown about 120 kt P50); takeoff liftoff 118 kt with the +60 mm nose leg (stall-limited canard assumption confirmed by low-speed CFD at +10/+15 deg); flow-through inlet case (nose band +/-30-50 N); Mach sweep for dry acceleration through M1.0; fitted-skin CFD; fairing 15 N (Euler +4 N); rig priors; R-lite break-even k_BE 1.40 assumed; B' engine move and fuselage +0.07 m not in the chain drag; swept fins (T7) not booked; the x1.87 increment scale is not used for rc5 dash drag (CFD basis) and is too high for jet-on flight.
