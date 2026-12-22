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
::status <b>Rev F.2 reference text and numbers; Rev G.2 rc1 chain numbers and six-DOF findings are in 8.0; the rc7 flight-critical SAS requirement is in 8.0a.</b> The airframe is unaugmented-unacceptable: at M1.1 the open-loop short-period damping is {{j:base:analysis/revF2_eval.json#stab.1.1.sp_zeta|x|2}} (Level 1 needs 0.35 or more) and the Dutch roll {{j:base:analysis/revF2_eval.json#stab.1.1.dr_zeta|x|2}} (needs 0.19). The Rev E.4 SAS closes pitch and lateral loops with positive margins in the linear model (pitch gain margin at least {{j:base:analysis/sas/linear_checks.json#points_150.2.A.plants.nom.GM_up_dB|x|1}} dB, phase margin at least 51° over 17 points), but that design predates Rev F. The six-DOF simulation on Rev F shows departures in every failure case run, an 8x discrepancy between the SAS plant and CFD canard moment, a destabilising yaw-rate term above M0.4 and a landing flare that does not close. Do not read the linear margins as flight clearance.

::key G.2 open-loop short-period ζ at takeoff / landing (rc1 chain) | {{j:base:analysis/revG2R_results.json#sas_long.0.open.zeta|x|2}} / {{j:base:analysis/revG2R_results.json#sas_long.1.open.zeta|x|2}}; closed loop {{j:base:analysis/revG2R_results.json#sas_long.0.closed.zeta|x|2}} / {{j:base:analysis/revG2R_results.json#sas_long.1.closed.zeta|x|2}}
::key G.2 open-loop Dutch-roll ζ at landing / dash (3 km, M1.1) | {{j:base:analysis/revG2R_results.json#sas_lat.1.open.dr_zeta|x|3}} / {{j:base:analysis/revG2R_results.json#sas_lat.6.open.dr_zeta|x|3}} (rc1 chain); six-DOF dash 0.108 with four fins, 0.089 up fins only (REPORT_REVG_SIXDOF.md)
::key G.2 six-DOF dash lateral loop margins | phase margin 29°, gain margin 4.0 dB: below the 45° and 6 dB targets (REPORT_REVG_SIXDOF.md, hand-typed)

## 8.0 Rev G.2 rc7: what applies and what has been rerun

The control law, its theory and the loop-shaping method below are unchanged. What changed is the plant: wing 0.20 m&sup2;, fuselage 2.57 m, up fins only (down fins deleted), 8 to 12 degree alpha limiter, dash Mach 1.05 at 8 km with q capped at 28 kPa (six-DOF peak 28.0 kPa at k 1.23), and a 20 s burn. The newest linear S&C run is the Rev G.2 rc1 chain (<code>analysis/revG2R_*.json</code>, bill 24.07 kg; the rc7 bill is {{rc5.bill_c01}} incl. C01); <b>no SAS rerun exists on rc7</b>. The tables in 8.5 onward are the Rev F.2 runs (<code>analysis/revF2_sas_sim.json</code>) and the Rev E.4 17-point margin table, labelled below. Rev G.2 six-DOF findings (sixdof_g/REPORT_REVG_SIXDOF.md, interim, 2026-12-22, hand-typed; vehicle database is the G.0 one with G.2 takeoff runs):

- <b>Alpha limiter and landing:</b> with the 12° limiter and approach 72 m/s, 96 runs gave 90 landed and 67 inside limits; touchdown P1/P50/P99 129/140/150 kt, sink P50 0.75 m/s, roll with brakes and the 0.31 m&sup2; chute P50 470 ft. A 14° limiter with a 62 m/s approach gives touchdown P50 120 kt, P99 133 kt (practical floor; the 117 kt used for gear sizing is not reachable at the 12° limiter). The limiter, which was 'designed but not verified' on F.2, is now exercised in the six-DOF.
- <b>Stuck-open nozzle:</b> dry thrust ×0.44 to 0.73; with throttle gains ×2.2 landing is as good (34 of 48 inside limits); forced go-around at 14 m with the nozzle open reaches a minimum altitude P50 5.6 m (worst 1.2 m), so a decision height of 25 m or more is required (a reclosable nozzle is not required if so).
- <b>Dash lateral loop:</b> phase margin 29° and gain margin 4.0 dB at the dash, already below the 45° and 6 dB targets in the baseline; down-fin deletion lowers dash Dutch-roll damping from 0.108 to 0.089 (nominal estimate) or 0.079 (pessimistic), 30° bank step sideslip 0.43 to 0.50°. Fin-load peak scatter is 16 to 18 % of the mean, and 8 % is not achievable with the SAS (no rudder: a gust sideslip cannot be controlled).
- <b>Takeoff:</b> liftoff P50/P90/P99 119/127/129 kt, roll 318 to 359 ft, no tail strike in 16 runs (64 pending) with the canard capped at 10°.

### 8.0a Rev G.2 rc7: the SAS is flight-critical

<b>Why.</b> The landing CG (1.573 to 1.594 m) is 0.03 to 0.05 m aft of the low-speed neutral point (1.544 m core, 1.556 m with the d3 gear; section 7.0a, PR #95 addenda, branch origin/claude/project-thread-pjkld3), so the unaugmented airframe is neutral to slightly unstable in pitch at landing (static margin about −3.5 % to −10 % MAC, arithmetic on the quoted values). Without feedback a pitch divergence grows on the time scale of the open-loop unstable root; the loop must hold it, so a SAS failure at landing is a loss-of-control case, not a handling downgrade. This is risk R25 in section 21 (score 15) and it adds to R08 (failure departure) and R07 (plant moment mismatch).

<b>What the six-DOF rc6 shows</b> (branch origin/claude/project-thread-l8rgy8, analysis/sixdof/revg_landing_rc6_f1_cg0.011, .019, .032.json; counted from the files): with the SAS closed, 22 of 24 landings are inside limits at CG 1.573, 1.581 and 1.594 m alike (touchdown P50 about 140 kt, roll P50 about 465 ft with the chute), so no cliff appears in that range. The cg0 and a12 variants pass 10 and 8 of 24 (go-arounds 10 and 9), and REV_G2_RC7.md records that 8 to 10 of 24 pass without the 0.45 kg landing reserve, so the reserve must remain after approach. Takeoff at CG 1.40 m works with the canard at +15° and the nose leg +60 mm (section 7.0a).

<b>Gate: bench BT-03.</b> The servo bandwidth bench (avionics BENCH_TESTS.md, BT-03: chirp 0.5 to 30 Hz, 1° at the surface) passes at −3 dB of at least 60 rad/s (9.5 Hz) with phase lag under 45° at 10 Hz, target 150 rad/s. The source conflict on the bandwidth the loops need (SAS chapter 60 rad/s and 24 Hz, six-DOF 100 rad/s, earlier text over 100 rad/s) is still open, so the pass value for a flight-critical loop is not frozen: it is to be set from the six-DOF landing run at the worst CG, not from the 60 rad/s bench criterion alone. BT-03 must pass before the first flight; no flight-critical sensor or actuator single-point failure is yet covered (R08).

<b>Changes at rc6.</b> The cost bill carries 235 mm fins with a rudder yaw damper (AV05, one added servo, T36 +40 h, cost HANDOFF rc6), so the earlier statement that the vehicle has no rudder is superseded for the yaw channel; the closed-loop Dutch-roll results below are F.2/rc1 chain runs and have not been repeated for the rudder yaw damper.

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

The design limits angle of attack between 8° and 12° (soft limit by blending in a pitch-rate-to-alpha-error term, hard limit as a surface-deflection and command clamp) so the canard never stalls and the tail does not scrape on rotation. At approach the available flare authority and the alpha limit interact: the six-DOF thread found that approach at 8° of alpha left no flare authority, so the flare law was retuned (flare target sink −(0.5 <i>h</i> + 0.25), gain 1.4, flare height 10 m). The F.1 landing flare still gives 7 m/s sink even with fuel; touchdown pitch is 3° against 8° on Rev E.6 (all hand-typed from the six-DOF handoff). The limiter is **not verified in the Rev F nonlinear simulation.**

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
::open Reconcile the SAS plant canard moment with CFD (8x low), then rerun margins on the rc7 plant with the rudder yaw damper, the landing CG aft of the neutral point and the BT-03 bandwidth (the Rev E.4 17-point table is stale; no SAS rerun exists on G.2 rc7). The dash lateral loop (29°, 4.0 dB) is below target and needs a gain-schedule or sideslip-limiter decision.
::open Alpha limiter: exercised in the G.2 six-DOF (8.0; 12° limiter touchdown P50 140 kt, a 14° limiter lowers it to about 120 kt) but the limiter value is not frozen; the flare law of the F.1 text (7 m/s sink) is superseded by the corrected flare of the G.2 runs (sink P50 0.75 m/s).
::open Sideslip held by split elevons at M0.9 to 1.3 is 0.5° to 0.9° (balanced-hinge option 1.1° to 1.4°) from the Rev E.4 CFD derivatives; supersonic Cl and Cn above M1.1 are assumed in the six-DOF.
