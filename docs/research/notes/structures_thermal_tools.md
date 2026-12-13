# Structures, Aeroelasticity, Thermal and Toolchain for a 25 kg M1.2 RC Jet

Scope note: about 14 tool calls. Several primary sources (FreeCAD wiki, some NTRS tables) returned bot-block pages or figure-only data. Items I could not source are listed under Gaps, not asserted. Confidence tags: [H] read directly in the source, [M] source partial/OCR-garbled, [L] weak source.

## Flutter, divergence, AGARD 445.6, panel flutter, control-surface flutter

### Takeaway
AGARD 445.6 geometry and mode frequencies are confirmed, but the numeric flutter-speed-index table was only available as plots in the sources I could fetch. NASA SP-8004 gives usable panel-flutter margin rules (1.5x q, flutter margin of 2 or more is no serious problem) and the piston-theory validity limits.

### Cited Findings
- AGARD 445.6 wing: root chord 22 in, span 30 in, 45 deg quarter-chord sweep, taper 0.66, NACA 65A004 (4% t/c, same as the user's 4% wing), first four natural frequencies 9.58, 38.16, 49.52, 91.72 Hz (weakened model), experimental flutter q available at M 0.5, 0.678, 0.901, 0.96, 1.072, 1.141 only as a plot [H] — [NTRS SciTech 2023 AGARD](https://ntrs.nasa.gov/api/citations/20220017734/downloads/SciTech_2023_agard.pdf)
- Altair OptiStruct verification model of 445.6 uses orthotropic shell properties E1=3.151e9, E2=4.162e8, G12=4.392e8, nu12=0.31, rho=381.98 (units not stated; consistent with Pa and kg/m3), 200 CQUAD4; root chord 0.5587 m, tip chord 0.3682 m, span 0.762 m [M: span full/semi not stated] — [Altair](https://help.altair.com/hwsolvers/os/topics/solvers/os/flutter_analysis_agard_4456_wing_verification_r.htm)
- 445.6 test mass ratios ranged 8.5 to 260; at M1.0 about 12, 34, 250 [M] — [NTRS 19890009875](https://ntrs.nasa.gov/api/citations/19890009875/downloads/19890009875.pdf)
- Flutter is zero net damping (structural plus aerodynamic); divergence is a static instability; cantilever torsional divergence occurs at lambda*L = pi/2 [M: formulas garbled]; control-surface flutter is usually cured by mass balancing; Collar (1947) defined the aeroelastic triangle of inertial, elastic and aerodynamic forces [H] — [Wikipedia: Aeroelasticity](https://en.wikipedia.org/wiki/Aeroelasticity)
- Panel flutter design rule: panels must be flutter-free to 1.5x maximum local dynamic pressure in the envelope; flutter margin of 2 or more is treated as no serious problem; below 2 needs systematic investigation [H] — [NASA SP-8004 (NTRS 19730003205)](https://ntrs.nasa.gov/api/citations/19730003205/downloads/19730003205.pdf)
- Panel flutter nondimensional parameter: 24(1-nu^2) q_f a^3 / (E h^3); critical value not given in the fetched text [M, OCR-garbled] — same source
- Quasi-steady piston theory is valid for M>=1.6 at all aspect ratios and M>=1.3 when a/b>=2; below that use full unsteady potential-flow theory. At M1.2 piston theory is therefore NOT valid, so use unsteady (doublet-lattice/supersonic panel method or CFD) [H] — same source
- Effective aspect ratio conservative estimate: geometric AR x sqrt(M^2-1) [H]; q_f scales about with h^3, E, and 1/a^3 [H] — same source
- Minimum-gage panels are especially flutter-prone [H] — same source

### Inferences
- At M1.2, sqrt(M^2-1)=0.663, so effective panel aspect ratios drop by about a third; panels near M1.2 sit in the transonic-to-low-supersonic regime where panel flutter is typically worst. Skin thickness should be checked with a 3D unsteady method, not piston theory.
- AGARD 445.6 (45 deg sweep, 4% t/c) is a suitable validation case for a CFD or panel-method flutter tool before applying it to the 25 kg airframe; weakened-model frequencies above give the FE tuning targets.
- With q about 120 kPa and a 1.5x panel margin, panels must be flutter-free to about 180 kPa local q.

### Gaps
- Numeric AGARD 445.6 flutter speed index and frequency ratio vs Mach (Yates 1987 NASA TM 100492 table) not extracted; only plots seen. Fetch NTRS 19880001820 or 19870011943 as follow-up.
- Collar triangle quantitative use, Dowell panel-flutter criterion (his formula for the critical dynamic pressure parameter, lambda_cr about 745 for a 2D plate with no in-plane load is my recollection, UNSOURCED), Hollowell/ Dowell simplified wing flutter estimate (e.g. Dowell/ Hollowell "flutter speed index" thin-wing formula), tail-pipe thermal-panel flutter: no source fetched.
- Control-surface flutter mass-balance criteria and actuator stiffness requirement (typically a torsional/rotational stiffness criterion with free-play limits): no source found. Free-play limits of MIL-A-8870 not retrieved.
- All-moving tail flutter data (hinge-stiffness and free-play sensitivity): not researched.

## Design loads, materials and allowables

### Takeaway
A usable load-factor reference exists (high-load-factor aircraft 6 / -3 g), and verified material numbers for T700S and Bambu PET-CF. IM7/T300 values, PA-CF/PPS-CF allowables, gust and dash load rules were not retrieved.

### Cited Findings
- Limit load factors in a UAV airworthiness manual: normal/transport 3.8 / -1.5; high load factor airplanes 6 / -3; ultimate safety factor and gust speeds not in the visible text [M] — [CU Boulder Airworthiness Manual v1.1](https://www.colorado.edu/publicsafety/sites/default/files/attached-files/airworthiness_manual_v1.1.pdf)
- T700S fiber: tensile strength 4,900 MPa, modulus 230 GPa, density 1.80 g/cc; composite at 60% Vf epoxy: 0-deg tension 2,860 MPa / 134 GPa, compression 1,450 MPa, ILSS 86.9 MPa, cure 130 C. These are fiber-level normalized values, NOT design allowables [H] — [Toray T700S data sheet](https://www.toraycma.com/wp-content/uploads/T700S-Data-Sheet.pdf)
- Bambu PET-CF (dry, annealed): tensile modulus XY 4,730 MPa, Z 2,160 MPa; tensile strength XY 74, Z 35 MPa; flexural modulus XY 5,320 / Z 2,210 MPa; flexural strength XY 131 / Z 49 MPa; HDT 182 C at 1.8 MPa and 205 C at 0.45 MPa; Tg 75 C; density 1.29 g/cc. Z strength about 47% of XY [H] — [Bambu PET-CF TDS](https://cdn.shopify.com/s/files/1/0224/5205/files/Bambu_PET-CF_Technical_Data_Sheet.pdf)
- Search surfaced datasheets for PA-CF, PPA-CF and PPS-CF (not read): [Raise3D PPA-CF TDS](https://cdn.shopify.com/s/files/1/2104/4351/files/Raise3D-Industrial-PPA-CF_TDS.pdf), [Shapeways PPS-CF](https://shapeways.com/materials/pps-cf), [Torayca Technical Manual](https://www.toraycma.com/wp-content/uploads/Torayca-Technical-Manual_4-28-2020.pdf), [CMH-17 T700S data](https://thyme.ornl.gov/CFCrush/materials/cmh17/T700SDataSheet.pdf) [L: not opened]

### Inferences
- Printed PET-CF has Tg 75 C even though HDT is 182 C; for a structure near hot skins use Tg as the limit for stiffness knockdown, not HDT. Z-direction (layer) strength is about half of XY, so layup/print orientation must align with primary load paths and FEA should be orthotropic.
- Design allowables should be roughly 50-60% of the T700S normalized numbers after laminate/knockdown (my engineering judgment, not sourced).
- 6g limit with 1.5 ultimate factor is a reasonable start for a 25 kg dash aircraft (assumption; ultimate factor not found in source).

### Gaps
- Standard gust speeds (e.g. 25 fps/ 50 fps) at q=120 kPa, dash loads, 4% t/c wing-box layouts, sandwich skin allowables, IM7/T300 values, PA-CF/PPS-CF numbers, aluminium (7075-T6) and titanium (Ti-6Al-4V) properties: no source fetched. Use CMH-17 / MMPDS values; cite when retrieved.

## Aero-heating, resins, engine bay

### Takeaway
Only partial sourcing. The standard relations are well known but sources fetched did not state them cleanly.

### Cited Findings
- Recovery factor r = (T_aw - T_m)/(T_s - T_m); NACA data gave average r about 0.88 for M 0.2 to 1, jacketed section 0.875 to 0.905 [M: duct experiment, OCR] — [NTRS 19930090549](https://ntrs.nasa.gov/api/citations/19930090549/downloads/19930090549.pdf)
- Stagnation temperature T0 = T(1 + (gamma-1)/2 M^2), gamma about 1.4 [H for variables, formula garbled] — [Wikipedia: Stagnation temperature](https://en.wikipedia.org/wiki/Stagnation_temperature)

### Inferences
- Worked example (my arithmetic, ISA sea level 288.15 K, M1.2): T0 = 288.15 x (1 + 0.2 x 1.44) = 371.1 K (98 C). With r about 0.88-0.89 turbulent, T_aw about 288.15 x (1 + 0.89 x 0.288) = 361.9 K (about 89 C); on a hot day (315 K) about 99 C wall equilibrium. Stagnation at nose/LE after normal shock is the same total temperature, about 98 C at ISA, 125 C on a 40 C day (derived). These exceed the Tg of many wet room-temperature-cure epoxies (about 60-80 C) and PET-CF Tg (75 C): use a 120+ C-cure epoxy or high-Tg resin, and light-colour paint/ solar loading checks.
- Flight is short (RC jet), so skins will not reach equilibrium; transient heating gives lower wall temperature. Engine tail-pipe and exhaust impingement will dominate thermal design, not aero-heating.

### Gaps
- Epoxy/high-temperature resin Tg tables (BMI, cyanate ester, PPS Tg), heat-shield materials, jet exhaust temperatures for 25 kg-class turbines, tail-pipe skin temperature data: not researched.

## Landing gear, braking, drag chute

### Takeaway
Parachute drag force form and opening-shock factors found; gear and brake loads for 150-250 km/h RC jets not sourced.

### Cited Findings
- Drag force Fc = CD S q with q = 0.5 rho v^2; ellipsoidal chute CD about 1.5 (projected area, one example); opening-force factor Cx: flat circular 1.7, ellipsoidal 1.6, cross 1.2; assume X1=1 for design [H] — [Nakka rocketry Appendix K](https://nakka-rocketry.net/Appendix-K.htm)
- Search also surfaced NTRS drag-chute references, not opened: [NTRS 19770004060](https://ntrs.nasa.gov/api/citations/19770004060/downloads/19770004060.pdf), [NTRS 20150003466](https://ntrs.nasa.gov/api/citations/20150003466/downloads/20150003466.pdf) [L]

### Inferences
- Example sizing (my arithmetic, not sourced): 25 kg at 250 km/h = 69.4 m/s gives q = 2.95 kPa. With CD=1.5 and S=0.5 m^2 the drag is about 2.2 kN (about 9 g on 25 kg) at deployment, so a chute should be deployed at landing-roll speeds, not dash speeds. At 150 km/h (q = 1.06 kPa) the same chute gives about 0.8 kN (about 3.2 g).

### Gaps
- Landing gear sink rate and ground loads (reserve energy absorption), tire/brake energy, RC jet drag chute practice (e.g., typical 1-1.5 m chutes): no source.

## Free FEA/CAD toolchain

### Takeaway
CalculiX is GPL, Abaqus-like input, with FreeCAD FEM as front end. The FreeCAD wiki was blocked by bot protection, so FreeCAD specifics are unsourced.

### Cited Findings
- CalculiX: GPL; CCX solver (implicit and explicit) by Guido Dhondt; CGX pre/post-processor by Klaus Wittig; input format similar to Abaqus; pre-processor can output Nastran, Ansys, Abaqus decks [H] — [Wikipedia: CalculiX](https://en.wikipedia.org/wiki/Calculix)
- FreeCAD FEM wiki pages exist for CalculiX and Ccxtools solvers [existence only; content fetch blocked by Anubis] — [FEM CalculiX](https://wiki.freecad.org/FEM_CalculiX), [FEM SolverCalculixCcxtools](https://wiki.freecad.org/FEM_SolverCalculixCcxtools)

### Inferences
- A Python-scripted pipeline (build123d/cadquery STEP -> Gmsh mesh -> CalculiX .inp -> results) avoids the GUI and supports parametric updates; CalculiX does static, modal (*FREQUENCY) and buckling (*BUCKLE) steps, enough for divergence/flutter modal inputs, but has no built-in flutter solver, so flutter solves need an external code (e.g., own Python p-k or doublet-lattice) fed with CalculiX modes. (CalculiX step capabilities from my knowledge, unsourced.)

### Gaps
- Code_Aster, Gmsh, cadquery, build123d details, FreeCAD Python scripting API: no sources fetched. Try GitHub docs of each.
