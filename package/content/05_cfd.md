---
id: cfd
num: 5
title: CFD: OpenFOAM, VLM and DUST
group: Aerodynamics
status: draft
basis: F2
blurb: Finite-volume Euler method, scheme and mesh choices, verification status, uncertainty bands; low-speed VLM and DUST.
chapters: [cfd, lowspeed]
links: [aero, performance]
---
::key Full-aircraft mesh (Rev E) | 252 to 256 thousand cells, 12.5 mm surface cells (source quote)
::key Converged lift slope M1.1 (56 ms, Rev E) | {{j:base:analysis/aerofast/converged_m110.json#CLa|x|2}} per rad
::key Neutral point M1.1 (Rev E geometry) | {{j:base:analysis/aerofast/converged_m110.json#NP|m|2}}
::status The latest converged CFD is Rev E (inviscid Euler, rhoCentralFoam, 252 to 256 thousand cells). The converged Rev F.2 geometry CFD (canard {{f2.geom.canard}}, tip fins, pod, fairing, gear blisters) is in progress in another thread, so every CFD number on this page is a Rev E number, flagged as such. Mesh independence, a second-order scheme at M1.2 and a verification against the Sears-Haack and cone-cylinder benchmarks are not done; the drag uncertainty of about 12 % reflects that.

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

## 5.6 Rev E results (latest converged CFD)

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

::open Converged Rev F.2 geometry CFD (canard, tip fins, pod, fairing, gear blisters) is in progress in another thread; replace the Rev E tables when it lands.
::open Pitch-up above α of about 9° on the Rev E geometry: confirm on Rev F.2 and with a vortex-breakdown-capable method.
::open Mesh independence (fine mesh at M1.1 and M1.2) and a second-order scheme at M1.2.
::open Euler verification on a Sears-Haack body and a cone-cylinder (Taylor-Maccoll) to put an error band on the wave drag.
