<div class="titlepage">
<div class="nasa">SSRC TECHNICAL REPORT &nbsp;|&nbsp; SSRC-TR-001 &nbsp;|&nbsp; 2026-12-13</div>
<h1>SSRC-1: Initial Design of a Supersonic Radio-Controlled Aircraft for the Boom Supersonic Prize</h1>
<p class="sub">Requirements, configuration, propulsion, aerodynamics, mass, stability and control, structures, CFD/FEA verification, risks and decisions</p>
<p>Prepared for the chief engineer (Benny). Repository: BennyGodwinM/SSRC-Design-Buildup. All numbers in this report are generated from <code>params/ssrc1.json</code> by the models in <code>src/ssrc</code>.</p>
<table class="doc"><tr><td><b>Report type</b></td><td>Initial design (conceptual + first-pass preliminary), design review draft</td></tr>
<tr><td><b>Configuration</b></td><td>SSRC-1: single-turbojet, slender area-ruled body, clipped-delta wing, all-moving tail, one fin</td></tr>
<tr><td><b>Status</b></td><td>Draft for chief-engineer review. Models are first-order (stated uncertainty); several rule interpretations are unverified (Sec. 14).</td></tr></table>
</div>
<div class="pb"></div>

## Abstract

This report documents the initial design of SSRC-1, an uncrewed, air-breathing RC aircraft intended to satisfy the Boom Supersonic amateur supersonic prize: true Mach 1.0 or more for 5 s in level or climbing flight on each of two flights in one day, with a maximum takeoff mass of 55.1 lb (25 kg) including fuel and gear [R1]. The design target set by the chief engineer is Mach 1.1. A parametric model chain (engine cycle, area-rule wave drag, drag/lift buildup, mass, stability and control, mission, nonlinear dash simulation, Monte-Carlo error model) was built around a single parameter file and cross-checked with AeroSandbox, DUST (low-speed), OpenFOAM (Euler, M1.2) and CalculiX FEA.

**Principal findings.** (Findings 1 to 6 were written for Revisions A and B; Revisions C and D, which precede Section 1, supersede their drag, mass, centre-of-gravity and performance numbers.) (1) A single JetCat P1000-class engine (247 lbf (1,100 N) static, about 227 lbf (1009 N) installed at M1.2 and 9,843 ft (3,000 m) in the cycle model) is the smallest commercially available engine that closes the thrust budget; engines of 67.4 to 124 lbf (300 to 550 N) cannot reach Mach 1 at this mass. (2) Under the model, thrust-to-drag at M1.2 and 9,843 ft (3,000 m) is 1.01 and at M1.1 is 1.04; the maximum level Mach number is 1.21 at 9,843 ft (3,000 m) and 0.99 with a 15 percent thrust margin. With the CFD-corrected drag of Revision B, M1.2 is not reachable at 9,843 ft (3 km) (see B4), while the prize threshold (M1.02 indicated) has a margin of about 9 percent. (3) Test altitude is a first-order design variable: the same aircraft is predicted to reach M1.00 at sea level and M1.39 at 16,404 ft (5,000 m). (4) After applying the six mass reductions the roll-up is 53.4 lb (24.22 kg) against the 54.9 lb (24.9 kg) cap (margin 1.50 lb (0.68 kg); the first roll-up was 56.3 lb (25.55 kg)). (5) The aircraft is statically stable but has low damping (about 0.1) in pitch and yaw at transonic and supersonic speed, so a stability-augmentation system is mandatory. (6) **Revision B (Sec. B3):** axisymmetric second-order CFD resolved the earlier 486 lbf (2,160 N) versus 77.6 lbf (345 N) discrepancy: the area-rule solver's truncated Fourier series under-predicted the aft boat-tail drag by about 4 times. With CFD-based fuselage drag the maximum level Mach at 9,843 ft (3 km) falls to 1.11, M1.2 needs about 16,404 ft (5 km) and M1.1 is a 1.8 percent pass at 9,843 ft (3 km) (Sec. B4); a reshaped aft body halves the fuselage drag. (7) **Revision D (Sec. D):** body-fitted CFD showed 90 percent of the aft-body drag is made in the last 1.80 ft (0.55 m) of the shell; an 0.315 in (8 mm) shell over the engine and a 0.656 ft (0.2 m) longer tailpipe fairing cut the body pressure drag at M1.1 from 93.7 lbf (417 N) to 52.8 lbf (235 N), lifting T/D at M1.1 and 9,843 ft (3 km) from 0.86 to 1.04 (1.14 at 16,404 ft (5 km)); no larger engine or reheat fits the 55 lb cap. (8) The regulatory path (14 CFR 91.817 and the 55 lb threshold) and the supersonic range (about 7.46 mi (12 km) of straight track) are the least resolved risks.

<div class="pb"></div>



## Revision B: closure of the mass, fin and CFD items (2026-12-11)

Revision B supersedes the corresponding numbers elsewhere in this report where they differ. It records three results: the mass cap is met, the fin has a flutter margin, and the CFD refinement found and corrected a large error in the area-rule drag model that changes the performance conclusion.

### B1. Mass reduction (cap met, margin small)

The six reductions from the previous workbook are now applied in `params/ssrc1.json` (`mass_reductions`) and flow through `mass.py`, the workbook and the stability model. Total removed 2.65 lb (1.20 kg). The fin gained 0.110 lb (0.05 kg) (spar caps), and fuel rose to 8.16 lb (3.70 kg) because the closed mission fuel changed with the drag correction (B3). Result: **54.4 lb (24.68 kg) against the 54.9 lb (24.9 kg) cap, margin 0.485 lb (0.22 kg)** (previously 56.3 lb (25.55 kg), 1.43 lb (0.65 kg) over). The 3 percent contingency is thin for an unbuilt airframe; the margin is therefore a statement about the model, not about a weighed aircraft.

| ID | Reduction | kg | Main risk |
|---|---|---|---|
| MR1 | Integrate duct and fuel tank into one CFRP shell (duct is the fuselage inner skin; no separate tank liner) | 0.25 | Fuel-tight bonded joints; needs a leak/pressure test coupon in Phase 6 |
| MR2 | Hollow Ti/ceramic-coated nozzle shell instead of full liner | 0.15 | Thermal soak and buckling of thin Ti shell near the nozzle |
| MR3 | Single tank, no inter-tank plumbing (aft-CG simplification) | 0.15 | Fuel slosh and CG shift during dash; needs bladder or baffle and a CG-travel check |
| MR4 | Wing skin per face 0.0354 to 0.0260 in (0.90 to 0.66 mm) (strength margin more than 10x; FEA first mode 327 Hz) | 0.25 | Panel flutter and skin buckling; wing frequency must stay above 250 Hz |
| MR5 | Three servos not five: flap-less taileron plus rudder, retract-less skid | 0.20 | No flaps raises landing speed; taileron servo torque is the sizing case |
| MR6 | Engine-mounted pump/ECU variant, shared battery | 0.20 | Depends on vendor offering that variant; confirm at engine purchase |

The wing skin pair was thinned from 0.0354 to 0.0260 in (0.90 to 0.66 mm) per face (MR4); re-run FEA gives a first bending mode of 327 Hz (336 Hz before), still far above the flutter-critical range.

### B2. Fin redesign and flutter screen

Method: a CalculiX S8R composite-shell model of the fin (CFRP skins, foam core, spar-cap strip, root clamped; `flutter.py`) for frequencies and static deflection, plus the NACA TN 4197 flutter criterion [R(21)] with an effective shear modulus derived from the sandwich torsion constant and a 0.8 knock-down for root compliance. Acceptance: flutter Mach at least 1.15 times the dive Mach (1.3 at 9,843 ft (3 km), 1.2 at sea level). The shell model reproduces the earlier solid-equivalent model (87.7 Hz and 2.27 in (57.6 mm) tip deflection against 82 Hz and 2.24 in (57 mm)), which supports both.

| Case | Thickness | Spar cap | First bending | Tip deflection at ultimate side load | Flutter Mach / design Mach (sea level) | Root skin stress at ultimate |
|---|---|---|---|---|---|---|
| Baseline | 4.5 % | none | 87.7 Hz | 2.27 in (57.6 mm) | 1.18 | 298 MPa |
| **Revised (adopted)** | **5.5 %** | **0.0236 in (0.6 mm) over 25 to 45 % chord** | **91 Hz** | **1.61 in (41 mm)** | **1.30** | **153 MPa** |

Fin mass 1.29 lb (0.587 kg). At 9,843 ft (3 km) the ratio is 1.44. The thickness increase costs less than 0.225 lbf (1 N) of drag in the engineering model. The root skin stress is a beam estimate and is the next number to check against a laminate allowable. **Limit of this evidence:** TN 4197 is a screening rule; the transonic dip, control-surface and root joint effects need a ground vibration test and an unsteady (doublet-lattice or CFD-coupled) flutter analysis in Phase 4. No flutter-margin claim should be read as a clearance.

### B3. CFD refinement: the discrepancy is explained, and it was an error in the area-rule model

<figure><img src="../../figures/cfd_axi.png" style="width:100%"/><figcaption>Figure B1. Axisymmetric Euler CFD at M1.2, 3 km (second-order, vanLeer). Left: pressure ratio around the revised body. Centre: wall pressure. Right: cumulative axial pressure force on the outer wall for the previous and revised aft bodies.</figcaption></figure>


**Solver verification.** A 10 degree half-angle cone at M1.2 gives a surface pressure of 1.1536 p_inf from Taylor-Maccoll theory (shock angle 57.5 degrees); the second-order rhoCentralFoam wedge model gives a cone pressure force of 231 lbf (1027 N) (13 thousand cells) and 232 lbf (1032 N) (3 thousand cells) against 236 lbf (1052 N) from theory, a difference of 2 percent.

**Open-inlet body.** The CFD geometry is now the real body of revolution: sharp cowl lip (0.0394 in (1 mm) edge blending to the full wall over 0.492 ft (0.15 m), a design change in `design.py`), the diffusing duct bore, an engine-face outlet carrying the engine mass flow, a closed aft body with the nozzle jet imposed at the design thrust (exit pressure 1.6 p_inf, 1,225 kt (630 m/s)), on a five-degree wedge mesh with 0.0197 in (0.5 mm) cells at the lip. Mesh levels: 6.7, 13 and 28 thousand cells (f = 0.35, 0.5, 0.75).

| Body | Mesh f=0.35 | f=0.5 | f=0.75 | Area-rule model |
|---|---|---|---|---|
| Previous aft body (bulge 0.482 ft (0.147 m) radius, taper starting at 45 % of the engine length), lip + outer wall [N] | 1144 | 1126 | 1159 | 306 |
| Closed equivalent body with exactly the area-rule area distribution [N] |  | 1219 |  | 306 |
| **Revised aft body** (no bulge, taper from 20 % of engine length), lip + outer wall [N] | 482 | 489 | 492 |  |

The three meshes agree to 2 percent on the revised body (extrapolated about 111 lbf (495 N)). Force bookkeeping excludes the base (a few newtons, carried separately by the engineering model) and does not include additive (spillage) drag, which the momentum balance puts at 0 to -38.2 lbf (0 to -170 N) and is not converged; this is an uncertainty of about 15 percent of the fuselage figure.

**What happened.** The closed equivalent body with exactly the area-rule area distribution gives 274 lbf (1219 N) in CFD against 68.8 lbf (306 N) from the area-rule solver, so the earlier 6 to 1 discrepancy was not mainly the blunt nose, the first-order scheme or the coarse mesh. The cause is the truncated 14-term Fourier series in the Ward/Lighthill solver. It was validated only on the Sears-Haack body, whose area curve ends with zero slope. A body whose area falls to zero at the tail with a finite slope has a logarithmically divergent series, and a direct quadrature of the same area curve gives D/q = 0.797 ft² (0.074 m2) against 0.0420 ft² (0.0039 m2) from the module. The fuselage shape had also been tuned against that solver (`opt.py`): its 0.482 ft (0.147 m) radius bulge at 82 % of the length ended in a 10 degree boat-tail whose expansion fan accounts for about 234 lbf (1041 N). Removing the bulge and starting the tail taper earlier (axisymmetric scan at f=0.35: 253 lbf (1125 N), 143 lbf (634 N), 104 lbf (462 N)) halves the fuselage pressure drag and removes the dependence on the solver that was wrong.

**Model change.** `aero.py` now takes the fuselage pressure drag from the CFD table in `params/ssrc1.json` (`cfd_fuselage`: D/q = 0.00750, 0.00691, 0.0661 ft² (0.00614 m2) at M1.1, 1.2, 1.3) and only the wing and tail increment from the area rule. That increment is still unverified by CFD (a three-dimensional second-order run is the next item) and is the main remaining aerodynamic uncertainty. The revised aft body assumes the engine tail cone fits a 6 degree taper; the vendor drawing must confirm this (test plan Q4).

### B4. Consequence for performance (this changes the Mach recommendation)

Thrust-to-drag with the corrected fuselage drag, mass 54.4 lb (24.68 kg), mid-mission mass:

| Altitude [ft (km)] | T/D at M1.02 | T/D at M1.1 | T/D at M1.2 | Max level Mach | Max level Mach with 15 % thrust margin |
|---|---|---|---|---|---|
| 6,562 (2) | 1.047 | 0.975 | 0.905 | 1.07 | 0.99 |
| 9,843 (3) | 1.094 | 1.018 | 0.945 | 1.11 | 0.99 |
| 13,123 (4) | 1.142 | 1.063 | 0.987 | 1.17 | 1.01 |
| 16,404 (5) | 1.193 | 1.111 | 1.031 | 1.27 | 1.05 |

At 9,843 ft (3 km) the earlier figures (T/D 1.24 at M1.1, 1.12 at M1.2, maximum Mach 1.32) fall to 1.018, 0.945 and 1.11. **M1.2 is not reachable at 9,843 ft (3 km) and needs about 16,404 ft (5 km)** (T/D 1.03 there, still no margin). M1.1 is a bare pass at 9,843 ft (3 km) (1.8 percent) and comfortable only from about 16,404 ft (5 km). The prize threshold (M1.02 indicated) has a 9 percent excess thrust margin at 9,843 ft (3 km) and 19 percent at 16,404 ft (5 km). **Recommendation: commit to the prize threshold with a 15 percent thrust margin by testing at 13,123 to 16,404 ft (4 to 5 km) altitude, treat M1.1 as the design point and M1.2 as out of reach for this engine unless the wing and tail drag, the aft body and the engine thrust (rig test) all come in better than modelled.** The mission fuel is now sized for M1.1.


### B5. Three-dimensional CFD: wing, tail and fin drag (2026-12-12) - this reverses part of B4

A second-order 3-D Euler run (rhoCentralFoam, 254 thousand cells, 0.492 in (12.5 mm) surface cells, M1.1, 9,843 ft (3 km); sharp closed body with the area-rule area distribution plus wing, tail and fin) settled to 164 lbf (731 N) pressure drag (changes under 0.1 percent over the last 0.5 ms). The axisymmetric run of the same body alone gives 101 lbf (450 N), so wings, tails, fin and interference add **63.4 lbf (282 N)**, against 6.07 lbf (27 N) from the area-rule model. A hand check with the swept-wing normal-Mach rule supports the size: the wing (mid-chord sweep 51 degrees) and tail (42 degrees) have subsonic normal Mach number at M1.1 and add almost nothing, but the **fin (14 degrees mid-chord sweep, 5.5 percent thick) gives about 71.9 lbf (320 N)** from a biconvex section. The fin is therefore the dominant lifting-surface drag, and its thickness increase in B2 costs about 22.5 lbf (100 N) at M1.1, not the "less than 0.225 lbf (1 N)" the old model said.

`aero.py` now takes this increment from the CFD (`cfd_wing_tail` in params, scaled with 1/beta). Result with the same mass and engine:

| Altitude [ft (km)] | T/D M1.02 | T/D M1.1 | T/D M1.2 | Max level Mach |
|---|---|---|---|---|
| 9,843 (3) | 0.876 | 0.818 | 0.797 | 0.99 |
| 13,123 (4) | 0.916 | 0.856 | 0.833 | 0.99 |
| 16,404 (5) | 0.958 | 0.895 | 0.871 | 0.99 |
| 19,685 (6) | 1.002 | 0.936 | 0.911 | 1.02 |

**This means the present SSRC-1 cannot reach M1.02 below about 19,685 ft (6 km).** Caveats: the mesh is coarse (tips of the 4 percent wing are under-resolved, so some of the increment may be numerical dissipation; a refinement study is the first check), and only M1.1 was run. The cause is understood and fixable in the design: sweep the fin so that its normal Mach number is subsonic (mid-chord sweep above about 25 degrees at M1.1, 34 degrees at M1.2) and re-check thickness for flutter; a fin with 55 degrees leading-edge sweep and a similar area removes most of the 71.9 lbf (320 N) in linear theory. This needs a Cn_beta and flutter re-sizing, so it is not yet in the baseline. The Monte-Carlo (analysis/montecarlo.json, 9,843 to 16,404 ft (3 to 5 km), 73 to 93 percent prize success) was run before this correction and is stale again.

**Open items after Revision B:** three-dimensional second-order CFD for wing, tail and interference drag; additive-drag bookkeeping with a converged duct; engine tail-cone envelope; thrust-rig test (docs/thrust_rig_test_plan.md); ground vibration test and unsteady flutter analysis; Benny's decisions on Mach commitment, Boom query and test range remain open.


## Revision D: aft-body redesign and engine-thrust study (2026-12-13)

Revision D supersedes the aft-body, fuselage drag, mass, centre-of-gravity and performance numbers of Revision C. **Result: the body pressure drag at M1.1 falls from 97.3 lbf (433 N) to 56.4 lbf (251 N) (lip included) and total drag at M1.1 and 9,800 ft (9,843 ft (3 km)) falls from 252 lbf (1120 N) to 205 lbf (914 N). The thrust-to-drag ratio at M1.1 rises from 0.86 to 1.04 at 9,843 ft (3 km) (1.14 at 16,404 ft (5 km)). M1.1 is now reachable at 9,843 ft (3 km) (a 4 percent pass, thin), the prize threshold (M1.02) has 12 percent margin at 9,843 ft (3 km) and 22 percent at 16,404 ft (5 km), and the M1.2 stretch is marginal at 9,843 ft (3 km) (1.01) and 10 percent at 16,404 ft (5 km).** A full-aircraft 3-D CFD run of the Rev D layout (D4) confirms the reduction (total 194 lbf (861 N) to 139 lbf (619 N) in the same pipeline) but shows the fin and horizontal tail 6.74 lbf (30 N) worse; that is included. No larger engine or reheat module fits within the 55 lb cap (D7).

### D1. Where the Rev C aft-body drag came from

The body-fitted axisymmetric CFD (open sharp-lip inlet, duct, engine-face demand, jet; second-order rhoCentralFoam; verified against Taylor-Maccoll, three meshes within 2 percent; see B3) integrates to the outer-wall pressure drag. Plotting its cumulative value along the body (<figure><img src="../../figures/revD_aftbody.png" style="width:100%"/><figcaption>Figure D1. Body profiles and cumulative outer-wall pressure drag (axisymmetric body-fitted CFD, M1.1, 9,800 ft).</figcaption></figure>
) shows that the forebody and the cylindrical engine bay cost only about 8.99 lbf (40 N) of the 93.7 lbf (417 N): **84.1 lbf (374 N) (90 percent) is generated in the last 1.80 ft (0.55 m), where the shell closes from 0.430 ft (0.131 m) radius to 0.203 ft (0.062 m).** Two things set that drag: the area being closed (the shell was 0.551 in (14 mm) outboard of the engine casing, so the closure started at radius 0.430 ft (0.131 m) instead of 0.410 ft (0.125 m)) and the length over which it closes (boat-tail drag scales roughly as area change squared over length).

### D2. Aft-body scan (body-fitted CFD, M1.1, 9,800 ft, f = 0.35 mesh, about 100 s per case)

| Variant | Outer-wall drag [lbf (N)] | vs Rev C [%] | Note |
|---|---|---|---|
| Rev C aft body (knots + 0.551 in (14 mm) wall) | 93.7 (417) | +0 | Reference |
| Knot-free: engine envelope alone defines the aft body | 101 (451) | +8 | Isolates the envelope |
| ... taper exponent 1.5 (fast early closure) | 120 (534) | +28 | Worse |
| ... taper exponent 0.6 (late closure) | 112 (497) | +19 | Worse |
| ... wall over engine 0.551 to 0.315 in (14 to 8 mm) | 72.4 (322) | -23 | Largest single lever |
| ... wall 0.236 in (6 mm) | 68.3 (304) | -27 | Limit of the idea (little clearance) |
| 0.315 in (8 mm) wall, exponent 1.25 | 77.1 (343) | -18 | Straight taper is best |
| 0.315 in (8 mm) wall, exponent 0.8 | 74.4 (331) | -21 | Straight taper is best |
| 0.315 in (8 mm) wall, taper starts at 45 % of engine length | 99.1 (441) | +6 | Envelope risk: engine tail-cone not as tapered as assumed |
| **Rev D: 0.315 in (8 mm) wall, engine 0.656 ft (0.2 m) forward (tail gap 0.984 ft (0.3 m))** | 52.8 (235) | -44 | Adopted |
| Rev D with late taper start (45 %) | 61.8 (275) | -34 | Rev D envelope-risk case |
| Engine 1.31 ft (0.4 m) forward (tail gap 1.64 ft (0.5 m)) | 43.8 (195) | -53 | Needs 0.558 ft (0.17 m) wing shift, high stability margin |
| Body 1.31 ft (0.4 m) longer, engine unmoved | 40.7 (181) | -57 | Costs 1.31 ft (0.4 m) of shell and tail arm |

<figure><img src="../../figures/revD_aftscan.png" style="width:100%"/><figcaption>Figure D2. Outer-wall pressure drag of the aft-body variants.</figcaption></figure>


Reading the scan: (1) wall thickness over the engine is the strongest lever: 0.551 to 0.315 in (14 to 8 mm) radial wall (casing radius 4.61 in (117 mm), so the shell sits at 4.92 in (125 mm)) cuts 29 percent of the knot-free drag (23 percent of the Rev C drag) because the closed area scales with radius squared. (2) A straight conical tailpipe fairing is best; curved closures in either direction cost 3 to 7 percent. (3) Moving the engine forward lengthens the tailpipe fairing and cuts drag a further 27 percent for 0.656 ft (0.2 m). The price is that the tailpipe between the engine nozzle and the exit becomes a 0.984 ft (0.3 m) heat-resistant duct (0.441 lb (0.2 kg) assumed, 0.5 percent thrust loss assumed). (4) **Risk:** if the real engine tail cone does not allow the fairing to start 20 percent into the engine length (the vendor drawing is still missing), a 45 percent start adds 8.99 lbf (40 N) for the Rev D body and 27.0 lbf (120 N) for the 0.315 in (8 mm) shell alone.

### D3. Adopted Rev D configuration

Changes in `params/ssrc1.json`: aft fuselage knots removed so that the engine envelope defines the aft body; radial wall over the engine casing 0.551 to 0.315 in (14 to 8 mm) (`engine.wall_extra_m`); tail gap 0.328 to 0.984 ft (0.1 to 0.3 m) (engine face moves 0.656 ft (0.2 m) forward); wing root leading edge moved 0.459 ft (0.14 m) forward so that the subsonic static margin stays near the Rev C value (it rises from 10 to 15 percent, because the slimmer shell is also less destabilising); installation loss 0.94 to 0.935 for the longer tailpipe; tailpipe mass 1 kg/m for the extra 0.656 ft (0.2 m); fin trimmed from 1.17 to 0.969 ft² (0.109 to 0.090 m2) (see below); fuel closed to 8.16 lb (3.70 kg) for M1.1 (was 9.02 lb (4.09 kg)). Mass 53.4 lb (24.22 kg) (Rev C 54.5 lb (24.71 kg)), margin to the 54.9 lb (24.9 kg) cap 1.50 lb (0.68 kg). Centre of gravity 6.43 ft (1.96 m) (70 % of length; Rev C 6.76 ft (2.06 m)).

| Mach | Static margin [%] Rev C / D | Cn_beta [1/rad] Rev C / D | Trim tail deflection [deg] Rev C / D |
|---|---|---|---|
| M0.3 | 10 / 15 | 0.10 / 0.31 | -0.94 / -1.24 |
| M0.95 | 30 / 35 | 0.47 / 0.67 | -0.32 / -0.31 |
| M1.1 | 47 / 47 | 0.86 / 1.05 | -0.46 / -0.37 |
| M1.2 | 53 / 54 | 0.90 / 1.10 | -0.46 / -0.37 |

Moving the engine forward raises the directional stability: Cn_beta at M0.3 would be 0.69 with the Rev C fin, against the 0.10 floor used to size it. **The fin is therefore trimmed from 1.17 to 0.969 ft² (0.109 to 0.090 m2)** (same aspect ratio 2.4, taper 0.3, t/c 4.5 percent; skin re-solved to 0.0441 in (1.12 mm) so the flutter-screen ratio stays at 1.30 at sea level and 1.44 at 9,843 ft (3 km); mass 1.29 lb (0.587 kg) against 1.65 lb (0.747 kg); first bending 91 Hz, 1.61 in (41 mm) tip deflection and 153 MPa root skin stress at the ultimate side load in the CalculiX shell model). Cn_beta at M0.3 stays 0.31, three times the floor. The fin drag is scaled with area from the Rev C fin CFD (drag follows area times (t/c)^2); this scaling was not re-run in CFD.

### D4. CFD drag table for the Rev D body (axisymmetric, f = 0.5 mesh)

| Mach | Lip [lbf (N)] | Outer wall [lbf (N)] | Base [lbf (N)] | D/q [ft² (m2)] |
|---|---|---|---|---|
| 1.02 | 3.57 (15.9) | 46.3 (206) | 1.57 (7) | 0.0468 (0.00435) |
| 1.1 | 4.41 (19.6) | 52.8 (235) | 4.50 (20) | 0.0462 (0.00429) |
| 1.2 | 5.53 (24.6) | 56.7 (252) | 5.40 (24) | 0.0422 (0.00392) |
| 1.3 | 6.05 (26.9) | 58.7 (261) | 4.72 (21) | 0.0374 (0.00347) |

`aero.py` takes the fuselage pressure drag from this table (previously M1.1, 1.2, 1.3 only; M1.02 is new, so the table is no longer held flat below M1.1). The wing, tail and fin increments are those of the Rev C 3-D CFD (see C5) scaled with 1/beta and then rescaled with the Rev D 3-D run (D4b).

### D4b. Full-aircraft 3-D CFD check (same pipeline as Rev C: closed equivalent body, 0.492 in (12.5 mm) cells, M1.1, 9,800 ft)

| Component force [lbf (N)] | Rev C (revC_L3) | Rev D (revD_L3, Rev C fin 1.17 ft² (0.109 m2)) | Change |
|---|---|---|---|
| Total | 861 | 619 | -242 |
| Body (closed equivalent) | 699 | 426 | -273 |
| Fin | 88 | 108 | +20 |
| Wing and horizontal tail | 74 | 84 | +10 |

The independent 3-D pipeline confirms the aft-body result: the body drops by 61.4 lbf (273 N) (the body-fitted axisymmetric open-inlet CFD gives 40.9 lbf (182 N); the larger 3-D figure is not credited, because the closed equivalent body is sensitive to aft tessellation, see C2) and the total falls 54.4 lbf (242 N). The fin and the horizontal surfaces, however, get worse: the fin by 4.50 lbf (20 N) and the horizontal surfaces by 2.25 lbf (10 N), because the wing moved forward and the shell is slimmer at the fin and tail. Both increments are carried into the drag model (fin table x1.23, horizontal-surface term x1.14; the body-junction interference term is held), and the fin is then trimmed to 0.969 ft² (0.090 m2) as above.

### D5. Drag budget and performance

| Drag at 9,800 ft, mid-mission mass [lbf (N)] | Rev C M1.1 | Rev D M1.1 | Rev D M1.02 | Rev D M1.2 |
|---|---|---|---|---|
| Skin friction | 446 | 418 | 367 | 486 |
| Body pressure drag (CFD, incl. lip) | 445 | 255 | 222 | 277 |
| Wing, tails, fin and interference (CFD increments) | 207 | 219 | 207 | 214 |
| Base | 21 | 21 | 18 | 25 |
| Induced | 1 | 1 | 2 | 1 |
| **Total** | 1120 | 914 | 815 | 1003 |

Skin friction is now the largest item (46 percent at M1.1), followed by the body pressure drag (28 percent) and the wing/tail/fin set (24 percent). The remaining body pressure drag is mostly the unavoidable closure area (engine casing radius 4.61 in (117 mm) against the 2.20 in (56 mm) nozzle) and the inlet lip.

| Altitude [ft (km)] | T/D M1.02 (Rev C / D) | T/D M1.1 | T/D M1.2 | Max level Mach | Max Mach with 15 % thrust margin (D) |
|---|---|---|---|---|---|
| 9,843 (3) | 0.92 / **1.12** | 0.86 / **1.04** | 0.82 / **1.01** | 0.99 / **1.21** | 0.99 |
| 13,123 (4) | 0.96 / **1.17** | 0.90 / **1.09** | 0.86 / **1.05** | 0.99 / **1.32** | 1.03 |
| 16,404 (5) | 1.00 / **1.22** | 0.94 / **1.14** | 0.90 / **1.10** | 1.02 / **1.39** | 1.09 |
| 19,685 (6) | 1.05 / **1.28** | 0.98 / **1.19** | 0.94 / **1.15** | 1.07 / **1.46** | 1.18 |
| 22,966 (7) | 1.10 / **1.33** | 1.03 / **1.24** | 0.98 / **1.20** | 1.13 / **1.50** | 1.31 |

<figure><img src="../../figures/revD_td_altitude.png" style="width:100%"/><figcaption>Figure D3. Thrust-to-drag versus test altitude, Rev C (dashed) against Rev D (solid).</figcaption></figure>


### D6. Monte-Carlo (Rev D, M1.1 design point, N = 24 per altitude)

| Altitude [ft (km)] | P(M>=1.02 for 5 s, altitude held) | Max Mach p10 / p50 / p90 |
|---|---|---|
| 9,843 (3) | 83 % | 1.01 / 1.10 / 1.12 |
| 13,123 (4) | 92 % | 1.06 / 1.10 / 1.12 |
| 16,404 (5) | 96 % | 1.10 / 1.11 / 1.12 |

Uncertainty terms are unchanged (drag factor sigma 12 percent, thrust sigma 6 percent, ISA offset, mass, Cm_alpha). The error model does not include the systematic risks listed in D8.

### D7. Engine-thrust study: bigger engine and reheat

Options compared at the same airframe drag (Rev D body; for larger-diameter engines the body pressure drag is scaled with frontal area, which is a first-order correction). Mass includes the engine allowance for ECU, pump and valves and the re-closed mission fuel.

| Engine | Static thrust [lbf (N)] | Engine mass [lb (kg)] | Aircraft mass [lb (kg)] | Margin to 54.9 lb (24.9 kg) [lb (kg)] | T/D M1.1 at 9,843 ft (3 km) | T/D M1.1 at 16,404 ft (5 km) | T/D M1.2 at 9,843 ft (3 km) |
|---|---|---|---|---|---|---|---|
| Baseline JetCat P1000 (dry) | 247 (1100) | 27.6 (12.5) | 53.4 (24.2) | +0.68 | 1.04 | 1.14 | 1.01 |
| P1000 + reheat module (1450 K) | 247 (1100) | 32.8 (14.9) | 59.3 (26.9) | -4.48 (-2.03) | 1.28 | 1.39 | 1.25 |
| PBS TJ100 (270 lbf (1.2 kN)) | 270 (1200) | 38.8 (17.6) | 66.1 (30.0) | -11.2 (-5.07) | 0.89 | 0.98 | 0.85 |
| PBS TJ150 (337 lbf (1.5 kN)) | 337 (1500) | 37.7 (17.1) | 64.8 (29.4) | -9.94 (-4.51) | 1.13 | 1.23 | 1.08 |

<figure><img src="../../figures/revD_engines.png" style="width:100%"/><figcaption>Figure D4. Engine options: thrust-to-drag at M1.1 against mass margin to the 55 lb cap.</figcaption></figure>


- **Larger engines are out.** The PBS TJ100 (247 to 281 lbf (1.1 to 1.25 kN), 38.8 lb (17.6 kg)) [R5] and TJ150 (337 lbf (1.5 kN), 37.7 lb (17.1 kg)) [R40] weigh 11.0 to 13.2 lb (5 to 6 kg) more than the P1000 [R4] and put the aircraft 10.4 to 11.7 lb (4.7 to 5.3 kg) over the cap even with the larger body drag not fully counted; the TJ200 (513 lbf (2.28 kN), 61.7 lb (28 kg)) [R41] is out of the question. Mass flow and SFC of the PBS engines are assumed.
- **Reheat helps thrust but not mass.** A reheat module (1450 K, 0.85 combustion efficiency, 5 percent cold-flow pressure loss, variable-area nozzle) adds 23 percent to installed thrust at M1.1 (about 264 lbf (1174 N) against 215 lbf (955 N)) and lifts T/D at M1.1 to 1.28 at 9,843 ft (3 km), enough for M1.2 with a 15 percent margin. The assumed 5.29 lb (2.4 kg) and 1.48 ft (0.45 m) module puts the aircraft 4.41 lb (2.0 kg) over the cap. Published small-engine reheat work is discouraging: the Wren MW54 afterburner showed no marked temperature rise because of poor flame quality [R42], and an AFRL-sponsored JetCat P100 study rejected reheat for flame-holding, thermal fatigue, low compressor pressure ratio and weight [R43]. Reheat is therefore recorded as a technology-development option, not a baseline.
- **Smaller engine with reheat fails.** A P550 with a reheat module (about 16.8 lb (7.6 kg), 10.8 lb (4.9 kg) lighter than the baseline propulsion) reaches only T/D 0.86 at M1.02 and 9,843 ft (3 km) and 0.93 at 16,404 ft (5 km), even after crediting its smaller body (frontal area 0.56 times, body pressure drag scaled), and its mission cannot be closed in the model.
- **No hot-rodding headroom.** The cycle calibrated to the static thrust has a static exhaust temperature of 842 C, already above the 750 C maximum on the P1000 data sheet [R4]. Either the cycle model under-predicts the turbine temperature drop or the engine is not operated at the model's turbine inlet temperature; this must be settled on the thrust rig (`docs/thrust_rig_test_plan.md`) because it also bounds the thrust at M1.1.

Sensitivity of T/D (baseline engine, 9,843 ft (3 km), mid-mission mass):

| Case | M1.02 | M1.1 | M1.2 |
|---|---|---|---|
| T4 -50 K | 1.05 | 0.98 | 0.94 |
| T4 +50 K (EGT over limit) | 1.19 | 1.11 | 1.07 |
| installation 0.90 | 1.08 | 1.01 | 0.97 |
| installation 0.97 | 1.16 | 1.08 | 1.04 |

A 50 K turbine-inlet-temperature loss, or an installation efficiency of 0.90, removes the M1.1 margin at 9,843 ft (3 km). This is why the recommended test altitude stays 13,123 to 16,404 ft (4 to 5 km) even though 9,843 ft (3 km) now closes on paper.

### D8. Open items and caveats

1. The 3-D check (D4b) used the standard 0.492 in (12.5 mm) mesh and the untrimmed 1.17 ft² (0.109 m2) fin; a refined-mesh run (about 5 h on 4 cores) and a run with the trimmed 0.969 ft² (0.090 m2) fin are still to do. The 3-D body drop (61.4 lbf (273 N)) is larger than the axisymmetric one (40.9 lbf (182 N)) and is not credited.
2. Engine tail-cone envelope and engine radial clearance (0.315 in (8 mm) shell over the casing, 0.157 in (4 mm) shell plus 0.157 in (4 mm) gap assumed) need the vendor drawing and a heat-shield design; if the clearance cannot be 0.315 in (8 mm) the drag rises about 2.25 to 4.50 lbf (10 to 20 N) per mm (3 to 6 percent of the body drag).
3. The tailpipe thrust loss (0.5 percent) and mass (0.441 lb (0.2 kg)) are assumptions; the thermal design of a 0.984 ft (0.3 m) hot-gas duct inside a composite shell is unresolved.
4. The CFD is Euler: skin friction is added from correlations, the shell closure is inviscid, and base and jet interference are only partly resolved (base force +4.50 lbf (20 N) at M1.1 in the CFD against the empirical base drag in the model). Body drag from the f = 0.35 (3,200 cells) and f = 0.5 (6,700 cells) meshes agrees within 2 percent (Rev C body 417 and 95.5 lbf (425 N); Rev D body 52.8 lbf (235 N) on both).
5. M1.02 body drag is taken from a steady run that is close to the sonic transition; treat it to +/- 20 percent.
6. Next levers: skin friction (94.0 lbf (418 N), the largest term), the wing/tail/fin set (49.2 lbf (219 N)), thrust-rig data for the real thrust at M1.1, and the refined full-aircraft CFD.


## Revision C: fin CFD study and fin redesign (2026-12-13)

Revision C supersedes the fin, wing/tail drag and performance numbers of Revision B (B2, B4, B5) where they differ. In short: **sweeping the fin, the Rev B5 recommendation, does not reduce drag once the directional-stability floor is respected. A thinner, slightly taller, unswept fin does.** Performance improves about 4 percent in thrust-to-drag, which is not enough to change the conclusion that the prize threshold needs about 16,404 to 19,685 ft (5 to 6 km) altitude.

### C1. Where the 3-D drag actually sits

Splitting the Rev B 3-D Euler result (164 lbf (731 N), 0.492 in (12.5 mm) cells, M1.1, 9,843 ft (3 km)) by component: fin 32.6 lbf (145 N), horizontal surfaces 16.6 lbf (74 N), and the body 115 lbf (513 N), which is 14.2 lbf (63 N) above the axisymmetric body alone (101 lbf (450 N)). The 71.9 lbf (320 N) fin figure in B5 was a hand estimate and was too high; the area-rule solver (1.26 lbf (5.6 N) for the fin) is far too low. The fin sits at a normal Mach number near 1 (M cos(mid-chord sweep) = 1.07 at M1.1), a regime where linear theory fails.

### C2. Mesh refinement (is the fin drag numerical dissipation?)

A truncated fin-on-cylinder domain (upstream influence is nil in supersonic flow) makes grid studies affordable. Rev B fin, M1.1, 9,843 ft (3 km), second-order vanLeer: **28.7 lbf (127.5 N) with 0.492 in (12.5 mm) cells, 27.0 lbf (120.3 N) with 0.246 in (6.25 mm) cells (-6 %)**. The drag is therefore physical, and the coarse mesh over-predicts it by about 6 percent (a 0.118 in (3 mm) level was not run). The refined-mesh full-aircraft run had not finished when this report was generated; the fin-on-cylinder refinement (above) is the evidence available. The same coarse-mesh run of the regenerated Rev B body (control) gives fin 32.1 lbf (143 N) and horizontal surfaces 16.9 lbf (75 N), reproducing the earlier 32.6 lbf (145 N) and 16.6 lbf (74 N). The control body drag (158 lbf (702 N) against 115 lbf (513 N) earlier) differs because the regenerated closed body is tessellated differently at the aft end; the body result is highly sensitive to the aft profile, so body numbers are used only from the earlier run and the new work uses differences between runs of the same pipeline.

### C3. Fin planform scan (CFD, M1.1, 9,843 ft (3 km), 0.492 in (12.5 mm) cells)

| Fin | Area [ft² (m2)] | t/c [%] | Mid-chord sweep [deg] | Fin pressure drag [lbf (N)] | Drag per area [N/m2] |
|---|---|---|---|---|---|
| Rev B fin (adopted in Rev B) | 1.33 (0.124) | 5.5 | 13.9 | 28.8 (128) | 1028 |
| Rev B fin, 0.236 in (6 mm) cells (L4) | 1.33 (0.124) | 5.5 | 13.9 | 27.0 (120) | 970 |
| Rev B planform, t/c 4.5 % | 1.33 (0.124) | 4.5 | 13.9 | 19.8 (88) | 713 |
| Swept 26 deg, sized for Cn_beta | 1.71 (0.159) | 5.5 | 26 | 33.9 (151) | 952 |
| Swept 26 deg, t/c 4.5 % | 1.71 (0.159) | 4.5 | 26 | 23.4 (104) | 656 |
| Swept 30 deg | 2.11 (0.196) | 5.5 | 30 | 39.6 (176) | 900 |
| Swept 38 deg (Cn_beta floor not met at the area cap) | 4.31 (0.400) | 5.5 | 38 | 74.2 (330) | 825 |
| **Rev C fin** | 1.17 (0.109) | 4.5 | 12.6 | 18.7 (83) | 765 |

Each swept fin is sized so that Cn_beta stays at 0.10 per rad at M0.3 (the floor; sweep cuts lift slope and shortens the lever arm, so the area grows from 0.124 to 0.159, 0.196 and above 4.31 ft² (0.40 m2)). Sweeping reduces drag per unit area only 10 to 20 percent up to 38 degrees, far less than the area growth; the swept fins are heavier (2.05 to 5.07 lb (0.93 to 2.3 kg) against 1.61 lb (0.73 kg)) and all drag more. Thickness is the effective lever: drag scales as area times (t/c) squared, which reproduces the CFD within 4 percent (19.8 lbf (88 N) predicted from 28.7 lbf (127.5 N) against 19.9 lbf (88.4 N) computed for 4.5 percent).

### C4. Adopted fin (Rev C)

Trade over t/c and aspect ratio at Cn_beta >= 0.10, flutter-screen ratio >= 1.30 (TN 4197 with 0.8 knock-down, skin thickness solved), first bending from the CalculiX shell model:

| t/c [%] | Aspect ratio | Area [ft² (m2)] | Skin [in (mm)] | Mass [lb (kg)] | First bending [Hz] | Fin wave drag, scaled [lbf (N)] |
|---|---|---|---|---|---|---|
| 4.5 | 2.2 | 1.27 (0.118) | 0.0425 (1.08) | 1.68 (0.760) | 91 | 18.4 (82) |
| 4.5 | 2.6 | 1.10 (0.102) | 0.0547 (1.39) | 1.64 (0.746) | 75 | 15.7 (70) |
| 4.5 | 3.0 | 0.980 (0.091) | 0.0681 (1.73) | 1.67 (0.757) | 61 | 14.2 (63) |
| 5.0 | 2.2 | 1.27 (0.118) | 0.0346 (0.88) | 1.51 (0.685) | 103 | 22.5 (100) |
| 5.0 | 2.6 | 1.09 (0.101) | 0.0445 (1.13) | 1.46 (0.664) | 86 | 19.3 (86) |
| 5.0 | 3.0 | 0.980 (0.091) | 0.0551 (1.40) | 1.47 (0.665) | 71 | 17.3 (77) |
| 5.5 | 2.2 | 1.27 (0.118) | 0.0283 (0.72) | 1.39 (0.630) | 113 | 27.2 (121) |
| 5.5 | 2.6 | 1.09 (0.101) | 0.0366 (0.93) | 1.33 (0.603) | 96 | 23.4 (104) |
| 5.5 | 3.0 | 0.969 (0.090) | 0.0457 (1.16) | 1.32 (0.598) | 81 | 20.9 (93) |

Adopted: **t/c 4.5 %, AR 2.4, taper 0.3, area 1.17 ft² (0.109 m2), 0.0488 in (1.24 mm) skins with the 0.0236 in (0.6 mm) spar caps, mass 1.65 lb (0.749 kg), first bending 82 Hz, tip deflection 1.81 in (46 mm) at the ultimate side load, flutter ratio 1.30 at sea level and 1.45 at 9,843 ft (3 km).** It keeps the fin mass within 0.0441 lb (0.02 kg) of Rev B and satisfies the earlier 82 Hz target, without the thick-skin penalty of the 4 percent options. Cost: Cn_beta at M0.3 falls from 0.164 to 0.097 per rad (still above the 0.07 criterion; supersonic 0.86 at M1.1). Total mass 54.5 lb (24.71 kg) against the 54.9 lb (24.9 kg) cap (margin 0.419 lb (0.19 kg)). The flutter result is a screen only; ground vibration test and unsteady analysis remain required.

### C5. Full-aircraft CFD with the Rev C fin (0.492 in (12.5 mm) cells, M1.1, 9,843 ft (3 km))

| Component force [lbf (N)] | Rev B fin (control) | Rev C fin |
|---|---|---|
| Fin | 143 | 88 |
| Wing and horizontal tail | 75 | 74 |
| Body (regenerated, see C2) | 702 | 699 |

The fin change saves 12.4 lbf (55 N) (38 %). Fin-on-cylinder runs at M1.02, 1.1, 1.2 give 78, 83 and 19.6 lbf (87 N), so fin drag is nearly flat in Mach (not 1/beta). `aero.py` now takes: fin from this table, and wing/tail plus a 14.2 lbf (63 N) body-junction interference term from the 3-D run scaled with 1/beta.

### C6. Consequence for performance

Thrust-to-drag at mid-mission mass, mass 54.5 lb (24.71 kg), ISA:

| Altitude [ft (km)] | T/D M1.02 | T/D M1.1 | T/D M1.2 | Max level Mach |
|---|---|---|---|---|
| 9,843 (3) | 0.918 | 0.857 | 0.820 | 0.99 |
| 13,123 (4) | 0.960 | 0.896 | 0.858 | 0.99 |
| 16,404 (5) | 1.004 | 0.937 | 0.897 | 1.02 |
| 19,685 (6) | 1.050 | 0.980 | 0.938 | 1.07 |

Against Rev B5 (9,843 ft (3 km): 0.88, 0.82, 0.80) the gain is 4 to 5 percent. **M1.02 needs about 16,404 ft (5 km), M1.1 about 21,325 ft (6.5 km), and neither has margin.** Remaining drag is dominated by the aft body (about 135 lbf (600 N) of 193 lbf (860 N) pressure drag in the 3-D run), not the fin. Levers still open, in order: aft-body shape and engine tail-cone envelope (vendor drawing), engine thrust (thrust rig, larger engine or reheat), additive drag. Monte-Carlo with the Rev C model (N=30, target M1.1):

| Altitude [ft (km)] | P(M>=1.02 for 5 s, altitude held) | Max Mach p10 / p50 / p90 |
|---|---|---|
| 13,123 (4) | 40 % | 0.99 / 1.00 / 1.11 |
| 16,404 (5) | 53 % | 1.00 / 1.03 / 1.11 |
| 19,685 (6) | 60 % | 1.00 / 1.09 / 1.11 |

All numbers in this section are US customary with SI in parentheses where converted by the report generator; model inputs remain SI.


<div class="pb"></div>

## 1. Introduction and scope

The Boom Supersonic prize offers $800,000 to the first verified amateur team to fly an air-breathing RC aircraft of 55.1 lb (25 kg) or less to Mach 1 twice in one day [R1]. No supersonic RC jet has flown; the verified speed record is 749 km/h (about M0.61) [R6] and recent builds (Reaper, Kingchaser) are subsonic [R7, R8, R9]. This report covers the initial design: requirements, mission, configuration, sizing, first-pass analyses and the plan to verify them. It is the first deliverable of a phased programme (Sec. 15).

**What this report is not.** It is not a validated design. The drag, thrust and derivative models are engineering estimates with stated uncertainty; no wind-tunnel or flight data exist for this configuration. The tools disagree where they should, and those disagreements are reported rather than hidden (Sec. 12).

## 2. Requirements and assumptions

| ID | Requirement | Source | Design response |
|---|---|---|---|
| B1 | MTOW <= 55.1 lb (25 kg) including fuel and gear; only fuel may be shed | [R1] | Mass budget uses 54.9 lb (24.9 kg) cap (the 55 lb threshold is 55.0 lb (24.95 kg)) |
| B2 | Air-breathing only, liquid fuel; no rockets, stored gas, solid propellant | [R1] | Kerosene turbojet |
| B3 | True M>=1.0 for >=5 s, level/climbing; indicated >=1.02 nominal | [R1] (1.02 unverified) | Design to M1.2, check M1.02 for 5 s |
| B4 | After M0.8, altitude never >32.8 ft (10 m) below the running maximum; no dive | [R1] | Altitude-hold autopilot (Sec. 10) |
| B5 | Reciprocal supersonic headings, 180 +/- 10 deg | [R1] | About 7.46 mi (12 km) straight track each way (Sec. 8) |
| B6 | Two flights, one day; no replacement of wing, fuselage, empennage, engine, flight computer | [R1] | Refuel-only turnaround |
| B7 | Remote pilot with continuous command and abort; autopilot allowed | [R1] | Pilot in loop; SAS and altitude hold as augmentation |
| B8 | Nothing jettisoned or separated | [R1] | Rail launch cradle stays on the ground (needs written confirmation) |
| D1 | Target Mach 1.2 (chief engineer) | Benny | Stretch target; committed target M1.1 (Sec. 8) |
| D2 | Budget a variable with tiers | Benny | Engine/avionics tiers in workbook Engines sheet |
| D3 | All build methods available (3D print, composites, CNC) | Benny | CFRP sandwich skins, printed Ti nozzle, printed fittings |


**Assumptions recorded instead of blocking:** test altitude 9,843 ft (3,000 m) AGL on a restricted range (needs airspace authority); rail/cradle launch with belly-skid landing; kerosene fuel; dash held 10 s; reserve 10 percent of mission fuel; ISA day. Items the chief engineer must confirm are listed in Sec. 14.

## 3. Approach and model chain

All models read one file, `params/ssrc1.json`; changing a parameter regenerates mass, aerodynamics, stability, performance, simulation, CAD, CFD/FEA/DUST inputs, the Excel workbook, figures and this report. The chain is: engine cycle -> geometry -> area-rule wave drag -> drag/lift buildup -> mass/CG -> stability and control -> performance and mission -> 3-DOF dash simulation -> Monte-Carlo error model. External cross-checks: AeroSandbox AeroBuildup, DUST vortex lattice, OpenFOAM Euler, CalculiX [R32, R33, R34, R35].

| Module | Method | Stated uncertainty |
|---|---|---|
| engine.py | Single-spool turbojet cycle calibrated to data-sheet static point; Mach and altitude variation from ram conditions | +/-15 % at M>1 |
| areaRule.py | Mach-cut equivalent area (fuselage minus inlet capture area, plus wing/tail slices), Ward/Lighthill Fourier wave drag; checked against Sears-Haack to 0.001 % | +/-15-25 % transonic |
| aero.py | Friction (Raymer compressible flat plate, form factors, roughness cutoff), wave, base, induced; lift slopes | as above |
| mass.py | Component masses, CG, inertias from areal densities | +/-10 % |
| stability.py | Component-buildup derivatives vs Mach, trim, hinge moment, linear modes | low-medium confidence |
| performance.py, sim.py, montecarlo.py | Max level Mach, mission fuel, nonlinear dash with altitude hold, uncertainty propagation | inherits |


## 4. Configuration

<figure><img src="../../figures/three_view.png" style="width:100%"/><figcaption>Figure 1. SSRC-1 side and top views (to scale) from the parametric geometry. Engine envelope in orange, CG marked.</figcaption></figure>


The configuration was chosen by the physics of the problem. Friction drag is the largest single term at M1.2 and scales with wetted area, so the fuselage is as short and thin as packaging allows; wave drag scales with the square of the *net* cross-section area over the square of length, so the net area is minimised by subtracting the inlet capture streamtube (the air the engine swallows does not push on the body) and by smoothing the area distribution. Resulting choices:

- **Single JetCat P1000-class turbojet, buried aft, nose pitot inlet.** At M1.2 a normal-shock inlet recovers about 0.99 of total pressure [R2] (MIL-E-5008B fit, flagged unverified in the research notes), so no variable geometry is needed. Inlet capture radius is 1.93 in (49 mm); the long duct (diffusing to the 9.21 in (234 mm) engine face) doubles as the structural spine and carries annular fuel tanks.
- **Fuselage length 9.19 ft (2.8 m),** radius profile from an area-rule/packaging optimisation with boattail limited to 9 degrees; ends at the nozzle exit.
- **Clipped-delta wing** 1.83 ft² (0.17 m²), aspect ratio 1.6, leading-edge sweep 59 deg, 4 percent biconvex section. The leading edge stays subsonic at M1.2 (the Mach angle complement is 34 degrees), which keeps wing wave drag low. The wing is sized by thrust, not lift: with a thrust-to-weight of about 4 the aircraft is accelerated by a rail-launch cradle and then by its own thrust.
- **All-moving tail** 1.21 ft² (0.112 m²) (differential for roll) and **single fin** 0.969 ft² (0.090 m²) (aspect ratio 2.4); both sized from the stability criteria of Sec. 9, then given 4 to 4.5 percent thickness after the first FEA flagged a flexible fin (Sec. 11).
- **Launch and recovery:** a ground rail or truck cradle (the Reaper team launched from a rail or truck [R7]) and a belly skid with brake chute. This saves about 2.76 lb (1.25 kg) of landing gear against Option A (retractable gear) but depends on Boom accepting a stay-on-ground cradle (rule B8).

<figure><img src="../../figures/area_distribution.png" style="width:80%"/><figcaption>Figure 2. Fuselage cross-section area, net area used by the wave-drag solver, and total equivalent area including wing and tail (Mach-cut mean at M1.2).</figcaption></figure>


**Configuration alternatives considered.** Tailless delta (no arm for control through the large aft shift of the aerodynamic centre); two or three smaller turbojets (same thrust but more frontal area and wetted area, and the 55.1 lb (25 kg) cap leaves no mass margin); canard (heavier, adds a second lifting surface in the intake flow). A twin-engine side-by-side layout was rejected because frontal area and mass both rise. These trades are scored in the workbook and should be revisited with CFD in Phase 2b.

## 5. Propulsion

Commercial micro-turbojets publish static sea-level data only; no thrust-versus-Mach data exist for any of them [R2, R3, R4, R5]. The cycle model (engine.py) fixes the mechanical speed limit, holds turbine inlet temperature, applies a normal-shock recovery and a 6 percent installation loss, and is calibrated to each data sheet (thrust, mass flow, SFC). It predicts installed thrust rising mildly with Mach because ram pressure raises mass flow, and falling with altitude roughly with density.

| Engine | Static N | Mass kg (with accessories) | Dia mm | Installed N at M1.2, 9,843 ft (3 km) | N per kg |
|---|---|---|---|---|---|
| JetCat P300-PRO | 300 | 3.57 | 130 | 283 | 79 |
| JetCat P400-PRO-LN | 425 | 4.81 | 150 | 408 | 85 |
| JetCat P550-PRO-GH | 550 | 5.80 | 175 | 506 | 87 |
| JetCat P1000-PRO | 1100 | 12.55 | 234 | 1009 | 80 |
| PBS TJ100 | 1200 | 17.60 | 272 | 1061 | 60 |
| JetCat P1000-PRO + reheat module | 1100 | 14.95 | 234 | 1259 | 84 |
| JetCat P550-PRO + reheat module | 550 | 7.60 | 175 | 641 | 84 |
| PBS TJ150 | 1500 | 17.10 | 272 | 1351 | 79 |


Single engines below about 225 lbf (1,000 N) cannot overcome the predicted drag at M1.0 and this mass. The JetCat P1000 is therefore the baseline; the PBS TJ100 (38.8 lb (17.6 kg)) exceeds any workable mass budget. Reheat is the most promising route to margin (only a 1993 test on a Sundstrand TJ-90 is documented: 1.57x thrust augmentation, liner failure) [R1]; it is recorded as a research option, not baseline. **Uncertainty:** engine thrust at M>1 and altitude is model-only; the first thing to measure is installed thrust under ram-air loading.

## 6. Aerodynamics

**Method.** Friction uses the Raymer compressible flat-plate coefficient with form factors and a roughness cutoff for a smooth moulded composite surface (k = 0.52 micrometre) [R13, R14, R15]; wave drag uses the Mach-cut area rule above M1.12 and a transonic hump (peak 1.25 times the M1.2 value near M1.1, Korn onset) below it [R11, R12]; base drag uses a base-pressure coefficient of -0.16 on the exposed base area; induced drag uses 1/CL-alpha supersonic with a 20 percent trim/interference allowance. Whitcomb and Holdaway wind-tunnel comparisons suggest budgeting 10 to 20 drag counts of error near M1.0 for such predictions [R16], so the uncertainty carried is +/-15 percent supersonic and +/-25 percent for M0.95 to 1.12.

<figure><img src="../../figures/drag_buildup.png" style="width:75%"/><figcaption>Figure 3. Drag coefficient buildup vs Mach (reference area = wing area).</figcaption></figure>

<figure><img src="../../figures/thrust_drag.png" style="width:100%"/><figcaption>Figure 4. Installed thrust vs drag and T/D at four altitudes. Altitude raises T/D because the cold air improves the engine at a given Mach number, while skin friction falls with Reynolds number.</figcaption></figure>


| Mach | Thrust N (9,843 ft (3000 m)) | Drag N | T/D |
|---|---|---|---|
| 0.9 | 855 | 310 | 2.76 |
| 1.0 | 904 | 787 | 1.15 |
| 1.1 | 955 | 914 | 1.04 |
| 1.2 | 1009 | 1003 | 1.01 |


**Verification and disagreement.** An independent AeroSandbox AeroBuildup run on the same geometry matches this model within 10 percent at M0.3 (CD0 0.049 vs 0.053; CL-alpha 3.74 vs 3.75 per rad) but predicts roughly twice our supersonic zero-lift drag (M1.2: 0.124 vs 0.084) and about half our lift-curve slope. We believe the main reason is that AeroBuildup counts the full fuselage cross-section whereas the area rule here subtracts the inlet capture area; if AeroBuildup were right, M1.2 would be out of reach at 55.1 lb (25 kg). This is the single most important aerodynamic open question and is the first item for the inlet-included CFD in Phase 3. The OpenVSP supersonic panel code is documented as not valid in the transonic region [R16], so it is not used for drag.


## 7. Mass and balance

<figure><img src="../../figures/mass_budget.png" style="width:80%"/><figcaption>Figure 5. Mass budget by component.</figcaption></figure>


| Component | kg | x m |
|---|---|---|
| Engine (dry+ECU) | 12.55 | 2.23 |
| Engine accessories (pump,valves,battery) | 0.30 | 1.98 |
| Fuselage shell + frames | 1.05 | 1.40 |
| Inlet duct | 0.26 | 0.90 |
| Firewall, tailpipe, nozzle (Ti) | 0.85 | 2.60 |
| Wing (CFRP sandwich, 2 panels + carry-through) | 0.85 | 2.10 |
| Horizontal tail (all-moving) | 0.67 | 2.58 |
| Vertical tail | 0.59 | 2.63 |
| Gear (A) / belly skid (B) | 0.35 | 1.74 |
| Control servos (tail x2, rudder, flaps, gear) | 0.40 | 2.35 |
| Avionics (FC, GNSS, air data x2, RC/telem, FTS, battery) | 1.10 | 0.48 |
| Fuel system (lines, filters, vent) | 0.20 | 1.40 |
| Recovery chute (brake) + hardware | 0.40 | 2.63 |
| Fasteners, paint, wiring | 0.35 | 1.54 |
| Fuel | 3.70 | 1.40 |
| Contingency | 0.60 | 1.54 |
| **Total** | **24.22** | CG 6.43 ft (1.96 m) (70 % L) |
| Cap | 24.9 | margin +1.50 lb (0.68 kg) |


The engine is 27.6 lb (12.5 kg) of a 54.9 lb (24.9 kg) budget, so the entire airframe, fuel, systems and recovery gear must fit in about 27.1 lb (12.3 kg). The baseline is already lean (areal densities 0.133 lb/ft² (0.65 kg/m²) shell, 0.113 lb/ft² (0.55 kg/m²) duct; skid instead of gear). The first roll-up was 56.3 lb (25.55 kg), 1.43 lb (0.65 kg) over the cap. Six reductions worth 2.65 lb (1.2 kg) in total (integrated duct/tank shell, lighter nozzle liner, single tank, wing skin to stiffness minimum, fewer servos, engine-mounted pump/ECU) are now applied (Sec. B1); the margin is 1.50 lb (0.68 kg). FEA shows the wing is overbuilt for strength by more than ten times (Sec. 11), so wing-skin gauge is the largest lever. Mass is a first-order risk and is tracked on the workbook Mass sheet.

## 8. Performance and mission

| Altitude m | Max level Mach (T>D) | With 15 % margin |
|---|---|---|
| 0 | 1.00 | 0.99 |
| 1,000 | 1.04 | 0.99 |
| 2,000 | 1.09 | 0.99 |
| 3,000 | 1.21 | 0.99 |
| 4,000 | 1.32 | 1.03 |
| 5,000 | 1.39 | 1.09 |


Altitude is the cheapest margin: pressure scales thrust and dynamic pressure together, but colder air improves the compressor's corrected operating point and lowers Reynolds-number friction. This is a model prediction and depends on engine behaviour at altitude that has not been measured; it also requires airspace above 400 ft AGL, so a restricted range is mandatory (Sec. 13). Starting and relight limits of the engine at 9,843 ft (3,000 m) must be confirmed.

| Segment | Time s | Distance km | Fuel kg |
|---|---|---|---|
| Start and ground idle on rail (30 s) + start fuel | 30 | 0.0 | 0.34 |
| Rail launch and transition (6 s, full) | 6 | 0.4 | 0.25 |
| Climb to test altitude (energy method) | 12 | 2.1 | 0.50 |
| Level acceleration M0.8 to target | 14 | 4.6 | 0.63 |
| Supersonic dash (hold) | 10 | 3.6 | 0.46 |
| Deceleration to M0.8 at idle | 25 | 6.0 | 0.18 |
| Return leg at M0.6 (T = D) | 51 | 10.0 | 0.36 |
| Descent, pattern, landing (90 s at idle) | 90 | 6.0 | 0.66 |
| **Fuel burned** |  |  | **3.37** |
| **Required with {int(P['mission']['reserve_frac']*100)} % reserve** |  |  | **3.70** |
| Carried |  |  | 3.70 |


The accelerate-and-dash segments need about 4.97 mi (8 km) of straight track in one direction (plus turn-around and return); the reciprocal-heading rule therefore needs a range of at least 39,370 ft (12 km) in length. The supersonic dash itself is 10 s (about 13,123 ft (4 km)), twice the 5 s the rules require.

## 9. Stability and control

**Method.** Component buildup: wing-body lift slope with slender-body carry-over, tail slope with downwash and dynamic-pressure ratio, fuselage Munk moment, aerodynamic-centre shift (0.25 to 0.50 of the mean chord between M0.85 and M1.2 [R17, R19]), vertical-tail effectiveness with a destabilising fuselage term, strip-theory damping, and a 6-DOF linearisation giving short-period, Dutch-roll, roll and spiral modes. Wing position and tail/fin areas were sized from the criteria: static margin at M0.3 >= 5 percent, Cn_beta >= 0.07 per rad at all Mach numbers, tail trim deflection <= 6 degrees; the original arrangement was strongly unstable (static margin -96 percent, Cn_beta -1.2) until the wing was moved aft and the empennage enlarged, which is a direct consequence of the long, thin fuselage with the heavy engine at the tail.

<figure><img src="../../figures/stability.png" style="width:100%"/><figcaption>Figure 6. Static margin, directional stability and 1 g trim vs Mach.</figcaption></figure>


| Mach | SM % MAC | Cn_beta | alpha deg | delta deg | SP wn/zeta | DR wn/zeta | Tail hinge N m/half |
|---|---|---|---|---|---|---|---|
| 0.2 | 14.4 | 0.29 | 8.22 | -1.90 | 3.2 / 0.17 | 2.8 / 0.12 | -1.9 |
| 0.5 | 15.5 | 0.36 | 1.88 | -0.47 | 8.4 / 0.17 | 7.6 / -0.01 | -1.9 |
| 0.8 | 17.6 | 0.53 | 0.72 | -0.20 | 14.6 / 0.16 | 14.8 / -0.03 | -2.1 |
| 0.95 | 34.6 | 0.67 | 0.47 | -0.31 | 26.5 / 0.13 | 19.9 / -0.03 | -1.6 |
| 1.05 | 42.8 | 0.95 | 0.35 | -0.35 | 35.3 / 0.12 | 26.1 / -0.03 | -0.7 |
| 1.2 | 53.7 | 1.10 | 0.26 | -0.37 | 47.4 / 0.11 | 32.1 / -0.03 | 1.2 |
| 1.3 | 53.1 | 0.76 | 0.23 | -0.31 | 49.9 / 0.11 | 28.9 / -0.03 | 1.2 |


**Findings.** (1) Static margin grows from about 5 percent subsonic to about 60 percent supersonic as the aerodynamic centre moves aft; trim needs under 1 degree of tail so control authority is ample, but the large margin means pitch response is stiff and the tail loads the structure at high dynamic pressure. (2) Short-period damping falls to about 0.1 and Dutch-roll damping to about 0.01 to 0.05 at transonic and supersonic speed (the level-1 floor for Dutch roll in MIL-F-8785C is 0.19 [R20]), so **pitch and yaw rate feedback is mandatory** with a dual-redundant IMU and a hardware failsafe; SAS failure should be treated as loss of aircraft. (3) The tail pivot torque is small at trim but the centre of pressure moves from 0.25 to 0.45 of the chord; a pivot at 0.40 chord balances the supersonic load and must be sized for the subsonic arm with a 1.5 to 2 times margin on the servo.

**Verification.** DUST (incompressible vortex lattice, M0.3) gives a wing-alone CL-alpha of 2.17 per rad against 1.90 from this model, a tail CL-alpha (on wing area) of 0.66 against 0.84, and a wing-plus-tail pitching-moment slope about the CG of -2.37 against -2.89 excluding the fuselage term. The model is within 13 to 26 percent of DUST at low speed and slightly over-estimates tail effectiveness. Supersonic derivatives are unverified: AeroSandbox predicts a much smaller lift slope and a destabilising pitching moment at supersonic speed, so the S&C model carries LOW-MEDIUM confidence and a panel/CFD derivative study at M0.9 to 1.3 is required before the control-surface sizing is frozen. Directional stability is the sharpest sensitivity: the fuselage Munk term (-1.0 to -1.9 per rad) is of the same size as the fin contribution.

## 10. Dash simulation and error model

A nonlinear longitudinal (3-DOF) simulation flies the Boom manoeuvre from M0.8 at 9,843 ft (3000 m) with engine spool lag (0.6 s), an elevator rate limit (150 deg/s), a gain-scheduled pitch damper, an altitude-hold loop (flight-path command) and an integral throttle governor holding Mach 1.1.

<figure><img src="../../figures/dash_timehistory.png" style="width:100%"/><figcaption>Figure 7. Dash time history: Mach, altitude deviation, thrust and drag, and angle of attack / tail deflection.</figcaption></figure>

<figure><img src="../../figures/dash.gif" style="width:70%"/><figcaption>Figure 8. Animation of the dash (ground track vs altitude deviation); the HTML review includes the animated version.</figcaption></figure>


In the nominal case the aircraft reaches the target Mach number with a maximum altitude deviation of about 0.984 ft (0.3 m) (limit 32.8 ft (10 m)), so the altitude-hold requirement (rule B4) is met in simulation with a very large margin.

**Error model.** The parametric uncertainty model draws a drag factor (lognormal, sigma 12 percent), installed thrust (normal, sigma 6 percent), ISA temperature offset (mean +5 K, sigma 10 K), mass (sigma 2 percent) and a pitching-moment-slope error (sigma 0.12 per rad), runs the full simulation for each draw and scores it against the Boom criteria. Results (N=40 per altitude at 1 and 6,562 ft (2 km), N=24 at 3 and 13,123 ft (4 km), so the 3 and 13,123 ft (4 km) probabilities are coarser):


| Altitude m | P(M>=1.02 for 5 s, alt. ok) | P(M>=1.18 for 5 s) | Max Mach p10 / p50 / p90 |
|---|---|---|---|
| 3000 | 73 % | 30 % | 1.00 / 1.10 / 1.11 |
| 4000 | 90 % | 30 % | 1.03 / 1.10 / 1.12 |
| 5000 | 93 % | 37 % | 1.09 / 1.11 / 1.12 |


Probability of meeting the prize criterion is high at the design altitude but the probability of holding M1.2 is much lower; this is the quantitative form of the statement that M1.2 is a stretch target. Raising test altitude or adding thrust moves the distribution more than any airframe refinement within the present uncertainty.

## 11. Structures and aeroelasticity (CalculiX)

Lifting surfaces were modelled as homogeneous-solid equivalents of CFRP sandwich (skin 0.0354 in (0.9 mm), E = 70 GPa, a T700-class laminate [R23]; normalised, not allowable, values) at limit load 0.212 oz (6 g) with an ultimate factor 1.5, clamped at the root; the engine-mount frame carries 1.5 times 1.2 times static thrust plus 0.212 oz (6 g) of engine inertia.

| Model | Criticality | Load N | Tip deflection mm | Equivalent peak von Mises MPa | Modes 1/2 Hz |
|---|---|---|---|---|---|
| wing_panel | CRITICAL | 762 | 1.4 | 5.26 | 327 / 828 |
| htail_panel | CRITICAL | 2199 | 3.8 | 31.12 | 337 / 887 |
| vtail_fin | CRITICAL | 3896 | 38.4 | 59.65 | 101 / 345 |
| engine_mount_frame | CRITICAL | - | -0.4 | 29.14 | - |


**Reading the results.** The wing is overbuilt for strength (skin stress is a few percent of allowable) and its first mode is above 300 Hz; the all-moving tail is similar. The **fin was the weak element**: at 3.5 percent thickness its first bending mode was 64 Hz, at 4.5 percent 82 Hz and 2.24 in (57 mm) tip deflection; the revised fin (5.5 percent, spar caps, Sec. B2) is 100 to 111 Hz. At a dynamic pressure of 2,089 to 2,506 psf (100 to 120 kPa) that frequency is low for flutter safety, so the fin needs spar caps, a thicker section or a second smaller fin, a ground vibration test and an unsteady-aerodynamics flutter analysis (piston theory is invalid at M1.2 [R21]; panels need to be flutter-free to 1.5 times the maximum local dynamic pressure). Aero-heating at M1.2 gives a stagnation temperature near 98 C at ISA sea level, above the glass-transition temperature of standard epoxies and of PET-CF (75 C) [R24], so high-Tg resins are required for skins and the engine bay needs a firewall and blanket. Control-surface actuators and hinge stiffness must be verified; flutter-safe mounting was a lesson from the Kingchaser build [R8, R9].

## 12. CFD and independent verification

**DUST (PoliMi, incompressible vortex lattice, M0.3).** Built from source [R33]; wing plus tail at 0, 4 and 8 degrees at 6 chordwise by 12 spanwise elements with a rigid wake. DUST is not valid transonically, so it covers only the low-speed derivatives used in Sec. 9. The first runs diverged when the fin lay in the symmetric wing wake and when the tail was coplanar with the wake; the tail was offset 0.197 ft (0.06 m) and the fin omitted, after which the runs were stable.

**OpenFOAM, first run (superseded by Sec. B3: its 486 lbf (2,160 N) was inflated by a blunt nose, first-order scheme and the old boat-tail).** ESI v1912, rhoCentralFoam, Euler, M1.2. The case is built by `export_openfoam.py` from the CAD of the same parameters: inlet-subtracted equivalent body plus wing and tails at 9,843 ft (3000 m) ISA conditions, snappyHexMesh (about 257 thousand cells, level 2 to 3, so cell size near the surface 0.492 in (12.5 mm)), Kurganov flux, first-order start-up then vanLeer. The inviscid solution gives pressure (wave plus induced) drag only; friction, base and inlet terms come from the engineering model.


| Quantity | OpenFOAM Euler | Area-rule solver | Ratio |
|---|---|---|---|
| Pressure drag at M1.2, 9,843 ft (3,000 m) [N] | 2164 | 346 | 6.25 |

Euler (inviscid) rhoCentralFoam, 257k-cell mesh, first-order upwind, impulsive start, run to 10 ms (force change 0.05 percent between 9 and 10 ms, so settled in time). The CFD body is the closed inlet-subtracted equivalent body, whose nose is blunt (radius about 2.09 in (53 mm), about 0.0947 ft² (0.0088 m2) frontal face; a flat-face estimate alone is of the order 135 lbf (600 N) at M1.2) and whose base is closed. First-order upwind on this coarse mesh adds numerical dissipation drag. The result is therefore an upper bound and NOT a validation: it is 6 times the area-rule wave drag (77.6 lbf (345 N)), and if real it would make M1.2 unreachable with about 225 lbf (1 kN) installed thrust. Second-order (vanLeer) restarts hit floating-point exceptions on this mesh. Required next: sharp-lip open-inlet geometry, second-order scheme, mesh refinement study. Also computed: side force -3.37 lbf (-15 N), vertical force -30.1 lbf (-134 N) at alpha 0 (asymmetry of the equivalent body/tail).


**Limits.** The surface mesh (0.492 in (12.5 mm)) under-resolves the 0.394 in (10 mm) thick tail and fin and the sharp leading edges, so numerical error can bias the computed drag; the comparison is a plausibility check of the area-rule solver, not a validation. The inlet is not modelled, so the key question (Sec. 6) is untested.

## 13. Regulatory, range and operations

Findings from the research notes [R36] (not legal advice, to be re-checked against the eCFR text before any filing):

- **55 lb line.** 55.1 lb (25 kg) is 55.1 lb; under 49 USC 44809 an aircraft of 55 lb or more must meet FAA-approved community-based-organisation standards and fly from an approved fixed site [R28]. The mass cap is therefore set at 54.9 lb (24.9 kg).
- **Part 107** caps groundspeed at 87 kt [R27]; the AMA turbine program caps speeds near 200 mph [R29]; neither framework covers Mach 1.
- **14 CFR 91.817** bars civil supersonic flight in the US without a special flight authorisation (91.818) requiring an environmental review; XB-1 obtained one for the R-2515 corridors [R26, R30, R31]. Whether this applies to an unmanned RC aircraft is not stated by the FAA; it is treated as applying.
- **Remote ID** (14 CFR 89.115) [R32] and FCC 15.247 limits for 900 MHz/2.4 GHz links [R33].

**Range.** About 39,370 ft (12 km) of straight, clear track plus turn-around; line-of-sight is impossible at that distance, so the pilot flies with telemetry/video, a chase aircraft and a hard failsafe (engine kill on link loss, geofence). Candidate sites are restricted-airspace ranges such as the R-2515 high-altitude corridor [R29]; no site has been agreed with any operator.

## 14. Risks, open items and decisions needed

| ID | Risk | L x C | Mitigation |
|---|---|---|---|
| K1 | Thrust-drag margin at M1.2 thin (T/D 1.01) and drag uncertain +/-15-25 % | 4x5 | Commit to M1.1; altitude 9,843-13,123 ft (3-4 km); inlet CFD; reheat research |
| K2 | Mass margin only 1.50 lb (0.68 kg) (Rev B, model value, contingency 3 %) | 3x5 | Weigh parts early; keep reduction list in reserve |
| K3 | Engine thrust at M>1 and altitude is model-only | 3x5 | Ram-air engine test; datasheet-plus-margin |
| K4 | Fin flutter and divergence (revised fin 111 Hz first bending, screen ratio 1.44; baseline 88 Hz) | 2x5 | Revised fin adopted (Rev B); GVT and unsteady flutter analysis still required |
| K5 | Low pitch/yaw damping; SAS mandatory | 3x5 | Dual IMU, rate-limited SAS, hardware failsafe |
| K6 | Regulatory: 91.817, 55 lb threshold, range access | 4x5 | Engage range operator and FAA early |
| K7 | Boom 1.02 indicated and air-data protocol unverified | 3x4 | Obtain protocol; dual air data + GNSS |
| K8 | Rail/cradle launch may count as separation (B8) | 3x4 | Written ruling; fallback retractable gear (+2.76 lb (1.25 kg)) |
| K9 | Hot-section thermal near fin/nozzle | 3x4 | Ti shield, blanket, thermocouples |
| K10 | Same-day second flight turnaround | 3x3 | Rehearsed refuel; consumables-only spares |
| K11 | 7.46 mi (12 km) track, BVLOS visibility | 4x4 | Telemetry piloting; chase aircraft; restricted range |
| K12 | Sonic boom overpressure at observers | 2x4 | 9,843 ft (3 km) AGL; exclusion zone |


**Decisions requested from the chief engineer:**
1. Accept M1.1 as the committed performance target (about 4 percent thrust margin at 9,843 ft (3000 m)) with M1.2 as a stretch, or authorise reheat research to buy margin.
2. Authorise a written query to Boom on (a) the indicated Mach 1.02 and air-data protocol and (b) whether a ground-based rail launch cradle is permitted.
3. Choose the test altitude and range strategy (9,843 ft (3 km) AGL on a restricted range vs 400 ft recreational limits, which cannot support supersonic flight).
4. Approve the mass-reduction list and the fin redesign (thicker section vs twin fins).
5. Approve phase-2b CFD with inlet and a thrust-measurement rig before purchasing the engine.

## 15. Programme plan and recommendations

Phase 2b (configuration lock): inlet-resolved CFD and panel derivatives M0.9 to 1.3; resolve the AeroBuildup-vs-area-rule drag gap; fin/tail configuration. Phase 3 (propulsion): thrust-versus-Mach rig test, inlet design, fuel system. Phase 4 (structures): flutter, ground vibration test, mass reduction. Phase 5 (systems): SAS, air-data redundancy, flight termination, range and FAA plan. Phase 6 (per-component design): drawings, BOM, build method per part. Phase 7 (test): ground runs, subsonic envelope expansion, supersonic build-up with go/no-go criteria.

## 16. Reproducibility

Repository layout: `params/` (single source), `src/ssrc/` (models and generators), `cad/` (STEP/STL), `exports/` (OpenVSP script, XFLR5 XML, AVL), `cfd/openfoam` and `cfd/dust` (cases), `fea/` (CalculiX decks), `models/excel/` (workbook), `figures/`, `docs/` (report, research, handoff). One command, `python3 -m ssrc.build_all`, regenerates everything except the long OpenFOAM run. FreeCAD: the macro `freecad/ssrc1_build.FCMacro` reads the same parameters (not executed in the generating environment, where FreeCAD was unavailable); the CadQuery STEP files are the verified geometry. XFLR5 and AVL files were generated by AeroSandbox exporters and were not opened in those programs.

## References


- **R1** Boom Supersonic, Prize rules (public page). <https://boomsupersonic.com/prize>

- **R2** JetCat PRO engine table 2024. <https://www.jetcat.de/jetcat/2024/2025/JetCat%20PROEngines%202024.pdf>

- **R3** JetCat P550-PRO data sheet. <https://www.jetcat.de/jetcat/anleitungen/P550-PRO-Datasheet.pdf>

- **R4** JetCat P1000-PRO data sheet. <https://hepf.com/mediafiles/downloads/JetCat/DataSheet-P1000-PRO-Versions_V1.2.pdf>

- **R5** PBS TJ100 (Wikipedia summary of manufacturer data). <https://en.wikipedia.org/wiki/PBS_TJ100>

- **R6** Guinness World Records, RC jet speed record (Herbrich 2017). <https://www.guinnessworldrecords.com/news/2018/3/video-german-pilot-builds-jet-powered-model-rc-plane-that-can>

- **R7** Tom's Hardware, Reaper jet drone. <https://www.tomshardware.com/tech-industry/drones/college-student-unofficially-breaks-world-record-for-fastest-jet-powered-drone-with-491-mph-aircraft-built-in-his-dorm-reaper-aims-to-grab-the-usd800-000-boom-prize>

- **R8** DroneXL, Kingchaser. <https://dronexl.co/2026/10/03/mach-initiative-kingchaser-rc-jet-465-mph-record/>

- **R9** Hackaday, 3D-printed transonic RC jet. <https://hackaday.com/2026/10/05/ambition-thy-name-is-a-3d-printed-transonic-r-c-jet/>

- **R10** Project BreaCH. <https://project-breach-718.pages.dev/>

- **R11** Sears-Haack body (Wikipedia). <https://en.wikipedia.org/wiki/Sears%E2%80%93Haack_body>

- **R12** AeroSandbox transonic module (Raymer/Mason blend, Korn). <https://aerosandbox.readthedocs.io/en/master/_modules/aerosandbox/library/aerodynamics/transonic.html>

- **R13** Mason, Configuration aerodynamics: supersonic notes. <https://archive.aoe.vt.edu/mason/Mason_f/ConfigAeroSupersonicNotes.pdf>

- **R14** Mason, Appendix D (skin friction, Van Driest). <https://archive.aoe.vt.edu/mason/Mason_f/CAtxtAppD5.pdf>

- **R15** AeroToolbox, skin friction. <https://aerotoolbox.com/skin-friction/>

- **R16** OpenVSP forum: VSPAERO supersonic limits. <https://groups.google.com/g/openvsp/c/OuT8P7ZLGUg>

- **R17** Mach tuck (Wikipedia). <https://en.wikipedia.org/wiki/Mach_tuck>

- **R18** Griffin & Grandhi, AIAA 2023-3231 (trim, directional stability trends). <https://labs.engineering.asu.edu/aircraft-design/wp-content/uploads/sites/115/2023/05/AIAA-2023-3231-TGriffinG>

- **R19** NASA CR-96008 (Teper, derivative trends, inertias). <https://jsbsim.sourceforge.net/NASA_CR-96008.pdf>

- **R20** NASA CR-112323 (BQM-34E study). <https://ntrs.nasa.gov/api/citations/19730015330/downloads/19730015330.pdf>

- **R21** NASA CR-1796 (MIL-F-8785C limits). <https://ntrs.nasa.gov/api/citations/19860021266/downloads/19860021266.pdf>

- **R22** NASA SP-8004 (panel flutter). <https://ntrs.nasa.gov/api/citations/19730003205/downloads/19730003205.pdf>

- **R23** NASA SciTech 2023 (AGARD 445.6 benchmark). <https://ntrs.nasa.gov/api/citations/20220017734/downloads/SciTech_2023_agard.pdf>

- **R24** Toray T700S data sheet. <https://www.toraycma.com/wp-content/uploads/T700S-Data-Sheet.pdf>

- **R25** Bambu PET-CF data sheet. <https://cdn.shopify.com/s/files/1/0224/5205/files/Bambu_PET-CF_Technical_Data_Sheet.pdf>

- **R26** 14 CFR 91.817 (civil supersonic flight). <https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-91/subpart-I>

- **R27** 14 CFR 107.51 (operating limits, 87 kt). <https://www.ecfr.gov/current/title-14/chapter-I/subchapter-F/part-107/subpart-B/section-107.51>

- **R28** 49 USC 44809 (recreational exception). <https://www.law.cornell.edu/uscode/text/49/44809>

- **R29** AMA Document 520-A (turbine). <https://WWW.MODELAIRCRAFT.ORG/system/files/documents/520-A.pdf>

- **R30** R-2515 Handbook (Edwards AFB). <https://www.edwards.af.mil/Portals/50/R2515_Handbook_250725_.pdf>

- **R31** CompositesWorld, XB-1 supersonic authorization. <https://compositesworld.com/news/xb-1-supersonic-jet-authorized-for-flights-exceeding-mach-1>

- **R32** 14 CFR 89.115 (Remote ID). <https://www.law.cornell.edu/cfr/text/14/89.115>

- **R33** 47 CFR 15.247 (ISM links). <https://www.law.cornell.edu/cfr/text/47/15.247>

- **R34** OpenFOAM v1912 (ESI) and rhoCentralFoam. <https://www.openfoam.com>

- **R35** DUST (Politecnico di Milano) source. <https://public.gitlab.polimi.it/DAER/dust>

- **R36** CalculiX (via Wikipedia). <https://en.wikipedia.org/wiki/Calculix>

- **R37** AeroSandbox (Sharpe). <https://github.com/peterdsharpe/AeroSandbox>

- **R38** CadQuery. <https://github.com/CadQuery/cadquery>

- **R39** Research synthesis for this project (internal). `docs/research/references-report.md`

- **R40** PBS TJ150 (Wikipedia summary of manufacturer data). <https://en.wikipedia.org/wiki/PBS_TJ150>

- **R41** PBS TJ200 data page. <https://www.pbs.cz/en/aerospace/aircraft-engines/pbs-tj200>

- **R42** Engineering an afterburner for a miniature gas turbine engine (Wren MW54), Aircraft Eng. Aerospace Tech. 2005. <https://www.emeraldinsight.com/doi/abs/10.1108/00022660510585929>

- **R43** Improving the thrust-to-weight ratio of a JetCat P100-RX small turbojet (AIAA, Oklahoma State). <https://core.ac.uk/download/395415818.pdf>


*Equations not backed by a retrieved source (Raymer wave-drag blend, DATCOM derivative formulas, normal-shock recovery) are standard textbook forms and are flagged as unverified in docs/research; they should be checked against the primary texts before the design is frozen.*
