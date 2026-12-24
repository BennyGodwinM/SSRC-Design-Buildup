---
id: aero
num: 4
title: Aerodynamics model, theory and drag buildup
group: Aerodynamics
status: draft
basis: mixed
blurb: Supersonic linear theory, delta-wing vortex lift, area rule, the Rev G.2 rc8 drag basis (409 N airframe booking at 8 km from jet-on CFD plus friction and externals, +3 N tail, +20 N d3h6 gear fairing, drag decomposed into coefficients), low-speed neutral point and CFD yaw stability, and the fast model with its uncertainty; the rc2c chain recalibration x1.87, F.2 and Rev E numbers kept as history.
links: [cfd, performance, sc, config]
reqs: [R3]
---
::key Wing area, G.2 rc8 (unchanged from rc7) | {{g2.geom.wing_area}} (history: F.2 {{f2.geom.wing_area}})
::key Dash drag booked, M1.05, 8 km, Rev G.2 rc8 | airframe basis {{rc5.drag8}} (+3 N tail) plus gear fairing +{{rc8.gear_drag_book}} = about 432 N (derived here by adding the booked terms; the six-DOF chain carries a 10 N tail term instead of 3 N); expected {{rc5.drag8exp}}, band top {{rc5.drag8top}} on the airframe basis
::key Drag coefficient at the dash point (derived here) | C_D = 432 / (27,470 Pa x 0.25 m²) = 0.063 (pressure 0.031, friction 0.024, externals 0.004, tail 0.0004, gear fairing 0.003)
::key Dash P(T/D >= 1), 8 km, mid Reynolds, rc5 chain on the 409 N basis, before gear fairing (6 % rating / R-lite) | {{rc5.dash.a.mid}} / {{rc5.dash.b.mid}}; six-DOF hold-and-land with the d3h6 fairing 24 of 24; joint with mass {{rc5.joint.k10.a.mid.pol}} policy / {{rc5.joint.k10.a.mid.aud}} audited
::key Neutral point, low speed (PR #95) / CFD Cn-beta at dash CG 1.55 m | core 1.544 m, wing-root bulge (variant d, d3 family) 1.556 m, d3h6 not run / +0.58 per rad (baseline fin), +0.42 (235 mm swept), +0.17 (dorsal)
::key History, rc2c: chain transonic increment calibration / chain drag at 8 km and 9 km | {{g2c.drag_scale}} / {{g2c.D8}} and {{g2c.D9}}; clean 3-D Euler G.0 / F.2 {{g2c.drag_g0}} / {{g2c.drag_f2}} (old chain {{g2c.drag_oldchain}}); rc2c P(T/D >= 1) {{g2c.dash.a.h8.mid}} / {{g2c.dash.b.h8.mid}}
::status The fast aerodynamic model is calibrated to Euler CFD and to a vortex-lattice method (VLM). On Rev G.2 rc8 the dash drag at Mach 1.05, 8 km is a CFD-based booking, not the recalibrated chain total: 213 N of Euler airframe pressure drag (cone-plume case, airframe-only force), 166 N of friction from the chain and 30 N of externals = {{rc5.drag8}}, plus 3 N for the ABM-1 tail growth (rc7 resize, 5.3 mm) and +{{rc8.gear_drag_book}} for the wing-root gear fairing d3h6 (+{{rc8.gear_drag_cfd}} measured on the true skin, 5.6 N trim drag for the fairing lift loss, 2 N saddle band ring). The sum is about 432 N (derived here). The six-DOF chain carries a 10 N tail term, so its DRAGN scale reads the fairing as g + 10 N; the dash with the d3h6 fairing and its lift and moment increments is 24 of 24 hold M1.02 for 5 s and land (REPORT_RC8_SIXDOF.md), and the booked dash probability is about 100 % with joint {{rc5.joint.k10.a.mid.pol}} policy and {{rc5.joint.k10.a.mid.aud}} audited ex-fuel, per attempt including fuel {{rc7.attempt.pol}} and {{rc7.attempt.aud}} (REV_G2_RC8_GEAR.md, 16:00Z). The rc2c chain, with its transonic increment multiplied by {{g2c.drag_scale}}, gave {{g2c.D8}} at 8 km; that basis is history because part of the Euler result carried closed-base (end-cap) suction. The theory in 4.2 to 4.5 is unchanged and valid; the F.2 drag tables and the Rev E CFD numbers in 4.6 to 4.8 are history, marked as such. Drag at M1.1 carries a one-sigma uncertainty of about 12 % from the CFD; the airframe booking has a band of 396 to 459 N (k 0.96 to 1.12). The fairing also costs lift: at Mach 1.05 dCL {{rc8.dCL_m}} and dCm +{{rc8.dCm_m}}, and at 126 kt (alpha 6 deg, final CFD, PR #144) dCL {{rc8.dCL_ls}} and dCm +{{rc8.dCm_ls}} (alpha 10 deg: -0.0308 and +0.0195), see 4.0b.

## 4.0 Rev G.2 rc8: the drag basis and the aerodynamic inputs

Baseline: one JetCat P550 plus a 127 mm dash afterburner, wing {{g2.geom.wing_area}}, fuselage 2.57 m, dash at Mach 1.05 and 8 km (docs/revG/REV_G2_RC5.md, REV_G2_RC7.md and REV_G2_RC8_GEAR.md, 2026-12-22 and 2026-12-23; Rev F.2, P1000, Mach 1.1 is the reference design). rc8 changes the airframe drag only by the gear fairing: the airframe booking below is the rc5 one with the rc7 tail resize. The keys named rc5.* in the fact register hold the rc8 odds.

**Drag decomposition.** The total drag at the dash point is the sum of three kinds of term, $D = D_p + D_f + D_x$: the Euler airframe pressure drag $D_p$ (wave drag, vortex-induced and base terms), the skin friction $D_f$ that the Euler runs do not have, and the externals $D_x$. With $q = 	frac12
ho V^2 = 27.47$ kPa at Mach 1.05, 8 km and $S_{ref}=0.25$ m² the coefficient is $C_D = D/(qS)$. REV_G2_RC5.md books:

| Term | Force | Coefficient (derived here) | Source |
|---|---|---|---|
| Airframe pressure drag, CFD, cone plume | 213 N (expected 200 N, band of 30 to 50 N for nose and inlet) | 0.031 | PR #100 drag-cut CFD (5.13) |
| Skin friction (from the chain) | 166 N | 0.024 | REV_G2_RC5.md |
| Externals: spine 15, fairing 15, chute 0.5 | 30 N | 0.004 | REV_G2_RC5.md |
| **Booked** | **409 N (92 lbf)**, k = 1.00 | **0.060** | REV_G2_RC5.md |
| Expected / band top | 396 N (k 0.96) / 459 N (k 1.12) | 0.058 / 0.067 | REV_G2_RC5.md |
| Dry acceleration check | 227 + 166 + 30 = 424 N (k 1.03) | 0.062 | REV_G2_RC5.md |
| Tail term (ABM-1 growth, CAD grown-tail OML, 5.3 mm peak) | +3 N (k 1.003); the six-DOF chain carries 10 N | 0.0004 | REV_G2_RC7.md update 23:30Z |
| Gear fairing d3h6: CFD 12.6 + trim drag 5.6 + band ring 2 | +20 N (+21.3 N in the older k form) | 0.003 | REV_G2_RC8_GEAR.md 13:50Z and 16:00Z |
| **rc8 total (derived here, ASSUMED additive)** | **about 432 N** | **0.063** | 409 + 3 + 20 |

The pressure term is body dominated: of the 215.7 N airframe-only baseline the body carries 148.0 N (69 %), the wing 46.8 N, the fins 15.9 N, the canard 6.8 N and the annulus -1.8 N. The slender-body theory of 4.5 says why: for a given length and volume the Ward-Sears-Haack minimum wave drag is $D_w/q = \tfrac{9\pi}{2}(S_{max}/l)^2$, and any departure of the area curve from that shape adds drag; the fuselage here is not a Sears-Haack body because it carries the inlet, the tank annulus and the engine bay (section 5.11). The drag-cut experiments (5.13) show where the remaining levers are: thickness x0.75 -25.8 N, a 45 deg fin sweep -10 to -16 N, and none of them is booked.

**The rc2c basis is history.** The chain had been recalibrated by x1.87 on its transonic increment to the clean 3-D Euler CFD (4.0a). The rc5 to rc8 bookings replace it: the Euler force is taken airframe-only (no plume cap), friction and externals are added, and the airframe result at 8 km (409 N) is 101 N below the rc2c chain total of 510 N, and even with the rc8 gear fairing (about 432 N) it is 78 N below. That difference is what moves the dash probability from the rc2c value to {{rc5.dash.a.mid}} (section 12 holds the joint calculation); the base-suction question behind the x1.87 is the coordinator's drag-basis hold.

**Stability inputs from the CFD.** The pitch stability margin used by the six-DOF is $(x_{np}-x_{cg})/\bar c$ with $\bar c=0.4835$ m: the low-speed RANS gives $x_{np}$ = 1.544 m for the core and 1.556 m with the d3-family wing-root bulge (variant d, 5.12.1; the d3h6 teardrop has no neutral-point run), so the landing CG of 1.573 m is 0.029 m, or 6 % of a chord, aft of the neutral point; the chain's NP is about 0.29 m further aft and is not used for the absolute window. The yaw stability from the Euler sideslip runs is $C_{n\beta}$ = +0.58 per rad at the dash CG of 1.55 m for the 292.5 mm fins, +0.42 for the 235 mm swept fin and +0.17 for the dorsal fin (5.13), 30 to 50 % below the chain's +0.8 to +1.2; for the booked straight 235 mm fin the value is +0.41 at that CG (computed in the CFD thread, 5.13). Low-speed yaw damping on approach is poor for every fin (0.026 to 0.040, FIN235_CHECK.md, assumed aero ratios), so the yaw damper is needed whichever fin is flown.

::fig pf:cadasm/g2/figs/fig3_area.png | Rev G.2 net cross-section area with the original external main-gear blisters (red). The area curve is the input to the area-rule argument above; the wing-root gear under the d3h6 teardrop fairing replaces the blisters (section 11C.2); the figure shows the blister geometry only. | cadasm/g2/figs (CAD thread, Rev G.2)

## 4.0b Rev G.2 rc8: the gear fairing in the aerodynamic model

The main gear sits at the wing root under the teardrop fairing gear_d3h6 (CAD PR 133, fit-verified: it encloses the pedestal, housing and 16 mm leg). Drag, from the drag-cut CFD (cfd/dragcut/HANDOFF.md, PR #128; Euler, Mach 1.05, 8 km, OML body, airframe-only force): d3h6 +{{rc8.gear_drag_cfd}} N on the true skin; d3h7b +13.1, d3h8b +18.9, d3h5 +30.5 and d3e +52.9 N. The d3h3 result (+16.0 N) did not enclose the hardware and is not a solution. The booking is +{{rc8.gear_drag_book}} N = {{rc8.gear_drag_cfd}} CFD + {{rc8.trim_drag}} trim + 2 saddle band ring. The net-body CFD overstates gear deltas against the true skin, so the net-body numbers (d3h5 +57.8 N) are not used for booking; a net-body d3h6 run is still open.

**Lift and moment.** The fairing reduces lift on the wing root. At Mach 1.05 the CFD gives dCL {{rc8.dCL_m}} (about 170 N at q = 27.5 kPa and a 0.20 m² reference; the REV_G2_RC8_GEAR.md thread note quotes 210 N on a different reference) and dCm +{{rc8.dCm_m}} nose-up about x 2.0066 m. That is about 0.6 deg of alpha at a lift slope near 3 per rad, which costs 3 to 5 N of induced and wave drag (ASSUMED) and is why the booking carries 5.6 N of trim drag. At 126 kt the final low-speed CFD (PR #144, fine mesh) (stowed fairing, free air) gives dCL {{rc8.dCL_ls}} and dCm +{{rc8.dCm_ls}} at alpha 6 deg, and -0.0308 and +0.0195 at alpha 10 deg: the lift loss carries over from supersonic flight and the nose-up moment is 2.1 to 3.1 times the Mach 1.05 value. With these increments and no flight-control change the six-DOF landing inside limits is 28 of 48 against 35 of 48 with no fairing, and the P90 sink rate rises from 1.40 to 3.80 m/s. A 5° trailing-edge-down elevon reflex on final and flare restores it to 41 of 48 with P50 / P90 sink 0.71 / 1.08 m/s (8° gives 41 of 48 and 0.92 m/s at P90; PR #145). Takeoff is not hurt (liftoff 118 / 121 / 122 kt at P50 / P90 / P99 against 122 / 126 / 126 kt, roll 305 / 330 ft, no tail strike).

**Status.** The low-speed CFD is final for the stowed fairing; the landing configuration has the wheel down, a different shape that is not known, so the reflex margin matters (it tolerates at least 1.2 times the final increments, 21 of 24 in the 24-draw run). Without the reflex the landing tolerates only about a quarter of the increments (dCL no worse than about -0.007). The landing odds are not in the booked joint probability.

## 4.0a Rev G.2 rc2c: the drag basis (history, superseded by 4.0)

Baseline: one JetCat P550 plus a 127 mm dash afterburner, wing {{g2.geom.wing_area}}, fuselage 2.57 m, dash at Mach 1.05 and 8 km (docs/revG/REV_G2_RC2.md, 2026-12-22; Rev F.2, P1000, Mach 1.1 is the reference design). What changed in the aerodynamic basis:

| Item | Before (Rev G.0 to G.2 provisional) | Rev G.2 rc2c |
|---|---|---|
| Clean drag, M1.05, 9 km | {{g2c.drag_oldchain}} (chain) | {{g2c.drag_g0}} (3-D Euler CFD, clean G.0); F.2 {{g2c.drag_f2}} |
| Chain transonic increment | x1 | x{{g2c.drag_scale}} (F.2 needs 1.90, G.0 needs 1.85) |
| Chain drag, M1.05 | 357 N at 9 km (G.0) | {{g2c.D9}} at 9 km, {{g2c.D8}} at 8 km (k = {{g2c.k}} against the old chain) |
| Body wave drag | stale Rev D table, 103 N | 215 N in the G.0 CFD body (REV_G2_SOURCE_CONFLICTS.md) |
| Externals | tail friction + tolerance, layout L 15, main fairings 15, growth 10, chute 0.5: about +45 N | same placeholders; CFD pending |

**Source conflict (REV_G2_SOURCE_CONFLICTS.md, G.2 provisional).** The chance of the dash was carried as 0.83 if the chain stands and about 0.10 at 9 km (0.05 at 8 km) once the clean-G.0 CFD is believed. rc2c booked the CFD-consistent chain (history): P(T/D >= 1) at Mach 1.05, 8 km, mid Reynolds is {{g2c.dash.a.h8.mid}} with the 6 % rating and {{g2c.dash.b.h8.mid}} with R-lite (none / full Reynolds loss, 6 % rating: {{g2c.dash.a.h8.none}} / {{g2c.dash.a.h8.full}}; R-lite: {{g2c.dash.b.h8.none}} / {{g2c.dash.b.h8.full}}). Median thrust over drag at the mid case is {{g2c.td.a.h8.mid}} (6 %) and {{g2c.td.b.h8.mid}} (R-lite). The joint probability with the mass (flame 0.85, wall 0.99, efficiency 0.92) is {{g2c.joint.a.h8.mid.pol}} / {{g2c.joint.b.h8.mid.pol}} on policy growth and {{g2c.joint.a.h8.mid.aud}} / {{g2c.joint.b.h8.mid.aud}} on audited growth (6 % / R-lite); P(MTOW <= 25 kg) is {{g2c.pol.p_le25}} on policy growth and {{g2c.aud.p_le25}} on audited growth (P50 {{g2c.pol.p50}} and {{g2c.aud.p50}}).

**Why earlier dash figures for every revision were optimistic.** The chain's wing/fin/canard/junction increment came from Rev C/D tables and the fuselage table from a stale Rev D CFD, so the chain total at Mach 1.05 was about 83 N too low for G.0 (357 against 440 N); the Rev E CFD number quoted in 4.6 (534 N, M1.1, 3 km) was an Euler pressure drag with a different geometry and altitude and is not comparable. The F.2 reference design shifts the same way: the rc2c-era corrected chain gave P(T/D >= 1) for the F.2 design of 55 % at 9 km Mach 1.05, 29 % at 8 km and 13 % at Mach 1.10, 8 km (history: REV_G2F_PREP.md, refcompare.py, Rev F.2 on the corrected chain drag, which is itself superseded by the rc7 CFD basis; the earlier 98 to 100 % figure used the low drag). Euler CFD detail and the component split are in 5.11; the drag-reduction experiments are in 5.13.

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
| Gear fairing (G.2 rc8: d3h6 teardrop) | Increment only | CFD +12.6 N on the true skin, booked +20 N (4.0b); not in the aero database tables |
| Inlet and jet, viscous skin friction | Partial | Estimated outside the Euler CFD |

::open Pod and fairing externals are not in the aero database: at rc8 the externals are 30 N of placeholders (spine 15 N, fairing 15 N, chute 0.5 N) plus the 3 N tail term, none from CFD. The gear fairing is the only CFD-backed external (4.0b); the saddle, band and hardware clearances of 0.35 to 0.93 mm (below the 1.0 mm fit rule) have not been seen by CFD, and the band ring is booked at 2 N. The rc2c list (fairing 15, layout 15, growth 10, chute 0.5, tail 4.5 N) is history.
::open History: the rc2c calibration x1.87 was a one-point fit (9 km, Mach 1.05) and is not used at rc8; the rc8 drag is a jet-on CFD booking plus the gear fairing delta. The airframe booking has not been rerun on the CAD part-set skin with the grown tail; net-body d3h6 and the remaining OML runs (d3h6b, c2) are queued. The fitted-skin CFD (solid 0.375 mm skin) and interference recovery (about 98 N) are not demonstrated.
::open Mesh independence and a second-order scheme at M1.2 are not demonstrated (see Section 5).
::open The AeroSandbox cross-check and the in-house pitch slope disagree for M above 0.8; the arbiter is the Rev F.2 CFD.
::open Polhamus constants K_p and K_v come from the low-speed chain; a stall and vortex-breakdown measurement (the canard and wing at α above 9°) is not available.
::open Gear fairing lift and moment at low speed (4.0b): the CFD is final for the stowed shape; the wheel-down shape is not run; the 5° elevon reflex (flight requirement R5) is validated only in the six-DOF, with servo and hinge load at 8° and moderate turbulence (12 of 24) open.
