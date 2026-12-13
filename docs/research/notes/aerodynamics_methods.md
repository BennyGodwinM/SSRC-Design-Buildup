# Aerodynamic methods for small slender aircraft at M0.8-1.3

Confidence tags: [H] read directly from a fetched page; [M] fetched but the page's text extraction was garbled or secondary; [L] search listing only (title seen, content not read). Equations that fetched pages dropped are listed under Gaps, not asserted.

## 1. Supersonic area rule, wave drag, Raymer/Korn interpolation

### Takeaway
Slender-body wave drag depends on the second derivative of the area distribution S(x). Sears-Haack gives CDA = 9*pi^2*R^2/(2 L^2) = 128 V^2/(pi L^4). Raymer's transonic shape and Korn's equation are implemented in a free library (AeroSandbox) that cites Raymer 12.5.10 and Mason ch. 7. I could not read Raymer's text itself, so E_WD equation numbers (12.46-12.50) are unverified.

### Cited Findings
- Sears-Haack is the minimum-wave-drag closed-ended slender body for given length and volume. Wave drag scales with the square of the second derivative of the area distribution. It is valid only for L >> 2 R_max. [H] — [Wikipedia: Sears-Haack body](https://en.wikipedia.org/wiki/Sears%E2%80%93Haack_body)
- Sears-Haack drag area from max radius R and length L: CDA = 9 pi^2 R^2 / (2 L^2). From volume V: CDA = 128 V^2 / (pi L^4). Assumes linearized (Prandtl-Glauert) flow, so it is independent of Mach number. [H, code docstring] — [AeroSandbox transonic/inviscid module source](https://aerosandbox.readthedocs.io/en/master/_modules/aerosandbox/library/aerodynamics/transonic.html)
- Korn: M_dd = kappa_A/cos(L) - (t/c)/cos^2(L) - |Cl|/(10 cos^3(L)); M_crit = M_dd - (0.1/80)^(1/3); CD_wave = 20 (M - M_crit)^4 for M > M_crit. Attributed to Mason, Configuration Aerodynamics, Sect. 7.5.2. [H] — [AeroSandbox source](https://aerosandbox.readthedocs.io/en/master/_modules/aerosandbox/library/aerodynamics/transonic.html)
- Raymer/Mason blend (`approximate_CD_wave`): CD_wave is scaled to its Mach 1.2 value; 20(M-Mcrit)^4 up to M_dd; cubic Hermite patches M_dd to 1.05 and 1.05 to 1.2; blend to 0.8x above 1.2. Peak is about 1.23x the Mach 1.2 reference at M = 1.10, asymptote 0.80x "as empirically stated by Raymer". Cites Raymer Sect. 12.5.10 and Mason Eq. 7-8, based on Lock's shape from Hilton (1952). Stated validity about Mach 0 to 2-3. [H] — [AeroSandbox source](https://aerosandbox.readthedocs.io/en/master/_modules/aerosandbox/library/aerodynamics/transonic.html)
- Mason's notes: Eq. 10-2 is slender-body wave drag in terms of S(x), with no Mach number. Eqs. 10-3/10-4 give the von Karman ogive (open base) minimum drag. Eqs. 10-5/10-6 give Sears-Haack. A body minimized for given max area has 11% less drag than one for given volume. Rule of thumb "19/(l/d)^2" versus Sears-Haack 11.1 (the page excerpt does not say what quantity these multiply). [M, equation bodies dropped] — [Mason, Config Aero supersonic notes](https://archive.aoe.vt.edu/mason/Mason_f/ConfigAeroSupersonicNotes.pdf)
- Mason: "flattened-out" planar volumes can cut wave drag substantially versus axisymmetric volume (Kuchemann, Fig. 10-19). [M] — same source.
- Harris wave drag program (NASA TM X-947) is free via Carmichael's PDAS site; Eminton's method finds the interpolating area curve that minimizes wave drag, which suppresses interpolation noise; Harris uses "Craidon input" and subtracts inlet capture area. [M] — [Mason notes](https://archive.aoe.vt.edu/mason/Mason_f/ConfigAeroSupersonicNotes.pdf)
- Mason's Harris validation: l/d=10 body of revolution "reasonably good" at moderate Mach; Squire wing trend right below M~2.2 but overpredicts; HSCT at M2.4, CL=0.082: 79.2 counts (PNS), 78.9 (Euler+Cf), 77.1 (linear theory+Cf), Harris within 2 counts of CFD. [M] — [Mason notes](https://archive.aoe.vt.edu/mason/Mason_f/ConfigAeroSupersonicNotes.pdf)
- Mach-cut: the Mach-cut method in Mason's text is not given as a formula; only the beta = sqrt(M^2-1) definition. Patents describe Mach-weighted area ruling but I did not read them. [L] — [US 6,942,178](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6942178)

## 2. Skin friction, form factors, roughness

### Takeaway
Van Driest II with a reference-temperature laminar branch is available in Mason's appendix; the page gives form factors FF = 1+1.8(t/c)+50(t/c)^4 (wings) and 1+1.5(d/l)^1.5+50(d/l)^3 (bodies). Roughness cutoff Reynolds number and excrescence fractions were not found in any source I could read.

### Cited Findings
- Laminar: T*/Te ~ 0.5 + 0.039 Me^2 + 0.5 Tw/Te; Cf = 0.664 C*/sqrt(Rex). [M, reconstructed from garbled text] — [Mason App D](https://archive.aoe.vt.edu/mason/Mason_f/CAtxtAppD5.pdf)
- Turbulent van Driest II: r=0.88, effective Reynolds Rex* = Fx*Rex with Fx = F_theta*Fc; solve .242/sqrt(CF) = log10(Rex*CF) iteratively, starting from CF0 = 0.074/Rex^0.2. [M] — [Mason App D](https://archive.aoe.vt.edu/mason/Mason_f/CAtxtAppD5.pdf)
- Transition blend: CF = CFturb(ReL) - (xc/L)[CFturb(Rec) - CFlam(Rec)]. [M] — same source.
- Form factors as above (p. D-36). [M] — same source.
- Datcom-derived power-law fits Cf = A Re^B: M0 A=0.0391 B=-0.157; M0.9 0.0376/-0.159; M1.0 0.0381/-0.161; M1.5 0.0371/-0.164; M2.0 0.0329/-0.162 (R^2 ~0.994-0.998). Page notes the nearest tabulated Mach is used. [H] — [AeroToolbox skin friction](https://aerotoolbox.com/skin-friction/)

## 3. Lift and drag due to lift of low-aspect-ratio wings

### Takeaway
Linear supersonic theory gives CL_alpha scaled by beta = sqrt(M^2-1) and by m = beta*cot(sweep_LE). Leading-edge suction is bounded between 0% and 100% branches; subsonic edges favor suction, supersonic edges do not. Polhamus' analogy (NASA TN D-3767) is the standard vortex-lift method for sharp-edge deltas, but I could only confirm the document exists.

### Cited Findings
- Mason: arrow-wing lift slope Eq. 10-16 (subsonic LE, uses complete elliptic integral E(k)), Eq. 10-17 (supersonic LE); plotted as beta*CL_alpha versus m. [M] — [Mason notes](https://archive.aoe.vt.edu/mason/Mason_f/ConfigAeroSupersonicNotes.pdf)
- Mason: drag due to lift Eq. 10-18 contains a leading-edge thrust term T, zero for supersonic edges; Fig. 10-27 plots dCD/(beta*CL^2) versus m for 0% and 100% suction. Cambering can recover an effect equivalent to full suction, though only part of predicted suction is attainable. SC3 demonstration wing at CL=0.4: 21% lower drag due to lift than the envelope. [M] — same source.
- Polhamus, NASA TN D-3767 (Dec 1966), "A concept of the vortex lift of sharp-edge delta wings based on a leading-edge-suction analogy." [H for existence; equations not read] — [NTRS 19670003842](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/19670003842.pdf)

## 4. Base, boattail, inlet drag

### Takeaway
Base drag is separate from wave drag and must be added; one flight dataset gives boattail/nose drag at M1.4 with theory comparisons. No inlet cowl/spillage source was read.

### Cited Findings
- Mason: wave drag is nearly linear in base-area ratio (Eq. 10-12); base drag is excluded from wave drag; assume zero when the base is an exhaust nozzle. [M] — [Mason notes](https://archive.aoe.vt.edu/mason/Mason_f/ConfigAeroSupersonicNotes.pdf)
- NACA RM L51L03 (Stoney, 1952): fin-stabilized parabolic body, fineness 8.91, max diameter at 80% length, base area 19.1% of frontal; M0.6-1.9; Re 15-70 million. At M1.4 nose/boattail/total CD: experiment -0.006/0.157/0.151; method of characteristics 0.015/0.134/0.149; von Karman-Moore 0.027/0.184/0.211 (slender-body theory overpredicts boattail drag by about 40%). Base drag only in a figure. [H] — [NTRS 19930087950](https://ntrs.nasa.gov/api/citations/19930087950/downloads/19930087950.pdf)
- Hitchcock, BRL MR 546 (1951): missile CD = wave + base + friction + interference; base-pressure fit valid M1-4, source data about M1.2-3.8. Example at M3.0 (75/32 mm shell): body wave 0.031, body base 0.0226, fin wave 0.0095, fin base 0.0142. Scan noisy. [M] — [DTIC AD0802065](https://apps.dtic.mil/sti/pdfs/AD0802065.pdf)

## 5. Validation datasets

### Takeaway
Whitcomb RM L53I15a and Holdaway RM A54F22 give transonic area-rule validation with numbers. I found no small supersonic UAV/target drag buildup (GQM, BQM-34) or Missile DATCOM document that I could read.

### Cited Findings
- Whitcomb RM L53I15a (1953): near M1.03 drag rise of thin wing-bodies matches equivalent bodies of revolution (one swept airplane an exception). Indentation removed about 90% of drag rise on a 6%-thick 45-deg swept wing-body at M1.00-1.05. A 4%-thick 60-deg delta wing-body benefited, but stayed above body-alone. Fuselage extension of about 8% on a 60-deg delta cut drag rise. At M1.4-2.0 indentation had little effect on the swept configuration. Design for M1.4 gave more supersonic benefit than design for M1.0. [H] — [NTRS 20050019402](https://ntrs.nasa.gov/api/citations/20050019402/downloads/20050019402.pdf)
- Holdaway NACA RM A54F22 (1954): free-fall models, M0.84-1.15, wing AR 3.1, taper 0.39, 3% thick, fuselage fineness 12.4; Re 6-14 million. Predictions were generally within 20% of measurement at M1.02-1.14 (max 23.7%), but poor at M1.00, underpredicting benefit by about 0.001-0.002 CD. Balance accuracy +/-0.0004 at M1.00. [H] — [NTRS 19930093744](https://ntrs.nasa.gov/api/citations/19930093744/downloads/19930093744.pdf)
- Candidate datasets seen in search listings but not read: [NTRS 19930088265](https://ntrs.nasa.gov/api/citations/19930088265/downloads/19930088265.pdf), [19930087423](https://ntrs.nasa.gov/api/citations/19930087423/downloads/19930087423.pdf), [19930087914](https://ntrs.nasa.gov/api/citations/19930087914/downloads/19930087914.pdf), [DTIC ADA199695](https://apps.dtic.mil/sti/tr/pdf/ADA199695.pdf). [L]

## 6. Free tools

### Takeaway
VSPAERO's VLM has a linearized supersonic extension that is not valid transonically; the developer points to VORLAX and PANAIR for supersonic work. Nothing found on SU2, Cart3D, or AVL limits.

### Cited Findings
- Rob McDonald (OpenVSP): VSPAERO VLM mode "should do" a Mach 2 delta wing; its supersonic extension is "not valid in the transonic region, but is valid for fully supersonic flow." VORLAX and PANAIR suggested as alternatives. [H, forum] — [OpenVSP Google Group](https://groups.google.com/g/openvsp/c/OuT8P7ZLGUg)
- VSPAERO is a potential-flow tool with thin-surface VLM, thick-surface panel and hybrid modes. [H] — [NASA OpenVSP/VSPAERO basics](https://www.nasa.gov/reference/openvsp-vspaero-basics)

## Inferences
- For a parametric model at M0.8-1.3, an AeroSandbox-style stack is reasonable: Korn/Lock subsonic rise, a Sears-Haack-times-E_WD reference at M1.2, Hermite blend through M1.05-1.2. This is the same shape Raymer's text describes per the library docstring.
- Because Holdaway's theory missed M1.00 by 0.001-0.002 CD, budget a margin of that size (about 10-20 counts) around M1.0 on any slender-body prediction.
- VSPAERO cannot be trusted for M0.9-1.1; use it only at M>=1.2 or for stability derivatives, and use Euler CFD for transonic checks.
- Stoney's M1.4 case suggests von Karman-Moore boattail drag can run roughly 35-40% high versus experiment.

## Gaps
- Raymer text itself: E_WD formula (eqs 12.46-12.50), the "1 - 0.386(M-1.2)^0.57" style supersonic correction, and typical E_WD values (recalled values near 1.8-2.2 for supersonic aircraft are unverified). Not found online in readable form.
- Exact Sears-Haack/von Karman/Ward/Lighthill formulas as typeset; fetched pages dropped equation bodies. Von Karman ogive CDA expression not obtained.
- Mach-cut and Eminton formulae; Ward/Lighthill integral form.
- Roughness cutoff Reynolds number (Re_cutoff vs l/k) for printed/composite surfaces, and excrescence/interference drag fractions: no readable source.
- Supersonic lift-slope closed forms (4/beta, pi*AR/2 slender), Polhamus equations: bodies not read.
- Inlet cowl drag and spillage: no source found.
- Missile DATCOM manual, GQM/BQM-34/other Mach 1.2 target drag data: not found.
- SU2, Cart3D availability/limits, AVL supersonic limits (AVL uses Prandtl-Glauert, so invalid at M>1, but unsourced here): not researched.
- Search budget (about 19 calls) was spent; the TU Delft file and the Mason Hypersonic/supersonic presentations, plus NTRS 19660027086 (wing nonlinear supersonic estimates), are the best next fetches.
