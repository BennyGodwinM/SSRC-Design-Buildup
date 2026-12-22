---
id: cfd
num: 5
title: CFD: OpenFOAM and DUST
group: Aerodynamics
status: draft
blurb: Supersonic RANS, low-speed DUST and RANS, convergence and force tables.
chapters: [cfd, lowspeed]
links: [aero, performance]
---
::status The converged CFD for Rev F.1 (pod, fairing, gear blisters, tip fins) is in progress in another thread; the numbers on this page are the Rev E sweep until that lands, and are flagged stale.

## 5.1 Theory and method

The supersonic cases solve the compressible Reynolds-averaged Navier-Stokes equations,

$$ \frac{\partial \mathbf{U}}{\partial t} + \nabla\cdot\mathbf{F}(\mathbf{U}) = \nabla\cdot\mathbf{F}_v(\mathbf{U}), \qquad \mathbf{U} = (\rho,\ \rho\mathbf{u},\ \rho E) $$

with a density-based central-upwind scheme (<code>rhoCentralFoam</code>) [@OpenFOAM], a first-order limiter at M1.2 to avoid pressure/energy failures, and a mesh refinement ladder (L1 to L3). Force convergence is judged from the last-cycle drift. The low-speed cases use the vortex-particle code DUST and low-speed RANS; DUST is compared with the VLM.

::fig base:cfd/revE_sweep/figs/contours_centre_a4.png | [Rev E] Centre-plane Mach contours at α = 4°. | cfd/revE_sweep (stale)
::fig base:lowspeed/figs/dust_vs_vlm.png | [Rev E] DUST against VLM lift. | lowspeed/ (stale)
::fig base:lowspeed/figs/cl_alpha.png | [Rev E] Low-speed lift curve. | lowspeed/ (stale)
::fig base:lowspeed/figs/landing_roll.png | [Rev E] Landing roll against touchdown speed. | lowspeed/ (stale)

::open Rev F.1 and F.2 geometry CFD (pitch-up above α ≈ 9° noted for Rev E).
::open Mesh independence and a second-order scheme at M1.2.
