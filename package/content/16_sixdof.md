---
id: sixdof
num: 16
title: Six-DOF flight simulation on the P550 vehicle
group: Flight
status: draft
basis: mixed
blurb: Rigid-body equations and linear modes; Rev G.2 rc6 and rc7 six-DOF results (CG curve, 140 kt minimal-flare landing 22 of 24, takeoff at CG 1.40 m with canard +15 deg and nose leg +60 mm, 60-run burn Monte Carlo and the fuel load of 4.90 kg); the rc2c results (135 kt, 119 kt liftoff, 20 s burn matrix), the Rev G.0 racetrack and OPT-C runs are labelled history; linear modes, margins and failure cases still on Rev F vehicle files.
links: [performance, gear, sas, propulsion]
reqs: [R8, R9]
---
::key Burn P50 / P90 / P99, 60-run Monte Carlo, rc6 set used at rc7 | 3.98 / 4.70 / 5.15 kg (excluding moderate turbulence 3.95 / 4.31 / 4.55 kg); 59 of 60 hold Mach 1.02 for 5 s
::key Fuel load, Rev G.2 rc7 | {{g2c.tank}} = (light-air P90 4.31 + 0.45 reserve) x 1.03
::key Landing, 140 kt minimal-flare concept, light turbulence, wind up to 10 m/s | 22 of 24 inside limits at CG 1.573 / 1.581 / 1.594 m; moderate turbulence 5 of 11
::key Takeoff at CG 1.40 m, canard +15 deg, nose leg +60 mm | liftoff 121 / 126 / 130 kt (P50 / P90 / P99), roll 331 / 370 ft
::key Go-around decision height | 25 m (82 ft) or more (rc2c result, not re-flown)
::key History, rc2c | tank 4.43 + 0.15 + 0.30 kg then; takeoff 119 / 127 kt; touchdown 140 kt P50 (12 deg limiter); fuel at k 1.22: {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.22 6% (x1.04) 20s.fuel_total|kg|2}} (6 % rating)
::status On Rev G.2 rc7 the six-DOF sets four booked items. (1) The fuel load: the 60-run Monte Carlo burn is P50 / P90 / P99 3.98 / 4.70 / 5.15 kg and the load is light-air P90 4.31 kg plus 0.45 kg reserve plus 3 % unusable = {{g2c.tank}}. (2) The landing concept: 140 kt touchdown with minimal flare and the chute at touchdown, flown only in light turbulence with wind up to 10 m/s; 22 of 24 runs are inside limits at CG 1.573, 1.581 and 1.594 m alike, so the CG window stays at the baseline. (3) The takeoff: it works at the full-tank CG of 1.40 m only with the canard limit at +15 deg and the nose leg lengthened by 60 mm (liftoff 121 / 126 / 130 kt). (4) The go-around decision height stays at 25 m from rc2c. The landing CG sits 0.03 to 0.05 m aft of the neutral point (1.544 to 1.556 m), so the pitch SAS is flight-critical. The 135 kt design, the 20 s-burn matrix at k 1.22 and the 119 kt liftoff of rc2c are history (16.0a). Linear modes, margins and failure cases (16.2, 16.5) are still Rev F.1 and F.2 vehicle files.

## 16.0 Rev G.2 rc6 and rc7 six-DOF results

Source: the six-DOF thread's branch claude/project-thread-l8rgy8 (PR #80 successor), files analysis/sixdof/rc6_mc_fuel.json, rc6_toff_*.json, revg_landing_rc6_*.json, sixdof/rc6/rc6_cg_curve.csv and src/ssrc/sixdof/rc6_land.py, rc6_toff.py; the headline numbers as booked are in docs/revG/REV_G2_RC6.md, LEVER_TRACKER.md and REV_G2_RC7.md (update 23:15Z). The run lists are plain arrays of per-run records, so the counts and percentiles below were computed from them for this section (labelled "computed from the JSON"); the figures that REV_G2_RC7.md also quotes agree with them. Mass basis of the runs: rc6 vehicle on the G2E CG curve, landing mass 19.3 to 19.6 kg; the rc7 bill is {{rc5.bill_c01}} with the fuel load {{g2c.tank}} (rc7 headline: MTOW P50 {{g2c.pol.p50}} on policy growth and {{g2c.aud.p50}} audited; P(MTOW <= 25 kg) {{g2c.pol.p_le25}} and {{g2c.aud.p_le25}}). The six-DOF runs are not re-flown on the rc7 mass.

### 16.0.1 Centre of gravity and neutral point (the setting of every run)

With the real tank shape (annulus volume concentrated forward, burn aft first, 0.45 kg of reserve and unusable fuel in a nose cell at x 0.30 m), revG2/out/rc6_cg_curve.csv gives the CG against the burn:

| Burn fraction | Fuel (kg) | Mass (kg) | CG gear down (m) | CG gear up (m) |
|---|---|---|---|---|
| 0 | 5.15 | 23.998 | 1.3995 | 1.4078 |
| 0.5 | 2.80 | 21.648 | 1.4440 | 1.4532 |
| 0.9 | 0.92 | 19.768 | 1.5391 | 1.5492 |
| 1.0 | 0.45 | 19.298 | 1.5731 | 1.5833 |

(The table is the rc6 tank of 5.15 kg, hand-typed from the CSV; at the rc7 load of {{g2c.tank}} the full-tank CG moves slightly aft but the landing end, 0.45 kg left, is the same 1.573 m.) The CG travel from full to landing is 0.173 m. The neutral point is the low-speed CFD value, core 1.544 m and with the d3 gear 1.556 m (range 1.49 to 1.57 m across alpha, fine mesh; section 5.12 and 13.0.5), so the landing CG sits **0.03 to 0.05 m aft of the neutral point**: the airframe is statically unstable at landing and the pitch SAS is flight-critical there. The static margin of a tail-first layout is $h_n - h = (x_{np}-x_{cg})/\bar c$ with $\bar c = 0.4835$ m, so 1.544 - 1.573 = -0.029 m is a margin of -6 % of the mean chord; the SAS bandwidth gate is bench test BT-03. The CG window decision of REV_G2_RC7.md (update 23:15Z) is the baseline with no W1 or W2: the wing leading edge stays at x 1.6745 m, because moving the wing aft by 0.06 m buys nothing measured in the landing runs below.

### 16.0.2 Landing: 140 kt minimal-flare concept

**Concept (rc6_land.py).** Approach 72 m/s (140 kt) with final 68 m/s, alpha limiter 12 deg, flare gain 0.38, lateral gain 0.012, chute out at touchdown; forced light turbulence, wind up to 10 m/s. The earlier approach near 120 kt failed on lift margin: a rough lift balance in free air at CL = 0.397 (the CFD value at alpha 12 deg, S_ref 0.25 m², canard 0, no ground effect; section 5.12) and a landing mass of 19.3 kg gives a stall speed $V_s=\sqrt{2W/(\rho S C_L)}$ of about 56 m/s (108 kt), so an approach at 62 m/s (120 kt) has only 1.1 V_s before gusts and the limiter, and 72 m/s has 1.29 V_s (derived here, an illustration, not a source value).

| Run set (24 runs each, computed from the JSON) | CG (m) | Landed | Inside limits | Touchdown P50 / P90 (kt) | Sink P50 / P90 (m/s) | Roll-out P50 / P90 (ft) |
|---|---|---|---|---|---|---|
| 0.45 kg left (f1_cg0.011) | 1.573 | 24 | **22** | 140 / 146 | 0.76 / 1.79 | 465 / 583 |
| 0.45 kg left (f1_cg0.019) | 1.581 | 24 | **22** | 140 / 144 | 0.81 / 1.52 | 462 / 584 |
| 0.45 kg left (f1_cg0.032) | 1.594 | 23 | **22** | 138 / 143 | 0.79 / 1.45 | 463 / 591 |
| no fuel left (cg0) | base | 17 | 10 | 116 / 142 | 0.92 / 2.93 | 364 / 554 |
| no fuel left, 12 deg limiter (a12_cg0) | base | 16 | 8 | 128 / 144 | 1.64 / 4.26 | 385 / 558 |

The pass rate does not depend on the CG over 1.573 to 1.594 m (22 of 24 at each), which is the basis for keeping the baseline window; the 0.45 kg reserve must still be on board at touchdown (8 to 10 of 24 pass without it). The earlier six-DOF notes quote 23 of 24 in light turbulence for wind 0 to 10 m/s at CG 1.55 m, 7 of 7 in calm air, and **5 of 11 in moderate turbulence**, where the failures are lateral offset (there is no rudder), not sink; sink P99 is 1.8 m/s against the 2.13 m/s gear (18 % margin) and touchdown ranges 133 to 153 kt (LEVER_TRACKER.md 18:46Z). Moderate turbulence is excluded from the operating limit. The strip, the roll with the chute and the brake energy are in 13.0.6 (about 2,900 ft with a failed chute at 156 kt, 613 to 835 ft with the chute working).

### 16.0.3 Takeoff at the forward CG

The full-tank CG is 1.40 m, below the 1.48 m canard-saturation floor of earlier notes; the six-DOF result drops that floor. 32 runs per case (computed from the JSON; liftoff speed in kt, roll in ft, no tail strike and no failure in any case):

| Case | Liftoff P50 / P90 / P99 (kt) | Ground roll P50 / P90 (ft) |
|---|---|---|
| canard limit +10 deg (A_can10) | 148 / 155 / 159 | 484 / 553 |
| canard limit +15 deg (A_can15) | 127 / 133 / 138 | 354 / 409 |
| **canard +15 deg and nose leg +60 mm (A_can15_nose6, baseline)** | **121 / 126 / 130** | **331 / 370** |
| the same with CG 0.04, 0.06, 0.08 m further aft (D_cg+0.04 / +0.06 / +0.08, nose +60 mm) | 116 / 120 / 122; 114 / 118 / 119; 111 / 116 / 116 | 303 / 339; 294 / 320; 281 / 310 |
| canard area 0.09 m² (CANK, +32 %) with nose +60 mm, CG 1.40 m (E_can0.09_nose6) | 114 / 118 / 120 | 293 / 320 |

Rotation needs the pitching moment of the canard to beat the weight moment about the mains (13.5), so every centimetre of forward CG adds about 2.5 kt to liftoff speed; a +10 deg canard limit is not enough (148 to 159 kt), and +15 deg with the nose leg lengthened by 60 mm (more incidence at rotation) brings it back to 121 / 126 / 130 kt. The slide-only window W1 (equipment moved forward by 0.56 kg·m) would raise liftoff to 127 / 132 / 136 kt, which approaches the 135 to 140 kt tyre acceptance and is the reason it was not taken. The rc2c takeoff (119 / 127 kt at an earlier CG) is history (16.0a).

### 16.0.4 Fuel burn and the fuel load of {{g2c.tank}}

The Monte Carlo (rc6_mc_fuel.json, 60 runs; light, moderate and no turbulence 18, 20 and 22; full and no Reynolds loss 28 and 32; thrust and drag factors varied; computed from the JSON): the burn is **P50 / P90 / P99 3.98 / 4.70 / 5.15 kg** (8.8 / 10.4 / 11.4 lb) with all air, and 3.95 / 4.31 / 4.55 kg excluding moderate turbulence (a flight limit already in the landing concept). 59 of 60 hold Mach 1.02 for at least 5 s (the worst case holds 5.3 s); 56 of 60 landed with fuel remaining; reheat time P50 7.3 s and P90 10.4 s; range about 11 km (P50) to 12 km (P90). The fuel load follows (REV_G2_RC7.md update 23:15Z):

$$ m_\mathrm{load} = \left(P_{90,\,\mathrm{light\,air}} + m_\mathrm{reserve}\right)(1+f_\mathrm{unusable}) = (4.31 + 0.45)(1.03) = 4.90\ \mathrm{kg}\ (10.8\ \mathrm{lb}). $$

The tank volume stays sized for 5.4 kg. The per-attempt fuel adequacy prior is 0.90 (it is P90 by construction in light air; 0.80 at the earlier 5.15 kg basis is history), which gives the per-attempt probability including fuel of {{rc7.attempt.pol}} policy and {{rc7.attempt.aud}} audited (joint ex-fuel {{rc5.joint.k10.a.mid.pol}} and {{rc5.joint.k10.a.mid.aud}}; keys named rc5 hold the rc7 values). Three burn Monte Carlos disagree on the basis, listed in 16.7: P50 / P90 / P99 4.71 / 5.37 / 5.69 kg (earlier drag factor 0.95 to 1.15), 4.26 / 4.92 / 5.24 kg (REV_G2_RC6.md, 21:45Z) and 3.98 / 4.70 / 5.15 kg (this set, used at rc7).

### 16.0.5 What the six-DOF does not yet cover at rc7

The dash matrix, the yaw damper with the CFD Cn-beta (+0.58 baseline fin, +0.42 swept 235 mm, +0.17 dorsal per rad at the dash CG of about 1.55 m; cfd_dragcut/RESULTS.md) and the go-around from 25 m were not re-flown at the rc6 CG and rc7 mass; they carry the rc2c to rc5 values of 16.0a. The CFD yaw stability is 30 to 50 % below the chain's +0.8 to +1.2 per rad, and the open-loop approach Dutch-roll damping is poor for every fin (0.026 to 0.040, FIN235_CHECK.md): a yaw damper through rudders on the up fins is needed in all cases.

::fig sixdof:sixdof/figs/mc.png | [Rev F.1 reference] Landing Monte-Carlo outcomes in the format used by the six-DOF thread; the rc6 numbers are in the table of 16.0.2. | sixdof/figs (PR #80, history)

## 16.0a Rev G.2 rc2c six-DOF results (history; superseded by 16.0 at rc6 and rc7)

Source: sixdof_g/REPORT_REVG_SIXDOF.md (interim report, 2026-12-22, PR #80 successor thread, G.0 vehicle database with the G.2 takeoff case; numbers below are quoted from that report unless a JSON lookup is shown) and the PR #80 branch files analysis/sixdof/revg_*.json (commit 5a0c5b5, 11:09Z). Assumptions of the report: autopilot is a harness; servo, spool and noise models as Rev F; canard moment re-referenced x1.40 to S x cbar of G.0 (the low-speed CFD says another x1.59 at M < 0.3, not yet applied; see 5.12). Placeholders are labelled.

<b>Fuel and the 20 s burn limit.</b> Racetrack at 8 km, nominal with the full Reynolds-loss deck: burn 4.21 kg from a 5.5 kg tank (roll 0.10, climb 2.12 with a spiral about the field of 11 to 12 km maximum range, level acceleration 0.36, dash 0.32, idle descent 0.83 over about 250 s, final and landing 0.42); +0.15 kg ground idle and +0.30 reserve gives a 4.7 kg nominal tank. A 24-run Monte Carlo (earlier guidance) gives burn P50 / P90 / P99 of 4.24 / 4.52 / 4.62 kg, so tank 4.7 / 5.0 / 5.1 kg; the 100-run Monte Carlo with corrected guidance had not finished at the time of the report. The dash matrix with the transonic drag factor k (k = 1.00 is the old chain, 1.22 to 1.23 is the clean CFD, 3-D Euler, section 5.11), a 20 s burn limit and 50 % light-off step:

| Case (8 km, light-off M0.9) | Time above M1.02 | Reheat time | Fuel to end of dash | Total fuel |
|---|---:|---:|---:|---:|
| k 1.1, 6 % rating | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.1 6% (x1.04) 20s.t_M102|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.1 6% (x1.04) 20s.reheat_s|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.1 6% (x1.04) 20s.fuel_dash_end|kg|2}} | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.1 6% (x1.04) 20s.fuel_total|kg|2}} |
| k 1.1, R-lite | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.1 R-lite (x1.11) 20s.t_M102|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.1 R-lite (x1.11) 20s.reheat_s|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.1 R-lite (x1.11) 20s.fuel_dash_end|kg|2}} | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.1 R-lite (x1.11) 20s.fuel_total|kg|2}} |
| k 1.14, 6 % rating | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.14 6% (x1.04) 20s.t_M102|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.14 6% (x1.04) 20s.reheat_s|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.14 6% (x1.04) 20s.fuel_dash_end|kg|2}} | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.14 6% (x1.04) 20s.fuel_total|kg|2}} |
| k 1.14, R-lite | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.14 R-lite (x1.11) 20s.t_M102|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.14 R-lite (x1.11) 20s.reheat_s|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.14 R-lite (x1.11) 20s.fuel_dash_end|kg|2}} | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.14 R-lite (x1.11) 20s.fuel_total|kg|2}} |
| k 1.22, 6 % rating | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.22 6% (x1.04) 20s.t_M102|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.22 6% (x1.04) 20s.reheat_s|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.22 6% (x1.04) 20s.fuel_dash_end|kg|2}} | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.22 6% (x1.04) 20s.fuel_total|kg|2}} |
| k 1.22, R-lite | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.22 R-lite (x1.11) 20s.t_M102|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.22 R-lite (x1.11) 20s.reheat_s|x|1}} s | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.22 R-lite (x1.11) 20s.fuel_dash_end|kg|2}} | {{j:sixdof:analysis/sixdof/revg_dash_matrix.json#k1.22 R-lite (x1.11) 20s.fuel_total|kg|2}} |

At the 15 s burn limit and k 1.22 the time above M1.02 is only 7 s and the total fuel 5.22 kg (this is why rc2b moved to a 20 s burn); lighting at M0.95 instead of M0.90 costs +0.06 kg; unloaded acceleration by a descent of 60 or 120 m gains no fuel (rejected). Break-even for the Option R reheat (446 N at 9 km, 15 s) is k about 1.25 at 8 km, and k 1.34 needs x1.10 to 1.15 reheat thrust; the rc2c chain k was {{g2c.k}}, just outside the tested range (history; the rc7 drag basis is CFD, 409 N booked plus a 10 N tail term). The rc2c tank was 4.9 kg (hand-typed history: 4.43 kg at k 1.24, extrapolated, from REV_G2_RC2.md rc2b, + 0.15 + 0.30; the rc7 load is {{g2c.tank}}, 16.0.4); the report's own P90 of 5.0 kg at k = 1 and the 20 s result at k 1.22 differ in basis and are not combined further.

<b>Landing and go-around.</b> With the 12 deg alpha limiter, approach 72 m/s (140 kt), corrected flare gain 0.38 and the go-around rule: 96 runs, 90 landed, 67 inside limits. Failures: 7 with sink above 2.13 m/s (all in moderate turbulence), 17 with offset above 12 m and 6 not landed after one go-around. Touchdown P1 / P50 / P99 129 / 140 / 150 kt; sink P50 0.75 m/s, P90 1.7 m/s; pitch P99 9.7 deg; roll with brakes and the 0.31 m² chute P50 470 ft, P90 560 ft and maximum 750 ft. Lowest safe touchdown speed (36 runs each): approach 66 m/s with a 12 deg limiter gives 118 / 131 / 138 kt (sink P90 4.6 m/s); 66 m/s with 14 deg gives 121 / 129 / 137 kt (sink P90 2.4); 62 m/s with 14 deg gives 100 / 120 / 133 kt, sink P50 0.97, P90 1.9, P99 4.7 m/s, pitch P99 12.9 deg and roll 406 to 572 ft; 58 m/s with 14 deg gives 114 kt P50 with 3 of 36 go-arounds. The practical floor is about 62 m/s approach with touchdown P50 120 kt and P99 133 kt, **not** the 117 kt of the Rev G.0 gear design. Stuck-open nozzle (dry thrust x0.44 to 0.73): with throttle gains x2.2 the landing is as good (34 of 48 inside limits). Forced go-around at 14 m, 12 runs each: normal nozzle minimum altitude P50 7.8 m and climb 19 m/s; open nozzle minimum altitude P50 5.6 m (worst 1.2 m), climb 14 m/s and 50 m in 7.3 s. **Decision height 25 m or more**; a reclosable nozzle is then not required.

<b>Takeoff (G.2: wing 0.20 m², canard 0.068 m² capped 10 deg, mains 1.67 m, CG -11 mm, MTOW 24.9 kg, dry P550).</b> Liftoff P50 / P90 / P99 of 119 / 127 / 129 kt, roll 318 / 359 ft, no tail strike (16 runs; 64 pending). Gear-up (3 s) at full dry thrust reaches 216 kt P50; idle at liftoff gives 133 to 142 kt but 10 of 16 tail strikes; 15 % throttle gives 151 to 160 kt (1 of 16 strikes); reduced roll throttle 0.6 and 35 % after liftoff gives 172 to 185 kt (1 of 16). The 11 mm CG shift of the 11:20Z forward-fold design is removed in rc2c (aft-fold mains), so the 64 pending runs are the ones to read.

<b>Down-fin deletion and fin load.</b> Dutch-roll damping at the dash falls from 0.108 to 0.089 (nominal estimate) or 0.079 (pessimistic); lateral margins are unchanged (dash phase margin 29 deg, gain margin 4.0 dB, already below the 45 deg and 6 dB targets in the baseline); a 30 deg bank step gives maximum sideslip 0.43 to 0.50 deg and elevon 3.2 deg both. Fin-load peak (q x beta at the dash, light and moderate turbulence, 48 runs each): sigma 16 to 18 % of the mean with four fins or up fins only, P99 sideslip 0.7 and 1.3 deg. An 8 % one-sigma is not achievable with SAS (no rudder, so a gust sideslip cannot be controlled; scatter is set by gust intensity, and moderate rather than light doubles the mean). The 16 to 18 % scatter and the 0.089 damping are not yet in the structure booking (REV_G2_RC2.md rc2b).

::fig sixdof:sixdof/figs/fuel.png | Fuel-use figure from the PR #80 report (Rev F.1 vehicle; shown as the format reference, the Rev G.2 numbers are in the table above). | sixdof/figs (PR #80, history)
::fig sixdof:sixdof/figs/mission.png | Mission profile figure from the PR #80 report (Rev F.1 vehicle, history). | sixdof/figs (PR #80, history)

<b>Conflicts against earlier text.</b> Touchdown: 117 kt (gear thread, G.0) against 140 kt P50 with the 12 deg limiter and 120 kt with a 14 deg limiter and 62 m/s approach; rc2c designed the gear for 135 kt (section 13; superseded by the 140 kt concept, 16.0.2). Liftoff: 119 kt (G.2 six-DOF) against 141 kt (gear thread). Tank: 4.7 / 5.0 / 5.1 kg (six-DOF P50/P90/P99, 15 s era, k=1) against the rc2c booking (history); at rc7 the load is {{g2c.tank}} (16.0.4).

## 16.1 Governing equations

### Rigid-body equations of motion
The simulation treats the aircraft as a rigid body of mass <i>m</i> and inertia tensor <b>I</b> acting under aerodynamic, thrust, gear and gravity loads. In body axes (<i>x</i> forward, <i>y</i> right, <i>z</i> down) with velocity <b>v</b> = (<i>u, v, w</i>) and angular rate <b>ω</b> = (<i>p, q, r</i>), Newton and Euler give [@StevensLewis; @EtkinReid]

$$ m\left(\dot{\mathbf{v}} + \boldsymbol{\omega}\times\mathbf{v}\right) = \mathbf{F}_{aero} + \mathbf{F}_{thrust} + \mathbf{F}_{gear} + m\,C_{b/n}\,\mathbf{g}, \qquad \mathbf{I}\dot{\boldsymbol{\omega}} + \boldsymbol{\omega}\times\mathbf{I}\boldsymbol{\omega} = \mathbf{M} $$

In scalar form for a body with the <i>x–z</i> plane of symmetry (<i>I<sub>xy</sub> = I<sub>yz</sub> = 0</i>) the moment equations are

$$ I_x\dot p - I_{xz}(\dot r + pq) + (I_z - I_y)\,qr = L, \quad I_y\dot q + (I_x - I_z)\,pr + I_{xz}(p^2 - r^2) = M, \quad I_z\dot r - I_{xz}(\dot p - qr) + (I_y - I_x)\,pq = N $$

Attitude is carried as a quaternion <b>q</b> = (q₀, q₁, q₂, q₃) to avoid the Euler-angle singularity at ±90° pitch:

$$ \dot{\mathbf{q}} = \tfrac{1}{2}\,\mathbf{q} \otimes (0, p, q, r), \qquad \|\mathbf{q}\| = 1 $$

Aerodynamic force and moment come from coefficients interpolated in Mach <i>M</i>, angle of attack α, sideslip β and surface deflections δ, scaled by dynamic pressure <i>q̄</i>, wing area <i>S</i>, span <i>b</i> and mean chord <i>c̄</i>:

$$ \mathbf{F}_{aero} = \bar q S\,[C_X,\,C_Y,\,C_Z]^T, \qquad [L,\,M,\,N] = \bar q S\,[\,b\,C_l,\;\bar c\,C_m,\;b\,C_n\,], \qquad \bar q = \tfrac{1}{2}\rho V^2 $$

The vehicle file for Rev G (<code>vehicle_db_G.json</code>, PR #80) holds a coefficient grid from Mach {{j:sixdof:sixdof/vehicle_db_G.json#M.0|x|2}} to {{j:sixdof:sixdof/vehicle_db_G.json#M.12|x|1}}, a wing reference area of {{j:sixdof:sixdof/vehicle_db_G.json#S|m2|2}}, a reference span of {{j:sixdof:sixdof/vehicle_db_G.json#b|m|2}} and a mass table against fuel fraction from {{j:sixdof:sixdof/vehicle_db_G.json#mass.0.m|kg|2}} (no fuel) to {{j:sixdof:sixdof/vehicle_db_G.json#mass.6.m|kg|2}} (full), with pitch inertia {{j:sixdof:sixdof/vehicle_db_G.json#mass.6.Iyy|x|2}} kg m² at full fuel (the G.0 bill; the Rev G.2 rc2c bill is {{g2c.bill}} ex-C01). Engine thrust and fuel flow come from the deck with spool lag, the gear is a spring-damper with brake friction, turbulence is a Dryden-type gust filter and wind is a steady vector.

::gen prog.eom | Structure of the six-DOF simulation: guidance, SAS, servos, aero, engine and gear feed the rigid-body integrator; states feed the sensor model. | PR #80 sixdof/ (src/ssrc/sixdof)

### Linearisation: longitudinal and lateral modes
Small perturbations about a trimmed steady flight condition decouple, for a symmetric aircraft, into longitudinal states <i>x<sub>lon</sub></i> = (Δu, Δα, Δq, Δθ) and lateral-directional states <i>x<sub>lat</sub></i> = (Δβ, Δp, Δr, Δφ) [@Bryan1911; @Nelson]:

$$ \dot{\mathbf{x}} = A\,\mathbf{x} + B\,\boldsymbol{\delta} $$

The longitudinal characteristic polynomial is quartic and factors into a fast <b>short-period</b> mode and a slow <b>phugoid</b>. A good approximation for the short period (holding speed constant) is

$$ \omega_{sp}^2 \approx -M_\alpha + \frac{Z_\alpha}{U_0}M_q, \qquad 2\zeta_{sp}\omega_{sp} \approx -\left(M_q + M_{\dot\alpha} + \frac{Z_\alpha}{U_0}\right) $$

where <i>M<sub>α</sub></i> = (<i>q̄ S c̄/I<sub>y</sub></i>) <i>C<sub>mα</sub></i> is the pitch-stiffness derivative, which is negative when the aircraft is statically stable. The static margin links it to geometry: <i>C<sub>mα</sub> = −C<sub>Lα</sub> · SM</i> with SM the distance from centre of gravity to neutral point in mean chords. The lateral polynomial has a fast <b>Dutch roll</b>, a heavily damped <b>roll subsidence</b> and a slow <b>spiral</b> mode. For Dutch roll

$$ \omega_{dr}^2 \approx N_\beta + \frac{Y_\beta}{U_0}N_r\ (\text{neglecting coupling}), \qquad 2\zeta_{dr}\omega_{dr} \approx -\left(N_r + \frac{Y_\beta}{U_0}\right) $$

so directional stability <i>N<sub>β</sub></i> (fin area times lever arm) sets the frequency and yaw damping <i>N<sub>r</sub></i> sets the damping. The linear models are used for the SAS design; the nonlinear simulation checks them. Flying-quality limits on damping and frequency are in [@MILF8785] and [@MIL1797], and pilot-rating language in [@CooperHarper]; for a remotely piloted vehicle with an autopilot they are design targets, not requirements.

### SAS loops and margins
Each axis closes a rate loop through a rate-limited servo. For a loop transfer function <i>L(s)</i> the gain margin, phase margin and peak sensitivity

$$ M_s = \max_\omega \left|\frac{1}{1 + L(j\omega)}\right| $$

describe robustness [@SkogestadPostlethwaite]; a design with <i>M<sub>s</sub></i> below about 2 tolerates the modelling error expected from CFD-derived derivatives. The servo is second order with natural frequency <i>ω<sub>a</sub></i> and a rate limit; saturation of the rate limit adds phase lag, which is why the sim runs the same cases at 400 and 150 °/s.

## 16.2 Linear modes, SAS and margins (Rev F.1 and F.2 vehicle files; awaiting Rev G rerun)

The linearised open-loop modes (<code>linear_modes.json</code>, PR #80, run on the Rev E.6 and F.1 vehicle; the file's takeoff mass is {{j:sixdof:analysis/sixdof/linear_modes.json#0.m|kg|2}} at takeoff) show the problem the SAS has to solve: both oscillatory modes are lightly damped across the envelope.

| Condition | Mach | Short-period ω (rad/s) / ζ | Dutch-roll ω (rad/s) / ζ | Static margin |
|---|---|---|---|---|
| Takeoff | {{j:sixdof:analysis/sixdof/linear_modes.json#0.M|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#0.sp.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#0.sp.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#0.dr.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#0.dr.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#0.SM|pct|0}} |
| Landing approach | {{j:sixdof:analysis/sixdof/linear_modes.json#2.M|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#2.sp.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#2.sp.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#2.dr.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#2.dr.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#2.SM|pct|0}} |
| Transonic | {{j:sixdof:analysis/sixdof/linear_modes.json#7.M|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#7.sp.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#7.sp.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#7.dr.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#7.dr.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#7.SM|pct|0}} |
| Dash M1.1, 3 km | {{j:sixdof:analysis/sixdof/linear_modes.json#9.M|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#9.sp.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#9.sp.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#9.dr.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#9.dr.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#9.SM|pct|0}} |

::gen prog.modes | Open-loop short-period, phugoid and Dutch-roll frequency and damping against Mach from the PR #80 linearisation. | analysis/sixdof/linear_modes.json (PR #80)

The short-period damping of 0.1 to 0.15 and the Dutch-roll damping of 0.07 to 0.14 are well below a typical 0.35 design target, so the SAS must supply almost all of the damping. With the Rev G SAS laterals redesigned for the P550 vehicle (<code>lat_design_G.json</code>) the closed-loop Dutch-roll damping at Mach 1.1 is {{j:sixdof:sixdof/lat_design_G.json#1.1.zeta.0|x|2}} to {{j:sixdof:sixdof/lat_design_G.json#1.1.zeta.2|x|2}} on the designed set (Rev F: {{j:sixdof:sixdof/lat_design_F.json#1.1.zeta.0|x|2}} to {{j:sixdof:sixdof/lat_design_F.json#1.1.zeta.2|x|2}}); the open-loop dash Dutch-roll damping stays at 0.14 to 0.19 per the Rev F hand-off.

### Static pitch and roll authority at the SAS design points
The SAS-sim file (<code>analysis/revF2_sas_sim.json</code>, Rev F.2; the Rev G.1 file revG1_sas_sim.json carries the same cases) runs a 2° disturbance through the design at three conditions and two servo rate limits. At the M1.1, 16,400 ft point the peak elevon deflection is {{j:base:analysis/revF2_sas_sim.json#4.peak_defl_deg|deg|1}} and the peak rate {{j:base:analysis/revF2_sas_sim.json#4.peak_rate_dps|x|0}} °/s with a 400 °/s limit; with a 150 °/s limit the rate saturates at {{j:base:analysis/revF2_sas_sim.json#5.peak_rate_dps|x|0}} °/s but the response still settles in all six cases. At the M0.3 landing point the peak deflection is only {{j:base:analysis/revF2_sas_sim.json#0.peak_defl_deg|deg|1}}. That is a linear small-disturbance check; it does not include sensor noise or large gusts.

The Rev F.2 roll study (<code>revF2_roll.json</code>, seven fin options) gives the roll and yaw effectiveness of the baseline dorsal fin of {{j:base:analysis/revF2_roll.json#options.0.area|m2|2}}: at M1.1 the fin gives <i>C<sub>nβ</sub></i> = {{j:base:analysis/revF2_roll.json#options.0.M1.1.Cn_b_fin|x|2}} and <i>C<sub>lβ</sub></i> = {{j:base:analysis/revF2_roll.json#options.0.M1.1.Cl_b_fin|x|2}} per radian, and an elevon must give {{j:base:analysis/revF2_roll.json#options.0.M1.1.de_per_deg_beta|x|1}}° of deflection per degree of sideslip to cancel the rolling moment. Roll-control authority is thin because the pivoting 38 % chord panels are small, and sideslip is the dominant roll disturbance.

## 16.3 Mission on the P550: racetrack with reheat dash (Rev G.0 history; the Rev G.2 results are in 16.0)

The Rev G.0 mission in PR #80 (commit "Rev G.0 racetrack mission") uses the customengine deck of <code>customengine/decks</code> (P550 = 0.5 × the P1000 deck with reheat at 2000 K, rpm rating, and a Reynolds-loss column; <code>src/ssrc/sixdof/deckengine.py</code>) on the Rev G.0 vehicle file. The guidance is a schedule climb in an orbit to the dash altitude, an accelerate-and-dash leg toward home with reheat lit from Mach 0.75, a deceleration, an idle descent orbit and a stabilised final gate. Four cases were run: 8 and 9 km, each with the full Reynolds loss and with no loss. The dash is held for 5 s after the Mach 1.02 crossing.

::gen p550.sd_profile | Rev G.0 racetrack, full Reynolds loss, 8 km (blue) and 9 km (green): Mach, altitude and ground track. The vehicle accelerates once and the return and descent orbits continue until the tank empties. | analysis/sixdof/revg_profile_traces.json (PR #80)

| Racetrack run (Rev G.0 vehicle, 5.5 kg tank) | Max Mach | Time above M1.02 | Reheat time | Time above 18 kft | Fuel burned | Fuel exhausted at | Dash altitude loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8 km, full Reynolds loss | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.max_M|x|2}} | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.t_M102|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.reheat_s|x|1}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.t_above_18kft|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.burn|kg|2}} | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.events.0.0|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.dash_alt_loss_m|m|0}} |
| 8 km, no loss | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km_noloss.max_M|x|2}} | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km_noloss.t_M102|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km_noloss.reheat_s|x|1}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km_noloss.t_above_18kft|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km_noloss.burn|kg|2}} | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km_noloss.events.0.0|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km_noloss.dash_alt_loss_m|m|0}} |
| 9 km, full Reynolds loss | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.max_M|x|2}} | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.t_M102|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.reheat_s|x|1}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.t_above_18kft|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.burn|kg|2}} | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.events.0.0|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.dash_alt_loss_m|m|0}} |
| 9 km, no loss | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km_noloss.max_M|x|2}} | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km_noloss.t_M102|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km_noloss.reheat_s|x|1}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km_noloss.t_above_18kft|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km_noloss.burn|kg|2}} | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km_noloss.events.0.0|x|0}} s | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km_noloss.dash_alt_loss_m|m|0}} |

**Reading.** (1) The dash works: all four runs exceed Mach 1.02 with the dash altitude loss in the table at {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.dash_alt_loss_m|m|0}} in the 8 km case, so the Boom acceleration rule (altitude not falling more than 10 m below the phase peak) holds in these runs. (2) The Reynolds loss lowers the peak Mach and lengthens the reheat time by a few seconds (compare the full-loss and no-loss rows). (3) The reheat time of {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.reheat_s|x|0}} to {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.reheat_s|x|0}} s is within the 18 s duty of the booked module and well below the 30 s budget (6.10). (4) The fuel is the problem: the mission climbs in an orbit for {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.marks.accel.t|x|0}} s (8 km) and {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.marks.accel.t|x|0}} s (9 km) and the return, descent orbit and final spend the rest, and the tank empties. After fuel exhaustion the aircraft has no thrust; the traces end in a departure (peak angle of attack {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.max_alpha|deg|0}}), which is the unpowered vehicle flying out of the guidance envelope and not a flight-control result. The fuel at the end of the climb orbit is {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.marks.accel.fuel|kg|2}} at 8 km and {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.marks.accel.fuel|kg|2}} at 9 km, so more than half of the tank is gone before the dash starts, against 1.4 to 1.7 kg for a straight climb to altitude in the invention thread's point-mass mission.

**Earlier P550 runs (OPT-C, F.2 airframe, 23.7 kg, 5.0 kg tank, straight climb, no racetrack).** The first P550 flights in PR #80 had the F.2 aerodynamics with the mass reduced by 3.6 kg:

| OPT-C run (analysis/sixdof/optC_F2.json) | Max Mach | Dash time | Reheat time | Burn | Fuel left | Range | Sink at touchdown |
|---|---:|---:|---:|---:|---:|---:|---:|
| 9 km, full Reynolds loss | {{j:sixdof:analysis/sixdof/optC_F2.json#0.maxM|x|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#0.dash_s|x|0}} s | {{j:sixdof:analysis/sixdof/optC_F2.json#0.rh_s|x|0}} s | {{j:sixdof:analysis/sixdof/optC_F2.json#0.burn|kg|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#0.fuel_end|kg|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#0.max_dist_km|x|0}} km | {{j:sixdof:analysis/sixdof/optC_F2.json#0.sink|x|1}} m/s |
| 9 km, no loss | {{j:sixdof:analysis/sixdof/optC_F2.json#1.maxM|x|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#1.dash_s|x|0}} s | {{j:sixdof:analysis/sixdof/optC_F2.json#1.rh_s|x|0}} s | {{j:sixdof:analysis/sixdof/optC_F2.json#1.burn|kg|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#1.fuel_end|kg|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#1.max_dist_km|x|0}} km | {{j:sixdof:analysis/sixdof/optC_F2.json#1.sink|x|1}} m/s |
| 8 km, full Reynolds loss | {{j:sixdof:analysis/sixdof/optC_F2.json#2.maxM|x|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#2.dash_s|x|0}} s | {{j:sixdof:analysis/sixdof/optC_F2.json#2.rh_s|x|0}} s | {{j:sixdof:analysis/sixdof/optC_F2.json#2.burn|kg|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#2.fuel_end|kg|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#2.max_dist_km|x|0}} km | {{j:sixdof:analysis/sixdof/optC_F2.json#2.sink|x|1}} m/s |
| 10 km, full Reynolds loss | {{j:sixdof:analysis/sixdof/optC_F2.json#3.maxM|x|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#3.dash_s|x|0}} s | {{j:sixdof:analysis/sixdof/optC_F2.json#3.rh_s|x|0}} s | {{j:sixdof:analysis/sixdof/optC_F2.json#3.burn|kg|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#3.fuel_end|kg|2}} | {{j:sixdof:analysis/sixdof/optC_F2.json#3.max_dist_km|x|0}} km | {{j:sixdof:analysis/sixdof/optC_F2.json#3.sink|x|1}} m/s |

::gen p550.sd_fuel | Left: fuel remaining at each phase mark of the four racetrack runs (× marks fuel exhaustion). Right: fuel burned and left in the OPT-C straight-climb runs. | analysis/sixdof/revg_profile.json, optC_F2.json (PR #80)

In the straight-climb runs the 9 km full-loss case reaches only Mach 1.05, the tank is empty at touchdown with no reserve, and the distance from the start is 34 to 41 km, which is a range-safety question for the flight-test site (section 24A). The touchdown sink rates (1.9 to 15.5 m/s) show the unstabilised-approach problem remains.

**What the two disagree on.** The invention thread's point-mass mission (REPORT_P550_ROUND3.md) burns 3.13 kg at 8 km with an energy-height climb of 1.42 kg (take-off to Mach 1.05 at 8 km, 75 s, reheat 10 s), against 5.0 to 5.5 kg in the six-DOF: a gap of about 1.7 kg that the invention thread itself lists as unreconciled. The invention thread's tank estimate is 4.5 kg (8 km) to 5.1 kg (9 km); the six-DOF needs more than 5.5 kg on the guidance as flown. The cause is mainly the climb guidance (an orbit climb to altitude takes the times in 16.3 against 56 to 75 s in the point-mass model, hand-typed from REPORT_P550_ROUND3.md) and the descent and return time at idle. Reconciling needs the close-in flight profile on Rev G, which is still running.

## 16.4 Takeoff (Rev F.2 files, Rev G.0 racetrack and OPT-C)

Takeoff is pitch-authority limited. On the Rev F.2 vehicle (canard 0.068 m², mains at 1.72 m) the rotation study gives a liftoff at P50 119 kt, P90 147 kt and P99 176 kt, with ground distance 267 ft (P50) and 384 ft (P90), and no tail strike in 96 draws (hand-typed from sixdof/HANDOFF.md, <code>takeoff_mc_F2.json</code>). The lighter OPT-C aircraft lifts off at {{j:sixdof:analysis/sixdof/optC_F2.json#0.lof_kt|x|0}} kt; the Rev G.0 racetrack lifts off at {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.V_lof|ms|0}} after {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.t_liftoff|x|1}} s on the Rev G.0 vehicle. The earlier F.1 base case was {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.1|kt|0}} after {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.2|x|0}} ft, with levers canard limit 20° ({{j:sixdof:analysis/sixdof/takeoff_study_F1.json#1.1|kt|0}}), canard moment ×1.5 ({{j:sixdof:analysis/sixdof/takeoff_study_F1.json#2.1|kt|0}}) and mains forward to 1.60 m ({{j:sixdof:analysis/sixdof/takeoff_study_F1.json#8.1|kt|0}}). The Rev G gear has the mains moved to 1.67 m (REV_G1.md), which is the gear lever the study identified. The Rev G.0 racetrack liftoff is faster than the 128 kt of the OPT-C run on the same engine; the Rev G.0 run used the Rev G.0 mass and the schedule guidance, and the difference has not been reconciled (listed in 16.7).

::gen prog.takeoff | [Rev F.1 reference] Liftoff speed and ground roll for the base case and the pitch-authority levers. | analysis/sixdof/takeoff_study_F1.json (PR #80)

## 16.5 Landing, margins and failure cases (Rev F.1 and F.2 vehicle; awaiting Rev G rerun)

The F.1 hand-off retuned the landing flare law (target sink −(0.5 h + 0.25), gain 1.4, flare height 10 m) and flew the final on ground track to correct wind drift; the final-approach Monte-Carlo (192 runs on Rev F.2) gives sink P50 0.84 m/s, P90 1.91 and P99 5.4 m/s with 93 % under 2.13 m/s and 97 % inside 12 m of the aim point, and roll-out with brakes at μ = 0.45 a P50 of 1,150 ft and a P90 of 2,760 ft (64 % within 1,500 ft); with a 0.4 m² chute P50 392 ft and P99 552 ft (hand-typed from sixdof/HANDOFF.md, <code>mc_land.json</code> and <code>mc_land_chute.json</code>). The Rev G vehicle carries a smaller 0.31 m² chute (REV_G0.md; the Rev G.1 booking is 0.22 kg) and a lighter, faster-flying P550 aircraft, so these results do not transfer; the full-mission landing arrives at the final gate unstabilised (200 m/s at 1,400 m in the F.2 mission) and the Rev G.0 racetrack never reached it.

At the takeoff condition the pitch loop (Rev F.1 file) has a phase margin of {{j:sixdof:analysis/sixdof/margins.json#0.pitch.PM_deg|deg|0}}, an upward gain margin of {{j:sixdof:analysis/sixdof/margins.json#0.pitch.GM_up_dB|x|1}} dB and a peak sensitivity of {{j:sixdof:analysis/sixdof/margins.json#0.pitch.Ms|x|2}}; the Rev F.2 note gives approach gain margins of only 4.5 to 5.2 dB, below the 6 dB target. The lateral loop has a gain margin of {{j:sixdof:analysis/sixdof/margins.json#0.lat.GM_up_dB|x|1}} dB and peak sensitivity {{j:sixdof:analysis/sixdof/margins.json#0.lat.Ms|x|2}}.

::fig sixdof:sixdof/figs/mc.png | [Rev F.1 reference] Landing Monte-Carlo outcomes. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/resp.png | [Rev F.1 reference] Step responses. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/pm.png | [Rev F.1 reference] Phase margin across the envelope. | sixdof/ (PR #80)
::gen prog.fail | [Rev F.1 reference] The injected failure cases at the dash and approach conditions and whether the aircraft departs. | analysis/sixdof/failures.json (PR #80)

Of the 19 injected failures (10 at the Mach 1.1 dash, 9 on approach) six depart (counted from the figure): pitch-gyro loss at the dash and on approach, roll-gyro loss at the dash, a right-elevon hardover at the dash, a frozen alpha vane on approach and an engine flameout on approach. There is no failure detection and isolation (FDI). The P550 vehicle adds failure cases the Rev F files cannot show: a reheat flame-out or blow-out at the dash (thrust drops to dry, Mach falls back through the drag step, 6.10), a nozzle stuck in wet (surge) and an overspeed from the rating; each is a thrust-step case for the SAS and none has been flown in the six-DOF.

## 16.6 High-altitude dash on the F.2 airframe (comparison)

For context, the F.2 airframe with the P1000, flown at 7, 8 and 9 km with a 4.1 kg tank (OPT-A in PR #80), reaches Mach 1.22, 1.39 and 1.52 with 26, 36 and 44 s above Mach 1.02 and 29 to 37 km from the start; the dash Monte-Carlo on that vehicle with the PR #82 thrust prior (48 runs per altitude) gave P(at least 5 s above Mach 1.02) of 98, 100 and 100 % at 7, 8 and 9 km (hand-typed from sixdof/HANDOFF.md, <code>highalt_F2.json</code>, <code>mc_dash_highalt.json</code>). That is a different engine and thrust prior from the P550 Monte-Carlo of section 12; it is not comparable to {{g.pdash.1p05.h8}} at 8 km.

## 16.7 Open items

::open Awaiting rerun at rc7: SAS margins, step responses, linear modes and the injected failure cases (16.2, 16.5) use the Rev F.1 and F.2 vehicle files. The rc6 runs (16.0) fly the rc6 vehicle on the G2E CG curve; the rc7 bill ({{rc5.bill_c01}} incl. C01, fuel {{g2c.tank}}) is not itself in a six-DOF run. Not yet re-flown at the rc6 CG: the dash matrix (trim drag), the fin Dutch roll at CG 1.55 and 1.582 m, the go-around from 25 m, and the lateral retune (moderate turbulence 5 of 11).
::open Rev G.0 history: the first racetrack runs (16.3) exhausted the 5.5 kg tank; the later G.2 report (16.0) closes the mission at 4.2 to 4.4 kg burned with the 20 s burn limit and corrected guidance, but 3 of 24 earlier-guidance runs did not land and there was no go-around logic then (REV_G2F_PREP.md risk 6). A glide or engine-off return policy (relight limit of the P550 not published) is open.
::open Conflict, mission fuel: three burn Monte Carlos on different drag and CG bases: P50 / P90 / P99 4.71 / 5.37 / 5.69 kg (earlier, drag factor 0.95 to 1.15, sixdof/HANDOFF.md), 4.26 / 4.92 / 5.24 kg (REV_G2_RC6.md 21:45Z) and 3.98 / 4.70 / 5.15 kg (rc6_mc_fuel.json, 60 runs, used at rc7). The fuel load of {{g2c.tank}} rests on the last; its CG basis (the sim default table, DXCG shift) is flagged in the six-DOF HANDOFF. History list: 3.13 kg (invention point-mass, 8 km), 4.5 kg tank (invention), 5.0 to 5.5 kg (six-DOF, G.0), 5.5 kg booked in G.0 and G.1, 4.43 + 0.15 + 0.30 kg at rc2c; the tank volume closure (6.44 L for 5.0 kg against 4.74 L at 3 mm wall; REV_G2_SOURCE_CONFLICTS.md) is section 15.
::open Conflict, liftoff speed (history): {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.V_lof|ms|0}} (Rev G.0 racetrack) against 128 kt (OPT-C) and 105 to 111 kt (invention model); the rc2c six-DOF gave 119 / 127 kt (P50 / P90) at the old CG; at rc6 (CG 1.40 m, canard +15 deg, nose leg +60 mm) it is 121 / 126 / 130 kt.
::open Reheat duration in the six-DOF is {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.reheat_s|x|0}} to {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.reheat_s|x|0}} s (full Reynolds loss), against the 30 s budget of the customengine study and the 18 s of the lighter module.
::open Dash criterion: the rc2c tests ran to k 1.22 (break-even k about 1.25 at 8 km, REV_G2_RC2.md, history); at rc7 the drag is the CFD 409 N plus a 10 N tail term (k about 1.025) and the dash probability is {{rc5.dash.a.mid}} (section 12). Go-around: decision height 25 m or more; a stuck-open nozzle gives 0.44 of dry thrust at takeoff so there is no full-weight go-around without a reclosable nozzle (+0.10 to 0.15 kg).
::open SAS canard authority: the plant canard moment C<sub>mδ</sub> was 8 times below the CFD value in the original hand-off (the sim itself uses the CFD value); the SAS gains and margins must be re-derived once reconciled. Yaw (Kr) feedback destabilises the nonlinear loop above Mach 0.4 and is switched off there. No FDI or redundancy is modelled.
::open Assumed inputs: servo bandwidth 100 rad/s, spool lags, sensor noise, C<sub>l</sub> and C<sub>n</sub> above Mach 1.1, the alpha-table fade between Mach 0.3 and 0.9, and the Reynolds loss and reheat deck (customengine, not validated) are assumed. The autopilot is a test harness, not flight software.
::open CFD for Rev G and CAD on Rev G (inertia, CG and the engine bay) are still running; the six-DOF mass table scales the F.2 inertia (OPT-C) or uses the G.0 bill (racetrack) and must be regenerated when they finish.
