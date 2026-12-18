
<span class="tag">SSRC-1 REV E · INLET AND NOZZLE · DRAFT</span>

# Inlet, duct, nozzle and hot-section integration

**Abstract.** A pitot (normal-shock) nose inlet is the right inlet for M1.0 to 1.3: a spike could recover at most the 0.11 % total-pressure loss of a normal shock at M1.1, and cannot attach below about 6 deg cone angle. The loss that matters is in the duct. A viscous axisymmetric RANS of the Rev E duct gives 2.0 % total-pressure loss at M1.1 and 9,840 ft (smooth wall, thin lip layer, incompressible: optimistic), and a conservative marched friction-plus-diffusion model gives 4.6 %, against the 1.5 % built into the Rev E engine model. That is 9 to 49 N of installed thrust (0.01 to 0.05 in T/D), so the thrust rig must measure it. The 2.8 deg half-angle proposed by the fuel/thermal thread does not separate in the RANS and loses nothing. Shortening the constant-area throat from 0.20 m to 0.05 m cuts the RANS loss from 2.0 % to 0.6 % (about 22 N); at 2.4 deg it costs no measurable body drag in axisymmetric CFD (-0.7 N), at 2.8 deg +12 N. The fixed convergent nozzle should stay: nozzle pressure ratio is only 3.4 to 3.9, so a convergent-divergent nozzle gains at most 1.8 % and loses up to 7 % at takeoff. The capture area is exactly large enough for supersonic flight and too small for takeoff and low-speed climb: the throat is at Mach 0.83 static at sea level and chokes below M0.3 at 9,840 ft, so spring-loaded blow-in doors of about 1.8 in² (12 cm²) are needed. The hot section fits the 8 mm (0.31 in) Rev E wall with a titanium shell and a 4 mm blanket, but only in flight: a still-air ground run drives the skin to 621 F, so the aft skin must be metal and the engine bay needs ground cooling air. **The engine casing must taper:** the Rev E envelope is only 3.18 in (radius, 81 mm) at the engine exit against a 4.61 in casing radius; the drag numbers assume it.

## 1. Results at a glance

| Item | Result | Source |
|---|---|---|
| Inlet type | Pitot, sharp lip, capture dia 3.86 in (98 mm), area 11.7 in² | inlet_analysis.json |
| Normal-shock recovery M1.1 / M1.2 | 0.9989 / 0.9928 (model uses 0.9966 / 0.9915) | NACA 1135 relations |
| Duct loss, Rev E, M1.1, 9,840 ft | 2.0 % viscous RANS (optimistic) to 4.6 % 1-D (conservative); model assumes 1.5 % | duct_simple_*.json, duct_design.json |
| Thrust vs Rev E model, M1.1, 9,840 ft | -9 N to -49 N, T/D -0.009 to -0.052 | thrust_effects.json |
| Diffuser 2.8 deg (fuel/thermal proposal) | no separation in RANS; loss 2.0 % vs 2.0 % at 2.4 deg | duct_simple_i28.json |
| Short throat (0.05 m) | RANS loss 0.6 % vs 2.0 %, +22 N; body drag -0.7 N at 2.4 deg, +12.3 N at 2.8 deg (CFD) | duct_simple_i28s.json, inlet_cfd.json |
| Throat Mach, sea level static | 0.83; chokes below M0.3 at 9,840 ft, M0.5 at 16,400 ft | inlet_analysis.json |
| Blow-in doors (throat Mach 0.6) | 1.8 in² static to 2.2 in² at 16,400 ft M0.6 | doors.json |
| Additive (spillage) drag, M1.1, 9,840 ft | 26 N theory, no lip suction (0.89 mass-flow ratio) | inlet_analysis.json |
| Convergent vs C-D nozzle | C-D at best +1.8 % at M1.1 to 1.2, -7 % at sea level M0.3: keep convergent | nozzle_analysis.json |
| Hot section layers | Ti shell 0.8 mm + blanket 4 mm + gap 1 mm = 5.9 mm; clearance 1.1 mm aft, 3.1 mm casing zone | cad_dims.json |
| Skin temperature, flight / ground, tailpipe zone, 4 mm blanket | 134 F / 621 F | thermal.json |

## 2. Inlet type

**Question.** Does anything beat a pitot inlet at M1.0 to 1.3, the Boom prize band, for a 55 lb aircraft whose engine wants to be fed at M0 to 1.3?

**Method.** Normal-shock total-pressure ratio (NACA 1135 relations). For external compression, Taylor-Maccoll cone flow (own solver, `gd.cone_pt`) followed by a terminal normal shock when the cone-surface Mach is still above 1; 2-D wedges use the oblique-shock relation.

| Mach | Normal shock | Model fit (MIL-E-5008B) | 10 deg cone + terminal shock | 14 deg cone |
|---|---|---|---|---|
| 1.00 | 1.0000 | 1.0000 | n/a | n/a |
| 1.05 | 0.9999 | 0.9987 | n/a | n/a |
| 1.10 | 0.9989 | 0.9966 | 1.0000 | n/a |
| 1.15 | 0.9967 | 0.9942 | 0.9999 | 0.9999 |
| 1.20 | 0.9928 | 0.9915 | 0.9993 | 0.9999 |
| 1.25 | 0.9871 | 0.9885 | 0.9974 | 0.9997 |
| 1.30 | 0.9794 | 0.9852 | 0.9941 | 0.9987 |

![FIG 1.4](figs/fig_recovery.png)

**Findings.**

1. At M1.1 the normal shock loses 0.11 % of total pressure. A spike can recover at most that. At M1.2 the prize is 0.72 %; at M1.3 2.1 %.
2. In the cycle model, putting recovery at 1.0 (isentropic, impossible) changes installed thrust by only 5 N at M1.1 and 14 N at M1.2 (9,840 ft). The model's fit is slightly pessimistic versus the true normal shock at M1.1 to 1.2 and optimistic at M1.3.
3. A 2-D wedge cannot hold an attached shock at M1.1 above about 1.5 deg; the cone needs about 6 deg or more. Both add spike mass, wave drag, and a worse low-speed inlet. **Decision: pitot.**

## 3. Capture area, low-speed choking and doors

The Rev E capture area is the engine's mass flow at M1.0 to 1.3, 9,840 ft, times 1.10. It is therefore small: dia 3.86 in against a 9.2 in engine casing.

![FIG 1.5](figs/fig_capture.png)

- Supersonic: stream-tube to capture ratio A0/Ac is 0.89 at M1.1 and 9,840 ft (0.86 at sea level, 0.92 at 16,400 ft). The inlet spills 8 to 14 % and the normal shock stands ahead of the lip: stable, no buzz mechanism (no ramp or cone vortex sheet), no starting problem.
- Subsonic: static sea-level throat Mach is 0.83 and 0.80 to 0.83 through the takeoff run. With a sharp lip that is a lip-separation and loss risk. At altitude the throat **chokes**: M<0.3 at 9,840 ft, M<0.5 at 16,400 ft, M<0.7 at 19,700 ft. The aircraft passes through that regime accelerating from release to M1, so engine mass flow, and thrust, are capped by the inlet there.
- Fix: spring-loaded blow-in (auxiliary) doors opening when duct static pressure falls below ambient. Required area to hold throat Mach at 0.6:

| Condition | Required total area | Door area | Door / capture |
|---|---|---|---|
| SL static | 13.5 in² | 1.8 in² (11.7 cm²) | 16 % |
| SL M0.1 (rotation) | 13.5 in² | 1.8 in² (11.6 cm²) | 15 % |
| SL M0.3 (climb-out) | 13.4 in² | 1.7 in² (10.8 cm²) | 14 % |
| 3 km M0.5 | 13.7 in² | 2.0 in² (12.9 cm²) | 17 % |
| 5 km M0.6 | 13.9 in² | 2.2 in² (14.4 cm²) | 19 % |

Doors this small (2.2 in² at most) fit as a ring just aft of the lip (x about 2.4 to 6 in), ahead of the tank zone. Alternative: enlarge the fixed capture by 20 %: additive drag at M1.1 rises from 26 N to 123 N (Ac x 1.25), which costs 0.14 in T/D. Doors win.

**Additive drag and CFD.** Theory (stream-tube momentum balance, no lip suction credited, so an upper bound):

| Capture area factor | Mass-flow ratio | Additive drag at M1.1, 9,840 ft |
|---|---|---|
| 1.00 | 0.89 | 26 N |
| 1.10 | 0.81 | 61 N |
| 1.25 | 0.72 | 123 N |
| 1.50 | 0.60 | 241 N |

Axisymmetric second-order CFD (rhoCentralFoam, 5 deg wedge, Euler, open sharp-lip body with duct and jet, 24 ms) at engine demand x 1.15, 1.0, 0.8, 0.6 gives lip-patch force 16, 16, 17, 11 N and outer-body force 237, 235, 218, 192 N. Captured mass-flow ratio at nominal demand is 0.86 in CFD against 0.89 in theory. The body force falls as demand falls (43 N from 1.0 to 0.6): spillage onto the forebody is not a drag penalty here, and the lip force is of the order of the theory value. **Caveat:** 24 ms is eight body flow-through times but not enough to flush the duct. Engine-face recovery from these runs is not converged (it ranges 0.92 to 1.11 and exceeds 1 at low demand) and is **not used**. Forces and capture ratio are the usable output.

## 4. Duct

Friction is marched along the Rev E duct on the Mach number implied by the engine mass flow (flat-plate turbulent Cf with a 1.15 factor), plus a diffusion loss from an assumed effectiveness (0.92 up to 3 deg half-angle, falling 0.04 per degree above).

![FIG 1.6](figs/fig_duct.png)

| Design | Loss, 9,840 ft M1.1 | Installed thrust | vs Rev E model (1.5 % loss) | T/D |
|---|---|---|---|---|
| Rev E (0.20 m throat, 2.4 deg) | 4.6 % | 942 N | -49 N (-4.9 %) | -0.052 |
| Rev E + 2.8 deg (fuel/thermal proposal) | 4.4 % | 945 N | -45 N (-4.6 %) | -0.049 |
| short throat 0.03 m, 2.8 deg | 3.3 % | 963 N | -28 N (-2.8 %) | -0.030 |
| short throat 0.03 m, 3.0 deg | 3.2 % | 964 N | -27 N (-2.7 %) | -0.028 |
| RANS i243 (2.4 deg, throat 200 mm) | 2.0 % | 982 N | -9 N (-0.9 %) | -0.009 |
| RANS i28 (2.8 deg, throat 200 mm) | 2.0 % | 983 N | -8 N (-0.8 %) | -0.008 |
| RANS i28s (2.8 deg, throat 50 mm) | 0.6 % | 1005 N | +14 N (+1.4 %) | +0.015 |
| RANS i35 (3.5 deg, throat 200 mm) | 2.0 % | 983 N | -8 N (-0.8 %) | -0.008 |

**Findings.**

1. The Rev E duct (constant-area 7.9 in, then 2.4 deg to the casing radius) loses between 2.0 % (viscous RANS, smooth wall, thin layer from the lip, incompressible) and 4.6 % (1-D friction with assumed diffusion effectiveness, conservative), not 1.5 %. That is 9 to 49 N, 0.01 to 0.05 T/D. The truth is likely in between, since the RANS has no lip, shock, bellmouth or distortion loss and the 1-D model's factors are assumptions. **The Rev E T/D of 1.06 (9,840 ft) and 1.15 (16,400 ft) at M1.1 should carry this uncertainty.** The thrust rig should measure engine-face total pressure.
2. **Fuel/thermal proposal (2.4 to 2.8 deg half-angle):** both models say it is neutral to slightly better (4.4 % vs 4.6 % 1-D; 2.0 % vs 2.0 % RANS), and the RANS shows no reverse flow (below). The screening estimate of -1.2 % does not appear.
3. **Better: shorten the constant-area throat to 2.0 in (50 mm).** The viscous RANS at 2.8 deg and 50 mm gives 0.6 % loss against 2.0 % with the 200 mm throat, so +22 N; the 1-D model gives +21 N. Body CFD (axisymmetric, M1.1, 9,840 ft, outer mold line follows the duct bore plus the fixed 8 mm wall): 50 mm throat at 2.4 deg 234.3 N against 235.0 N, **no drag change**; at 2.8 deg the body is fatter from x = 12 in to 57 in and the force is 247.3 N (+12.3 N). **Recommendation: 50 mm throat at 2.4 deg** (full thrust gain, no drag cost). The extra OML (up to 0.2 in near x = 12 in) is duct interior, **not tank volume**: the wall annulus stays 8 mm, and extra fuel volume needs a thicker wall in the tank zone independent of the duct.

**Separation and distortion (requested check).** The Euler CFD above has no boundary layer and cannot show separation. Two viscous checks were attempted:

- A boundary-layer integral method (Head's entrainment method with axisymmetric terms) was coded and gave separation for every case, including 1.4 deg. It is not credible for this deceleration (Mach 0.66 to 0.09, area ratio 5.7 over 60 in) and is **not used**.
- Compressible RANS (rhoSimpleFoam, fixed outlet pressure, then mass-flow outlet) would not converge or ran away (mass flow 2 to 5 times demand, residuals stuck). **Not used.**
- **Incompressible viscous axisymmetric RANS** (simpleFoam, k-omega SST, y+ about 1, 500 x 80 cells, converged to 1e-9): duct from the capture plane to the 4.6 in casing radius, inlet velocity set to the real throat velocity (Mach 0.66, 233 m/s) and viscosity from the throat state, so Reynolds number and area ratio (5.69) match; compressibility is neglected. Thin boundary layer starting at the lip (optimistic: no shock-induced or lip-separated layer). Throat length 7.9 in, 9,840 ft M1.1 demand.

| Half-angle (deg) | Throat length (in) | Cp recovered | Cp ideal | Reverse-flow cells | Loss / inlet dynamic head | Exit wall-layer velocity / mean |
|---|---|---|---|---|---|---|
| 2.43 | 7.87 | 0.866 | 0.969 | 0 | 0.09 | 0.68 |
| 2.80 | 7.87 | 0.869 | 0.969 | 0 | 0.09 | 0.73 |
| 2.80 | 1.97 | 0.901 | 0.969 | 0 | 0.03 | 0.75 |
| 3.50 | 7.87 | 0.870 | 0.969 | 0 | 0.09 | 0.77 |

**Result: no separation at 2.43, 2.8 or 3.5 deg half-angle in this model, and the viscous loss is about 2 % of total pressure (0.09 inlet dynamic heads).** Recovered pressure rise is 0.87 of the ideal 0.97 for all three, and the exit near-wall velocity is 0.68 (2.43 deg), 0.73 (2.8 deg) and 0.77 (3.5 deg) of the mean: the exit profile is fuller at the steeper angles because the area is gained earlier where the boundary layer is thin. **The 2.8 deg proposal passes this check.** Limits: no distortion at angle of attack, no thick inlet layer, incompressible.

Empirical context, trend only: conical diffusers stall at higher angles when short; at 2.4 to 2.8 deg half-angle (4.8 to 5.6 deg included) the wall angle is below the usual 7 to 8 deg onset for unstalled flow with thin inlet boundary layers (Reneau, Johnston and Kline 1967; chart values not re-read). The area ratio of 5.7 over a length of 33 throat radii is a high ratio for that length, so this is not conclusive. **Not covered:** circumferential distortion at angle of attack, canard-wake ingestion at the nose, lip separation at takeoff. Those need a 3-D RANS case at 3 to 5 deg alpha; listed as open.

The Rev E duct also diffuses to the casing radius (4.6 in), not to the compressor face. The face radius used here (2.76 in, face Mach 0.3) is an assumption; the vendor drawing sets it. A bellmouth contraction from the casing radius to the face costs about 0.3 % at Mach 0.3.

## 5. Nozzle

The cycle model gives a nozzle pressure ratio of 3.37 at M1.1 and 9,840 ft, 3.86 at M1.2 and 16,400 ft. A convergent nozzle at that ratio is only slightly underexpanded.

![FIG 1.7](figs/fig_nozzle.png)

| Condition | NPR | Convergent thrust | C-D, area ratio 1.10 | 1.20 | 1.30 |
|---|---|---|---|---|---|
| SL static | 1.86 | 1028 N | +0.0 % | +0.0 % | +0.0 % |
| SL M0.3 | 1.94 | 913 N | -2.9 % | -6.9 % | -11.7 % |
| 3 km M0.9 | 2.88 | 855 N | -0.2 % | -1.5 % | -3.7 % |
| 3 km M1.1 | 3.37 | 955 N | +0.8 % | +0.4 % | -0.9 % |
| 5 km M1.1 | 3.55 | 815 N | +1.0 % | +0.9 % | -0.1 % |
| 5 km M1.2 | 3.86 | 862 N | +1.5 % | +1.8 % | +1.2 % |
| 6 km M1.1 | 3.65 | 750 N | +1.2 % | +1.2 % | +0.4 % |

A fixed C-D nozzle gains at most 1.8 % (about 15 N) at M1.2 and loses 3 to 12 % at takeoff and transonic speeds from overexpansion. It also needs a larger exit than the 4.42 in jet and so more base area. **Keep the fixed convergent nozzle.** Not studied: reheat, variable geometry (no mass margin; see Rev D engine study).

## 6. Hot section and thermal shielding

Steady radial balance from the hot wall through a 1 mm air gap and radiation shield (emissivity 0.15), an aerogel-class blanket, a Ti-6Al-4V shell, and the external stream (M1.1 flight) or still air (ground run). Hot-wall temperatures are assumptions: 700 K (800 F) at the casing, 1050 K (1,430 F) at the tailpipe (datasheet EGT limit 720 C on this engine class; model EGT runs higher).

![FIG 1.8](figs/fig_thermal.png)

| Zone | Blanket | Skin, flight | Skin, still-air ground run |
|---|---|---|---|
| casing zone | 2 mm | 118 F | 398 F |
| casing zone | 4 mm | 110 F | 312 F |
| casing zone | 6 mm | 105 F | 263 F |
| tailpipe | 2 mm | 157 F | 819 F |
| tailpipe | 4 mm | 132 F | 621 F |
| tailpipe | 6 mm | 121 F | 502 F |

- In flight the stream cools the skin to 111 to 134 F with 4 mm. Composite is acceptable forward of the engine and in flight.
- On the ground the skin reaches 312 F (casing zone) and 621 F (tailpipe zone) with 4 mm. Epoxy composite is out (about 250 F). **Use a titanium aft shell from the engine face (x = 77 in) to the exit, and provide a ground cooling fan or ram-air scoop for engine-bay runs.** The thrust rig and every taxi run need it.
- Radial space: Rev E leaves 9.0 mm (casing zone) and 6.0 mm (aft) between engine envelope and outer skin. Layers need 5.9 mm: **1.1 mm of margin aft**, so the blanket cannot grow there without changing the outer mold line.
- Mass: shell 1.79 kg (Ti-6Al-4V, 0.8 mm), blanket 0.38 kg, foil about 0.05 kg: about 2.2 kg before the existing tailpipe allowance (0.3 kg), which this replaces in part. Rev E mass margin is about 0.3 kg, so **this is mass-negative by roughly 1 to 2 kg and must go to the mass thread.** The shell can be thinned (0.5 mm) or limited to the hottest 20 in.

## 7. Integration finding: engine casing against aft skin

Rev D and Rev E aft-body drag assumes the aft taper starts 20 % of the way along the engine (81.1 in) and closes to the jet radius at the fuselage end. A cylindrical P1000 casing (radius 4.61 in) would poke through the skin from x = 81 in to 98 in: radial interference up to 1.4 in at the engine exit plane (envelope radius 3.18 in). Rev D CFD found that starting the taper at 45 % of engine length costs about 40 N at M1.1. **Needed from the vendor or a measurement: the real casing outline aft of the turbine.** The envelope here (Fig 1.1, sheet 1) is the specification the engine must fit inside.

![DWG IN-01](drawings/IN-01_general_arrangement.png)
![DWG IN-03](drawings/IN-03_hot_section.png)

## 8. Geometry deliverables

- `cad/*.step`, `cad/*.stl`: cowl and duct, aft Ti shell, blanket, engine envelope, assembly. Parametric from `params/ssrc1_revE.json` via `cad_inlet_nozzle.py`. Cowl is 1.05 m² mid-surface; as a 1.7 kg/m² CFRP and foam sandwich (assumed) it is 1.8 kg.
- `drawings/IN-01..03` (PDF and PNG), US units with SI. Not verified: STEP import in FreeCAD or a CAD package (no such tool here).
- Run all: `python3 inlet_analysis.py; nozzle_analysis.py; thermal_analysis.py; duct_design.py; thrust_effects.py; doors.py; cad_inlet_nozzle.py; drawings.py; figures.py; build_report.py` (CFD: `inlet_cfd.py`, `duct_rans.py`).

## 9. Open items

1. Vendor drawing of the P1000 aft casing and compressor face radius; confirm the envelope.
2. Thrust rig: measure engine-face total pressure and thrust with the real duct, ground-run skin temperature.
3. 3-D viscous CFD at 3 to 5 deg alpha for distortion, canard wake at the nose, lip separation at takeoff.
4. Feed duct loss into the Rev E propulsion model (replace the 1.5 % constant). Owner: propulsion/performance.
5. Decide the OML change (throat 0.05 m and 2.8 deg): body CFD at M1.1 shows no drag penalty; flutter, fuel volume and mass need an integration pass.
6. Mass: thermal shielding adds roughly 1 to 2 kg unless cut back.

## Sources

- Ames Research Staff, *Equations, Tables, and Charts for Compressible Flow*, NACA Report 1135 (1953): [NTRS 19930091059](https://ntrs.nasa.gov/citations/19930091059). Normal-shock and isentropic relations (relations, not tables, were used).
- MIL-E-5008B recovery fit: as quoted in `docs/research/notes/propulsion_and_inlets.md` (not independently fetched).
- Taylor and Maccoll (1933), conical shock theory; solver cross-checked against the repo's axisymmetric CFD (2 %, `docs/HANDOFF.md`).
- Seddon and Goldsmith, *Intake Aerodynamics*, 2nd ed. (1999): additive drag as the stream-tube pressure force (formula used from memory of the definition; not re-read).
- Reneau, Johnston and Kline (1967), *J. Basic Engineering* 89, conical diffuser performance maps (trend only; values not re-read).
- JetCat P1000-PRO data sheet via `docs/research/notes/propulsion_and_inlets.md` (mass flow 1.8 kg/s, 4.0 pressure ratio, EGT 480 to 720 C).
- Aerogel blanket conductivity: fit to published values, e.g. [Pyrogel XTE datasheet](https://www.aerogel.com/wp-content/uploads/2021/06/Pyrogel-XTE-Datasheet-English-v4.2.pdf) (linked, fit not checked against its table).
- Summerfield et al. nozzle separation criterion p_e/p_0 about 0.4 (from memory; not re-read).
- OpenFOAM v1912 (rhoCentralFoam, rhoSimpleFoam), Menter k-omega SST.

<div class="foot">Benny · 2026-12-18 · Rev E · DRAFT · all temperatures, loss and effectiveness values marked assumed are screening estimates (plus or minus 25 % on thrust effects).</div>
