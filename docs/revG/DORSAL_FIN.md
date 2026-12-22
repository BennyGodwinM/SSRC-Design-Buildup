# Single centreline dorsal fin vs wing-tip up fins (12:30Z) — revG2/dorsal.py, revG2/out/dorsal.json
Method: chain stability.py and aero.py (x1.87 increment) on G2C, tip fins replaced by the centre vtail (one fin, 0.04-0.10 m2). Stability terms are linear theory with sidewash ignored (conservative) and no fuselage-fin interference; the chain mass model does NOT scale with vtail area, so the mass figures below are my estimate, not chain output.

| Case | Cn_b M0.3 | Cn_b M1.05 | Cl_b M1.05 | Cn_r M1.05 | D 9 km M1.05 (N) |
|---|---|---|---|---|---|
| Tip fins, 2 up + 2 down (chain baseline) | 0.79 | 1.22 | -0.27 | -5.1 | 443.7 |
| Tip fins up only | 0.47 | 0.85 | -0.30 | -4.2 | 443.7 (down-fin drag not removed in chain, about -9 N more) |
| Dorsal 0.06 m2 | 0.39 | 0.78 | -0.32 | -4.3 | 431.7 |
| Dorsal 0.08 m2 | 0.80 | 1.32 | -0.48 | -6.0 | 436.6 |
| Dorsal 0.10 m2 | 1.21 | 1.88 | -0.65 | -7.8 | 441.4 |

Reading: a dorsal fin of about 0.07 m2 matches the up-fin-only stability (Cn_b 0.5-0.6 at M0.3, 1.0 at M1.05, Cn_r equal, so equal dutch-roll damping at the same Cn_b; down fins are not needed). Cl_b is 10-60% higher (a roll-coupling check for the SAS). Drag: 0.07 m2 is about 434 N, so equal to or about 10 N below tip-fins-up-only after removing the down-fin drag; this is within the chain's accuracy and the centre-fin CFD precedent (Rev E: centre fin 564 N vs tip fins 534 N at M1.1/3 km, +30 N) points the other way, so call drag neutral to +10 N until CFD.

Mass (estimate): tip system now = 2 up fins 0.34 + 24-ply patches 0.10 + 40-ply plugs 0.12 + wing doubler share + 2 rudder servos 0.17, about 0.85 kg. Dorsal 0.07 m2 at 5.1 kg/m2 x1.3 (single cantilever) 0.46 + fuselage root frames 0.06 + Ti root and aerogel for the hot module 0.10 + one servo 0.08 = about 0.70 kg. Net about -0.15 kg, plus the wing loses the 148 N.m tip moment (lighter patch and better flutter) and the tip-fin sideslip limiter may go. Uncertainty +/-0.15 kg.

Risks: (1) heat: the fin root sits on the skin over the reheat module (x 1.85-2.57 m) and needs Ti root, aerogel and a temperature check; tip fins are cool. (2) The chute hardpoint at x 1.85 m and its door lie in the same top-aft region. (3) Root bending about 340 N.m ultimate goes into the aft frames, not the wing. (4) Forebody sidewash and body vortices at alpha cut dorsal-fin effectiveness (the chain ignores it); a dorsal fin loses effectiveness at high alpha behind the delta wing wake, unlike tip fins in clean flow. (5) Rudder on one fin only: yaw control goes to one servo (redundancy, differential elevon drag as backup).
Verdict: promising (about -0.15 kg, stability equal, drag neutral) but unproven; it removes the fin-load and tip-flutter problems and the 22 N tip-fin wave drag only if CFD agrees. Need: 3-D Euler of G2F with a 0.07 m2 dorsal at M1.05 (wave drag, junction interference) and at M0.3 alpha 0-12 deg sideslip (Cn_b, fin effectiveness), thermal check at the root, DLM flutter, six-DOF dutch roll and sideslip limit.

## Booked in rc3 (same commit)
Up-fin root plug: G17 +0.12 kg (40-ply plug, 17% scatter). With it: policy MTOW P50 24.93 kg, P(<=25) 53%; audited 24.34 kg, 79%. Joint 8 km mid Reynolds: 6% rating 13% / 19%, R-lite 25% / 38%; 9 km R-lite 29% / 44%. Swept fins (+29 N.m, flutter -3 to -5%) are not booked.
