---
id: sixdof
num: 16
title: Six-DOF flight simulation
group: Flight
status: draft
basis: F2
blurb: Rigid-body equations, linear modes, SAS, mission fuel, takeoff, landing, failure cases and Monte-Carlo. Several results do not close.
links: [performance, gear, sas]
reqs: [R8, R9]
---
::key Best landed fuel burn, F.1 mission | {{j:sixdof:analysis/sixdof/fuel_study.json#baseline 4 km, 12 s dash.fuel_burn_kg|kg|2}}
::key Liftoff speed, F.1 base case | {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.1|kt|0}}
::key Tank, Rev F.2 | {{f2.fuel.tank}}
::status The simulation does not close the mission on the current design. With the 4.5 kg Rev F.1 tank the aircraft runs out of fuel before touchdown; the mission needs about 5.0 to 5.4 kg (5.9 kg with reserve), which the 5.2 kg Rev F.2 tank only just covers and which adds mass against a vehicle that is already {{f2.mass.total}}, above the 55.1 lb rule. Liftoff is pitch-authority limited at {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.1|kt|0}}, failure cases depart, and the SAS plant used one canard moment 8 times lower than the CFD value in the earlier hand-off. These are simulation results on Rev E.6 and Rev F.1 vehicle files; Rev F.2 has not been re-run.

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

The vehicle file for Rev F.1 (<code>vehicle_db_F.json</code>) holds a coefficient grid at {{j:sixdof:sixdof/vehicle_db_F.json#M.0|x|2}} to {{j:sixdof:sixdof/vehicle_db_F.json#M.12|x|1}} Mach, a wing reference area of {{j:sixdof:sixdof/vehicle_db_F.json#S|m2|2}} and span {{j:sixdof:sixdof/vehicle_db_F.json#b|m|2}}, and a mass table against fuel fraction: {{j:sixdof:sixdof/vehicle_db_F.json#mass.0.m|kg|2}} empty-of-fuel to {{j:sixdof:sixdof/vehicle_db_F.json#mass.6.m|kg|2}} full, with pitch inertia {{j:sixdof:sixdof/vehicle_db_F.json#mass.6.Iyy|x|2}} kg m² at full fuel. Engine thrust and fuel flow come from the deck with spool lag, the gear is a spring-damper with brake friction, turbulence is a Dryden-type gust filter and wind is a steady vector.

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

## 16.2 Linear modes from the simulation

The linearised open-loop modes (<code>linear_modes.json</code>, PR #80; the file's takeoff mass is {{j:sixdof:analysis/sixdof/linear_modes.json#0.m|kg|2}} at takeoff) show the problem the SAS has to solve: both oscillatory modes are lightly damped across the envelope.

| Condition | Mach | Short-period ω (rad/s) / ζ | Dutch-roll ω (rad/s) / ζ | Static margin |
|---|---|---|---|---|
| Takeoff | {{j:sixdof:analysis/sixdof/linear_modes.json#0.M|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#0.sp.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#0.sp.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#0.dr.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#0.dr.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#0.SM|pct|0}} |
| Landing approach | {{j:sixdof:analysis/sixdof/linear_modes.json#2.M|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#2.sp.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#2.sp.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#2.dr.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#2.dr.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#2.SM|pct|0}} |
| Transonic | {{j:sixdof:analysis/sixdof/linear_modes.json#7.M|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#7.sp.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#7.sp.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#7.dr.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#7.dr.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#7.SM|pct|0}} |
| Dash M1.1, 3 km | {{j:sixdof:analysis/sixdof/linear_modes.json#9.M|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#9.sp.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#9.sp.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#9.dr.wn|x|1}} / {{j:sixdof:analysis/sixdof/linear_modes.json#9.dr.zeta|x|2}} | {{j:sixdof:analysis/sixdof/linear_modes.json#9.SM|pct|0}} |

::gen prog.modes | Open-loop short-period, phugoid and Dutch-roll frequency and damping against Mach from the PR #80 linearisation. | analysis/sixdof/linear_modes.json (PR #80)

The short-period damping of 0.1 to 0.15 and the Dutch-roll damping of 0.07 to 0.14 are well below a typical 0.35 design target, so the SAS must supply almost all of the damping. With the Rev F SAS laterals redesigned (<code>lat_design_F.json</code>) the closed-loop Dutch-roll damping at M1.1 is {{j:sixdof:sixdof/lat_design_F.json#1.1.zeta.0|x|2}} to {{j:sixdof:sixdof/lat_design_F.json#1.1.zeta.2|x|2}} on the designed set and the open-loop dash Dutch-roll damping stays at 0.14 to 0.19 per the hand-off.

### Static pitch and roll authority at the SAS design points
The Rev F.2 SAS-sim file (<code>analysis/revF2_sas_sim.json</code>) runs a 2° disturbance through the design at three conditions and two servo rate limits. At the M1.1, 16,400 ft point the peak elevon deflection is {{j:base:analysis/revF2_sas_sim.json#4.peak_defl_deg|deg|1}} and the peak rate {{j:base:analysis/revF2_sas_sim.json#4.peak_rate_dps|x|0}} °/s with a 400 °/s limit; with a 150 °/s limit the rate saturates at {{j:base:analysis/revF2_sas_sim.json#5.peak_rate_dps|x|0}} °/s but the response still settles in all six cases. At the M0.3 landing point the peak deflection is only {{j:base:analysis/revF2_sas_sim.json#0.peak_defl_deg|deg|1}}. That is a linear small-disturbance check; it does not include sensor noise or large gusts.

The Rev F.2 roll study (<code>revF2_roll.json</code>, seven fin options) gives the roll and yaw effectiveness of the baseline dorsal fin of {{j:base:analysis/revF2_roll.json#options.0.area|m2|2}}: at M1.1 the fin gives <i>C<sub>nβ</sub></i> = {{j:base:analysis/revF2_roll.json#options.0.M1.1.Cn_b_fin|x|2}} and <i>C<sub>lβ</sub></i> = {{j:base:analysis/revF2_roll.json#options.0.M1.1.Cl_b_fin|x|2}} per radian, and an elevon must give {{j:base:analysis/revF2_roll.json#options.0.M1.1.de_per_deg_beta|x|1}}° of deflection per degree of sideslip to cancel the rolling moment. Roll-control authority is thin because the pivoting 38 % chord panels are small, and sideslip is the dominant roll disturbance.

## 16.3 Mission, fuel and takeoff

### Fuel
The mission is takeoff, climb to 4 km (13.1 kft), accelerate, dash at M1.1 for a stated time, decelerate, return, descend and land. The fuel study (<code>fuel_study.json</code>, Rev F.1 vehicle) shows that for a 12 s dash at 4 km the best landed fuel burn is {{j:sixdof:analysis/sixdof/fuel_study.json#baseline 4 km, 12 s dash.fuel_burn_kg|kg|2}}; 5 km needs {{j:sixdof:analysis/sixdof/fuel_study.json#5 km, 12 s dash.fuel_burn_kg|kg|2}}. A 7 s dash at 4 km ran dry. The hand-off reads the gap to the mission thread's 3.94 kg as the roughly 230 s of idle thrust during the 180° return and approach.

::gen prog.fuel | Fuel burned to landing for six mission variants against the 4.5 kg Rev F.1 tank and the 5.2 kg Rev F.2 tank. | analysis/sixdof/fuel_study.json (PR #80)
::fig sixdof:sixdof/figs/mission.png | Mission time history. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/fuel.png | Fuel burned by phase against the tank. | sixdof/ (PR #80)

### Takeoff
::gen prog.takeoff | Liftoff speed and ground roll for the base case and the pitch-authority levers (six-DOF F.1 takeoff study). | analysis/sixdof/takeoff_study_F1.json (PR #80)

The F.1 base case lifts off at {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.1|kt|0}} after {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.2|x|0}} ft. The levers are the canard authority (a 20° limit gives {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#1.1|kt|0}}), canard moment ×1.5 ({{j:sixdof:analysis/sixdof/takeoff_study_F1.json#2.1|kt|0}}), ×2 ({{j:sixdof:analysis/sixdof/takeoff_study_F1.json#3.1|kt|0}}), mains moved forward to 1.60 m ({{j:sixdof:analysis/sixdof/takeoff_study_F1.json#8.1|kt|0}}), while wing area and tail-scrape limits alone do nothing. This agrees with the gear section: rotation authority, not wing lift, sets the speed.

## 16.4 Landing

The hand-off (F.1) retuned the landing flare law (target sink −(0.5 h + 0.25), gain 1.4, flare height 10 m) and flew the final on ground track to correct wind drift. The retuned Monte-Carlo (N = 48; light and moderate turbulence, wind 0 to 10 m/s, 15 to 40 % fuel) lands 71 % inside the sink and offset limits (88, 100 and 40 % for no, light and moderate turbulence). Roll-out with brakes at μ = 0.45 has a P50 of 1,190 ft (363 m), P90 2,590 ft and a maximum of 3,320 ft, 62 % within 1,500 ft; with a 0.4 m² chute P50 374 ft (114 m), P90 464 ft, maximum 513 ft and 100 % within 1,500 ft (hand-off numbers from sixdof/HANDOFF.md, <code>mc_land_chute.json</code>). The earlier no-chute figure of 2,400 ft at 125 kt approach is superseded by these F.1 runs but not by an F.2 run.

::fig sixdof:sixdof/figs/mc.png | Monte-Carlo outcomes. | sixdof/ (PR #80)

## 16.5 Margins, step responses and failure cases

::fig sixdof:sixdof/figs/resp.png | Step responses. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/bode.png | Loop margins. | sixdof/ (PR #80)
::fig sixdof:sixdof/figs/pm.png | Phase margin across the envelope. | sixdof/ (PR #80)

At the takeoff condition the pitch loop has a phase margin of {{j:sixdof:analysis/sixdof/margins.json#0.pitch.PM_deg|deg|0}}, an upward gain margin of {{j:sixdof:analysis/sixdof/margins.json#0.pitch.GM_up_dB|x|1}} dB and a peak sensitivity of {{j:sixdof:analysis/sixdof/margins.json#0.pitch.Ms|x|2}}. The lateral loop has a gain margin of {{j:sixdof:analysis/sixdof/margins.json#0.lat.GM_up_dB|x|1}} dB and peak sensitivity {{j:sixdof:analysis/sixdof/margins.json#0.lat.Ms|x|2}}.

::fig sixdof:sixdof/figs/fail.png | Failure cases (workstream figure). | sixdof/ (PR #80)
::gen prog.fail | The injected failure cases at the dash and approach conditions and whether the aircraft departs. | analysis/sixdof/failures.json (PR #80)

Of the 19 injected failures (10 at the M1.1 dash, 9 on approach) six depart (counted from the figure): pitch-gyro loss at the dash and on approach, roll-gyro loss at the dash, a right-elevon hardover at the dash, a frozen alpha vane on approach and an engine flameout on approach. There is no failure detection and isolation (FDI) in the sim, so a dead gyro is not caught. A gyro bias of 3 °/s, a jammed or slow canard and a hardover of the canard do not depart at the dash. The consequence is a design requirement for redundant rate sensing and a simple fault monitor, carried as risk R08.

## 16.6 Open items

::open Liftoff speed: pitch-authority limited at {{j:sixdof:analysis/sixdof/takeoff_study_F1.json#0.1|kt|0}} against a 112 kt gear-thread figure and 110 to 125 kt design target; needs the Rev F.2 canard (toward 0.068 m²) and gear stations re-simulated.
::open Fuel need 5.0 to 5.4 kg (5.9 kg with reserve) against 4.5 kg Rev F.1 and about 5.2 kg Rev F.2 tank; adding fuel pushes MTOW further from the 55.1 lb rule, and the 5 km, 12 s dash is worse.
::open SAS canard authority: the plant canard moment <i>C<sub>mδ</sub></i> was 8 times below the CFD value in the original hand-off (the sim itself uses the CFD value); the SAS gains and margins must be re-derived once reconciled.
::open Landing roll: P50 1,190 ft with brakes only, with a 0.4 m² chute 374 ft; the chute is not in the F.2 mass bill or in the sim's drag build-up as a verified device.
::open Failure cases: 6 of 19 depart; no FDI or redundancy is modelled. Yaw (Kr) feedback destabilises the nonlinear loop above M0.4 and is switched off there.
::open Assumed inputs: servo bandwidth 100 rad/s, spool lags, sensor noise, <i>C<sub>l</sub></i> and <i>C<sub>n</sub></i> above M1.1 and the alpha-table fade between M0.3 and M0.9 are assumed, and the autopilot is a test harness, not flight software.
::open Boom-pass probability: the six-DOF Monte-Carlo gave P(at least 5 s above M1.02) of 64, 75 and 100 % at 3, 4 and 5 km (hand-off), against {{f2.mc.pboom3}}, {{f2.mc.pboom4}} and {{f2.mc.pboom5}} in section 12; the two use different dash definitions and different vehicle files.
