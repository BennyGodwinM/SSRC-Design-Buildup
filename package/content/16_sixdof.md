---
id: sixdof
num: 16
title: Six-DOF flight simulation on the P550 vehicle
group: Flight
status: draft
basis: mixed
blurb: Rigid-body equations and linear modes; the Rev G.0 racetrack mission flown on the P550 deck (climb, reheat dash at 8 and 9 km, return) with fuel, Reynolds-loss and dash results; OPT-C straight-climb runs; takeoff, landing and failure results still on the Rev F vehicle files and flagged as awaiting rerun.
links: [performance, gear, sas, propulsion]
reqs: [R8, R9]
---
::key Max Mach, racetrack 8 km, full Reynolds loss | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.max_M|x|2}}
::key Reheat time, racetrack 8 km | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.reheat_s|x|1}} s
::key Fuel burned, 5.5 kg tank, racetrack 8 km (tank empty) | {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.burn|kg|2}}
::key Tank, Rev G.1 bill | {{fuel.tank}}
::status The six-DOF simulation now flies the P550 with reheat. A racetrack mission from the Rev G.0 vehicle (bill {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.m0|kg|2}} with a {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.fuel0|kg|2}} tank) reaches Mach {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.max_M|x|2}} at 8 km with the full Reynolds loss and Mach {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.max_M|x|2}} at 9 km, holding Mach 1.02 for {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.t_M102|x|0}} s and {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.t_M102|x|0}} s, with {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.reheat_s|x|1}} s and {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.reheat_s|x|1}} s of reheat. The mission does not close: in all four runs the 5.5 kg tank is empty before touchdown (fuel exhausted at {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.events.0.0|x|0}} s at 8 km) and the vehicle is not landed. This is a result about the guidance and idle-return profile as flown, not a final fuel need. Takeoff, landing, SAS margins and failure results in 16.2, 16.5 and 16.6 are still the Rev F.1 and F.2 vehicle files and are awaiting a Rev G rerun; the close-in flight profile on Rev G is still running.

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

The vehicle file for Rev G (<code>vehicle_db_G.json</code>, PR #80) holds a coefficient grid from Mach {{j:sixdof:sixdof/vehicle_db_G.json#M.0|x|2}} to {{j:sixdof:sixdof/vehicle_db_G.json#M.12|x|1}}, a wing reference area of {{j:sixdof:sixdof/vehicle_db_G.json#S|m2|2}}, a reference span of {{j:sixdof:sixdof/vehicle_db_G.json#b|m|2}} and a mass table against fuel fraction from {{j:sixdof:sixdof/vehicle_db_G.json#mass.0.m|kg|2}} (no fuel) to {{j:sixdof:sixdof/vehicle_db_G.json#mass.6.m|kg|2}} (full), with pitch inertia {{j:sixdof:sixdof/vehicle_db_G.json#mass.6.Iyy|x|2}} kg m² at full fuel (the G.0 bill; the Rev G.1 bill is {{mass.total}}). Engine thrust and fuel flow come from the deck with spool lag, the gear is a spring-damper with brake friction, turbulence is a Dryden-type gust filter and wind is a steady vector.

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

## 16.3 Mission on the P550: racetrack with reheat dash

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

::open Awaiting rerun on Rev G. Takeoff, landing, SAS margins, step responses and failure cases (16.4 to 16.5) use the Rev F.1 and F.2 vehicle files. The Rev G.1 bill ({{mass.total}}), the 0.20 m² wing, the Rev G gear and the Rev G.1 SAS are not in a PR #80 run, and the close-in flight profile on Rev G is still running.
::open The racetrack mission does not close: all four runs exhaust the 5.5 kg tank before touchdown (fuel-exhaustion times in the table of 16.3) and the unpowered vehicle then departs. The orbit climb is the main fuel item; the invention thread's energy-height schedule (75 s, 1.42 kg) has not been flown. The final-gate stabilisation and a glide or engine-off return policy (relight limit of the P550 not published) are open.
::open Conflict, mission fuel: 3.13 kg (invention point-mass, 8 km), 4.5 kg tank (invention), 5.0 to 5.5 kg (six-DOF), 5.5 kg booked (REV_G0.md, six-DOF 07:45Z with 5.0 kg burned to Mach 1.05 at 9 km), and the Rev G.1 closure needs 7.08 L for the 5.5 kg against 4.74 L in the annulus at 3 mm wall (section 15).
::open Conflict, liftoff speed: {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.V_lof|ms|0}} (Rev G.0 racetrack) against 128 kt (OPT-C) on the same engine, and against the 105 to 111 kt of the invention thread's mission model; the pitch-limited rotation (V_R 25 m/s, hold about 8°) of the six-DOF gives 113 to 119 kt.
::open Reheat duration in the six-DOF is {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_8km.reheat_s|x|0}} to {{j:sixdof:analysis/sixdof/revg_profile.json#racetrack_9km.reheat_s|x|0}} s (full Reynolds loss), against the 30 s budget of the customengine study and the 18 s of the lighter module.
::open SAS canard authority: the plant canard moment C<sub>mδ</sub> was 8 times below the CFD value in the original hand-off (the sim itself uses the CFD value); the SAS gains and margins must be re-derived once reconciled. Yaw (Kr) feedback destabilises the nonlinear loop above Mach 0.4 and is switched off there. No FDI or redundancy is modelled.
::open Assumed inputs: servo bandwidth 100 rad/s, spool lags, sensor noise, C<sub>l</sub> and C<sub>n</sub> above Mach 1.1, the alpha-table fade between Mach 0.3 and 0.9, and the Reynolds loss and reheat deck (customengine, not validated) are assumed. The autopilot is a test harness, not flight software.
::open CFD for Rev G and CAD on Rev G (inertia, CG and the engine bay) are still running; the six-DOF mass table scales the F.2 inertia (OPT-C) or uses the G.0 bill (racetrack) and must be regenerated when they finish.
