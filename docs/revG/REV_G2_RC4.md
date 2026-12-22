# Rev G.2 rc4 (12:45Z): dash on the six-DOF criterion — SSRC_REV=G2C, revG2/rc4.py -> revG2/out/rc4.json
Changes vs rc3: tank 4.95 kg (six-DOF mission fuel 4.49 kg at k 1.24, 6% rating, 20 s burn, +0.15 ground, +0.30 reserve); R-lite case takes 0.15 kg less tank (4.34 kg fuel); dash probability redefined on the six-DOF criterion (>= 5 s above M1.02 within a 20 s burn) in place of static T/D >= 1 at M1.05.

## Method
Six-DOF at 8 km, P50 thrust: break-even drag factor k_BE = 1.31 for the 6% rating (1.30-1.32; k 1.34 fails), > 1.34 for R-lite (ASSUMED 1.40; lower bound 1.34 also shown). Chain k with externals = 1.24 (443.7 N / 357.8 N, 9 km M1.05; G2F chain). Success iff (F/F_ref)/g >= k_now/k_BE, F the Monte-Carlo thrust (deck draws x cycle ratio x reheat realisation x rating law x Reynolds loss x R-lite adds), F_ref its Reynolds-mid median (ASSUMED equal to the six-DOF P50 deck), g the drag scatter N(1, 0.06). So the margin is k_BE/k_now = 1.056 (6%), 1.13 (R-lite, 1.40) or 1.08 (R-lite, 1.34), spread by thrust, Reynolds and drag scatter. The static test required 1.00 at k 1.25 and gave 31%; the six-DOF criterion is the right one (rule: M > 1.0 net of error for 5 s).

## Result (8 km only; 9 km has no six-DOF run)
Mass: bill (G17 plug in) with tank 4.95 kg: policy F P50 24.99 kg, P(<=25) 50%; audited 24.39 kg, 77%. R-lite: P(<=25) 56% / 81% with the smaller tank.
| Case (Reynolds none / mid / full) | Dash P | Joint policy | Joint audited |
|---|---|---|---|
| 6% rating, k_BE 1.31 | 83 / 76 / 63% | 33 / 30 / 25% | 50 / 45 / 37% |
| R-lite, k_BE 1.40 | 97 / 93 / 87% | 42 / 40 / 38% | 61 / 59 / 55% |
| R-lite, k_BE 1.34 | 89 / 82 / 73% | 39 / 36 / 32% | 56 / 52 / 46% |
Joint includes flame 0.85, wall 0.99, efficiency 0.92. The dash is no longer the limit: the joint is now capped by mass (50-81%) and the rig priors (0.77).

## Placeholders
k_BE for R-lite beyond 1.34; F_ref = six-DOF deck; 9 km not rerun; the 4.49 kg fuel at k 1.24 is a six-DOF value, the 100-run Monte-Carlo is pending; every drag item still placeholder (fitted skin CFD, fairing, shaping).

## Dorsal fin comparison, rudder and approach damping
Six-DOF: with the down fins out the elevons cannot restore dutch-roll damping; rudders on the up fins (30% chord) give damping 0.30 at dash but 0.04-0.07 on approach. A tip-fin system needs two rudder servos (already 0.166 kg in the fin system) and a dorsal fin one rudder and one servo (0.08 kg, in my 0.70 kg estimate). Approach damping: MIL-F-8785C (from memory, verify) Class I Cat C Level 1 wants zeta >= 0.08 and zeta*wn >= 0.15 rad/s; Level 2 zeta >= 0.02. 0.04-0.07 is Level 2 only; with a SAS and a pilot-in-the-loop on FPV, Level 2 is acceptable but Level 1 (0.08) should be the target. A dorsal fin of 0.07 m2 holds about equal Cn_r (dutch-roll damping at equal Cn_b), and its rudder works on the centreline with no tip-fin aeroelastic loss, so it does not make approach damping worse; it should be checked in six-DOF with the same SAS.
