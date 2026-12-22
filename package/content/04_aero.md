---
id: aero
num: 4
title: Aerodynamics model and drag buildup
group: Aerodynamics
status: draft
blurb: Vortex-lattice lift, supersonic drag components, the CFD-calibrated fast model.
links: [cfd, performance, sc]
---
::status The fast model is calibrated to CFD and is trusted only inside the CFD envelope. Drag at M1.1 carries a ±12 % one-sigma uncertainty (CFD).

## 4.1 Theory

Lift-curve slope of a low-aspect-ratio wing in subsonic compressible flow follows the Helmbold relation

$$ C_{L\alpha} = \frac{2\pi A\!R}{2 + \sqrt{4 + A\!R^2\,\beta^2\left(1 + \tan^2\Lambda_{c/2}/\beta^2\right)}}, \qquad \beta = \sqrt{|M^2 - 1|} $$

[@Helmbold; @Raymer] (the wing-section efficiency factor is taken as 1), and supersonic slender-wing lift follows <i>C<sub>Lα</sub> ≈ (π/2) A\!R</i> from slender-body theory [@Jones]. Wave drag of a slender body in supersonic flow depends on the second derivative of its area distribution (see section 12), and the supersonic skin-friction drag on the flat-plate result with a compressibility correction [@Hoerner]. Total drag combines these with base, interference and installation terms.

::fig base:models/master/fig_areaRule.png | Area distribution used for wave drag. | models/master
::fig base:cfd/revE_sweep/figs/drag_split.png | [Rev E] Drag split from the 3-D CFD sweep. | cfd/revE_sweep (stale)
::fig base:cfd/revE_sweep/figs/alpha_curves.png | [Rev E] Lift and moment curves from the CFD sweep. | cfd/revE_sweep (stale)

::open Rev F.1 pod, fairing and gear-blister drag are not in the aero database.
