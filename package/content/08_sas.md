---
id: sas
num: 8
title: Flight control and stability augmentation
group: Flight
status: draft
basis: F2
blurb: Short-period and Dutch-roll theory, rate feedback, loop shaping, gain and phase margins, servo lag and rate limits, backlash, alpha limiter and the six-DOF failures that do not close.
chapters: [sas]
links: [sc, avionics, sixdof]
reqs: [R3]
---
::key Short-period damping, open loop, M1.1 | {{j:base:analysis/revF2_eval.json#stab.1.1.sp_zeta|x|2}}
::key Dutch-roll damping, open loop, M1.1 | {{j:base:analysis/revF2_eval.json#stab.1.1.dr_zeta|x|2}}
::key Worst pitch gain margin (landing point) | {{j:base:analysis/sas/linear_checks.json#points_150.2.A.plants.nom.GM_up_dB|x|1}} dB
::status <b>Rev F.2 reference text and numbers; Rev G.2 rc8 six-DOF findings are in 8.0, the flight-critical pitch SAS requirement in 8.0a and the reheat, engine-failure and canard-jam flight-code requirements in 8.0b; the landing elevon reflex R5 (PR #145) is in 8.0, 8.0b and the landing bullet.</b> The airframe is unaugmented-unacceptable: at M1.1 the open-loop short-period damping is {{j:base:analysis/revF2_eval.json#stab.1.1.sp_zeta|x|2}} (Level 1 needs 0.35 or more) and the Dutch roll {{j:base:analysis/revF2_eval.json#stab.1.1.dr_zeta|x|2}} (needs 0.19). The Rev E.4 SAS closes pitch and lateral loops with positive margins in the linear model (pitch gain margin at least {{j:base:analysis/sas/linear_checks.json#points_150.2.A.plants.nom.GM_up_dB|x|1}} dB, phase margin at least 51° over 17 points), but that design predates Rev F. The six-DOF simulation on Rev F shows departures in every failure case run, an 8x discrepancy between the SAS plant and CFD canard moment, a destabilising yaw-rate term above M0.4 and a landing flare that does not close. Do not read the linear margins as flight clearance; no linear rerun exists on rc8.

::key G.2 open-loop short-period ζ at takeoff / landing (rc1 chain) | {{j:base:analysis/revG2R_results.json#sas_long.0.open.zeta|x|2}} / {{j:base:analysis/revG2R_results.json#sas_long.1.open.zeta|x|2}}; closed loop {{j:base:analysis/revG2R_results.json#sas_long.0.closed.zeta|x|2}} / {{j:base:analysis/revG2R_results.json#sas_long.1.closed.zeta|x|2}}
::key G.2 open-loop Dutch-roll ζ at landing / dash (3 km, M1.1) | {{j:base:analysis/revG2R_results.json#sas_lat.1.open.dr_zeta|x|3}} / {{j:base:analysis/revG2R_results.json#sas_lat.6.open.dr_zeta|x|3}} (rc1 chain); six-DOF dash 0.108 with four fins, 0.089 up fins only (REPORT_REVG_SIXDOF.md)
::key G.2 six-DOF dash lateral loop margins | phase margin 29°, gain margin 4.0 dB: below the 45° and 6 dB targets (REPORT_REVG_SIXDOF.md, hand-typed)

## 8.0 Rev G.2 rc8: what applies and what has been rerun

The control law, its theory and the loop-shaping method below are unchanged. What changed is the plant and the mission rules: wing 0.20 m² (2.15 ft²), canard 0.068 m² (0.73 ft²), fuselage 2.57 m (8.43 ft), fixed 235 mm (9.3 in) up fins only, **no rudders** (yaw damping by differential elevon; first flights only in crosswind of 5 m/s (10 kt) or less), an 8 to 12 degree alpha limiter, dash Mach 1.05 at 8 km (26,250 ft) with q capped at 28 kPa, a 20 s burn, and the wing-root main gear under the d3h6 fairing (section 11C), which adds a nose-up moment and lowers lift. The newest linear stability and control run is the Rev G.2 rc1 chain (<code>analysis/revG2R_*.json</code>, bill 24.07 kg; the rc8 bill is {{rc5.bill_c01}} incl. C01). **No linear SAS rerun exists on rc8**: the rc8 evidence is the six-DOF rerun (PR #132, <code>sixdof_g/REPORT_RC8_SIXDOF.md</code>), which closes the loop in simulation but is plant-only for the gear fairing increments, so the SAS trim model does not know about them yet (PR #134 open item 3). The tables in 8.5 onward are the Rev F.2 runs (<code>analysis/revF2_sas_sim.json</code>) and the Rev E.4 17-point margin table, labelled below.

Six-DOF findings that apply to rc8 (hand-typed from the reports named, 24 paired draws per point, so intervals are wide):

- <b>Dash:</b> with the booked gear drag plus the 10 N carry (DRAGN 30 N) and the d3h6 lift and moment increments (dCL −0.031, dCm +0.0062 at Mach 1.05), hold Mach 1.02 for 5 s and land is 24 of 24. Trim alpha is about 1.2° (0.6° without the fairing), canard 1.6° median against about 8° of authority, trim drag 5.6 N (1.3 lbf). The dash is flat to about +40 N of extra drag (23 of 24) and falls to 17 of 24 at +85 N; failures are the 20 s reheat limit expiring, not a control problem (section 11C.3).
- <b>Landing (final, PR #145):</b> approach at 72 m/s (140 kt) with minimal flare, brake chute at touchdown, light turbulence only (1.0 kg landing reserve). Over 48 draws 35 land inside limits with no fairing and 28 with the fairing as is (P90 sink 1.40 against 3.80 m/s, 4.6 against 12.5 ft/s). A 5° trailing-edge-down elevon reflex on final and flare (R5, cap 8°) gives **41 of 48** and P50 / P90 sink 0.71 / 1.08 m/s (2.3 / 3.5 ft/s); the elevon peaks at 12 of 20°, and if the reflex fails to deploy the landing is the 28 of 48 case. Final CFD increments at 126 kt (65 m/s): alpha 6° dCL −0.0279, dCm +0.0128; alpha 10° −0.0308 and +0.0195; the nose-up moment is 2.1 to 3.1 times the Mach 1.05 value and is for the stowed-gear fairing, not the wheel-down shape. The earlier statement that a 14° limiter lowers touchdown speed to about 120 kt is not the rc8 landing case.
- <b>Takeoff:</b> canard +15° and nose leg +60 mm (2.4 in), liftoff about 126 kt: 119 / 122 / 124 kt at P50 / P90 / P99 with the fairing against 122 / 126 / 126 kt without, so takeoff is not hurt. Roll 318 to 359 ft (97 to 109 m) and no tail strike in 16 runs of the G.2 set (64 more pending).
- <b>Reheat and engine failures:</b> flight-code rules R1 to R4 are in 8.0b and the landing elevon reflex R5 in 8.0. Reheat flameout with abort to idle lands 8 of 8; core loss at the dash lands 0 of 8.
- <b>Stuck-open nozzle (G.2 interim, not rerun on rc8):</b> dry thrust ×0.44 to 0.73; with throttle gains ×2.2 landing is as good (34 of 48 inside limits); forced go-around at 14 m (46 ft) with the nozzle open reaches a minimum altitude P50 5.6 m (worst 1.2 m), so a decision height of 25 m (82 ft) or more is required.
- <b>Dash lateral loop (G.2 interim, not rerun on rc8):</b> phase margin 29° and gain margin 4.0 dB at the dash, already below the 45° and 6 dB targets; dash Dutch-roll damping 0.089 (nominal) or 0.079 (pessimistic) on up fins only against 0.108 with four fins; 30° bank step sideslip 0.43 to 0.50°. Fin-load peak scatter is 16 to 18 % of the mean, and 8 % is not achievable with the SAS (no rudder: a gust sideslip cannot be controlled), which is why first flights are limited to light crosswind.

### 8.0a Rev G.2 rc8: the pitch SAS is flight-critical

<b>Why.</b> The landing CG (1.573 to 1.594 m) is 0.03 to 0.05 m aft of the low-speed neutral point (1.544 m core, 1.556 m with the d3 gear; section 7.0a, PR #95 addenda), so the unaugmented airframe is neutral to slightly unstable in pitch at landing (static margin about −3.5 % to −10 % MAC, arithmetic on the quoted values). These neutral-point values predate the d3h6 fairing; its nose-up increment in the final CFD (above) moves the balance and has not been folded into them. Without feedback a pitch divergence grows on the time scale of the open-loop unstable root, so a SAS failure at landing is a loss-of-control case, not a handling downgrade. This is risk R25 in section 21 (score 15) and it adds to R08 (failure departure) and R07 (plant moment mismatch).

<b>What the six-DOF shows</b> (rc6 files counted from branch origin/claude/project-thread-l8rgy8, analysis/sixdof/revg_landing_rc6_f1_cg0.011, .019, .032.json; rc8 counts from PR #132): with the SAS closed, 22 of 24 landings are inside limits at CG 1.573, 1.581 and 1.594 m alike in the rc6 set (touchdown P50 about 140 kt, roll P50 about 465 ft (142 m) with the chute), so no cliff appears in that CG range; the rc8 set with light turbulence gives 35 of 48 without the fairing, 28 of 48 with it as is and 41 of 48 with the elevon reflex (final increments). The cg0 and a12 variants pass 10 and 8 of 24, and REV_G2_RC7.md records that 8 to 10 of 24 pass without the 0.45 kg landing reserve, so the reserve must remain after approach. Takeoff at CG 1.40 m works with the canard at +15° and the nose leg +60 mm (section 7.0a).

<b>Gate: bench BT-03.</b> The servo bandwidth bench (avionics BENCH_TESTS.md, BT-03: chirp 0.5 to 30 Hz, 1° at the surface) passes at −3 dB of at least 60 rad/s (9.5 Hz) with phase lag under 45° at 10 Hz, target 150 rad/s. The source conflict on the bandwidth the loops need (SAS chapter 60 rad/s and 24 Hz, six-DOF 100 rad/s, earlier text over 100 rad/s) is still open, so the pass value for a flight-critical loop is not frozen: it is to be set from the six-DOF landing run at the worst CG, not from the 60 rad/s bench criterion alone. BT-03 must pass before the first flight; no flight-critical sensor or actuator single-point failure is yet covered (R08). The servo back-drive test is also open.

<b>Yaw.</b> The rc6 bill briefly carried 235 mm fins with a rudder yaw damper; rc8 has fixed up fins and no rudders, so yaw damping comes from differential elevon and the Dutch-roll results in the table below are F.2 and rc1-chain runs that have not been repeated on the rc8 plant.

### 8.0b Rev G.2 rc8: flight-code requirements for reheat, engine failure and canard jam

Source: <code>avionics_f/G2_RC8_SAS_REQUIREMENTS.md</code> (PR #134, DRAFT REV B, PROVISIONAL, 2026-12-23), which supersedes item F1 of the rc7 requirements and leaves the other rc7 items standing. Thresholds marked ASSUMED are starting values for six-DOF and hardware-in-the-loop (HIL) tuning, not results. Propulsion-side detail is in 6.0b.

| Item | Requirement | Result so far |
|---|---|---|
| R1 reheat light-off | light-off at Mach 0.95 (accept 0.90 to 0.95, never above); 20 s burn limit enforced in the engine controller; spark at about 50 % fuel for 1 s; light confirmed within 1.5 s or counted as flameout; abort the dash if the limit expires without Mach 1.02 held 5 s | at +85 N, 18/24 at Mach 0.95 against 9/24 at Mach 0.975; expiry abort not yet simulated |
| R2 reheat flameout | detect (EGT fall over 150 K in 0.5 s or acceleration step over 0.08 g, ASSUMED) within 0.7 s; reheat fuel off, nozzle dry, idle, no relight above Mach 0.90, return | 8/8 land with the rule, 1/8 without; touchdown offset up to 18 m (59 ft) on 3 of 8 against a 12 m limit |
| R3 core loss at the dash | detect RPM below idle −10 % and falling for 0.3 s; glide speed not below 72 m/s (140 kt); energy gate; no turn below 72 m/s; bank at most 25° below 1,000 m (3,280 ft); final turn complete above 500 ft and 1.5 km (4,900 ft) out; alpha limiter active | **0/8 land today**; the pattern is a requirement, not a result; validation list (8 draws, then 24 with 20/24 pass, failure-time sweep, windmill drag ±30 %, wind to 10 m/s, HIL, surrogate flight) not done |
| R4 canard jam | detect command-to-encoder error over 2° for over 50 ms (detection ≤ 100 ms); drive the healthy panel to the jammed angle, cut nz feedback to 30 %, elevon-only pitch, alpha limiter reduced | landing case 22/24 at jam from 5 s with nz cut to 30 %; dash-phase jam (q 27 to 28 kPa, canard trim 2.5 to 3.6° of about 8°) not simulated |

The controller must export RPM, EGT, nozzle position and fuel flow over CAN or serial (ASSUMED for the P550 ECU and the ABM controller). No mass change, no cost line; HIL runs and a dead-stick surrogate flight are test-plan items (section 24). Power is unchanged (29.4 Wh of 37.2 Wh on pack A, enough for a 400 s glide and landing of about 9 Wh, to be checked against the gear-rail shed rule).

| Quantity | Rev G.2 rc1 chain | Rev F.2 chain (reference) |
|---|---|---|
| Open-loop short-period ζ, takeoff | {{j:base:analysis/revG2R_results.json#sas_long.0.open.zeta|x|2}} | {{j:base:analysis/revF2_results.json#sas_long.0.open.zeta|x|2}} |
| Closed-loop short-period ζ, takeoff | {{j:base:analysis/revG2R_results.json#sas_long.0.closed.zeta|x|2}} | {{j:base:analysis/revF2_results.json#sas_long.0.closed.zeta|x|2}} |
| Open-loop Dutch-roll ζ, landing | {{j:base:analysis/revG2R_results.json#sas_lat.1.open.dr_zeta|x|3}} | {{j:base:analysis/revF2_results.json#sas_lat.1.open.dr_zeta|x|3}} |
| Closed-loop Dutch-roll ζ, landing | {{j:base:analysis/revG2R_results.json#sas_lat.1.closed.dr_zeta|x|2}} | {{j:base:analysis/revF2_results.json#sas_lat.1.closed.dr_zeta|x|2}} |
| Open-loop Dutch-roll ζ, 3 km M1.1 | {{j:base:analysis/revG2R_results.json#sas_lat.6.open.dr_zeta|x|3}} | {{j:base:analysis/revF2_results.json#sas_lat.6.open.dr_zeta|x|3}} |
| Closed-loop Dutch-roll ζ, 3 km M1.1 | {{j:base:analysis/revG2R_results.json#sas_lat.6.closed.dr_zeta|x|2}} | {{j:base:analysis/revF2_results.json#sas_lat.6.closed.dr_zeta|x|2}} |

The rc1 chain's closed-loop Dutch-roll damping at M1.1 and M1.2 (3 km) is much higher than at the other points in the file; this is how the chain tuned those cases and is not a finding. The nonlinear six-DOF margins above (29°, 4.0 dB) are the better indicator and show the dash lateral loop is thin.

::fig sixdof:sixdof/figs/resp.png | Six-DOF thread: dash and landing response of the controlled vehicle (Rev F.1 database; G.2 runs are tabulated above). | sixdof/ (PR #80)

## 8.1 Why augmentation is needed

A delta with a canard flying at M1.1 has high static margin, which gives a high short-period frequency (<i>ω<sub>sp</sub></i> = {{j:base:analysis/revF2_eval.json#stab.1.1.sp_wn|x|0}} rad/s at M1.1, {{j:base:analysis/revF2_eval.json#stab.0.3.sp_wn|x|1}} rad/s at M0.3 from the F.2 evaluation) but very little damping, because pitch damping <i>M<sub>q</sub></i> of a small, short-coupled vehicle is weak. The tip fins give a Dutch roll that is barely damped at the dash and unstable at landing (Rev E.4: open-loop Dutch-roll damping −0.18 at landing with 15 % fuel, hand-typed from the SAS chapter). The control surfaces are canard and elevons only (no rudder: the up-fin root is 4.8 mm thick), driven by Volz DA 26 and ServoMax-class servos.

## 8.2 Short-period and Dutch-roll theory

The longitudinal short-period approximation holds speed constant and keeps angle of attack α and pitch rate <i>q</i> [@Etkin; @StevensLewis]:

$$ \begin{Bmatrix}\dot\alpha\\ \dot q\end{Bmatrix}=\begin{bmatrix}Z_\alpha & 1\\ M_\alpha & M_q\end{bmatrix}\begin{Bmatrix}\alpha\\ q\end{Bmatrix}+\begin{Bmatrix}Z_\delta\\ M_\delta\end{Bmatrix}\delta, \quad \omega_{sp}^2\approx -(M_\alpha+Z_\alpha M_q), \quad 2\zeta_{sp}\omega_{sp}\approx-(Z_\alpha+M_q) $$

With <i>M<sub>α</sub></i> = −<i>qS c̄ C<sub>mα</sub></i>/<i>I<sub>yy</sub></i> (static margin), <i>M<sub>q</sub></i> from the pitch-damping derivative, and the control power <i>M<sub>δ</sub></i> = <i>qS c̄ C<sub>mδ</sub></i>/<i>I<sub>yy</sub></i>. Because the surface effectiveness is proportional to dynamic pressure <i>q</i>, loop gain scales with <i>q</i> and the SAS gains are scheduled as 1/<i>q</i> on 11 Mach nodes. The Dutch-roll pair follows from the lateral-directional equations,

$$ \omega_{dr}^2\approx N_\beta, \qquad 2\zeta_{dr}\omega_{dr}\approx -\left(N_r + Y_\beta\right), \qquad N_\beta=\frac{qSb\,C_{n\beta}}{I_{zz}} $$

so the fin-driven <i>C<sub>nβ</sub></i> sets frequency ({{j:base:analysis/revF2_eval.json#stab.1.1.dr_wn|x|0}} rad/s at M1.1) and the weak yaw damping <i>N<sub>r</sub></i> sets the poor damping. At low speed the dihedral term <i>C<sub>lβ</sub></i> couples roll into yaw, which the lateral law exploits (yaw rate passed through the dihedral coupling to differential elevon).

## 8.3 Rate feedback and the root locus

Pitch-rate feedback δ = −<i>K<sub>q</sub></i> <i>q</i> adds damping to the short period. For the reduced plant, the closed-loop characteristic polynomial is

$$ s^2 + \left(2\zeta\omega + K_qM_\delta\right)s + \omega^2 + \ldots, \qquad \zeta_{cl}\approx\zeta_{ol}+\frac{K_q M_\delta}{2\,\omega_{sp}} $$

(the additional term involving <i>Z<sub>α</sub></i> is neglected here). With the servo lag, the loop transfer function is <i>L</i>(<i>s</i>) = <i>K</i> <i>s</i> / (<i>s</i>²+2ζω<i>s</i>+ω²) · <i>w<sub>a</sub></i>/(<i>s</i>+<i>w<sub>a</sub></i>), where the pole at <i>w<sub>a</sub></i> is the actuator and the zero at the origin is the rate gyro path. The locus below is computed from the F.2 short-period constants and the servo pole of the six-DOF sim; the gain is normalised (it lumps <i>K<sub>q</sub>M<sub>δ</sub></i>).

::gen struct.sas_locus | Root locus of pitch-rate feedback with a servo lag at M1.1. The short-period pair is pulled left, the servo pole moves in and the pair bends toward vertical asymptotes at about −(2ζω+w_a)/2; the ideal loop stays stable but the crossover rises with gain. | analysis/revF2_eval.json, analysis/revF2_sas_sim.json; computed here

The locus shows the design trade directly: damping is bought with gain until the pair is near the asymptote, after which more gain only raises the crossover frequency. In the ideal loop (no delay) it never goes unstable, so the real limits are the ones the ideal model leaves out: the 7.7 ms latency, the notch lag, the servo rate and torque limits and the structural mode at fuselage 1B. The servo pole position sets the maximum useful gain through those phase losses. The thread states, for the re-tuned gains, that a servo bandwidth of about 10 Hz (60 rad/s) is the requirement and 24 Hz (150 rad/s, second order, damping 0.7) is comfortable; the 150 rad/s value is an assumption pending the avionics bench test.

## 8.4 Loop shaping, gain margin, phase margin, sensitivity

The loop is broken at the actuator command, with all other loops closed. With the open-loop transfer function <i>L</i>(<i>s</i>), the sensitivity and complementary sensitivity are

$$ S=\frac{1}{1+L}, \qquad T=\frac{L}{1+L}, \qquad M_s=\max_\omega|S(j\omega)|, \qquad GM=\frac{1}{|L(j\omega_{180})|}, \qquad PM=180^\circ+\angle L(j\omega_c) $$

[@SkogestadPostlethwaite; @Nelson]. The specification used by the thread is GM ≥ 6 dB and PM ≥ 45° at the actuator command break point, both for gain reduction (the gain-down margin, which is infinite for these plants) and for gain increase (gain-up margin), with Level 1 handling targets from MIL-F-8785C of short-period damping ≥ 0.35 (target 0.6) and Dutch-roll damping ≥ 0.19 (target 0.25) [@MIL1797]. The Bode form of the normalised loop is:

::gen struct.sas_bode | Bode plot of the normalised pitch-rate loop at M1.1 with the servo lag; crossover and phase margin annotated. Illustrative gain, not the flight gain set. | analysis/revF2_eval.json, analysis/revF2_sas_sim.json; computed here
::fig sixdof:sixdof/figs/bode.png | Six-DOF thread: loop Bode plot of the Rev F.1 control law. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/pm.png | Six-DOF thread: phase margin against Mach. | sixdof/ (PR #80)

Each pitch node is a **robust** design: one gain set that meets spec for a static-margin family from 10 points below to 15 points above the worst-CG plant at that Mach, optimised by differential evolution on the worst member. Results from the Rev E.4 plant at all 17 flight points:

::gen struct.sas_margins | Gain-up margin and phase margin of the scheduled pitch law at 17 flight points, 24 Hz servo, nominal plant (Rev E.4). | analysis/sas/linear_checks.json (stale: Rev E.4 plant)
::fig base:docs/sas/figures/fig5_1_margins_vs_mach.png | [Rev E.4] Margins against Mach on the dense sweep with worst-CG plants and scheduled gains. | docs/sas/ (stale)
::fig base:docs/sas/figures/fig5_2_servo_bandwidth.png | [Rev E.4] Worst margin against servo bandwidth, gains re-tuned at each. | docs/sas/ (stale)
::fig base:docs/sas/figures/fig5_4_gain_schedule.png | [Rev E.4] Gain schedule against Mach. | docs/sas/ (stale)

The worst gain-up margin is at the landing approach (M0.28) where the plant is closest to neutral stability; the 5th-percentile gain-up margin of the Monte-Carlo with perturbed derivatives falls to {{j:base:analysis/sas/linear_checks.json#mc.1.GMup_p5|x|1}} dB at that point (probability of meeting the full specification {{j:base:analysis/sas/linear_checks.json#mc.1.P_spec|pct|0}}, relaxed specification {{j:base:analysis/sas/linear_checks.json#mc.1.P_relaxed|pct|0}}). The approach is the thin margin.

## 8.5 Actuator lag, rate limit and backlash (rate-limit sim: Rev F.2)

The servo is modelled as a second-order lag with a rate limit and a torque-limited authority (canard authority falls with dynamic pressure, canard 3.1° at 52 kPa and 1.9° at 86 kPa; hand-typed from the SAS chapter, Rev E.4). Non-servo latency is 7.7 ms (gyro filter 2.0, loop 2.5, PWM 3.0, wire 0.2). A fixed delay or lag τ costs phase at the crossover frequency ω<sub>c</sub>:

$$ \Delta\phi \approx -\omega_c\left(\tau_{delay}+\frac{1}{w_a}\right)\ \text{rad} $$

so a crossover of 20 rad/s with 7.7 ms of delay and a 150 rad/s lag costs about 8.8° + 7.6° ≈ 16°. A 59 Hz notch for the fuselage first bending mode sits in every command path (it adds further lag; section 10 requires the fuselage mode ≥ 60 Hz or a notch). Backlash is checked with the describing function: free-play of the hinge produces a limit cycle if the linear loop has a phase margin lower than the describing-function phase lag of the backlash at the amplitude of interest. The linear screen would allow only 0.05° against a PM of 10.6° at the supersonic dash (hand-typed from the canard chapter), but the SAS thread's time-domain runs with PD supersonic law tolerate the 0.5° data-sheet backlash with no limit cycle at M1.1; free-play results of all 16 (law × amplitude) runs show no divergence (amplitudes of order 1e-9 in the table). That is a verification item for the bench, not a closure.

The nonlinear step response of the rate-limited actuator is checked in a short sim for 2° alpha disturbance:

| Case | Servo pole (rad/s) | Peak deflection | Peak rate at 400°/s limit | Peak rate at 150°/s limit | Settled |
|---|---|---|---|---|---|
| M0.3 landing | {{j:base:analysis/revF2_sas_sim.json#0.servo_wa|x|0}} | {{j:base:analysis/revF2_sas_sim.json#0.peak_defl_deg|deg|1}} | {{j:base:analysis/revF2_sas_sim.json#0.peak_rate_dps|x|0}}°/s | {{j:base:analysis/revF2_sas_sim.json#1.peak_rate_dps|x|0}}°/s | yes |
| M0.95 | {{j:base:analysis/revF2_sas_sim.json#2.servo_wa|x|0}} | {{j:base:analysis/revF2_sas_sim.json#2.peak_defl_deg|deg|1}} | {{j:base:analysis/revF2_sas_sim.json#2.peak_rate_dps|x|0}}°/s | {{j:base:analysis/revF2_sas_sim.json#3.peak_rate_dps|x|0}}°/s | yes |
| M1.1, 16.4 kft | {{j:base:analysis/revF2_sas_sim.json#4.servo_wa|x|0}} | {{j:base:analysis/revF2_sas_sim.json#4.peak_defl_deg|deg|1}} | {{j:base:analysis/revF2_sas_sim.json#4.peak_rate_dps|x|0}}°/s | {{j:base:analysis/revF2_sas_sim.json#5.peak_rate_dps|x|0}}°/s | yes |

A 150°/s rate limit binds only at the dash (peak demand {{j:base:analysis/revF2_sas_sim.json#4.peak_rate_dps|x|0}}°/s unlimited), where it still settles. The Volz DA 26 is rated at 200°/s, the ServoMax20HD at 242°/s (source: SAS chapter).

## 8.6 Alpha limiter

The design limits angle of attack between 8° and 12° (soft limit by blending in a pitch-rate-to-alpha-error term, hard limit as a surface-deflection and command clamp) so the canard never stalls and the tail does not scrape on rotation. At approach the available flare authority and the alpha limit interact: the six-DOF thread found that approach at 8° of alpha left no flare authority, so the flare law was retuned (flare target sink −(0.5 <i>h</i> + 0.25), gain 1.4, flare height 10 m). The F.1 landing flare gave 7 m/s sink even with fuel; touchdown pitch was 3° against 8° on Rev E.6 (hand-typed from the six-DOF handoff). That flare law is superseded: the rc8 landing uses a minimal flare at 72 m/s (140 kt) and the limiter is exercised in the rc8 six-DOF (8.0), with the d3h6 fairing loss recovered by the 5° elevon reflex (R5) rather than by a flare retune. The limiter is **not verified in the Rev F nonlinear simulation**, and there is no bench or flight evidence.

## 8.7 Six-DOF findings that do not close

From the six-DOF thread (PR #80 handoff, hand-typed, Rev E.6/F.1 geometry; the rig and flight-test tables are the real check):

- Pitch authority: liftoff is canard-torque limited at 152 kt and 397 ft at F.1. Raising the canard limit to 20° gives 138 kt, a 1.5x canard moment 125 kt.
- The SAS plant has a canard pitching-moment derivative 8x below the CFD value (the sim uses CFD). The Rev E.4 linear margins therefore need rerunning with the CFD derivative.
- A yaw-rate (K<sub>r</sub>) term destabilises the nonlinear loop above M0.4, so it is switched off there; dash Dutch-roll damping is 0.14 to 0.19 open loop in the sim against {{j:base:analysis/revF2_eval.json#stab.1.1.dr_zeta|x|2}} in the F.2 evaluation.
- Failures that depart: pitch-gyro loss, frozen alpha vane on approach, flameout at approach or at dash start, roll-gyro loss at dash, elevon hardover at dash. No fault detection is modelled.
- Landing Monte-Carlo (n = 48): 71 % inside limits; roll-out P50 1,190 ft (363 m) with brakes, 374 ft (114 m) with the 0.4 m² chute.

::fig sixdof:sixdof/figs/resp.png | Six-DOF thread: dash and landing response of the controlled vehicle. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/fail.png | Six-DOF thread: failure-case traces. | sixdof/ (PR #80)
::fig base:docs/sas/figures/fig5_5_scenarios.png | [Rev E.4] SAS scenario responses. | docs/sas/ (stale)
::fig base:docs/sas/figures/fig5_6_roll_authority.png | [Rev E.4] Roll authority of split elevons. | docs/sas/ (stale)

::open The SAS is flight-critical at landing (R25): fault detection, redundant rate sensing and the single-point failure cases must be designed and tested; the pass bandwidth for BT-03 is not frozen.
::open Source conflict (servo bandwidth): the SAS chapter says about 10 Hz (60 rad/s) is enough with re-tuned gains and assumes 24 Hz; the six-DOF sim assumes 100 rad/s; the earlier text of this section required more than 100 rad/s at a 50 rad/s short period. No bench measurement exists; avionics bench test decides.
::open Source conflict (Dutch roll): F.2 evaluation open-loop dash Dutch-roll damping {{j:base:analysis/revF2_eval.json#stab.1.1.dr_zeta|x|2}} against 0.14 to 0.19 in the six-DOF sim and a 0.19 specification; different plant (tip-fin variant, CFD derivatives).
::open Reconcile the SAS plant canard moment with CFD (8x low), then rerun the linear margins on the rc8 plant (elevon yaw damper, no rudder, d3h6 fairing increments, landing CG aft of the neutral point) and the BT-03 bandwidth (the Rev E.4 17-point table is stale; no linear SAS rerun exists on G.2 rc8). The dash lateral loop (29°, 4.0 dB) is below target and needs a gain-schedule or sideslip-limiter decision.
::open Elevon reflex R5 is not yet built or bench-tested. Final CFD: alpha 6° dCL −0.0279, dCm +0.0128; alpha 10° −0.0308 / +0.0195 at 126 kt; landing 28/48 as is, 35/48 with no fairing and 41/48 with the reflex (P90 sink 3.80, 1.40 and 1.08 m/s); servo and hinge load at 8° open; Mach 1.05 dCL −0.031, dCm +0.0062. The alpha limiter value (8 to 12°) is not frozen, and the flare law of the F.1 text (7 m/s sink) is superseded; the rc8 landing uses the R5 reflex, with the alpha limiter kept at 12° (13 and 14° gave no benefit).
::open Sideslip held by split elevons at M0.9 to 1.3 is 0.5° to 0.9° (balanced-hinge option 1.1° to 1.4°) from the Rev E.4 CFD derivatives; supersonic Cl and Cn above M1.1 are assumed in the six-DOF.

::open rc8 flight-code items not yet simulated or tested: R1 expiry abort, R2 detection-time sweep and lateral-offset retune (18 m against 12 m), R3 dead-core pattern (0 of 8 land today; validation list in 8.0b), R4 canard jam at the dash. Controller telemetry (RPM, EGT, nozzle position, fuel flow) from the P550 ECU and ABM controller is ASSUMED (PR #134).
