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

## Correction (12:55Z): externals are OUTSIDE the 444 N / 510 N chain values
The chain's 443.7 N (9 km) and 510.2 N (8 km) are clean-airframe values (calibrated to the clean CFD 440 N). Inside: body table, increment x1.87 (wing, canard, fins incl. the two down fins, junction), friction, base. Outside: fuel/shell growth +10 N, layout-L spine +15 N, main-gear fairing +15 N (Euler +4 N), tail +3-5 N, chute +0.5 N; the down-fin deletion (-9 N) is booked in mass (G10) but not in the chain drag. So k_now 1.24 in the table above was too low; rc4's k_now 1.24 case is the clean-airframe bound.
| Case | Drag 9 km | k_now | Mass tank |
|---|---|---|---|
| Clean chain (rc4 table above) | 444 | 1.24 | 4.95 kg |
| Optimistic: fairing +4, spine +5, tail +3, fuel growth +10, chute +0.5, down fins -9 | 457.5 | 1.28 | 5.0 kg |
| Pessimistic: externals +45, down fins -9 | 480 (476-480) | 1.33 | 5.07 kg (6%), R-lite 4.91 |
Joint, 8 km, mid Reynolds, policy / audited (dash in brackets):
| Case | Optimistic k 1.28 | Pessimistic k 1.33 |
|---|---|---|
| 6% rating (k_BE 1.31) | 23 / 36% (dash 61%) | 15 / 23% (41%) |
| R-lite, k_BE 1.40 | 36 / 53% (86%) | 30 / 45% (74%) |
| R-lite, k_BE 1.34 | 30 / 45% (72%) | 21 / 32% (52%) |
Reading: the 6% rating is past its break-even at k 1.33 (1.31) and the joint falls to 15-23%; R-lite keeps it at 30-45% only if its break-even is 1.40 (21-32% if 1.34). The R-lite break-even and the drag recovery levers (shaping, fin sweep, fairing) decide the answer. Use the pessimistic row as the booked case until the 3-D CFD of the fairing and spine lands.

## Warning case (13:05Z, NOT booked): CAD long-geometry 3-D Euler +50 N
First 3-D Euler on the CAD G.2 clean geometry, M1.05, 8 km: 383.6 N pressure at q 27.5 kPa (body 327, wing 35, canard 5, up fins 17) vs G.0 clean about 334 N, so the body with fuel growth, fuller tail and plume stand-in costs about +50 N net (may be partly a plume/base modelling artefact; station split and tail-only/growth-only cases requested). Scenario: that +50 N (43 N at 9 km q 23.7 kPa) replaces my growth (10 N) and tail (4 N) placeholders; spine 15, fairing 15, chute 0.5 stay, down fins -9: 444 + 30.5 - 9 + 43 = 508 N, k 1.42; six-DOF fuel extrapolated 4.76 kg, tank 5.21 kg (+0.26). Joint, 8 km, mid Reynolds, policy / audited: 6% rating 5 / 8% (dash 16%); R-lite k_BE 1.40: 15 / 23% (dash 41%); R-lite k_BE 1.34: 9 / 14% (dash 25%). Mass P(<=25) falls to 41-46% policy, 67-73% audited. If it holds, the placeholders for growth and tail were about 30 N too low, and drag recovery (shaping, fin sweep, thickness, dorsal fin) would need about 90 N to return to k 1.28.

## 13:15Z: +50 N case WITHDRAWN; rc4 drag basis UNDER REVIEW
The drag-cut CFD thread finds 163.7 N of the 383.6 N CAD G.2 case is suction on the flat end cap of the plume stand-in solid (a modelling artefact). Without it G.2 long clean is about 220 N pressure drag at M1.05, 8 km (body 148, wing 47, canard 7, up fins 16), below G.0 scaled to the same q (334 N). The G.0 (288 N) and F.2 (303 N) numbers behind the x1.87 `cfd_inc_scale` may contain a similar closed-base artefact (76 N and 67 N in the aft closure, perhaps at the nose). Until the corrected G.0, F.2 and G.2 totals arrive: the x1.87 calibration, every rc4 k value (1.24 / 1.28 / 1.33 / 1.42) and every dash and joint figure above are under review and are not headline numbers. Recalibrate `cfd_inc_scale` (and the body-table term, which is the axisymmetric Euler run) on the corrected totals, then reissue rc5.

## 13:25Z: review result
G.0 and F.2 clean CFD have no plume solid or flat aft face; the G.0 aft 76 N is real boat-tail wave drag (58 N on the steep casing taper x 1.8-2.0 m), only 9.2 N of nose-lip annulus is artefact. Restated at M1.05, 9 km: G.0 279 N, F.2 303 N pressure. Refit of `cfd_inc_scale`: G.0 (279-102.6)/100.0 = 1.76, F.2 1.90; mean 1.83 (1.87 stands within about 2%; spread of the two points 4%). Left at 1.87 pending the G.2 reheat-on run. rc4 numbers stay "under review". G.2 long clean without the artefact cap is about 220 N at 8 km (q 27.5 kPa) vs G.0 scaled about 324 N, so with the reheat plume and fuller 2.57 m tail the body drag may be about 100 N lower at the dash than this chain assumes; NOT booked. rc5 will take the dash-condition drag from the G.2 reheat-on CFD and the dry acceleration drag from a jet-off case.

## 14:40Z: rc5 SETUP (indicative, NOT headline; waiting for the pointed-nose bound, the first CFD thread's independent M1.05 and the Mach sweep)
CAD G.2 long, cone plume, M1.05, 8 km, q 27.5 kPa, medium mesh, airframe-only pressure drag (plume surface excluded): reheat plume r 47 mm 212.9 N; 75 mm bulge 204.4 N; dry jet 227.4 N (boat-tail 48.6, base annulus +5.4; probably pessimistic, solid plume gives no entrainment). Nose face includes 71 N from an 11.2 cm2 blunt face (partly artefact). G.0 and F.2 clean runs closed the body to a point with no jet, so their aft closure (76 / 67 N at 9 km) overstates jet-on boat-tail: the x1.87 increment scale is too high for jet-on flight for every revision; do not use the F.2 comparison number (490 N at 9 km) for the P1000 reference either, it needs the same correction.
Dash airframe drag at 8 km: 205-213 N pressure + 166 N friction (chain) + externals not in the CFD (spine 15, fairing 15, chute 0.5; fuel growth and tail are in the geometry) = about 390-405 N, which is k = D8/410.7 N (the chain G.0 at 8 km) of about 0.95-0.99; dry acceleration 227 + 166 + 30 = about 424 N, k 1.03. Indicative joint (8 km, mid/full Reynolds, flame 0.85, wall 0.99, eff 0.92; the six-DOF dash break-even k_BE 1.31 for 6%, 1.40 R-lite; tank scaled from the six-DOF fuel slope, 4.7 kg at k 1.0 and 4.85 kg at k 1.1; gear 1.94, plug booked, module at 2.16 m, no CG-layout mass):
| k | Dash 6% | Joint 6% policy / audited | Joint R-lite policy / audited |
|---|---|---|---|
| 1.00 | 100% | 46 / 65% | 50 / 68% |
| 1.10 | 98-96% | 41 / 61% | 46 / 65% |
Dash is no longer limiting; the joint is capped by mass (P(<=25) 60-65% policy, 84-87% audited) and the rig priors (0.77). The dry acceleration through M1.0 (k 1.03 at M1.05, higher at M1.0-1.05 from the transonic rise) is the item not yet tested in six-DOF at this drag; the earlier pinch was dry T/D 0.64-0.78 at 9 km. Not yet in: Mach-sweep drag rise, pointed-nose correction (could lower drag by up to ~35 N), friction value from CFD, nose-face artefact, the fairing at Euler +4 N. Mass is the lever now: tank 4.7 kg is conditional on the six-DOF re-run at the lower drag.

## 15:20Z: pointed-nose bound, inlet bookkeeping (rc5 setup)
Pointed nose (flat 11.2 cm2 face removed): 198.9 N vs 212.9 N (-14 N). The remaining ~50 N on x < 0.25 m is the equivalent body's area growth with the capture area subtracted; the real cowl is constant radius with a thin lip, pitot additive drag replaces part. rc5 dash airframe pressure drag: 213 N booked (pessimistic), 200 N expected, with +/-30-50 N nose and inlet bookkeeping as the band until the flow-through inlet case runs. Dash drag at 8 km: booked 213 + 166 + 30 = 409 N (k 1.00), expected 396 N (k 0.96), band top about 459 N (k 1.12); the k 1.00 and k 1.10 rows of the 14:40Z table cover it.
Double-count check (engine.py, aero.py): the cycle deck takes ram recovery eta_r (MIL-E-5008B pitot, 1 - 0.075 (M-1)^1.35, 0.97 at M1.05 roughly) and a 0.985 duct loss, mass flow proportional to total pressure at the compressor face (captured flow = engine demand, no spillage), net thrust = gross - mdot V0, and a constant installation factor 0.97 (+/-15 % band in the Monte-Carlo thrust prior). aero.py has no additive or spillage term. So inlet recovery is in the thrust and additive drag from spillage (the bow-shock standoff of a pitot inlet at M1.05) is in neither, except implicitly inside the 3 % installation factor (about 15 N at 500 N). The CFD nose figure (71 N, 57 N pointed) is body area-growth drag and partly additive drag; to avoid double counting, if the CFD nose figure is booked in the airframe drag then the installation factor should not also be 0.97 on spillage: at most about 15 N of overlap, inside the band. No change made.
