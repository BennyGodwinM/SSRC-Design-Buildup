---
id: manufacturing
num: 18
title: Manufacturing and build procedures
group: Program
status: draft
blurb: Amateur-workshop processes, tooling, costed bill of materials. Build-ready layup and inspection content is in work.
chapters: [manufacturing]
links: [cost, structures, cad]
reqs: [R4]
---
::status The manufacturing plan is the Rev E.6 plan. A new thread is writing the build-ready layup, tooling and inspection procedures; until it lands this section is incomplete for the "build-ready" requirement.

## 18.1 Approach

Build methods are limited to what an amateur workshop can do: hand layup and vacuum bagging, prepreg cured in a home oven (no autoclave), hot-wire foam cores, waterjet or hobby CNC for plates and tooling, and 3D printing for jigs and fairings. Process hours are estimated per work package (section 19) with an amateur learning factor on hands-on tasks. Composite laminate stiffness follows classical laminate theory,

$$ \begin{bmatrix}\mathbf{N}\\\mathbf{M}\end{bmatrix} = \begin{bmatrix}\mathbf{A} & \mathbf{B}\\ \mathbf{B} & \mathbf{D}\end{bmatrix}\begin{bmatrix}\boldsymbol{\varepsilon}^0\\\boldsymbol{\kappa}\end{bmatrix} $$

with the extensional, coupling and bending stiffness matrices summed over plies [@Niu].

::fig base:mfg/out/fig_hours.png | [Rev E] Build hours by work package. | mfg/ (stale)
::fig base:mfg/out/fig_cost.png | [Rev E] Cost by category. | mfg/ (stale)
::fig base:mfg/out/fig_gantt.png | [Rev E] Build schedule. | mfg/ (stale)

::open Layup schedules, tooling drawings and inspection plan for every part (structure successor thread).
