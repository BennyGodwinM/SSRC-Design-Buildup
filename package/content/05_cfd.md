---
id: cfd
num: 5
title: CFD: OpenFOAM, VLM and DUST
group: Aerodynamics
status: draft
basis: mixed
blurb: Finite-volume Euler method, scheme and mesh choices, verification status, uncertainty bands; Rev G.2 rc8 drag basis (jet-on CFD airframe pressure 213 N + friction + externals = 409 N, +3 N tail, +20 N booked for the d3h6 gear fairing on the true skin, +12.6 N measured), the gear fairing CFD ranking and the net-body versus true-skin lesson (PR #128, #133), drag-cut CFD variants and the sideslip result (PR #100), low-speed canard RANS with the interim 126 kt fairing lift and moment increments, and the neutral-point finding (PR #95); the rc2c chain recalibration x1.87 (clean G.0 440 N, F.2 491 N) and the Rev E sweep as history.
chapters: [cfd, lowspeed]
links: [aero, performance]
---
::key Full-aircraft mesh (Rev E) | 252 to 256 thousand cells, 12.5 mm surface cells (source quote)
::key Converged lift slope M1.1 (56 ms, Rev E) | {{j:base:analysis/aerofast/converged_m110.json#CLa|x|2}} per rad
::key Neutral point M1.1 (Rev E geometry) | {{j:base:analysis/aerofast/converged_m110.json#NP|m|2}}
::key Dash drag booked at 8 km, M1.05, Rev G.2 rc8 (CFD basis) | airframe {{rc5.drag8}} (213 N pressure + 166 N friction + 30 N externals; +3 N tail; expected {{rc5.drag8exp}}, band top {{rc5.drag8top}}) plus gear fairing d3h6 +{{rc8.gear_drag_book}} (CFD true skin +{{rc8.gear_drag_cfd}}) = about 432 N (derived here)
::key Drag-cut baseline, airframe-only Euler pressure drag, M1.05, 8 km | 215.7 N (impulsive), 214.8 N (mapped control); best single credit E2 thickness x0.75 -25.8 N (conditional, not booked)
::key Neutral point, low speed (PR #95) | core 1.544 m, with wing-root bulge variant d (d3 family) 1.556 m, d3h6 not run; original external sponsons 1.382 m
::key Gear fairing drag by variant, Mach 1.05, 8 km, true-skin (OML body) CFD | d3h6 +{{rc8.gear_drag_cfd}}, d3h7b +13.1, d3h8b +18.9, d3h5 +30.5, d3e +52.9 N (d3h3 +16.0 N did not enclose the hardware)
::key Low-speed fairing increments, 126 kt (interim; FINAL VALUES PENDING: low-speed fairing CFD and six-DOF flare retune) | alpha 6 deg dCL {{rc8.dCL_ls}}, dCm +{{rc8.dCm_ls}}; alpha 10 deg -0.0363 / +0.0223
::key History, rc2c: clean G.0 drag, 3-D Euler CFD, M1.05, 9 km | {{g2c.drag_g0}}
::key History, rc2c: clean F.2 drag, same method | {{g2c.drag_f2}}
::key History, rc2c: old chain drag, G.0 (stale body table) | {{g2c.drag_oldchain}}
::key History, rc2c: chain calibration on the transonic increment (superseded by the jet-on CFD basis) | {{g2c.drag_scale}}
::key History, rc2c: chain drag at 8 km, M1.05 | {{g2c.D8}}
::status On Rev G.2 rc8 the dash drag at 8 km, Mach 1.05 is booked from jet-on CFD in two parts. The airframe part is {{rc5.drag8}}: 213 N of airframe pressure drag (expected 200 N, band of 30 to 50 N for the nose and inlet), 166 N of friction and 30 N of externals (spine 15 N, fairing 15 N, chute 0.5 N), k = 1.00 against that basis, expected {{rc5.drag8exp}} (k 0.96), band top {{rc5.drag8top}} (k 1.12), plus 3 N for the ABM-1 tail growth (rc7 resize, 5.3 mm). The gear part is the d3h6 teardrop fairing at +{{rc8.gear_drag_cfd}} N on the true skin (OML body), booked at +{{rc8.gear_drag_book}} N with 5.6 N trim drag and a 2 N saddle band ring (REV_G2_RC8_GEAR.md 16:00Z; cfd/dragcut/HANDOFF.md, PR #128). The sum is about 432 N (derived here). This replaces the rc2c chain figure of {{g2c.D8}}, which came from recalibrating the evaluation chain by a factor of {{g2c.drag_scale}} to the clean 3-D Euler results at 9 km ({{g2c.drag_g0}} for G.0, {{g2c.drag_f2}} for F.2): the drag-cut thread found that the plume stand-in solid with a flat end cap carries about 164 N of wake suction (closed-base artefact) and that only airframe-only forces are meaningful, so the x1.87 calibration is history. The drag-cut variants (5.13) give no booked credit; the biggest single lever is the thickness reduction (-25.8 N at x0.75, conditional) and the 235 mm straight tip fin is neutral (+2.3 N). <b>Lesson from rc8:</b> the net-body CFD (the equivalent body with the inlet capture removed, 7 to 9 mm slimmer in radius than the CAD skin) overstates gear fairing deltas against the true skin (d3h5 +57.8 N net body, +30.5 N OML body), and a fairing drag is not a solution until the shape has passed a fit check against the real hardware solids (two earlier shapes, gear_c and d3g, did not enclose the leg and their numbers were lower bounds). The low-speed RANS (5.12) shows the neutral point is 1.544 m for the core and 1.556 m with the wing-root bulge of the d3 family; the original external sponsons would have moved it forward by 0.16 m. <b>FINAL VALUES PENDING: low-speed fairing CFD and six-DOF flare retune</b> (interim 126 kt increments in the key above). Not yet run on the CAD skin: the neutral point with d3h6, the net-body d3h6 and the remaining OML runs, and the saddle, band and sub-1 mm hardware clearances. Sections 5.1 to 5.10 are the method, verification and Rev E results and are kept as history and theory; the Rev E numbers are marked as such.

## 5.0 Rev G.2 rc8: the CFD basis

1. **Airframe-only force and the end-cap artefact.** The drag-cut pipeline (PR #100, OpenFOAM v2406 rhoCentralFoam, Euler, about 255 thousand cells, Mach 1.05, 8 km, q 27.47 kPa, S_ref 0.25 m², Rev G.2 CAD long skin) counts body + canard + wing + fins + the annulus at the body end and excludes the plume surfaces: baseline 215.7 N (body 148.0, canard 6.8, wing 46.8, fins 15.9, annulus -1.8), mapped control 214.8 N. The old plume stand-in was a solid with a flat end cap: total 383.6 N, of which 164 N is the cap. With a cone plume (jet exit 47 mm swelling to 55 mm) the airframe-only force is 212.9 N and the total 225.9 N. (Source: cfd_dragcut/RESULTS.md and HANDOFF.md; hand-typed from those files.)
2. **The rc5 booking.** Airframe pressure 213 N (the cone-plume figure) + 166 N friction + 30 N externals = 409 N, REV_G2_RC5.md. Friction is not in the Euler runs and comes from the chain. The expected value 396 N takes the 200 N expected pressure drag; the band top of 459 N takes +50 N for the nose and inlet. rc7 first added 10 N for tail growth the CFD skin lacks and then resized it to +3 N (REV_G2_RC7.md update 23:30Z, CAD grown-tail OML, 5.3 mm peak growth against the 18.4 mm measured against the G.0 boat-tail); rc8 books +3 N. The six-DOF chain still carries 10 N, which is why its DRAGN scale reads a gear fairing of g N as g + 10 N.
3. **Pitfalls kept in the record.** The equivalent body (OML minus inlet capture) starts with a flat 11.2 cm² face and steep area growth (11 to 70 cm² in 0.12 m): about 71 N on x < 0.12 m, mostly an equivalent-body artefact (a pointed-nose bound gives -14 N). Whether the clean 288 N (G.0) and 303 N (F.2) results behind the rc2c x1.87 calibration contain the same end-cap suction is not stated in the files read; it is listed as an open item.
5. **Gear fairing on the true skin (rc8).** The first gear numbers (d3, d3e +69 to +75 N) came from the net body and were over the dash limit of the time; the OML body run (CAD skin, inlet face closed as a blunt solid, so the absolute drag is wrong but the fairing deltas are right) gave d3e +52.9 N, d3h5 +30.5 N and, after a fit-verified reshaping that encloses the 50 x 50 pedestal, the housing and the 16 mm leg, d3h6 +12.6 N (front x 1.5 to 2.1 m +9 N, wheel and closure x 2.1 to 2.3 m +15 N, offset by relief). The family converged at 12 to 13 N (d3h7b +13.1 N). The measured drag follows forward-facing area steeper than about 1.5 deg at stagnation-level pressure, so the lever is the growth rate of the plan-view width. Details, the full ranking and the dash curve are in section 11C.2 and 11C.3 (cfd/dragcut/HANDOFF.md, PR #128, #133).
4. **What is the CFD skin.** The CAD part-set skin skin_G2_long.json equals the study2 long OML used by the CFD (a first report of a 7 to 22 mm mismatch was a stale read of a G.0 master and was withdrawn at 23:20Z), but it lacks the ABM-1 tail growth.

## 5.0a Rev G.2 rc2c: what changed in the CFD basis (history, superseded by 5.0)

1. **Clean-airframe drag.** From cfd/converge (PR #86 branch claude/project-thread-12vjot, 3-D Euler, rhoCentralFoam, medium mesh about 250 thousand cells, 12.5 mm surface cells, 56 ms impulsive start): clean G.0 288 N and clean F.2 303 N of Euler pressure drag at Mach 1.05, 9 km (q 23.7 kPa, S_ref 0.25 m²); friction is added from the chain (G.0 145 N, F.2 180 N, from the converge HANDOFF.md, 2026-12-22). With the chain's friction and the other terms the booked totals are {{g2c.drag_g0}} (G.0) and {{g2c.drag_f2}} (F.2). The old chain gave {{g2c.drag_oldchain}} for G.0.
2. **Why the chain was low** (docs/revG/REV_G2_SOURCE_CONFLICTS.md and REV_G2F_PREP.md, Rev G.2): the chain's fuselage drag table was a stale Rev D CFD table, 103 N against 215 N in the G.0 CFD body (body pressure drag 215.2 N of 288 N); the CFD body is therefore 112 N higher than the table. Interference of about 98 N between body, wing and fins is the recovery target of the drag-reduction work.
3. **Recalibration.** The chain's Rev C/D 3-D increment term (wing, fins, canard, junction) is multiplied by `cfd_inc_scale` = {{g2c.drag_scale}}, blended in over Mach 0.95 to 1.0. The fit: F.2 needs 1.90 ((303 - 102.6) / 105.6) and G.0 needs 1.85 ((288 - 102.6) / 100.0), so 1.87 is within 1.5 % of both. Result at Mach 1.05, 9 km: G.2F chain 443.7 N (CFD about 440 N) and F.2 490.0 N (CFD about 491 N); at 8 km the G.2F chain gives 510 N, at Mach 1.10, 9 km 474 N; F.2 gives 563 N at 8 km and 602 N at Mach 1.10 (REV_G2F_PREP.md). The rc2 numbers are 443.8 N at 9 km and 510.3 N at 8 km, k = 1.24 against the 357 N chain (REV_G2_RC2.md).
4. **Assumed, not demonstrated:** the factor holds for Mach 1.0 and above and at 8 km (only 9 km Mach 1.05 was run); fairing drag 15 N (Euler basis +4 N pending a 3-D run); shaping, fin-sweep and thickness credits are 0 N; the thin-surface and interference drag are not mesh-converged. The Euler CFD has no friction, no inlet spillage and an inlet-subtracted equivalent body, with a plume stand-in only where stated.

::fig base:package/assets/cfd/area_g0_clean.png | Cross-section area distribution of the clean G.0 CFD body against the Sears-Haack ideal (the area-rule picture behind the 215 N body wave drag). | cfd/converge/results/area_g0_clean.png (PR #86, Rev G.0, 2026-12-22)

## 5.1 What the CFD is for

The CFD supplies three things that closed-form theory cannot: the drag of the body, tip fins and horizontal surfaces with their interference at M1.02 to M1.3; the pitch derivatives (lift slope and neutral point) that calibrate the stability model; and the control derivatives of the canard and elevons. It is an inviscid (Euler) calculation, so it carries pressure drag only; skin friction, inlet additive drag, the jet and the base-drag correction are added by the fast model (Section 4.6). Use CFD for increments, derivatives and component splits, not as a drag total.

## 5.2 Governing equations and the finite-volume scheme

The compressible Euler equations in conservation form are

$$ \frac{\partial \mathbf{U}}{\partial t} + \nabla\cdot\mathbf{F}(\mathbf{U}) = 0, \qquad \mathbf{U} = \begin{pmatrix}\rho\\ \rho\mathbf{u}\\ \rho E\end{pmatrix}, \qquad \mathbf{F} = \begin{pmatrix}\rho\mathbf{u}\\ \rho\mathbf{u}\otimes\mathbf{u} + p\,\mathbf{I}\\ (\rho E + p)\,\mathbf{u}\end{pmatrix} $$

closed by the perfect-gas law <i>p = ρRT</i>. The RANS version used by the low-speed runs adds the viscous flux <code>∇·F<sub>v</sub></code> and a turbulence model. The finite-volume method integrates the equations over each cell of volume <i>V<sub>i</sub></i> and applies the divergence theorem,

$$ \frac{d\mathbf{U}_i}{dt} = -\frac{1}{V_i}\sum_{f\in\partial i}\mathbf{F}_f\cdot\mathbf{S}_f $$

where the sum is over the faces of the cell and <i>S<sub>f</sub></i> is the face area vector. Everything in the scheme is then in how the face flux <i>F<sub>f</sub></i> is built from the left and right states reconstructed at the face [@Toro].

<code>rhoCentralFoam</code> (OpenFOAM) uses the semi-discrete central-upwind scheme of Kurganov and Tadmor, which needs no Riemann solver [@KurganovTadmor; @Greenshields]. The face flux is a weighted average of the flux from the two sides with a dissipative jump term,

$$ \mathbf{F}_f = \frac{a^+\,\mathbf{F}_f^{-} - a^-\,\mathbf{F}_f^{+}}{a^+ - a^-} + \frac{a^+a^-}{a^+ - a^-}\left(\mathbf{U}^+ - \mathbf{U}^-\right) $$

with the one-sided local speeds of propagation

$$ a^+ = \max\left(\,u_n^+ + c^+,\; u_n^- + c^-,\; 0\right), \qquad a^- = \min\left(\,u_n^+ - c^+,\; u_n^- - c^-,\; 0\right) $$

(<i>u<sub>n</sub></i> the face-normal velocity, <i>c</i> the sound speed). The flux and the states <i>U<sup>±</sup></i> are reconstructed from cell values; in the cases used here the case dictionary (<code>fluxScheme Kurganov</code>) sets the flux, and the reconstruction is the choice discussed next.

## 5.3 Reconstruction and why the M1.2 runs are first order

Reconstruction sets the order of accuracy. With <i>upwind</i> reconstruction the face value is the cell value (first order; very robust, adds artificial viscosity of order the cell size). With the van Leer limiter the face value uses the limited gradient, and the limiter function is

$$ \psi(r) = \frac{r + |r|}{1 + |r|}, \qquad r = \frac{\phi_C - \phi_U}{\phi_D - \phi_C} $$

which is second order where the solution is smooth (<i>r&nbsp;≈&nbsp;1</i>) and falls to first order at extrema and shocks (<i>r ≤ 0</i> gives ψ = 0), keeping the scheme total-variation-diminishing [@VanLeer]. The project's case files show both settings: the transonic cases carry an <code>fvSchemes.vanLeer</code> variant alongside a default that reconstructs density, velocity and temperature by <code>upwind</code>; the time step is Euler, the Courant number is held at 0.2 and the inviscid thermo (<i>μ = 0</i>, <i>c<sub>p</sub></i> = 1005 J/kg·K, molecular weight 28.96) is set in <code>thermophysicalProperties</code>.

The reason first order is used at M1.2 is stated in the CFD workstream's records. An early M1.2 run with first-order upwind on the coarse 257 thousand cell mesh gave a drag of {{j:base:analysis/cfd_results.json#D_cfd|N|0}}, which is {{j:base:analysis/cfd_results.json#ratio|x|1}} times the area-rule estimate ({{j:base:analysis/cfd_results.json#D_model|N|0}}); the workstream concluded the result was an upper bound and not a validation, because the closed equivalent body has a blunt nose and the numerical dissipation of first-order upwind adds drag. The attempted second-order (van Leer) restarts on the same mesh failed with floating-point exceptions (source: analysis/cfd_results.json note). The CFD workstream's later full-aircraft sweep at M1.1 is documented as second order (van Leer reconstruction, first order for the first 6 ms of the impulsive start); the M1.2 and M1.02 runs were made by the aero-calibration thread and the project convention is first order at M1.2. A first-order result is conservative (high) in drag. Whether the M1.2 first-order drag overstates the real value by a few percent or tens of percent is not measured, and it is one reason the T/D at M1.2 is not assured.

::open Run M1.2 second order on the 12.5 mm mesh with a first-order ramp, and quantify the dissipation drag against the first-order value.

## 5.4 Mesh, time convergence and wall treatment

The 3-D runs use <code>snappyHexMesh</code>: a background hexahedral block with refinement boxes around the airframe and surface refinement, with 252 to 256 thousand cells and a surface cell size of 12.5 mm (source quote: cfd/revE_sweep/REPORT.md). The wing, canard and fins are closed solids unioned to the closed, inlet-subtracted equivalent body. Because the Euler runs have no wall (the slip condition on the surface), the notion of <i>y<sup>+</sup></i> does not apply there and the near-surface resolution is set by the surface cell size and the shock-capturing needs; the low-speed RANS runs (40 m/s) use wall functions with <i>y<sup>+</sup></i> of the order of 100 to 700, which is why separated flow above α of about 10° is called indicative only in the CFD records. The conclusions:

- A change of attitude takes about 50 ms (about 5.5 body-lengths of flow) to settle. A 16 ms restart at α = 4° over-predicted CL by 14 % and Cm by a factor of 1.8 (source quote, cfd/revE_sweep/REPORT.md). The converged M1.1 lift slope is {{j:base:analysis/aerofast/converged_m110.json#CLa|x|2}} per radian and the neutral point {{j:base:analysis/aerofast/converged_m110.json#NP|m|2}}; both are 56 ms values.
- The mesh ladder (below) shows the neutral point moving with surface cell size, so the Rev E values are not mesh-independent; the shift of the NP between 25 mm and 12.5 mm cells is a few percent of the MAC.

::gen aero.mesh | Rev E mesh ladder at M1.1, α 3°: lift slope and neutral point against surface cell size for the full aircraft and the body alone (20 ms impulsive-start values), with the 56 ms converged value. | analysis/aerofast/mesh_ladder.json; analysis/aerofast/converged_m110.json

## 5.5 Verification status and uncertainty bands

Verification asks whether the code solves the equations correctly; validation asks whether the equations describe the flow. Neither is complete for the Rev E/F CFD.

| Check | Status | Evidence |
|---|---|---|
| Closed-form area rule against Sears-Haack | Done, tolerance 0.2 % | tests/aerofast: Ward integral reproduces 9π/2 (S<sub>max</sub>/l)² |
| Euler CFD against Sears-Haack body | **Not run** | No run in the tree; would give the numerical wave-drag error directly |
| Euler CFD against a cone-cylinder (Taylor-Maccoll surface pressure) | **Not run** | Exact conical-flow solution is the standard benchmark |
| Time convergence | Done for the Rev E runs | 56 ms histories, impulse restarts shown biased |
| Mesh convergence, transonic | **Not completed** | Coarse CD 0.0427 against medium 0.0360 (source quote, cfd/revE_sweep/REPORT.md); no fine mesh |
| Mesh convergence, low speed (RANS) | Partial | At α = 12° medium and fine CL agree within 3 %; at α = 4° the medium mesh is 16 % low in CL (source quote) |
| Axisymmetric CFD against closed-form | Done, stable ratio | CFD over Ward: {{j:base:analysis/aerofast/calibration.json#E_axi_M1.1.mean|x|2}} ± {{j:base:analysis/aerofast/calibration.json#E_axi_M1.1.sd|x|2}} |

The Taylor-Maccoll equation for the flow over a cone at zero incidence, the exact benchmark for the nose and the base cone of this body, is

$$ \frac{\gamma-1}{2}\left[1 - V_r^2 - \left(\frac{dV_r}{d\theta}\right)^2\right]\left[2V_r + \frac{dV_r}{d\theta}\cot\theta + \frac{d^2V_r}{d\theta^2}\right] - \frac{dV_r}{d\theta}\left[V_r\frac{dV_r}{d\theta} + \frac{dV_r}{d\theta}\frac{d^2V_r}{d\theta^2}\right] = 0 $$

with the velocity made non-dimensional by the stagnation speed [@Anderson; @LiepmannRoshko]. A cone-cylinder at M1.1 and M1.2 on the project meshes would give an error band for the surface pressure that no current run provides, and a Sears-Haack body would give the numerical wave-drag error for the area-rule comparison.

The uncertainty used downstream is a one-sigma value of about 12 % on drag. It combines the leave-one-out error of the fast model against the CFD runs (Section 4.7) with the unquantified mesh and scheme error; it is a planning number for the Monte-Carlo, not a derived confidence interval. For pitch, the REPORT records a moment accuracy of about 0.01 in Cm and, from the mesh ladder, a neutral-point uncertainty of about ±5 % MAC (source quotes, cfd/revE_sweep/REPORT.md).

::gen aero.cfdruns | Pressure drag of the 3-D Euler runs, split by component (M1.1, 3 km, α 0). | analysis/cfd3d_runs.json
::gen aero.valid | Fast-model drag error against each CFD run. | analysis/aerofast/validation.json

## 5.6 Rev E results (history; superseded by 5.11 for drag)

The Rev E sweep covers pitch and sideslip at M1.1, controls (canard and elevon deflection) and a low-speed RANS point. The following are source quotes from the CFD workstream (labelled Rev E; the geometry has the centre fin replaced by tip fins and the canard at the Rev E size):

- Pitch neutral point, tip-fin geometry: M1.1 at 83.9 in (2.131 m), static margin +26 % MAC; M0.9 +35 %; M0.6 +12 %; 40 m/s RANS +4 %. The margin falls steeply at low speed.
- Sideslip at M1.1: CY<sub>β</sub> −1.68, Cl<sub>β</sub> −0.19, Cn<sub>β</sub> +0.43 per radian.
- Drag (M1.1, 3 km, α 0, Euler pressure): tip-fin winner 534 N (120 lbf) (body 377, wing 99, up fins 42, down fins 13 N).
- Low-speed RANS at 40 m/s: CL<sub>α</sub> 1.85 per rad; the pitching moment turns nose-up at α of 9 to 10°.

(Source: cfd/revE_sweep/REPORT.md, Rev E.5 geometry; the canard-delta moment reference was the Rev E CG at 2.0066 m, which differs from the Rev F.2 CG of {{f2.geom.xcg}}; the static margin is therefore not directly comparable with Section 7, see the conflicts there.)

::fig base:cfd/revE_sweep/figs/contours_centre_a4.png | [Rev E] Centre-plane Mach contours at α = 4°, M1.1. | cfd/revE_sweep (Rev E, latest converged CFD)
::fig base:cfd/revE_sweep/figs/alpha_curves.png | [Rev E] Lift and moment curves from the CFD sweep. | cfd/revE_sweep (Rev E)
::fig base:cfd/revE_sweep/figs/lowspeed_alpha.png | [Rev E] Low-speed RANS angle-of-attack sweep (40 m/s). | cfd/revE_sweep (Rev E)

## 5.7 Low-speed aerodynamics: VLM and DUST

The vortex-lattice method (VLM) replaces each lifting surface by a grid of horseshoe vortices with the control point at three-quarter chord of each panel; the boundary condition of no flow through the surface gives a linear system for the circulations,

$$ \sum_{j}\mathbf{A}_{ij}\,\Gamma_j = -\,\mathbf{V}_\infty\cdot\mathbf{n}_i, \qquad \mathbf{A}_{ij} = \mathbf{v}_{ij}\cdot\mathbf{n}_i \;\;\text{(Biot-Savart)}, \qquad L = \rho V_\infty \sum_j \Gamma_j\,\Delta y_j $$

and the Kutta-Joukowski theorem gives the forces [@Drela; @Raymer]. It has no thickness, no viscosity and no vortex roll-up, so it holds for attached flow. DUST is a vortex-particle and vortex-lattice code, treating the wake as free vortex particles [@DUST]. The project used DUST 0.7.2 with full-span parametric lattices (the mesh-symmetry option fails on the 64° delta with a sewing error, and the fin case produced NaN). DUST is a potential-flow code: it has no vortex lift or stall, and its lift is 7 to 19 % below the VLM (source: lowspeed/HANDOFF.md). The wing-alone DUST lift slope in the cross-check is {{j:base:analysis/dust_crosscheck.json#dust_CLa_wing|x|2}} per radian against {{j:base:analysis/dust_crosscheck.json#model_CLa_wing|x|2}} for the model, so the wing-alone model value is lower than DUST, and the VLM table carries the wake factor and the canard interference. DUST is a cross-check of the VLM; neither gives the high-angle separated flow.

::gen aero.dust | VLM, DUST and the Polhamus vortex-lift curve against angle of attack. | analysis/lowspeed/dust_vs_vlm.json; analysis/lowspeed/lowspeed_results.json
::fig base:lowspeed/figs/dust_vs_vlm.png | [Rev E] DUST against VLM lift (as plotted by the low-speed workstream). | lowspeed/ (Rev E)
::fig base:lowspeed/figs/cl_alpha.png | [Rev E] Low-speed lift curve. | lowspeed/ (Rev E)
::fig base:lowspeed/figs/landing_roll.png | [Rev E] Landing roll against touchdown speed. | lowspeed/ (Rev E)

## 5.11 Rev G.2 drag story: 3-D Euler CFD against the chain

The Euler pressure drag by component at Mach 1.05, 9 km (cfd/converge split.py, results/split_cv_*_M105_h9_a0_base.json on the PR #86 branch; quoted here because the branch is not in the package alias list):

| Component (Euler pressure drag, N) | G.0 clean | F.2 clean |
|---|---:|---:|
| Body (inlet-subtracted equivalent) | 215.2 | 208.4 |
| Wing | 42.1 | 53.6 |
| Canard | 8.7 | 21.5 |
| Tip fins | 22.0 | 19.3 |
| **Total pressure drag** | **288.0** | **302.8** |

By body station for G.0: nose (x < 0.12 m) 26.6 N, ramp 0.12 to 0.25 m 14.0 N, 0.25 to 0.60 m -3.0 N, 0.60 to 1.10 m 8.2 N, 1.10 to 1.80 m 93.3 N and the aft section 1.80 m to the tail 76.2 N: about 79 % of the body drag (169.5 of 215.2 N) sits at x = 1.10 m and aft, which is where the wing, gear zone and boat-tail interact. The old chain's fuselage table gave 103 N of body wave drag, so it was a stale Rev D table. Mesh convergence of these runs is the coarse/medium/fine family (ratio 1.4, fine about 690 thousand cells) with a Celik GCI tool (gci.py); the Mach 1.05 transonic cases are medium mesh only, so the 12 % drag uncertainty of 5.5 stays.

**Theory: why a body-dominated total is expected.** At Mach 1.05 the wave drag of a slender body follows from the area-rule: with cross-section area S(x), the Ward-Sears-Haack minimum for a given length l and volume is 9&pi;/2 (S_max/l)&sup2; times q, and any departure of the area curve from the Sears-Haack shape (the fairing swell, gear blister, tail cone) adds wave drag. A body-dominated total is therefore a statement about the volume distribution, and the drag-recovery levers are shaping (area distribution, nose bevel, duct ramp) not a smaller wing.

::fig base:package/assets/cfd/area_g0_clean.png | Area distribution of the G.0 clean body against Sears-Haack (repeated from 5.0 for the derivation above). | cfd/converge (PR #86, Rev G.0)

**Effect on the programme at rc2c (history; superseded by the jet-on CFD basis of 5.0)** (REV_G2F_PREP.md 11:30Z, Rev G.2). With the CFD-clean 440 N the transonic drag factor is k = 1.23 (440 / 357); with externals (+45 N) and fins out (-9 N) it was 476 N, k = 1.33, which does not close in the six-DOF (break-even k about 1.25 at 8 km). The tank grows with k (+0.86 kg at k 1.33, +0.57 at 1.22). Dash probabilities and mass for the rc7 bill are in section 12; the six-DOF dash matrix of rc2c is in 16.0a and the rc6 runs are in 16.0.

## 5.12 Low-speed canard CFD (PR #95, Rev F.2 and G.0)

Source: cfd/lowspeed/REPORT.md on branch claude/project-thread-pjkld3 (PR #95, draft, 2026-12-22; figures copied from that branch). Incompressible steady RANS (simpleFoam, k-omega SST, wall functions) at 126 kt (64.8 m/s) sea level, meshes coarse 99 thousand, medium 254 thousand, fine 692 thousand cells (ratio 1.4); force is surface pressure only, so drag is pressure drag. The reference is S 0.25 m², mean chord 0.4835 m and CG x 2.0066 m (the Rev E dash CG, not the G.2 CG); the G.0 wing is 0.20 m² on the same reference, so multiply by 1.25 for wing-referenced values.

Theory: a canard adds lift L_c = q S_c C_Lc at an arm l_c ahead of the CG, so dC_m/d&delta; = (S_c l_c / (S c&#772;)) dC_Lc/d&delta; (1 + a small upwash term). Its wake lowers wing lift (Rev E VLM: 0.80 x), so the net lift changes by at most 0.02 per 10 deg: a moment device, not a lift device. Canard deflection is about a 30 % root-chord pivot, positive trailing edge down.

| Canard effectiveness dC<sub>m</sub> per deg (S 0.25 reference) | &alpha; 0 | &alpha; 4 (medium) | &alpha; 8 | &alpha; 12 | &alpha; 14 |
|---|---:|---:|---:|---:|---:|
| F.2 0.068 m², 0 to 10 deg | 0.0086 | 0.0091 | 0.0083 | 0.0048 | 0.0050 |
| F.2 0.068 m², 10 to 20 deg | 0.0111 | 0.0055 | 0.0001 | 0.0010 | 0.0007 |
| F.2 0.045 m², 0 to 10 deg | 0.0026 | 0.0034 | 0.0034 | 0.0013 | 0.0012 |
| F.2 0.045 m², 10 to 20 deg | 0.0055 | 0.0026 | 0.0027 | 0.0015 | 0.0012 |
| G.0 0.068 m², 0 to 10 deg | 0.0146 | 0.0127 | 0.0135 | 0.0103 | 0.0098 |
| G.0 0.068 m², 10 to 20 deg | 0.0112 | 0.0046 | 0.0018 | 0.0020 | 0.0026 |

Findings (from the report): (a) the 0.068 m² canard gives **2.7 x** the moment of the 0.045 m², more than the 1.5 x area ratio, because the small canard is partly stalled by &alpha; 4 plus 10 deg; (b) **both saturate past about 10 deg**: beyond 10 deg the canard adds little once &alpha; is 4 deg or more; (c) the G.0 slope is larger than F.2 (0.0127 against 0.0091 per deg) partly because the moments use the unchanged reference CG; (d) at 125 kt (q 2,533 Pa) the moment per 10 deg is 27.9 N m (20.6 lbf ft) for F.2 0.068 m², 10.4 N m (7.7 lbf ft) for F.2 0.045 m² and 38.9 N m (28.7 lbf ft) for G.0 0.068 m²; (e) lift is linear to &alpha; 14 (F.2) and 18 (G.0) with **no pitch-up onset found**, unlike Rev E.6 (about 9 deg), but steady RANS can miss unsteady separation, so the SAS alpha limiter stays; (f) the bare airframe is statically unstable at the reference CG (C<sub>m&alpha;</sub> about +0.033 per deg). Grid convergence (F.2, &alpha; 4): C<sub>L</sub> 0.1153 / 0.1465 / 0.1505 coarse/medium/fine, GCI 0.5 % (use 3 %); C<sub>m</sub> 0.1143 / 0.1188 / 0.1210, GCI 2.3 %; coarse C<sub>L</sub> is 23 % low. Uncertainty: use &plusmn;15 % on canard dC<sub>m</sub> in the Monte-Carlo. Not modelled: ground effect, gear down (blisters only) and other speeds.

The report recommends 0.068 m² with a plan for 10 to 12 deg, and asks the six-DOF to confirm; the six-DOF G.2 report (rc2c) applies a x1.40 canard moment re-reference and not yet the x1.59 at M < 0.3 from this CFD (16.0a); the rc6 six-DOF runs use the CFD low-speed tables (SSRC_CFDLS, canard slope 0.0125 per deg, stall at 16.3 deg local incidence). The earlier gear-thread statement that the six-DOF canard moment was 8 times below CFD is on the Rev E calibration and is superseded by these runs (13.5).

::fig base:package/assets/cfd/ls_g0_canard_eff.png | Rev G.0 canard effectiveness against angle of attack, 0.068 m² (low-speed RANS, 126 kt). | cfd/lowspeed/figs/g0_canard_eff.png (PR #95)
::fig base:package/assets/cfd/ls_f2_canard_eff.png | Rev F.2 canard effectiveness, 0.045 and 0.068 m². | cfd/lowspeed/figs/f2_canard_eff.png (PR #95)
::fig base:package/assets/cfd/ls_g0_sweep.png | Rev G.0 lift, moment and drag against angle of attack for canard 0, 10 and 20 deg. | cfd/lowspeed/figs/g0_sweep.png (PR #95)
::fig base:package/assets/cfd/ls_f2_sweep.png | Rev F.2 lift, moment and drag sweeps. | cfd/lowspeed/figs/f2_sweep.png (PR #95)

### 5.12.1 Addenda (PR #95, branch claude/project-thread-pjkld3, cfd/lowspeed/REPORT.md, 2026-12-22): neutral point and gear stowage

Set-up (Addendum 2): the CAD STEP bodies of the Rev G.2 long OML (body, spine, nose pocket, main-gear fairings, wing, canard, upper fins; chute blister excluded) are fused into one closed solid; medium mesh about 250,000 cells, 126 kt, free air, canard 0, S_ref 0.25 m², c̄ 0.4835 m, moments about x 2.0066 m unless stated; the neutral point is the secant of the pitching-moment curve between alpha 8 and 12 deg. The neutral point follows from $x_{np} = x_{ref} - \dfrac{C_{m,\alpha}}{C_{L,\alpha}}\,\bar c$ with nose-up moment positive, evaluated as the secant slope between the two alphas. From the rounded table values (core: CL 0.244 and 0.397, Cm 0.242 and 0.395) the formula gives about 1.52 m against the 1.544 m of the thread's own script, and 1.35 m against 1.382 m for the sponsons; the 0.02 to 0.03 m offset is inside the ±0.03 m interval scatter and the thread's values are the ones quoted.

| Variant | x_np (m) | Cm about 1.582 m, alpha 8 / 12 deg |
|---|---|---|
| core (body, wing, canard, fins) | 1.544 | +0.024 / +0.036 |
| long OML, original sponsons 95 x 40 mm | 1.382 | +0.149 / +0.230 |
| a: low-profile sponsons 60 x 26 mm | 1.463 | +0.071 / +0.113 |
| b: under and behind the wing | 1.551 | +0.042 / +0.053 |
| c: centreline belly bulge | 1.541 | +0.022 / +0.036 |
| d: wing-root bulge | 1.556 | +0.030 / +0.039 |
| gear_d2 (updated, 13 mm bulge) | 1.548 | +0.031 / +0.042 |

Findings: (1) body size is not the cause: the core NP of 1.54 to 1.57 m matches the G.0 value of 1.50 to 1.52 m; the original sponsons alone move the NP forward by 0.17 to 0.29 m. (2) Mechanism at alpha 12 deg: about +0.13 of lift on the fairing region x 1.1 to 1.6 m and about -0.09 on the inboard wing and body at x 1.8 to 2.3 m, net +0.04, with Cm +0.233 of which +0.22 comes from the forward lift. (3) Variants b, c and d are within 0.003 to 0.013 m of the core NP; variant a keeps 0.08 m of the shift. (4) Moving the wing 0.06 m aft moves the NP by +0.031 / +0.014 / +0.034 m (alpha 4 to 8 / 8 to 12 / 12 to 16 deg), mean +0.026 m, half of the +0.056 m of the chain. (5) NP also moves aft with alpha by about 0.08 m between alpha 6 and 14 deg; core 4 to 8 deg gives 1.573 m. Uncertainty: mesh ±2 % in CL and Cm, NP interval scatter ±0.03 m, so a margin below 0.03 m is not resolved; RANS, pressure force only, fairings act through their shape and the gear legs and wheels are not modelled. REV_G2_RC7.md quotes core 1.544 m and gear_d3 1.556 m; the landing CG of 1.573 to 1.594 m is therefore 0.03 to 0.05 m aft of the NP (section 16.0.1). The fine-mesh (670,000 cells) values are 0 to +0.05 m aft of medium (G.0 canard 0: 1.489, 1.556, 1.569 m in the three intervals). Numbers in this subsection are hand-typed from the report addenda.

::fig pf:cadasm/g2/figs/fig3_area.png | Net cross-section area of the Rev G.2 body with the original main-gear blisters in red: the external fairings were 64 cm² of frontal area (REV_G2_RC6.md) and are the geometry that moved the NP forward. | cadasm/g2/figs (CAD thread)

## 5.13 Drag-reduction experiments ("Cut transonic drag with CFD experiments", PR #100)

Status at 2026-12-22 22:50Z: **mostly delivered, nothing booked.** Source: cfd_dragcut/RESULTS.md, HANDOFF.md and the results folder (OpenFOAM v2406 rhoCentralFoam, Euler, medium mesh about 255 thousand cells, Mach 1.05, 8 km, q 27.47 kPa; airframe-only pressure force = body + canard + wing + fins + the annulus at the body end, plume surfaces excluded; variants are 36 ms mapped runs from the baseline, force spread over the last five write times about 0.3 N; the noise floor is the 0.9 N of the mapped control). The CFD OML is the study2 long body (area_curve_G2_long.csv); the CAD part-set skin was first reported 7 mm thinner at x 1.5 to 1.8 m and 11 to 23 mm fatter at x 2.2 to 2.4 m, a statement later withdrawn as a stale read (5.0).

| Case | Airframe force (N) | Change (N) | Notes |
|---|---|---|---|
| Baseline (impulsive, 56 ms) | 215.7 | 0 | body 148.0, canard 6.8, wing 46.8, fins 15.9, annulus -1.8 |
| Mapped control | 214.8 | -0.9 | noise floor |
| E1 fin sweep 40 deg, 292 mm | 203.3 | -12.4 | fins 15.9 to 4.1 |
| E1 fin sweep 45 deg, 292 mm | 199.8 | -15.9 | fins 15.9 to 1.0 |
| 235 mm fin swept 45 deg | 205.4 | -10.3 | fins 4.4 |
| 235 mm fin straight 18.1 deg (booked fin) | 218.0 | +2.3 | fins 15.8, wing +5.1, body -2.6 |
| E2 thickness x0.75 (wing, canard 3 %, fins 2.25 %) | 189.9 | -25.8 | wing -17.5, canard -2.9, fins -6.6 |
| E5 dorsal fin 0.07 m², 45 deg, 3 % (replaces the tip fins) | 211.0 | -4.7 | 11 N worse than the swept tip fins; dropped |
| Cone plume (jet exit 47 to 55 mm) | 212.9 | -2.8 vs capped | the cap artefact removed; total 225.9 N |
| Expanded plume (75 mm bulge) | 204.4 | -11.3 | boat-tail -8 N |
| Dry jet (35 mm exit, annulus exposed) | 227.4 | +11.7 | boat-tail +7, annulus +5.4 |
| Pointed nose (x^1.5 area growth) | 198.9 | -14.0 vs cone | flat-nose-face artefact |

Reading: the baseline is body-dominated (148.0 of 215.7 N, 69 %), as the area-rule theory of 5.11 predicts; the wing carries 46.8 N and the fins 15.9 N. Sweeping the tip fin cuts at most 16 N, the thickness reduction is the biggest lever (-25.8 N) but changes the structure (thinner wing and fins), and the booked straight 235 mm fin is neutral within the method (+2.3 N; rc6 carries +2 N). REV_G2_RC6.md books none of these credits (T7 sweep, -10.3 N, is conditional); the rc8 booking (409 N + 3 N tail + 20 N gear fairing) has no credit in it.

**Sideslip, 3 deg, Euler pressure forces.** The yaw moment is $M_z=\sum[(x-x_{ref})F_y-yF_x]$ and $C_{n\beta}=-M_z/(q\,S\,b_{ref}\,\beta)$ (stable positive), with $S_{ref}=0.25$ m², $b_{ref}=0.6325$ m, $\beta=0.05236$ rad; moving the reference from 2.0066 m to $x'$ gives $M_z'=M_z+(2.0066-x')F_y$ with $F_y$ about -430 to -460 N, so moving forward adds stability. Mapped runs of 44 ms from the alpha 0 case:

| Case | C_nβ about 2.0066 m | about 1.51 m | about 1.55 m (dash CG) | about 1.58 m | C_Yβ per rad | Fin-root bending, windward / leeward (N m) |
|---|---|---|---|---|---|---|
| Baseline 292.5 mm fins, 18 deg | -0.334 | +0.662 | +0.582 | +0.522 | -1.27 | 24.5 / 21.2 |
| 235 mm fin swept 45 deg | -0.357 | +0.484 | +0.416 | +0.365 | -1.07 | 21.3 / 11.7 |
| 235 mm fin straight 18.1 deg | -0.430 | +0.484 | +0.410 | +0.355 | -1.16 | 17.1 / 15.9 |
| Dorsal 0.07 m², 45 deg | -0.698 | +0.245 | +0.169 | +0.112 | -1.20 | 27.3 (single fin) |

The chain's C_nβ of +0.8 to +1.2 per rad at the dash (reference unknown to the CFD thread) is not reproduced: at the dash CG of 1.55 m the CFD gives +0.58, +0.42 and +0.17 per rad. Euler is inviscid, uses the equivalent body (no inlet flow) and only 3 deg; the forebody and the wing contribute the destabilising part, and the root bending scales linearly with beta only as an assumption. The six-DOF yaw-damper recheck on these values is pending (LEVER_TRACKER.md).

**Gear (history at 22:50Z, then rc8).** At the 22:50Z handoff no gear result existed; gear_d2 was never run and gear_c was dropped. The gear cases that followed are summarised in 5.0 item 5 and section 11C.2. The jet-on dash drag at Mach 1.05, 8 km, alpha 0 on the CAD-exported OML with the cone plume (to compare with the 226 N cone-plume total) has still not been reported.

::fig pf:cadasm/g2/figs/fig4_trade.png | Left: usable fuel against a uniform skin bump (dashed line: the 6.87 L requirement). Right: slender-body wave-drag screening at Mach 1.05, 8 km for the frozen master, the strict recut and the Rev G.2 skins (about 43 to 53 N, read from the bars). The skin used by the CFD and the CAD is the long shaped one. (CAD thread.) | cadasm/g2/figs (Rev G.2)

::open Rev E tables in 5.6 are history: the clean G.0 and F.2 Euler drag is in 5.11 (rc2c basis) and the rc8 basis is 5.0 and 5.13.
::open Jet-on dash drag at Mach 1.05, 8 km must be rerun on the CAD part-set skin with the ABM-1 tail growth (+3 N booked, 5.3 mm) and the d3h6 fairing; the booked 409 N airframe figure is the older baseline plus 30 N of externals, and the 20 N gear booking rests on OML-body runs (net-body d3h6 and d3h6b/c2 still queued).
::open FINAL VALUES PENDING: low-speed fairing CFD and six-DOF flare retune. Interim 126 kt (stowed fairing, free air, alpha 6 deg): dCL {{rc8.dCL_ls}}, dCm +{{rc8.dCm_ls}}; alpha 10 deg: -0.0363 / +0.0223; Mach 1.05: dCL {{rc8.dCL_m}}, dCm +{{rc8.dCm_m}}. The landing configuration (wheel down) has a different shape and no CFD; landing inside limits 14 of 24 against 17 of 24 and P90 sink 2.78 against 1.06 m/s if the increments apply.
::open Gear fairing fit: hardware-to-shell clearances of 0.35 to 0.93 mm (housing 0.35, pedestal 0.58, wheel 0.89, strut 0.93 mm) are below the 1.0 mm rule, and the saddle and band (0.3 to 1.5 mm proud) have no CFD (CAD PR 138, REPORT_RC8_PART_SET.md).
::open Source conflict: whether the clean 288 N / 303 N Euler results behind the rc2c x1.87 calibration carry the end-cap suction seen in the plume stand-in (164 N) is not shown in the files read; the calibration is treated as history.
::open Source conflict: the NP in this section is the medium-mesh CFD (1.544 m core, scatter ±0.03 m); the evaluation chain gave an NP about 0.29 m further aft and cannot be used for the absolute CG window (CG_TRAVEL.md).
::open Calibration x1.87 holds only at 9 km, Mach 1.05; check at 8 km and Mach 1.10 and with the G.2 body (2.57 m). Body wave drag in the chain was a stale Rev D table (103 N against 215 N CFD).
::open Source conflict: PR #95 reports a moment reference CG of 2.0066 m (Rev E dash CG); the rc2c CG differs, so low-speed moments must be re-referenced with C<sub>m</sub>' = C<sub>m</sub> + (x_cg - x_ref)/c&#772; C<sub>N</sub> before use.
::open Pitch-up above α of about 9° on the Rev E geometry: confirm on Rev F.2 and with a vortex-breakdown-capable method.
::open Mesh independence (fine mesh at M1.1 and M1.2) and a second-order scheme at M1.2.
::open Euler verification on a Sears-Haack body and a cone-cylinder (Taylor-Maccoll) to put an error band on the wave drag.
