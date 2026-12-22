---
id: aeroelastics
num: 10
title: Aeroelasticity and flutter
group: Structures
status: draft
blurb: Quasi-steady and doublet-lattice flutter screens for wing, canard and fins; GVT plan.
chapters: [flutter, flutter_dlm]
links: [structures, sas]
reqs: [R10]
---
::key Minimum flutter ratio (Rev F eval) | {{flutter.min}}
::status The screens show flutter speed ratios above the assumed 1.15 criterion for the evaluated Rev F surfaces, but the doublet-lattice verification and the ground vibration test are not done at the Rev F.1 geometry.

## 10.1 Theory

Flutter appears when the aerodynamic stiffness and damping couple two structural modes so that the net damping goes negative. A typical-section model of bending <i>h</i> and torsion <i>α</i> with natural frequencies ω<sub>h</sub> and ω<sub>α</sub> has the flutter speed estimated from the ratio

$$ V_f \propto \omega_\alpha\,b\,\sqrt{\mu}\,\ r_\alpha, \qquad \mu = \frac{m}{\pi\rho b^2} $$

where <i>b</i> is the semichord, <i>μ</i> the mass ratio and <i>r<sub>α</sub></i> the radius of gyration. The workstream uses a quasi-steady screen and a doublet-lattice (DLM) verification: the doublet-lattice kernel solves for the unsteady lifting pressure on panels at reduced frequency <i>k = ωb/V</i>, and the flutter point is the crossing of the V-g curve at zero damping [@Anderson]. The margin is the ratio of flutter speed to the dive speed.

::fig base:aeroelastics/figs/fig9_3_envelope.png | [Rev E] Flutter envelope. | aeroelastics/ (stale)
::fig base:aeroelastics/figs/fig9_1_vg_fin.png | [Rev E] V-g plot for the fin. | aeroelastics/ (stale)
::fig base:aeroelastics/figs/fig9_6_modes.png | [Rev E] Mode shapes. | aeroelastics/ (stale)
::fig base:aeroelastics/dlm/figs/fig_dlm_mach.png | [Rev E] DLM flutter against Mach. | aeroelastics/dlm (stale)

::open DLM rerun at Rev F.1; ground vibration test plan (GVT) executes on hardware.
