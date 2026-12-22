---
id: aero
num: 4
title: Aerodynamics model, theory and drag buildup
group: Aerodynamics
status: draft
basis: mixed
blurb: Supersonic linear theory, delta-wing vortex lift, area rule, the fast model recalibrated to 3-D Euler CFD (x1.87 on the transonic increment, Rev G.2 rc2c) and its uncertainty; F.2 and Rev E numbers kept as history.
links: [cfd, performance, sc, config]
reqs: [R3]
---
::key Wing area, G.2 rc2c | {{g2.geom.wing_area}} (history: F.2 {{f2.geom.wing_area}})
::key Chain transonic increment calibration | {{g2c.drag_scale}}
::key Chain drag, M1.05, 8 km / 9 km, Rev G.2 rc2c | {{g2c.D8}} / {{g2c.D9}}
::key 3-D Euler CFD, clean, M1.05, 9 km: G.0 / F.2 | {{g2c.drag_g0}} / {{g2c.drag_f2}} (old chain {{g2c.drag_oldchain}})
::key Dash P(T/D >= 1), 8 km, mid Reynolds: 6 % rating / R-lite | {{g2c.dash.a.h8.mid}} / {{g2c.dash.b.h8.mid}}
::status The fast aerodynamic model is calibrated to Euler CFD and to a vortex-lattice method (VLM). On Rev G.2 rc2c its transonic increment is multiplied by {{g2c.drag_scale}} so that it reproduces the clean 3-D Euler drag at Mach 1.05, 9 km ({{g2c.drag_g0}} for G.0, {{g2c.drag_f2}} for F.2) that the old chain under-predicted ({{g2c.drag_oldchain}} for G.0, about 83 N low). At 8 km, Mach 1.05 the chain now gives {{g2c.D8}}. The theory in 4.2 to 4.5 is unchanged and valid; the F.2 drag tables and the Rev E CFD numbers in 4.6 to 4.8 are history, marked as such. Drag at M1.1 carries a one-sigma uncertainty of about 12 % from the CFD; the 1.87 factor is fitted at one point (9 km, Mach 1.05) and assumed elsewhere.

## 4.0 Rev G.2 rc2c: the drag basis

Baseline: one JetCat P550 plus a 127 mm dash afterburner, wing {{g2.geom.wing_area}}, fuselage 2.57 m, dash at Mach 1.05 and 8 km (docs/revG/REV_G2_RC2.md, 2026-12-22; Rev F.2, P1000, Mach 1.1 is the reference design). What changed in the aerodynamic basis:

| Item | Before (Rev G.0 to G.2 provisional) | Rev G.2 rc2c |
|---|---|---|
| Clean drag, M1.05, 9 km | {{g2c.drag_oldchain}} (chain) | {{g2c.drag_g0}} (3-D Euler CFD, clean G.0); F.2 {{g2c.drag_f2}} |
| Chain transonic increment | x1 | x{{g2c.drag_scale}} (F.2 needs 1.90, G.0 needs 1.85) |
| Chain drag, M1.05 | 357 N at 9 km (G.0) | {{g2c.D9}} at 9 km, {{g2c.D8}} at 8 km (k = {{g2c.k}} against the old chain) |
| Body wave drag | stale Rev D table, 103 N | 215 N in the G.0 CFD body (REV_G2_SOURCE_CONFLICTS.md) |
| Externals | tail friction + tolerance, layout L 15, main fairings 15, growth 10, chute 0.5: about +45 N | same placeholders; CFD pending |

**Source conflict (REV_G2_SOURCE_CONFLICTS.md, G.2 provisional).** The chance of the dash was carried as 0.83 if the chain stands and about 0.10 at 9 km (0.05 at 8 km) once the clean-G.0 CFD is believed. rc2c books the CFD-consistent chain: P(T/D >= 1) at Mach 1.05, 8 km, mid Reynolds is {{g2c.dash.a.h8.mid}} with the 6 % rating and {{g2c.dash.b.h8.mid}} with R-lite (none / full Reynolds loss, 6 % rating: {{g2c.dash.a.h8.none}} / {{g2c.dash.a.h8.full}}; R-lite: {{g2c.dash.b.h8.none}} / {{g2c.dash.b.h8.full}}). Median thrust over drag at the mid case is {{g2c.td.a.h8.mid}} (6 %) and {{g2c.td.b.h8.mid}} (R-lite). The joint probability with the mass (flame 0.85, wall 0.99, efficiency 0.92) is {{g2c.joint.a.h8.mid.pol}} / {{g2c.joint.b.h8.mid.pol}} on policy growth and {{g2c.joint.a.h8.mid.aud}} / {{g2c.joint.b.h8.mid.aud}} on audited growth (6 % / R-lite); P(MTOW <= 25 kg) is {{mass.p_le25}} on policy growth and {{g2c.aud.p_le25}} on audited growth (P50 {{mass.mc_p50}} and {{g2c.aud.p50}}).

**Why earlier dash figures for every revision were optimistic.** The chain's wing/fin/canard/junction increment came from Rev C/D tables and the fuselage table from a stale Rev D CFD, so the chain total at Mach 1.05 was about 83 N too low for G.0 (357 against 440 N); the Rev E CFD number quoted in 4.6 (534 N, M1.1, 3 km) was an Euler pressure drag with a different geometry and altitude and is not comparable. The F.2 reference design shifts the same way: the corrected chain gives 55 % at 9 km Mach 1.05 and 29 % at 8 km, with P(T/D >= 1) of 13 % at Mach 1.10, 8 km (REV_G2F_PREP.md, refcompare.py, Rev F.2 on corrected drag; the earlier 98 to 100 % figure used the low drag). Euler CFD detail and the component split are in 5.11; the drag-reduction experiments are pending (5.13).

::fig base:package/assets/cfd/area_g0_clean.png | Cross-section area distribution of the clean G.0 CFD body against Sears-Haack: the area-rule illustration of why the body wave drag (215 N) is the largest term. | cfd/converge/results/area_g0_clean.png (PR #86, Rev G.0)

## 4.1 What the aerodynamic model has to deliver

The flight-performance, stability and control, and loads sections need four things from this model: the lift-curve slope and its aerodynamic-centre position against Mach number (for static margin and trim), the control derivatives of the canard and elevons, the lateral-directional derivatives (for the Dutch roll and the fin sizing), and the total drag at M1.02 to M1.3 (for the thrust-to-drag margin in section 12). Rev F is a single-turbojet, canard-delta layout, wing area {{f2.geom.wing_area}}, span {{f2.geom.span}} and aspect ratio {{f2.geom.ar}}, so the wing is a 64° leading-edge delta. That is the slender regime where both the supersonic leading edge and the vortex lift matter, and where the textbook formulas for high aspect ratio wings give wrong answers by tens of percent. The method below is therefore a three-layer stack: closed-form linear theory to understand the trends, VLM and DUST for the subsonic and low-speed range, and Euler CFD for the transonic and supersonic drag and pitch calibration.

::gen aero.planform | [Rev F.2 reference geometry] Planform from params/ssrc1_revF2.json: delta wing, canard (amber), tip fins (plan-view edges), full-fuel CG and the model neutral points at M0.3 and M1.1. Aft body is the engine envelope and is not drawn. | params/ssrc1_revF2.json; analysis/revF2_eval.json; analysis/revF2_results.json

## 4.2 Linear theory: Prandtl-Glauert, Ackeret and the Mach cone

For small disturbances of a uniform stream, the velocity potential φ of steady compressible flow satisfies

$$ (1-M_\infty^2)\,\phi_{xx} + \phi_{yy} + \phi_{zz} = 0 $$

When <i>M</i> is below one the equation is elliptic. The substitution <i>x′ = x, y′ = βy, z′ = βz</i> with <i>β = √(1−M²)</i> maps it to Laplace's equation, which gives the Prandtl-Glauert rule: the compressible pressure coefficient of a thin section is the incompressible value divided by <i>β</i>, and the section lift slope becomes <i>2π/β</i> [@Glauert; @Anderson]. When <i>M</i> is above one the equation is hyperbolic with <i>β = √(M²−1)</i>. Disturbances travel only inside the Mach cone of half-angle

$$ \mu = \arcsin\frac{1}{M}, \qquad \tan\mu = \frac{1}{\beta} $$

and for a thin two-dimensional section, Ackeret's result gives the pressure coefficient on a surface inclined at θ to the stream as

$$ C_p = \frac{2\theta}{\sqrt{M^2-1}}, \qquad c_{l\alpha} = \frac{4}{\beta}, \qquad c_d = \frac{4}{\beta}\left[\alpha^2 + \overline{\left(\frac{dy_t}{dx}\right)^2}\right] $$

where the second drag term is the wave drag of the thickness distribution (the mean-square surface slope of the profile; for a symmetric biconvex section of thickness ratio <i>t/c</i> it equals <i>(4/3)(t/c)²</i>) [@Ackeret; @LiepmannRoshko]. Both theories predict that the section lift slope goes to infinity at <i>M = 1</i>, which is non-physical; the singularity is removed by three-dimensional relief, because a finite wing has tip regions that lie inside the Mach cone of the leading edge. For a swept wing the key parameter is the ratio of the Mach-cone slope to the leading-edge slope,

$$ m = \frac{\beta}{\tan\Lambda_{LE}} $$

with <i>m &lt; 1</i> a subsonic (inside the Mach cone) leading edge and <i>m &gt; 1</i> a supersonic one. For this wing the LE sweep is about 64° (printed on the planform figure), so <i>tan Λ ≈ 2</i> and the leading edge stays subsonic up to roughly M2.2. That matters for drag: a subsonic leading edge carries leading-edge suction (and, past a few degrees of incidence, a leading-edge vortex), and the wave drag of the wing arises from the thickness distribution alone, not from the pressure on a blunt edge [@AshleyLandahl].

::gen aero.pg | Left: two-dimensional Prandtl-Glauert and Ackeret section lift slopes against Mach (the singularity at M = 1). Right: the lift slope of the real low-aspect-ratio delta from the CFD-calibrated six-DOF table (Rev F.1 lookups), with Helmbold's subsonic estimate and Jones' slender-wing limit π/2·AR. | analysis (sixdof:sixdof/vehicle_db_F.json); closed-form theory
::gen aero.machcone | Mach-cone geometry: at M0.8 disturbances run ahead of the body; at M1.1 and M2.0 they are confined to the cone of half-angle μ. | analytic
::anim base:package/assets/anim/mach_cone.gif | Animation (analytic, illustrative): wavefronts emitted by a point source as its speed rises from M 0.5 to M 1.5. Below M 1 the waves run ahead; at M 1 they pile into a normal front; above M 1 they are enveloped by the Mach cone with half-angle asin(1/M). | package/figs_gen/anim.py (linear acoustics, no data)
::fig base:package/assets/photos/mach_bullet_1888.jpg | Historical reference: Ernst Mach's 1888 schlieren photograph of the bow and tail waves of a supersonic brass bullet, the first image of a shock cone. | Credit: Ernst Mach (1838-1916), public domain, Wikimedia Commons https://commons.wikimedia.org/wiki/File:Photography_of_bow_shock_waves_around_a_brass_bullet,_1888.jpg
::fig base:package/assets/photos/t38_airbos_schlieren.jpg | Reference: background-oriented schlieren image of two T-38 jets at M 1.01, showing full-scale bow, tail and interacting shock waves (compare the Mach cone above). | Credit: JT Heineck / NASA Ames (AirBOS), public domain, https://images.nasa.gov/details/AD21-0016-003_F4_P4_plane_drop_v

The Helmbold relation, used in Section 7 to validate the VLM,

$$ C_{L\alpha} = \frac{2\pi A\!R}{2 + \sqrt{4 + A\!R^2\,\beta^2\left(1 + \tan^2\Lambda_{c/2}/\beta^2\right)}} $$

is the empirical finite-wing counterpart to Prandtl-Glauert [@Helmbold; @Raymer] and matches the model to within about 2 % (Section 7.2). Above Mach one the high-aspect-ratio forms stop being useful. Slender-body theory (Jones 1946) assumes the span is small relative to the length, so the cross-flow at each station is incompressible and two-dimensional; the lift per unit length is then the streamwise derivative of the added-mass of the cross-section, which for a flat delta gives a lift slope that depends on aspect ratio only,

$$ C_{L\alpha} \approx \frac{\pi}{2}A\!R \;\;\text{(per radian, based on wing area)} $$

The wing AR of {{f2.geom.ar}} gives a Jones limit near 2.5 per radian, below the calibrated aircraft values of 2.9 to 3.5 in the figure. The difference is the body and canard lift, which the wing-alone formula does not include, and the wing-body carry-over [@Jones; @Raymer]. For a body of revolution the same cross-flow argument gives the Munk term, that the body contributes a destabilising moment proportional to its volume and the angle of attack [@Munk]; this term is in the VLM chain as the fuselage Munk term (Section 7.2).

## 4.3 Delta wing lift: the leading-edge vortex

A sharp-edged delta at moderate incidence does not keep attached flow. The leading edge separates and rolls up into a pair of vortices above the wing. The low pressure under the vortex adds a non-linear lift component, and the wing lift is correctly modelled by Polhamus' leading-edge-suction analogy: the force that would act as suction on the leading edge in attached flow is rotated to act normal to the wing, so that

$$ C_L = K_p \sin\alpha\cos^2\alpha + K_v \cos\alpha\sin^2\alpha, \qquad C_D = C_L\tan\alpha \;\text{(separated regime)} $$

where <i>K<sub>p</sub></i> is the potential-flow lift slope (from VLM or Helmbold) and <i>K<sub>v</sub></i> is the vortex-lift constant, derived from the leading-edge suction that the attached-flow solution predicts [@Polhamus]. The low-speed chapter of the project uses this form with the constants printed in the figure. The vortex lift is a benefit at landing, where it raises the usable lift coefficient at the stall angle, and a hazard in pitch: the Rev E full-aircraft RANS run at 40 m/s shows a pitch-up above α of about 9° (Section 5.4), consistent with the loss of canard effectiveness and vortex breakdown on the wing. The wing-breakdown angle used by the six-DOF model is an assumed 35° and the canard stall is assumed at 15°; neither is measured.

::gen aero.dust | Low-speed lift against angle of attack: VLM, DUST (both attached-flow potential) and the Polhamus leading-edge-suction curve. DUST is 7 to 19 % lower than the VLM and has no vortex lift or stall. | analysis/lowspeed/dust_vs_vlm.json; analysis/lowspeed/lowspeed_results.json
::fig base:package/assets/photos/xb70_nasa_ec67-1826.jpg | Reference photo: the XB-70A, a large canard-delta flown at M 3 (the same layout family as the SSRC-1, at a very different scale and Reynolds number). | Credit: NASA (AFRC photo EC67-1826), public domain, https://images.nasa.gov/details/EC67-1826
::fig base:package/assets/photos/f106b_delta_grc-1969-c-01462.jpg | Reference photo: Convair F-106B Delta Dart, a tailless delta with a thin, highly swept wing like the SSRC-1 main wing. | Credit: NASA Lewis (GRC-1969-C-01462), public domain, https://images.nasa.gov/details/GRC-1969-C-01462

## 4.4 Canard-delta interference

In the canard-delta the canard sheds a vortex wake that passes over the wing and reduces its effective angle of attack, and the downwash factor for the wing is computed in the VLM as a wake-efficiency <i>η<sub>w</sub></i>. The wing lift slope in the presence of the canard is <i>C<sub>Lα,w</sub> = η<sub>w</sub>·C<sub>Lα,w,alone</sub></i>; the VLM output for the Rev F.2 geometry is shown below.

| Mach | η_w, wing in canard wake | η_w range over 8 meshes | wing alone CLα | canard alone CLα |
|---|---|---|---|---|
| 0.2 | {{j:base:analysis/revF2_results.json#vlm_interference.0.2.eta_w|x|2}} | {{j:base:analysis/revF2_results.json#vlm_interference.0.2.eta_w_min|x|2}} to {{j:base:analysis/revF2_results.json#vlm_interference.0.2.eta_w_max|x|2}} | {{j:base:analysis/revF2_results.json#vlm_interference.0.2.CLa_w_alone|x|2}} | {{j:base:analysis/revF2_results.json#vlm_interference.0.2.CLa_c_alone|x|2}} |
| 0.6 | {{j:base:analysis/revF2_results.json#vlm_interference.0.6.eta_w|x|2}} | {{j:base:analysis/revF2_results.json#vlm_interference.0.6.eta_w_min|x|2}} to {{j:base:analysis/revF2_results.json#vlm_interference.0.6.eta_w_max|x|2}} | {{j:base:analysis/revF2_results.json#vlm_interference.0.6.CLa_w_alone|x|2}} | {{j:base:analysis/revF2_results.json#vlm_interference.0.6.CLa_c_alone|x|2}} |
| 0.8 | {{j:base:analysis/revF2_results.json#vlm_interference.0.8.eta_w|x|2}} | {{j:base:analysis/revF2_results.json#vlm_interference.0.8.eta_w_min|x|2}} to {{j:base:analysis/revF2_results.json#vlm_interference.0.8.eta_w_max|x|2}} | {{j:base:analysis/revF2_results.json#vlm_interference.0.8.CLa_w_alone|x|2}} | {{j:base:analysis/revF2_results.json#vlm_interference.0.8.CLa_c_alone|x|2}} |

The spread across meshes (wake core size and spanwise panels) is 0.1 or more in <i>η<sub>w</sub></i>, so the interference factor is itself uncertain at about ±10 %. The canard-wake factor feeds the aerodynamic-centre calculation in Section 7, which makes this one of the larger contributors to the static-margin uncertainty. Section 7 shows the effect of this on the margin (the 'none', 'nominal' and ×1.5 interference modes).

::gen aero.vlm | Left: VLM lift slope against Helmbold for AR 2, 4 and 6. Right: convergence of the wing wake-efficiency with spanwise panels and vortex-core size. | analysis/revF2_results.json (vlm_validation, vlm_convergence)

## 4.5 Wave drag: the area rule

Within slender-body theory (and Whitcomb's transonic extension, the area rule), the wave drag at and above Mach one is that of an equivalent body of revolution whose cross-sectional area at each station is the area cut by planes tangent to the Mach cone. For an axisymmetric body of length <i>l</i> with cross-section area <i>S(x)</i>, closed at both ends,

$$ \frac{D_w}{q} = -\frac{1}{2\pi}\int_0^l\!\!\int_0^l S''(x_1)\,S''(x_2)\,\ln|x_1-x_2|\,dx_1\,dx_2 $$

Ward and Lighthill extended this to Mach-plane cuts at supersonic speed: the equivalent area at station <i>x</i> is the sum of the fuselage area and the area of the wing, canard and fin sections cut by the oblique plane <i>x − β y cos φ = const</i> at each roll angle <i>φ</i>, and the drag is the average over φ of the axisymmetric formula [@Ward; @Whitcomb1956; @AshleyLandahl]. The minimum-drag body for fixed length and volume is the Sears-Haack body, whose area is

$$ S(x) = S_{max}\left[4\frac{x}{l}\left(1-\frac{x}{l}\right)\right]^{3/2}, \qquad V = \frac{3\pi}{16}S_{max}\,l, \qquad \frac{D_w}{q} = \frac{9\pi}{2}\left(\frac{S_{max}}{l}\right)^2 = \frac{128\,V^2}{\pi\,l^4} $$

[@Sears; @Haack]. The practical implications are two. First, the cross-section area must change smoothly: the second derivative <i>S″</i> sets the drag, so a bluff base, a sharp inlet shoulder or a pod bump adds strongly. Second, the volume of the wing appears in the equivalent body at the station where the Mach plane cuts it, so the fuselage should be narrowed where the wing is thick. The delta wing on this aircraft is thin (t/c of 4 %) and its Mach-cut area is small compared with the fuselage, as the figure shows.

::gen aero.arearule | Left: the Sears-Haack body of the same length and volume as the Rev D fuselage. Right: Mach-cut area increment of the wing at three Mach numbers (roll angle zero; parabolic section; planform from the parameter file). | analytic; params/ssrc1_revF2.json; analysis/aft_study.json (volume)
::fig base:models/master/fig_areaRule.png | Area distribution used for wave drag in the fast model. | models/master

The closed-form integral is used only as a shape guide here. In Rev B a truncated 14-term Fourier model of this integral under-predicted the drag of the aft body against axisymmetric Euler CFD (project history: a factor of about four for the boat-tail), and the closed-form value and the CFD disagree in a stable way (CFD over closed-form: mean {{j:base:analysis/aerofast/calibration.json#E_axi_M1.1.mean|x|2}}, relative standard deviation {{j:base:analysis/aerofast/calibration.json#E_axi_M1.1.rel_sd|pct|0}} over {{j:base:analysis/aerofast/calibration.json#E_axi_M1.1.n|int|0}} body variants). The CFD table, not the closed form, is the authority in this package. The reason is that Ward theory is for closed slender bodies with a smooth aft closure, and this body has an open inlet and a jet exhaust.

::gen aero.shdrag | Left: cumulative pressure drag along the Rev D aft-body variant in axisymmetric Euler CFD. Right: ratio of CFD to the Ward area-rule drag for fourteen axisymmetric variants (the closed-form is low by a factor of about two). | analysis/aft_study.json; analysis/aerofast/calibration.json

## 4.6 Drag buildup (theory; table values are Rev F.2 and Rev E history)

The total drag is built from a zero-lift part and a lift-dependent part,

$$ C_D = C_{D,f} + C_{D,w} + C_{D,base} + C_{D,inst} + C_{D,i}, \qquad C_{D,i} = \frac{C_L^2}{\pi e A\!R} \to \frac{C_L\,\alpha}{1}\;\text{(low-AR, LE-suction lost)} $$

with the skin friction from the flat-plate result with a compressibility (reference-temperature) correction and a form factor [@Hoerner; @Raymer], the wave drag from the CFD tables for the body, fins and horizontal surfaces, the base drag from CFD and the installation terms (inlet lip, excrescences) from the parameter file. At the thrust-to-drag point the lift-dependent term is small because the aircraft flies at a trimmed lift coefficient of only about {{j:base:analysis/revF2_results.json#trim.8.CL1g|x|2}} (the 1 g trim at M1.1 shown in Section 7).

The CFD runs that built the table are summarised below. The pressure drag of the 3-D Euler runs fell from Rev B to Rev D because of the aft-body re-shaping, and it moves by 5 to 10 % between runs with different fin and tail-gap variants. The wing, canard and fin increments of Rev F.2 are carried by shifting the Rev E L3 drag by {{j:base:analysis/revF2_perf.json#cfd.dN|N|0}} and adding the tip-fin pairs ({{j:base:analysis/revF2_perf.json#cfd.tip_fin_drag_N|N|0}}); both are modelled steps, not CFD of the Rev F.2 geometry.

::gen aero.cfdruns | Euler pressure drag of the 3-D CFD runs, split by component (M1.1, 3 km, α 0). Inviscid: no skin friction, no inlet additive drag, no jet. Rev E L3 is the latest converged run. | analysis/cfd3d_runs.json
::fig base:cfd/revE_sweep/figs/drag_split.png | [Rev E] Drag split from the 3-D CFD sweep. | cfd/revE_sweep (Rev E, latest converged CFD)

| Altitude (Rev F.2 / Rev E CFD, history; not the rc2c chain) | CFD drag at M1.02 | M1.1 | M1.2 |
|---|---|---|---|
| 9.8 kft (3 km) | {{f2.D.h3.m1p02}} | {{f2.D.h3.m1p1}} | {{f2.D.h3.m1p2}} |
| 13.1 kft (4 km) | {{f2.D.h4.m1p02}} | {{f2.D.h4.m1p1}} | {{f2.D.h4.m1p2}} |
| 16.4 kft (5 km) | {{f2.D.h5.m1p02}} | {{f2.D.h5.m1p1}} | {{f2.D.h5.m1p2}} |

## 4.7 The fast model, its calibration and its validation

The fast aerodynamic model (<code>ssrc/aerofast</code>) evaluates every Mach and fuel state in milliseconds, which the Monte-Carlo and the six-DOF need. It is a physics-based model whose coefficients (a body factor, a fin factor, a horizontal-surface factor and a pitch calibration) are fitted to the CFD runs. The calibration constants are: body CFD-to-theory factor {{j:base:analysis/aerofast/calibration.json#E_axi_M1.1.mean|x|2}} (axisymmetric) and {{j:base:analysis/aerofast/calibration.json#E_body3D_M1.1.mean|x|2}} (3-D body), a fin factor {{j:base:analysis/aerofast/calibration.json#k_fin_M1.1.mean|x|1}} and a horizontal-surface factor {{j:base:analysis/aerofast/calibration.json#k_hz_M1.1.mean|x|1}}. Leave-one-out validation over the six CFD runs in the domain gives an RMS drag error of {{j:base:analysis/aerofast/validation.json#rms_pct_in_domain|x|1}} % and a maximum of {{j:base:analysis/aerofast/validation.json#max_pct_in_domain|x|1}} %. The runs outside the domain (older Rev B and C geometry) are 16 to 18 % low. That is the origin of the ±12 % one-sigma drag band in the Monte-Carlo (Section 12): it is the larger of the leave-one-out error and the unresolved mesh and scheme error (Section 5.5), not a statistical confidence interval.

::gen aero.valid | Fast-model drag error against each CFD run (leave-one-out). | analysis/aerofast/validation.json

The independent check, an AeroSandbox cross-check (analysis/asb_crosscheck.json), agrees with the in-house model on CD0 within 3 to 10 % but disagrees on the pitch slope at M0.8 and above, so the two are not interchangeable for stability. See the open items.

## 4.8 What is not in the model (Rev F.2 status table, history; see 4.0 for G.2)

| Item | In the aero database? | Basis |
|---|---|---|
| Wing, fuselage, canard, tip fins (Rev E CFD) | Yes | Euler CFD, Rev E |
| Canard 0.068 m² (Rev F.2) | By scaling | VLM and the pitch calibration, not CFD |
| Avionics pod, fairing | No | Not yet drawn in CFD |
| Gear blisters and bays | Increment only | Estimated increment (gear workstream) |
| Inlet and jet, viscous skin friction | Partial | Estimated outside the Euler CFD |

::open Pod, fairing and gear-blister drag are not in the aero database: on rc2c they are placeholders (fairing 15 N, layout 15 N, growth 10 N, chute 0.5 N, tail 4.5 N) with no CFD. Section 12 shows the dash margin is thin.
::open Calibration x1.87 is a one-point fit (9 km, Mach 1.05); at 8 km and Mach 1.10 it is assumed. The fitted-skin CFD (solid 0.375 mm skin) and interference recovery (about 98 N) are not demonstrated.
::open Mesh independence and a second-order scheme at M1.2 are not demonstrated (see Section 5).
::open The AeroSandbox cross-check and the in-house pitch slope disagree for M above 0.8; the arbiter is the Rev F.2 CFD.
::open Polhamus constants K_p and K_v come from the low-speed chain; a stall and vortex-breakdown measurement (the canard and wing at α above 9°) is not available.
