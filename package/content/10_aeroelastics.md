---
id: aeroelastics
num: 10
title: Aeroelasticity and flutter
group: Structures
status: draft
basis: mixed
blurb: Typical-section theory, Theodorsen and doublet-lattice methods, flutter speed margin, modal analysis, fin installation stiffness and the ground vibration test plan.
chapters: [flutter, flutter_dlm]
links: [structures, sas]
reqs: [R10]
---
::key Minimum flutter ratio, Rev G.2 screen (wing area only; no rerun) | {{j:base:analysis/revG2_eval.json#flutter.min_ratio|x|2}}
::key Minimum flutter ratio, Rev F.2 screen (reference) | {{f2.flutter.min}}
::key Wing screen ratio, Rev F.2 | {{j:base:analysis/revF2_eval.json#flutter.wing.ratio|x|2}}
::key Canard screen ratio, Rev F.2 | {{j:base:analysis/revF2_eval.json#flutter.canard.ratio|x|2}}
::status Rev G.2 rc8 still has **no flutter, DLM or GVT run**: the only G.2 number is the TN 4197 screen ({{j:base:analysis/revG2_eval.json#flutter.min_ratio|x|2}}, which responds to wing area only). The rc8 aeroelastic inputs are: 235 mm straight up fin with an aft-only 16-ply patch, no rudders (yaw damping is by elevon), KST X10 elevon servos behind the 62 % spar, the wing-root wheel well and stowed gear, and a new bonded sandwich fairing shell (d3h6) over the gear whose rib pitch is limited to 0.2 m by panel flutter. Each is a rerun trigger (10.0a). Bill {{rc5.bill_c01}} incl. C01. The low-speed lift and moment loss of the fairing and the 5° to 8° approach elevon reflex do not change the flutter inputs listed here (the reflex is a static offset, not checked for hinge stiffness). The DLM, modal and placard results from 10.1 on are Rev E results labelled as such. The Rev F.2 screen (reference design) gives a wing flutter speed ratio of {{j:base:analysis/revF2_eval.json#flutter.wing.ratio|x|2}} and a canard ratio of {{j:base:analysis/revF2_eval.json#flutter.canard.ratio|x|2}}, above the 1.15 criterion (1.53 if the transonic dip is allowed for as 1.15/0.75). These are screens, not clearance: the doublet-lattice runs and structure modes are Rev E (wing 6 to 10 ply skins, no tip fins in the baseline) and have not been redone at the G.2 geometry; no ground vibration test (GVT) has been done. The 28 kPa cap (dash q 24 to 27 kPa at Mach 1.05, 8 to 9 km) doubles the flutter dynamic-pressure margin against the F-series 59 kPa point, but the speed margin across the transonic band is not shown. The thin item is the tip-fin installed first mode (needs at least 67 Hz installed, measured only by GVT).

## 10.0a Rev G.2 rc8: flutter triggers (inputs changed since rc2c)

Sources: <code>docs/revG/REV_G2_RC6.md</code>, <code>REV_G2_RC7.md</code>, <code>REV_G2_RC8_GEAR.md</code>, <code>MASS_RECON_RC61.md</code>, <code>avionics_f/G2_RC6_AVIONICS.md</code>, <code>avionics_f/G2_RC8_SAS_REQUIREMENTS.md</code> (PR #134), <code>structure_wellfe/WELL_FE_REPORT.md</code>, <code>structure_rc8/REV_G2_RC8_WINGROOT_STRUCTURE.md</code> (PR #124), <code>cadasm/g2/part_set_rc8/REPORT_RC8_PART_SET.md</code> (draft PR 138). Nothing here is a result; it is the list of inputs that changed after rc2c and what each does to the flutter argument.

| Change (rc6 to rc8) | Flutter consequence | Gate |
|---|---|---|
| Up fin 235 mm straight, zero leading-edge sweep, same 0.0327 m² area; down fins deleted; **no rudders** (yaw damping is by the elevons, crosswind at most 5 m/s on first flights) | the swept-fin 3 to 5 % flutter-speed loss assumption of 10.0 no longer applies to the booked fin (the 45° swept variant W is conditional, not booked); with no rudder there is no extra fin control surface or free-play to clear, but the elevon servos now carry the yaw-damper duty, so their stiffness and free-play matter for both flutter and the yaw loop | DLM rerun with the straight fin; fin f1 requirement R1 (≥ 67 Hz) not computed |
| Fin root: aft-only 16-ply patch from y 0.15 m (the 24-ply patch and 40-ply plug are removed) | less root stiffness than rc2c assumed; FIN+LC2/LC8 skin FI at x 2.18 m, y 0.19 m disagrees between sub-model (1.3 to 1.4) and global shell (0.62), so the installed stiffness is not settled | finfit_g rerun, GVT of the installed fin |
| Elevon servo KST X10 Pro at x 2.20 m, behind the 62 % spar, 3:1 lever inboard and 1.5:1 outboard | actuator stiffness is the flutter link: required ≥ 35 N·m/rad per elevon panel (BT-02) and ≥ 100 N·m/rad canard goal; X10 stiffness is unpublished; a reflected stiffness scales with the lever ratio squared; the servo back-drive test is still open | bench BT-01 (backlash ≤ 0.5° at the surface), BT-02, BT-03 |
| Elevon lead balance Y07L/R (0.088 kg) | recovery candidate R2 would delete it with servo direct drive on the hinge axis; **not verified, not booked**: it needs a DLM flutter run with actuator stiffness | DLM with actuator stiffness |
| Outboard elevon servo does not fit the outboard panel (y 0.185 m, 1.9 mm bulge; unproven) and the inboard servo has only a foam pocket in the pivoting panel, no fixed bay | a servo mass and bay inside a pivoting panel changes its inertia and the hinge-line mass balance | CAD servo bay (17.0a) then mass-balance recheck |
| Canard +15° with X10 at 2.8:1 | travel 56 of 60° servo rotation; the 10° flutter case needs 2.71 N·m per panel against 3.16 N·m available (margin 1.17); freeplay of the canard shaft is a flutter parameter | BT-01b PWM travel; BT-03 bandwidth |
| Wing-root gear: 56 mm round well in the lower skin at x 2.085 m, y ±0.115 m, 12-ply doubler plus rim, notched ribs; stowed gear 0.30 kg | local torsion and bending stiffness near the root change slightly; the stowed gear sits near the root where its effect on flutter modes is smallest; not computed | root-stiffness check in the DLM/FE model |
| **Gear fairing d3h6 (rc8):** bonded sandwich shell (1 ply + 1 mm Rohacell 71 + 1 ply, 1.4 mm total, 591 cm² per side, 0.090 kg pair on the structure estimate), 5 ribs per side, fairing over x about 1.28 to 2.40 m on the lower body and wing root | non-structural, so no stiffness credit and no added wing flutter mode is expected, but the shell is a panel in supersonic flow: the flat-panel Dowell parameter 2 q a³/(β D) < 500 (β 0.32, q 28 kPa, Mach 1.05) limits the streamwise length of unsupported panel to 0.224 m (sandwich, D 3.96 N·m) or 0.216 m with the thin-ply face option; **rib pitch is fixed at 0.2 m (8 in)**; 4 ribs instead of 5 breaks the limit; the curvature of the teardrop stiffens the panel, so the check is conservative, but the formula is a supersonic flat-panel one and the transonic band M0.95 to 1.05 is not covered; the shell attachment (bonded flange, hot-rated adhesive, removable forward segment on four M2 nutplates) has no free-play budget | panel flutter check of one shell panel by ground vibration test and a coupon of thin-ply sandwich (3-point bend, flatwise shear); rib pitch kept in the part set |
| Aft metal skin Ti-6Al-4V 0.30 mm / IN625 0.25 mm and the module as a free-tail cylinder (fixed at x 2.00 m, free at the tail) | the fuselage 1B frequency (69 Hz in one source, 58.6 Hz in another, requirement R3 ≥ 60 Hz) must be recomputed with the lighter, free-ended tail and the +18.4 mm module growth | fuselage mode calculation |

*TBL 10.0a Aeroelastic rerun triggers added by rc6, rc7 and rc8.* Requirements R1 and R3 in the table are the aeroelastic gates of this section; the booked design is not shown to meet R1. The rc8 flight-code requirements (PR #134) keep the pitch SAS flight-critical, so the notch or low-pass question of 10.5 applies to the real loop and not to an optional one; the thresholds in that document are ASSUMED until the avionics bench and the six-DOF validation list are run.

## 10.0 Rev G.2 rc2c: what changed for flutter, and what has not been rerun (history; rc8 triggers are in 10.0a)

**No flutter, DLM or GVT run exists on Rev G.2.** The Rev G.0 freeze states "flutter ... still E.6/F.2 geometry" (REV_G0.md). The only G.2 number is the TN 4197 screen in <code>analysis/revG2_eval.json</code> (wing 0.20 m², canard-delta geometry): wing screen ratio {{j:base:analysis/revG2_eval.json#flutter.wing.ratio|x|2}}, canard {{j:base:analysis/revG2_eval.json#flutter.canard.ratio|x|2}}, minimum {{j:base:analysis/revG2_eval.json#flutter.min_ratio|x|2}}, against {{j:base:analysis/revF2_eval.json#flutter.wing.ratio|x|2}} for the Rev F.2 wing (0.25 m²). The G.0, G.1 and G.2 files all print the same 2.70, so this is a screen that responds to wing area, not a re-analysis; it is above the 1.15 criterion (1.53 with the transonic-dip allowance) and is quoted as a screen, not a clearance. The wing area falls from 0.25 m² (F.2) to 0.20 m² (G.0 onwards, unchanged through rc8).

**What the Rev G.2 baseline changes for the flutter argument** (structure and avionics threads, 2026-12-22):

| Change | Effect on flutter | Source |
|---|---|---|
| Dynamic-pressure cap 28 kPa (dash q 24 to 27 kPa at Mach 1.05, 8 to 9 km) against 59 kPa in the F-series fin case | flutter dynamic-pressure margin grows ×2 (flutter is a q-driven instability); the speed margin must still be shown at the transonic band | BUILD_STRUCTURE.md 10.5 |
| Down tip fins deleted, up fin only | fewer fin masses on the tips; the remaining up fin carries the fin case alone | 9.0 |
| Up-fin root: 24-ply patch, a solid root plug above that | stiffer root, which raises the installed fin first mode (requirement R1: ≥ 67 Hz); not computed | 9.0; BUILD_STRUCTURE.md 10.9 |
| Swept fins (40 to 45°, option only) | aft tip mass shift of about 0.02 m on 0.25 kg per side; ASSUMED −3 to −5 % flutter speed; **rerun the wing flutter (DLM and GVT) before accepting sweep** | BUILD_STRUCTURE.md 10.9 |
| Elevon and chute-door servos change to KST X10 (1.5:1 and 3:1 levers), canard X10 gated | servo stiffness is the actuator link in the flutter model: bench pass criteria BT-02 ≥ 35 N·m/rad per elevon panel (DLM F3) and ≥ 100 N·m/rad canard goal, backlash ≤ 0.5° at the surface (BT-01); the stiffness reflected through a lever scales with the ratio squared | G2_AVIONICS_FIRM.md, BENCH_TESTS.md |
| Buried elevon servo in the 10.8 mm wing root at y 0.14 m | local cut-out with a 2-ply doubler; wing torsion stiffness effect not computed | BUILD_STRUCTURE.md 10.8 |
| Fuselage 2.57 m, engine-bay skin recut to casing + 8 mm, external saddle doublers | fuselage 1B frequency (was 69 against 58.6 Hz in two sources) not recomputed; requirement R3 (≥ 60 Hz) stays the gate | 10.5, 9.0 |

*TBL 10.0 Rev G.2 inputs to the aeroelastic argument.* Everything below (10.1 to 10.5) is theory valid for any revision, plus Rev E/F.2 data labelled as such. The doublet-lattice margins, mode tables, fin attachment stiffness and the placard are Rev E results on the Rev E wing (6 to 10 ply skins, no tip fins in the baseline); the 0.75 transonic-dip knock-down and the 1 % modal damping are assumptions that move the margin directly.

**Pending (owner: structure and aeroelastics).** DLM rerun at 0.20 m² wing with the up fin only and the rc8 aft-only 16-ply root (this row was written for the rc2c 24-ply root); FE-coupled run across the transonic band; GVT on the first article (installed fin f1, fuselage 1B, free-play of every surface). No picture in this section is Rev G.2; the aeroelastic figures are the Rev E workstream figures and are flagged where they appear.

## 10.1 Governing theory (revision-independent)

Flutter is a dynamic instability in which aerodynamic forces on a vibrating surface feed energy into the structure. Two ideas are needed: unsteady aerodynamics that lag the motion, and coalescence of two structural modes.

**Typical section.** A rigid airfoil of semichord <i>b</i> on a plunge spring <i>K<sub>h</sub></i> and a torsion spring <i>K<sub>α</sub></i> about an elastic axis a distance <i>ab</i> behind mid-chord (centre of gravity <i>x<sub>α</sub>b</i> behind the elastic axis) has the equations of motion [@BAH; @HodgesPierce] (<i>h</i> positive down, <i>L</i> positive up)

$$ \begin{bmatrix} m & S_\alpha\\ S_\alpha & I_\alpha\end{bmatrix}\begin{Bmatrix}\ddot h\\ \ddot\alpha\end{Bmatrix}+\begin{bmatrix}K_h&0\\0&K_\alpha\end{bmatrix}\begin{Bmatrix}h\\ \alpha\end{Bmatrix}=\begin{Bmatrix}-L\\ M_\alpha\end{Bmatrix}, \qquad S_\alpha=m\,x_\alpha b,\; I_\alpha=m\,r_\alpha^2b^2 $$

The mass ratio <i>μ</i> = <i>m</i>/(π ρ <i>b</i>²) and the frequency ratio ω<sub>h</sub>/ω<sub>α</sub> set the flutter speed. For harmonic motion at reduced frequency <i>k</i> = ω<i>b</i>/<i>V</i> the unsteady lift and moment contain Theodorsen's circulation function [@Theodorsen],

$$ C(k)=\frac{H_1^{(2)}(k)}{H_1^{(2)}(k)+iH_0^{(2)}(k)}, \qquad L = \pi\rho b^2\left[\ddot h+V\dot\alpha-ba\ddot\alpha\right]+2\pi\rho V b\,C(k)\left[\dot h+V\alpha+b\left(\tfrac12-a\right)\dot\alpha\right] $$

with Hankel functions of the second kind. The first bracket is apparent (added) mass, the second is circulatory lift lagging the motion. Assuming structural damping <i>g</i> as the free variable (the **k-method**), the determinant of the complex eigenproblem

$$ \left[\mathbf K(1+ig)-\omega^2\left(\mathbf M+\hat{\mathbf A}(k)\right)\right]\begin{Bmatrix}h\\\alpha\end{Bmatrix}=0 $$

gives, for each <i>k</i>, a complex eigenvalue λ = ω²/(1+<i>ig</i>); then <i>g</i> = −Im λ / Re λ and <i>V</i> = ω<i>b</i>/<i>k</i>. The **flutter speed** is the first airspeed at which the required damping <i>g</i> of a branch crosses zero from below. Physically the torsion mode picks up plunge phasing from the circulatory lift lag, the two frequencies coalesce, and one branch loses damping.

::gen struct.flutter_ts | V-g and V-ω diagrams for a typical section solved here with the k-method and Theodorsen's C(k). The damping crossing and frequency coalescence near V/(bωα) of about 2.8 mark flutter. Generic parameters, not SSRC data. | computed here (figs_gen/struct.py)

The qualitative lessons used in this design: flutter speed rises with torsional stiffness (ω<sub>α</sub>), falls as the centre of gravity moves aft of the elastic axis (<i>x<sub>α</sub></i>), and falls as the two frequencies approach each other. The last point is the design rule that governs the SSRC-1 wing skin below. Mass balance of control surfaces (moving the surface centre of gravity to the hinge line) removes the *x<sub>α</sub>* coupling for the flap mode.

## 10.2 From section to wing: doublet-lattice and quasi-steady screens

A real surface is a plate or box. The workstream used three levels, in increasing fidelity:

1. **Typical-section screen, NACA TN 4197.** Martin's empirical flutter-speed screen for missile-type lifting surfaces [@Martin4197], which expresses the flutter Mach number from stiffness, thickness and aspect ratio. With a 0.8 knock-down it is conservative and was used for the Rev F.2 screen above; it is reported unmodified.
2. **Rayleigh-Ritz modes plus quasi-steady aerodynamics (corrected piston theory and a line-load strip).** Piston theory gives <i>dp</i> = −2ρ<i>a</i>(<i>w<sub>t</sub></i> + κ<i>V w<sub>x</sub></i>) with κ = <i>M</i>/β capped at 2.5 [@BAH]. It is valid only supersonically, and misses the transonic dip, so the source multiplies modelled flutter speed by 0.75 (assumed from the drop in the AGARD 445.6 index near M0.96).
3. **Doublet-lattice method (DLM).** The unsteady lifting pressure is represented by horseshoe doublets on a lattice of panels; the downwash at control points is related to pressure by an aerodynamic influence matrix <i>A</i>(<i>M</i>, <i>k</i>) [@AlbanoRodden]:

$$ \bar{\mathbf w}=\mathbf D\,\Delta\mathbf{C}_p, \qquad \mathbf Q_{aero}(k)=\boldsymbol\phi^{T}\,\mathbf S\,\mathbf D^{-1}\,\boldsymbol\phi $$

The generalised aerodynamic force matrix <i>Q</i>(<i>k</i>), computed on the structural mode shapes φ, feeds the same k-method or p-k solution as above. DLM is subsonic: the project's validated range is Mach 0.3 to 0.95, checked against Helmbold lift slopes and Theodorsen plunge lift, and the source's own FE-coupled run confirms it only to M0.95. Piston theory is used above M1.05. **The dash at M1.1 to 1.2 therefore lies between the two validated regimes, and the transonic band (M0.95 to 1.05) is not covered by either.**

The criterion is a flutter speed margin <i>V<sub>f</sub></i>/<i>V<sub>D</sub></i> ≥ 1.15 (a 15 % speed margin in the style of MIL-A-8870C), and 1.15/0.75 = 1.53 if the transonic dip is allowed for.

::fig base:aeroelastics/dlm/figs/fig_dlm_valid.png | [Rev E] DLM validation: lift slope and plunge lift against Helmbold and Theodorsen. | aeroelastics/dlm (stale)
::fig base:aeroelastics/dlm/figs/fig_dlm_mach.png | [Rev E] DLM flutter margin against Mach. | aeroelastics/dlm (stale)
::fig base:aeroelastics/figs/fig9_3_envelope.png | [Rev E] Flutter envelope with the placard. | aeroelastics/ (stale)

## 10.3 Modal analysis and the frequency-separation rule

Modes come from CalculiX shell models (and the Ritz plate model, validated against CalculiX within 5 % for the first four modes: wing 277 Hz Ritz against 275 Hz FE, fin 68.3 against 68.2 Hz, canard 540 against 540 Hz, hand-typed from the Rev E aeroelastics chapter table 9.1). The undamped modal problem is

$$ \left(\mathbf K-\omega_i^2\mathbf M\right)\boldsymbol\phi_i=0, \qquad \mathbf M_{gen}=\boldsymbol\phi^T\mathbf M\boldsymbol\phi, \qquad f_i=\frac{\omega_i}{2\pi} $$

The wing-skin design is governed by **frequency separation**: wing first bending (1B) must stay at least 1.1 times the pivot-panel mode. At 6 plies the 1B mode falls to 159 Hz against the 167 Hz panel mode, they coalesce, and the DLM reports flutter with a margin of {{j:base:analysis/aeroelastics/dlm_results9.json#6-ply (4 x45 + 2 x0).worst.0|x|2}} (no tip fins). At 8 plies 1B rises to 188 Hz and the margin is {{j:base:analysis/aeroelastics/dlm_results9.json#8-ply (4 x45 + 4 x0).worst.0|x|1}}; at 10 plies it is {{j:base:analysis/aeroelastics/dlm_results9.json#10-ply (6 x45 + 4 x0).worst.0|x|1}}.

::gen struct.modes | Lowest four wing modes for four skin layups from the DLM thread's finite-element data. The cluster near 160 to 167 Hz is wing 1B beside the panel modes. | analysis/aeroelastics/dlm_results9.json (Rev E skins, STALE)
::anim base:package/assets/anim/wing_bending.gif | Animation (illustrative): first two bending modes of the wing treated as a clamped-free beam, oscillating at the true frequency ratio of the finite-element modes, slowed down and exaggerated. The shapes are beam theory, not the finite-element vectors. | frequencies from analysis/aeroelastics/results.json (wing.modes_Hz)
::gen struct.flutter_dlm | DLM flutter speed margin against Mach for the four skin layups, sea level (solid) and 9.8 kft (dashed). Only the 4-ply and 6-ply skins fall under the criterion. | analysis/aeroelastics/dlm_results9.json (Rev E skins, STALE)

The Rev F wing uses the 6-ply skin [45, −45, 0, 0, −45, 45] (0.75 mm). Its margin is **{{j:base:analysis/aeroelastics/dlm_results9.json#6-ply (4 x45 + 2 x0).worst.0|x|2}} without tip fins** in that run, but the later FE-coupled runs with tip fins (4.5 for 12 ply, 2.1 for 6 ply, against the 1.53 requirement, hand-typed from the DLM chapter erratum) and the structures thread's note that a 6-ply skin with the fin gives 2.1 and a flutter screen of 0.95 for a 5-ply skin are all in the record. These do not agree; see the open item.

::open Source conflict (flutter of the 6-ply wing): the DLM chapter's baseline-without-fins run gives a margin of {{j:base:analysis/aeroelastics/dlm_results9.json#6-ply (4 x45 + 2 x0).worst.0|x|2}} (flutter, wing 1B coalescing with the panel mode), the same chapter's erratum gives 2.1 for 6 plies with fins (FE-coupled PR #40 3.4 to 4.0), the Rev E wing chapter gives 0.96 on the TN 4197 screen at sea level M1.2 (conservative), and the F.2 screen gives {{j:base:analysis/revF2_eval.json#flutter.wing.ratio|x|2}}. These differ in model (DLM, FE-coupled, screen), in layup assumed, and in whether the tip fins are included. The package does not choose; the GVT decides. Treat the wing as **not cleared**.

## 10.4 Tip fins, canard and elevon

**Tip fin.** The fin is the critical surface in the screening model: with a clamped first mode of 74 Hz the TN 4197 margin is 1.43 at sea level and 1.44 at 10,000 ft (hand-typed, Rev E aeroelastics chapter), but a 15 % drop of the installed first mode (63 Hz) takes it to 1.21 and flutter appears near Mach 1.0 to 1.1 in the line-load model. **Requirement R1: installed fin first mode ≥ 67 Hz (0.90 of 74 Hz)**, equivalent to a root bending stiffness of at least 28.9 kN·m/rad (21,300 lbf-ft/rad). The Rev E saddle root provides 25 kN·m/rad (section 9.10), which is the same order as the requirement, so this is verified only by GVT with the fin mounted. The FE-coupled DLM gives fin margin 2.56 for a 1.2 mm up-fin skin (against 1.53 needed) only valid to M0.95 (source: structlight LEVERS lever 8).

**Canard.** The all-moving canard shows no flutter or divergence for any hinge spring in the Rev E study (the pitch mode is aerodynamically restored and the elastic modes are above 2.6 kHz), so the problem is servo torque, covered in section 9.9. At F.2 area the F.2 screen gives {{j:base:analysis/revF2_eval.json#flutter.canard.ratio|x|2}}. Free-play of 0.5 deg (data sheet) is accepted on flutter grounds provided hinge stiffness is at least 50 N·m/rad per panel and the surface is clear at <i>k</i> = 0.

**Elevon.** A heavily balanced elevon (hinge arm 0.10 of flap chord) is feasible only if mass-balanced to zero static unbalance: 35 g (1.2 oz) of lead per panel and held by at least 35 N·m/rad of servo stiffness at M0.95 sea level; left unbalanced it flutters with margins 0.96 to 6.1 depending on where the flap mode falls relative to wing bending (DLM chapter). Static aeroelastics: no divergence or reversal, elastic-to-rigid roll effectiveness ≥ 0.94 at every Mach and altitude tested.

::fig base:aeroelastics/figs/fig9_1_vg_fin.png | [Rev E] V-g plot for the tip fin. | aeroelastics/ (stale)
::fig base:aeroelastics/figs/fig9_2_fin_attach.png | [Rev E] Fin flutter margin against installed attachment stiffness. | aeroelastics/ (stale)
::fig base:aeroelastics/figs/fig9_4_canard.png | [Rev E] Canard hinge moment against pivot location. | aeroelastics/ (stale)
::fig base:aeroelastics/figs/fig9_6_modes.png | [Rev E] Mode shapes of fin, wing and canard. | aeroelastics/ (stale)
::fig base:aeroelastics/dlm/figs/fig_dlm_fin.png | [Rev E] DLM tip-fin flutter results. | aeroelastics/dlm (stale)

## 10.5 Placard, SAS coupling and ground vibration test

The Rev E placard recommendation is Mach 1.3 above 10,000 ft and a dynamic-pressure limit of 85 kPa (1,775 lbf/ft², Mach 1.09 at sea level) below, because Mach 1.2 at sea level (102 kPa) is not supported by the fin margin once installation stiffness is considered. Servo and structure interact: with a 150 rad/s servo and 15 ms delay the SAS loop gain at fuselage mode 1 is at most −10.5 dB (shell effective thickness 0.4 mm, 64 Hz), and the 6 dB margin is lost without a notch if fuselage 1B falls below about 55 Hz (section 8). **Requirement R3: measured fuselage 1B ≥ 60 Hz, otherwise a gyro low-pass or notch.** The ground vibration test per the GVT plan:

| Step | Measure | Accept |
|---|---|---|
| Fin installed | f1 with tip excitation | ≥ 67 Hz; stop and stiffen at 63 to 67 Hz |
| Multi-point random, 10 to 600 Hz | modes, damping, shapes (PolyMAX or ERA) | damping ≥ 0.5 %; each frequency within 10 % of model |
| Canard and elevon hinge torque cycle | stiffness and free-play | canard ≥ 37 lbf-ft/rad (50 N·m/rad), free-play ≤ 0.1°; elevon ≤ 0.2° |
| Fuselage 1B and gyro mode slope | f1 and φ′(x<sub>gyro</sub>)φ(x<sub>canard</sub>) | ≥ 60 Hz |
| Servo-on coupling test | loop response, 20 to 120 Hz sweep | ≥ 6 dB at every mode below 200 Hz (MIL-F-9490D) |

Any measured frequency 10 % below prediction, or any new mode under 60 Hz in a lifting surface, triggers a model update and a rerun of the flutter and divergence cases before taxi. Instrumentation (hand-typed from the GVT plan): 24 triaxial accelerometers of at most 2 g each, impact hammer, 10 lbf (44 N) shaker, 32 data channels at ≥ 5 kHz.

::open Rerun the DLM at the Rev G.2 rc8 geometry (wing 0.20 m², canard 0.068 m², straight 235 mm up fin; the F.2 values were wing {{f2.geom.wing_area}}, canard {{f2.geom.canard}}), then add the transonic band M0.95 to 1.05 by a CFD-coupled check or flight test with a stepped-envelope buildup.
::open GVT executes on hardware: installed fin f1, fuselage 1B, free-play of every moving surface, damping, and one d3h6 fairing panel (panel flutter at the 0.2 m rib pitch).
::open The 0.75 transonic-dip knock-down and the 1 % modal damping are ASSUMED; both move the margin directly.
