---
id: sas
num: 8
title: Flight control and stability augmentation
group: Flight
status: draft
blurb: Rate and alpha feedback, servo bandwidth, margins, gain schedule, gust and failure cases.
chapters: [sas]
links: [sc, avionics, sixdof]
reqs: [R3]
---
::status The SAS closes the pitch and lateral loops with positive margins in the linear model, but the nonlinear six-DOF shows departures in failure cases and a destabilising yaw term above M0.4. The canard moment in the plant is 8 times below the CFD value.

## 8.1 Theory

A pitch-rate feedback adds damping. With rate gain <i>K<sub>q</sub></i> the closed-loop short-period damping rises approximately as

$$ \zeta_{cl} \approx \zeta_{ol} + \frac{K_q\,M_{\delta}}{2\,\omega_{sp}} $$

and the loop is judged by gain margin, phase margin and the sensitivity peak <i>M<sub>s</sub></i> = max |1/(1+L)| [@Nelson; @MIL1797]. The servo is modelled as a second-order lag with a rate limit; the phase it adds sets the usable crossover. With a short-period frequency near 50 rad/s supersonic, the servo bandwidth must be well above 100 rad/s.

::fig base:docs/revE/figs/fig_E5_sas.png | [Rev E] SAS closed-loop margins. | docs/revE (stale)
::fig base:docs/revE/figs/fig_E6_servo.png | [Rev E] Servo requirement. | docs/revE (stale)
::fig base:docs/revE/figs/fig_E7_gust.png | [Rev E] Gust response. | docs/revE (stale)
::fig sixdof:sixdof/figs/bode.png | Six-DOF loop margins (Rev F.1). | sixdof/ (PR #80)

::open Reconcile the SAS plant canard moment with CFD; rerun margins.
::open Alpha limiter (8 to 12 deg) is in the design but not verified in the Rev F nonlinear sim.
