# Stability and Control Modelling of a Small Supersonic Unmanned Jet Through the Transonic Regime

Scope note: research budget was about 15 tool calls. Search snippets returned titles only, so claims below come only from pages actually fetched. Many DTIC/NTRS scans have garbled tables or figure-only data. Items from textbook memory (Etkin, Nelson, Roskam, Raymer, DATCOM) are flagged "UNSOURCED" under Inferences or Gaps and need verification before use.

## 1. Aerodynamic-centre shift, Mach tuck, static-margin change, mitigation

### Takeaway
The aerodynamic centre moves aft through transonic and supersonic speeds, from about 25% chord for a subsonic flat plate to about 50% chord supersonic. Concorde's shift was roughly 5.5% of root chord. Mitigations in the sources are a larger or all-moving tail, fuel/CG transfer, a Mach trimmer and active trim. No source found gives a percent-MAC number for a small slender-wing UAV.

### Cited Findings
- 2-D flat plate: ac moves from 25% chord (subsonic) to 50% chord (supersonic). Concorde ac shift at supersonic cruise is about 5.5% of a 90.75 ft root chord (about 5 ft). Concorde CG limits are 52.5-53.5% root chord at takeoff/landing and 58-59% at supersonic cruise, held by fuel transfer. A pure delta shifts much more than a double delta; Lamar and Alford found the smallest shift with the delta break at about 45% semispan. The F-14 glove vane reduces the supersonic static-margin increase. Figures are % of root chord, not % MAC. — [Mason, VT supersonic configuration aero notes](https://archive.aoe.vt.edu/mason/Mason_f/ConfigAeroSupersonicNotes.pdf)
- Mach tuck has two causes: the wing centre of pressure moves aft as shocks move aft, and tail downwash decreases. Severity depends on thickness, sweep and tail position. — [Wikipedia: Mach tuck](https://en.wikipedia.org/wiki/Mach_tuck)
- Listed mitigations: larger stabilizer, all-flying stabilator, fuel shifting (Concorde), Mach trimmer (automatic pitch trim scheduled with Mach), and reducing speed or extending brakes. — [Wikipedia: Mach tuck](https://en.wikipedia.org/wiki/Mach_tuck)
- CL-alpha rises through transonic then falls at supersonic speed (Ackeret), so trim alpha must rise with Mach. A typical design rule is that static trim should use no more than 75% of maximum theoretical control power. Cmq tends to decline with Mach. — [Griffin and Grandhi, AIAA 2023-3231, high-speed S&C screening](https://labs.engineering.asu.edu/aircraft-design/wp-content/uploads/sites/115/2023/05/AIAA-2023-3231-TGriffinGrandhi-HighSpeedSC-final-approved.pdf)
- Public analogue, BQM-34E Firebee II (NASA CR-112323, Teledyne Ryan): CG range for free-flight design is 15-50% wing MAC; real CG is 29.93% MAC at zero fuel and 10.56% MAC at gross weight in level flight. Design points include M 0.75, 0.9 and 1.4. Stability, trim-elevator and CG-range figures exist (Figs. 3-71, 3-72, 3-75) but values were not extractable. — [NASA CR-112323](https://ntrs.nasa.gov/api/citations/19730015330/downloads/19730015330.pdf)

### Inferences
- A thin low-AR wing with a slender fuselage on a 25 kg vehicle will probably have an ac shift of the order of 15-25% of MAC subsonic to supersonic. This is UNSOURCED engineering judgement from the 25% to 50% flat-plate limit scaled by wing contribution; verify with a panel or Euler code.
- With no fuel-transfer budget on a 25 kg airframe, the practical routes are a generous all-moving tail with high trim-power margin, a Mach-scheduled SAS or trim, and CG placed to bracket the shifted ac (CG about 29% MAC at subsonic against the Firebee II's range gives a feel for the tolerable band).
- The Firebee II CG range (15-50% MAC) suggests a target-drone class vehicle tolerates a wide CG band because of a powerful tail.

### Gaps
- No sourced % MAC ac-shift value for a small supersonic UAV or low-AR wing. F-104 and X-5 trend data were not retrieved.
- Quantitative Mach-tuck Cm0 versus Mach for a thin wing was not found.
- Tail area and volume-coefficient rules for transonic trim (Raymer, Roskam) were not retrieved.

## 2. Wing-body-tail buildup, downwash, dynamic-pressure ratio, tail effectiveness, hinge moments, servo torque

### Takeaway
Only the method families and accuracy of fin hinge-moment prediction were sourced. Downwash and eta_t at supersonic speed, and servo torque formulas, were not found in retrieved text.

### Cited Findings
- Hinge-moment study for all-movable missile fins (USAMICOM RD-83-11): AERODSN (slender-body theory, NACA 1307 charts, small alpha) and MISSILE2A (Nielsen; Mach 0.8-3.0, alpha 0-45 deg). MISSILE2A predicted XCP/CR within 10% for 80% of cases and within 20% for the rest; AERODSN within 10% for 70%. Hinge moment from CN and XCP is reasonable to about 20 deg. Tested Mach was about 0.8, 1.3, 1.76 and 3.01. — [DTIC ADA133399](https://apps.dtic.mil/sti/pdfs/ADA133399.pdf)
- Body-alone slender-body potential theory gives CN-alpha of about 2.0 per rad based on base area. Missile DATCOM feasibility report covers Cm-alpha by component summation (nose, afterbody, boattail) and supersonic fin normal-force methods. — [AFWAL-TR-81-3130, DTIC ADA127378](https://apps.dtic.mil/sti/pdfs/ADA127378.pdf)
- Pitching moment definition Cm = L(CP-CG)/(q S c), and a Cmq vacuum-limit trend from -1.43 at M1 to -0.358 at M2. — [AIAA 2023-3231](https://labs.engineering.asu.edu/aircraft-design/wp-content/uploads/sites/115/2023/05/AIAA-2023-3231-TGriffinGrandhi-HighSpeedSC-final-approved.pdf)
- Wikipedia notes an all-flying stabilator gives wider pitch authority. — [Wikipedia: Mach tuck](https://en.wikipedia.org/wiki/Mach_tuck)

### Inferences
- Servo sizing recipe (UNSOURCED, standard practice): H = Ch q S_t c_t, with Ch = CN_t (x_cp - x_hinge)/c_t. Because x_cp moves from about 25% root chord (subsonic) to about 50% (supersonic) for thin low-AR panels, put the hinge near the supersonic CP or size for the worst-case arm at both ends. Add 1.5 to 2x factor for CP uncertainty (the 10-20% CP accuracy above) plus friction, inertia and a rate requirement.
- With a pivot at the subsonic quarter chord, the supersonic arm becomes about 25% of chord, so hinge moments can grow by an order of magnitude versus a pivot at the mean CP. This is a calculation from the cited CP shift, not a cited figure.

### Gaps
- No downwash gradient, eta_t, or tail-in-wake data for supersonic speed retrieved.
- No servo torque numbers for q levels at M1.3 sea level.
- MISSILE2A hinge-moment charts were not extractable (OCR).

## 3. DATCOM / Missile DATCOM / Finck methods and derivative values

### Takeaway
The DATCOM-family sources identify the methods, but retrieved text lacked the equations. Full-scale supersonic aircraft data show Cn-beta decaying strongly with Mach, which governs the dorsal/ventral fin decision.

### Cited Findings
- X-2: dCn/dbeta halves from about 0.003/deg to 0.0015/deg between M 1.2 and 1.8. X-15: removing the lower rudder plus speed brakes gives Cn-beta of about +0.008 (per rad as stated). XB-70: dCn/dbeta falls from +0.0017/deg at M1.6 to below +0.001/deg at M3; dCl/dbeta is about +0.0002/deg (anhedral) at high supersonic. Cn-beta-dynamic should exceed +0.004. — [AIAA 2023-3231](https://labs.engineering.asu.edu/aircraft-design/wp-content/uploads/sites/115/2023/05/AIAA-2023-3231-TGriffinGrandhi-HighSpeedSC-final-approved.pdf)
- Aileron adverse yaw: X-2 about 40% of roll yaw at M3; Orbiter 30-50% supersonic. Same source.
- Teper, NASA CR-96008 (Systems Technology Inc.): B-58 Cy-beta about -0.64 to -0.67 (M0.32-0.91), about -0.63 at M2; Clp from -0.194 (M0.32) to -0.232 (M2.0); Cnr about -0.25 to -0.21; Cn-beta from about 0.10 (M0.32) to about 0.03 (M2.0). T-38 Cn-beta rises from 0.080 (M0.6) to 0.110 (M1.0); Cl-beta -0.27 to -0.39. Tables are partly garbled; Teper warns early data are "guesstimates". — [NASA CR-96008](https://jsbsim.sourceforge.net/NASA_CR-96008.pdf)
- Missile DATCOM sections: body Cm-alpha by component summation; supersonic fin normal force (Sec. 4); vortex interference (Sec. 5.3); dynamic derivatives (Sec. 8) were listed but not visible. — [ADA127378](https://apps.dtic.mil/sti/pdfs/ADA127378.pdf)
- Additional candidate sources found by search but NOT opened: DTIC ADA319978, ADA220839, ADA109180, ADA171276; NTRS 19930092268, 19630003098. Treat as leads only.

### Inferences
- For a slender fuselage vehicle, the body destabilises Cn-beta roughly in proportion to volume/length and the vertical tail loses effectiveness as Mach rises (lift-curve slope falls roughly as 4/sqrt(M^2-1)), consistent with the X-2/XB-70/B-58 declines. Dorsal and ventral fins raise Cn-beta at high M (X-15 evidence is mixed: lower rudder removal helped in the one case cited). The 4/sqrt(M^2-1) relation is UNSOURCED textbook linear theory.
- Parametric model: tabulate Cn-beta = Cn-beta_body(M) + eta_v CL-alpha_v(M) S_v l_v/(S b) with a lookup for sidewash/body-shielding correction; verify against Missile DATCOM.

### Gaps
- USAF DATCOM equations for Cl-alpha, Cy-beta, Cl-beta dihedral effect and Finck supersonic tail method not retrieved.
- Clp, Cmq, Cnr formulas (strip theory/supersonic) not retrieved.

## 4. Control: roll authority, reversal, flutter, rate limits, SAS architectures

### Takeaway
The sources support the need for control-power margins and adverse-yaw awareness. Aileron reversal, flutter margins and SAS architecture were not covered by retrieved text.

### Cited Findings
- Trim should use at most 75% of control power; XB-70 saturated elevators on landing. — [AIAA 2023-3231](https://labs.engineering.asu.edu/aircraft-design/wp-content/uploads/sites/115/2023/05/AIAA-2023-3231-TGriffinGrandhi-HighSpeedSC-final-approved.pdf)
- Adverse yaw from differential aileron is 30-50% of roll yaw at supersonic speed (X-2, Orbiter). Same source.
- Time delay limits (stick-force response): 0.10 s Level 1, 0.20 s Level 2, 0.25 s Level 3. — [NASA CR-1796](https://ntrs.nasa.gov/api/citations/19860021266/downloads/19860021266.pdf)
- JSBSim has Python bindings, XML FCS definition and a pitch SAS notebook example. — [JSBSim GitHub](https://github.com/bcoconni/jsbsim)

### Inferences
- A taileron (differential all-moving tail) avoids wing aileron reversal on a thin flexible wing, and a thin low-AR wing is stiff. Roll authority from tail roll power is reduced by its small span; recommend a roll-power check at M1.3 sea level. UNSOURCED engineering judgement.
- Use a scheduled-gain pitch-rate/alpha SAS with Mach and q scheduling, plus a yaw damper; actuator bandwidth should be at least 5x the highest SAS crossover. UNSOURCED.

### Gaps
- No sourced flutter-margin or actuator rate-limit values; no altitude-hold-through-transonic architecture source retrieved.

## 5. Flight dynamics, modes, handling criteria, inertias

### Takeaway
MIL-F-8785C Level 1 limits found for a subset of criteria; radius-of-gyration ratios not found in a source. Morelli's flight inertia method and an Extra 330 subscale data point were found.

### Cited Findings
- MIL-F-8785C (via NASA CR-1796): short-period damping Cat. A/C Class IV Level 1 0.35-1.30, Level 2 0.25-2.00, Level 3 minimum 0.15; Dutch roll Level 1 Cat. A damping 0.19 (air-to-air/ground-to-air combat), 0.35 other Cat. A, minimum frequency 1.0 rad/s; roll-mode time constant Cat. A Class I/IV Level 1 1.0 s, Level 2 1.4 s (Class II/III 1.4 s, 3.0 s); spiral time to double: Level 1 12 s, Level 2 8 s, Level 3 4 s. — [NASA CR-1796](https://ntrs.nasa.gov/api/citations/19860021266/downloads/19860021266.pdf)
- MIL-F-8785C Level 3 static longitudinal instability time to double must be at least 6 s. — [DTIC ADA119421](https://apps.dtic.mil/sti/pdfs/ADA119421.pdf)
- Inertia, T-38 (9000 lb): Ix 1438, Iy 25874, Iz 26779 slug-ft^2; F-106B 29776 lb: Ix 18634, Iy 177858, Iz 191236; F-104 Iy about 56650-65000. — [NASA CR-96008](https://jsbsim.sourceforge.net/NASA_CR-96008.pdf)
- Subscale 40% Extra 330 (1.910 slug): Ix 2.964, Iy 8.776, Iz 11.716, Ixz 0.750 slug-ft^2 (ground test); k_x about 1.25, k_y 2.14, k_z 2.48 ft (computed by the fetch tool, not in paper). Inertia-from-flight estimation by equation-error with multisine inputs. — [Morelli, NTRS 20205010545](https://ntrs.nasa.gov/api/citations/20205010545/downloads/Morelli_Flight_Inertia_Paper.pdf)
- JSBSim: LGPL-2.1, nonlinear 6-DoF, XML-defined aero/FCS, Python module, Simulink S-function. — [JSBSim GitHub](https://github.com/bcoconni/jsbsim)

### Inferences
- Dimension check on T-38: k_y/length-type ratios can be derived from given I and W for any fighter, giving radius-of-gyration ratios for the parametric inertia model; the 25 kg UAV should be cross-checked by CAD mass properties (FreeCAD) rather than ratios.
- MIL-F-8785C applies as a design guide only; UAV Level 1 targets with damping above 0.35 short period, Dutch roll above 0.19-0.35 with at least 1 rad/s, spiral time to double above 12 s are reasonable starting values. 6-DOF equation set (Etkin/Nelson/Stevens-Lewis) is UNSOURCED here.

### Gaps
- MIL-F-8785C short-period frequency vs n/alpha limits, CAP, roll-performance values, and MIL-STD-1797 specifics not retrieved.
- No radius-of-gyration ratio table (Raymer/Roskam) retrieved. AeroSandbox and python-control not verified (only JSBSim fetched).

## 6. Public supersonic UAV/target-drone S&C examples

### Takeaway
Best accessible examples are the Firebee II feasibility study (CG and design Mach points, figure-only S&C data) and the Teper compilation of F-104/F-105B/F-106B/B-58/T-38 data.

### Cited Findings
- BQM-34E study (NASA CR-112323): high-speed limit follows constant q to M0.98 then constant Mach; low-speed limit uses M1.05 at sea level; design points M0.75, 0.9, 1.4. — [NASA CR-112323](https://ntrs.nasa.gov/api/citations/19730015330/downloads/19730015330.pdf)
- F-104: S 196.1 ft^2, b 21.9 ft, c 9.53 ft; Zw -0.44 (takeoff) to -1.05 (M1.9) and -3.21 (sea level, M1.36). — [NASA CR-96008](https://jsbsim.sourceforge.net/NASA_CR-96008.pdf)
- Search also surfaced F-104 flight-data candidates not opened: [NTRS 19630004010](https://ntrs.nasa.gov/api/citations/19630004010/downloads/19630004010.pdf) (fetch failed; content unverified).

### Inferences
- A full dataset for AQM-37, M-21, Hunter-Killer or X-5 is likely only in the figures of scanned reports; plan to digitise figures if needed.

### Gaps
- No S&C data found for AQM-37, M-21 or X-5; BQM-34E derivative values are in figures only. Confidence: moderate on cited numbers (OCR/scan caveats), low on all Inferences.
