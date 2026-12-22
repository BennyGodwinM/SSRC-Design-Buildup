---
status: DRAFT REV A
date: 2026-12-22
---
# Rev G.0 close-out: lever ledger, Reynolds loss, margin (single P550 + 2000 K reheat, M1.05)

`SECTION 0  SUMMARY`  (code: invention/p550/{reynolds,liner,closeout}.py; PR #91)

**Bottom line.** Of the levers my 63-77 % joint stacked on top of G.0, only two can be booked on analysis today (down tip fins -0.15 kg, hatches -0.12 kg). Three more are plausible but conditional (liner 0.6 mm, servos, fin skins). Weigh-as-built, paint-free, thin-ply and lattice I drop. Adding the analysed levers, the 8 km fuel saving and a 3 % drag margin gives, **with every conditional lever landing**, P50 24.55 kg, P(<=25 kg) 61 %, dash 85 % at 8 km, joint **about 52 %**; with only the analysed levers joint is **about 28 %**. The G.0 owner's 20 % is therefore right for what is booked today. A 90 % joint is not reachable by levers alone: the owner's MTOW spread (P10 24.36, P90 28.10 kg) means P(<=25 kg) of 90 % needs a P50 near 22.7 kg (3.1 kg below G.0, 1.9 kg beyond every lever above), and the joint needs dash near 98 % as well, or a narrower spread (weighed parts, reconciled fuel).

`SECTION 1  REYNOLDS LOSS (derived)`

Reynolds index RNI = (pt2 / 101.3 kPa) / (mu_rel sqrt(theta2)) is 1.06 at 4 km, 0.86 at 6 km, 0.69 at 8 km, 0.62 at 9 km, 0.55 at 10 km (M1.05; cycle code ssrc.atmos). Published: NASA TM X-3463 (Dengler and Macioce, 1976; 59 kg axial turbojet, RNI 0.35-1.0 at M0.38): corrected airflow and efficiency collapse on one curve for RNI >= 0.5 and fall below it; pressure ratio generalizes; no percentage is given in the text I could retrieve (figure only). I could not retrieve a published small-turbojet altitude thrust table; the size scaling below is my derivation, not a measurement.
Model: component Reynolds number scales with size, so the critical RNI of an engine of diameter D is 0.5 x (D_ref / D) (D_ref 0.25-0.35 m, ASSUMED for the 59 kg engine). Loss d_eta = 1 - (RNI D / (0.5 D_ref))^n with n 0.1-0.3 (Wassell/Kappler-type exponents, ASSUMED range), applied to compressor and turbine efficiency, with airflow x (1 - d_eta), in the project's calibrated generic cycle:

| M1.05 | RNI | P550 thrust loss n=0.1 / 0.2 / 0.3 | P1000 thrust loss n=0.2 |
|---|---|---|---|
| 6 km | 0.86 | 0 / 0 / 0 % | 0 % |
| 8 km | 0.69 | 3.8 / 7.6 / 11.4 % | 0 % |
| 9 km | 0.62 | 5.7 / 11.4 / 17.2 % | 1.1 % |
| 10 km | 0.55 | 7.6 / 15.3 / 23.0 % | 5.1 % |

Reading: the loss is **size-driven**: the P1000 (234 mm) barely feels it at 9 km, the P550 (175 mm) loses 6-17 %. The owner's sampled loss (U(0,1) x 12 % x 1.3 at 9 km, mean 7.8 %) is slightly below my central 11 %. Cross-check: with this physical loss my dash MC reproduces the owner's G.0 numbers (77 / 76 % at 8 / 9 km); without it 96 / 99 %, matching their 93-97 %. **Consequence: thrust-to-drag is flat from 7 to 10 km (T/D 1.18-1.20 at n=0.2 with the cycle thrust; 1.28 -> 1.19 -> 1.20 shrinking gain) and the altitude has almost no dash benefit above 8 km; fly 7-8 km.** Open: the 0.5 critical RNI and D_ref; the only way to settle it is the ram-air rig at 0.6-0.7 RNI.

`SECTION 2  LEVER LEDGER`  (bill rows from the G.0 bom.py)

| Lever | Derivation | Mass | Verdict |
|---|---|---|---|
| Down tip fins deleted (S37/S38 0.122 + attach) | chain Cn_beta at M0.3, 15 % fuel: 0.643 -> 0.357 (floor 0.33 from the landing Dutch-roll criterion in reve.py, 0.10 hard floor); at dash 1.028 -> 0.701; open-loop Dutch roll at M0.3 zeta -0.01 -> -0.14 (already unstable, SAS-stabilised); chain drag -2.1 % (vtail-area slope 0.6 % per 0.01 m2 x 0.035 m2 removed) | -0.15 kg, **-2.1 % drag** | **Book, conditional on SAS thread** re-running lat_sas at M0.3 with zeta -0.14 |
| Hatches: 3 -> belly only; side access through the reheat-module/tail ring (J02 0.107 + 2/3 T04 0.083 - new ring 0.04) | row arithmetic | -0.12 to -0.15 | **Book -0.12**, needs CAD of the engine removal path |
| Weigh-as-built / contingency release (C01 0.566) | bookkeeping; the MC already carries a growth allowance | 0 | **Drop** (double count) |
| Paint-free | S32 row is 0.25 kg incl. fasteners, sealant, potting; paint <= 0.10 | 0 to -0.06 | **Drop** (UV/moisture protection of CFRP needed) |
| Thin-ply skins, lattice fittings | no FE or coupon data in repo | -0.1 each, p 0.4 | **Drop** until coupons/FE |
| Fin skins thinned: fin flutter screen ratio 1.14 at M1.1/4 km (q 52 kPa); dash q is 24 kPa so ratio scales to about 2.5 | skin mass of the two up fins 0.34 kg x 25 % | -0.05 to -0.08 | Conditional: strength at sideslip load must be rechecked (flutter is not the only driver) |
| Reheat liner 0.8 -> 0.6 mm film-cooled (area 0.36 m2 for the 0.65 m liner: 0.8 mm = 2.4 kg, 0.6 mm = 1.8 kg) | lumped wall transient (liner.py): 0.5 mm eta 0.5 survives 31 s, eta 0.3 only 17 s; 0.8 mm bare 17 s, eta 0.3 28 s; 1.0 mm bare 21 s | -0.4 (of -0.6) | Conditional: needs film eta >= 0.4 after 0.6 m, a **burn timer cut-off at 25 s**, rig test; bare 0.8 mm is already 17 s, enough for the 13 s six-DOF burn but not the 30-45 s budget |
| Servos: dash q is 24 kPa vs 52 kPa, hinge moments halve; Y01a, Y02a, Y04 DA26 (0.111) -> DA15-N (0.030) | -0.24 kg | Conditional: avionics thread to check torque at the q cap (a q cap of 28 kPa in the flight envelope is required) |
| Dash at 8 km instead of 9 km | tank -0.3 kg (my burn grid 8 vs 9 km -0.66 kg, reduced because the grid used a different reheat) | -0.3 | Book once the six-DOF reconciles fuel |
| Relight or dead-stick return | P550 relight envelope unstated | -0.4 | Not booked |

**Drag/thrust margin found (G.0 chain):** down fins -2.1 %, excrescence 8 % -> 5 % -1.05 % (flush-finish requirement), wing 0.18 m2 -0.9 % (rejected: approach 126 -> 133 kt), nozzle contour convergent-divergent +0.8 % thrust at NPR 3.2 (rejected, not worth the mass). Altitude 7-8 km removes 4-8 points of Reynolds loss versus 9 km. Net: **about +3 % T/D from geometry and +4-8 % from the altitude choice** (5-10 % asked).

`SECTION 3  RESULT`

| Case (M1.05, 8 km) | MTOW P50 | P(<=25 kg) | dash | joint |
|---|---|---|---|---|
| G.0 as frozen | 25.77 | 26 % | 77 % | 20 % |
| + down fins, hatches (analysed) | 25.50 | 34 % | 83 % | 28 % |
| + excrescence 5 % | 25.50 | 34 % | 86 % | 29 % |
| + conditional: fin skin, liner 0.6 mm, servos | 24.85 | 54 % | 86 % | 46 % |
| + 8 km fuel saving 0.3 kg | 24.55 | 61 % | 86 % | **52 %** |
| + fuel reconciled to my 4.5 kg tank (-0.5 kg more) / -1.0 kg | 24.05 / 23.55 | 70 % / 79 % | 86 % | 60 % / 68 % |

Dash at 7 / 8 / 9 km (6 km): 73 / 77 / 76 % (59 %) as frozen with Reynolds loss; 84 / 86 / 85 % with fin deletion and excrescence.
Mass CDF is the owner's quantiles (P10 24.36, 25.0 -> 25.9 %, P50 25.77, 26.0 -> 56.6 %, P80 27.28, P90 28.10) shifted by the booked saving, joint = product (independent draws; the fuel burn correlation with thrust is ignored here, it was small in the first run).

`SECTION 4  WHAT IS STILL OPEN`  Tank (5.5 vs my 4.5 kg): each 0.5 kg is 8-10 joint points; six-DOF to rerun on 8 km, racetrack, reheat burn time. Reynolds exponent and D_ref: rig. Liner film efficiency: rig. Down-fin deletion: SAS. Servo torque at q cap: avionics. Fin skin: structure thread. 90 % joint requires either about 1.9 kg more or measured part masses that narrow the P10-P90 spread.
