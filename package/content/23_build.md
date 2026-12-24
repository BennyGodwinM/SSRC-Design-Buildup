---
id: build
num: 23
title: Build and assembly procedures
group: Program
status: draft
basis: mixed
blurb: Amateur-workshop layup, tooling, joints, gear and avionics installation, as written by the source threads. Gaps marked.
links: [manufacturing, structures, cad]
reqs: [R4]
---
::status Rev G.2 rc8 build status. The gear build is the wing-root gear under the d3h6 fairing (23.0b): 1.4 mm sandwich shell with ribs, wheel-well doubler and rim, joggled belt band, 16 mm tube leg with R3 lugs, and the proofs that gate it (830 N lateral, 1.0 kN lug pull, joint stiffness, 3-coupon well test). It also carries the 16-ply aft-only fin patch, the re-gauged aft skin and the avionics firm set. There is still **no Rev G.2 layup schedule for the 0.20 m² wing, no G.2 part cards and no engine-installation procedure**, and the CAD part set it would build from is the rc8 set (draft PR 138) with open revisions (17.0b, 17.0a). Bill {{rc5.bill_c01}} incl. C01. The low-speed CFD is final and the landing is recovered by the R5 elevon reflex (flight code), so the fairing mould is no longer held for landing; it is still cut from a faceted shape until a lofted STEP is issued. The ABM-1 R-lite build pack and the structure G.2 delta of 23.0 (rc2c) are DRAFT. Layup schedules, moulds and part cards (23.1a) are the Rev F.2 set for the 0.25 m² wing. Whole-aircraft assembly is section 23A, the test ladder 24A. This section collects the structure build instructions (layups, tooling, bonding, cure, inspection; Rev F.2), the structure DFM review and avionics installation.

## 23.0 Rev G.2 rc2c: build status

Rev G.2 rc2c adds four documents the build must follow, all DRAFT (2026-12-22): the **ABM-1 R-lite build pack** (afterburner thread, PR #92: module build, rig build, Gate A, Gate B, controller, nozzle Cv test, BOM), the **structure G.2 delta** (<code>BUILD_STRUCTURE.md</code> 10.7 to 10.9, 9.0), the **avionics firm set** (14.0) and the **CAD packaging study** (17.0, a fit study, not a drawing set). What does not exist: a Rev G.2 layup schedule for the 0.20 m² wing, G.2 part cards, a G.2 drawing set, and an engine-installation and hot-section procedure (still a gap, below).

**Build order for the propulsion-critical items (afterburner build pack README, layout confirmed 10:27Z).** Engine exit plane x 1.85 m, diffuser 0.15 m, burner 0.40 m (Ø127 mm untapered), nozzle 0.17 m, module ends x 2.57 m; CAD adds 2 mm tail-skin radius over x 2.05 to 2.45 m as build tolerance (drawn clearance on the flat 0.0 mm against the G.2 long OML table, +2.0 mm after that change). Configuration: 2000 K reheat, O6 (26 mm gutter plus staged fuel), 8 % rating for the dash seconds (Gate B), Cv 0.99 nozzle; fallback 2100 K with a tapered liner (+0.04 to +0.14 kg). Sequence: (1) build and weigh the module and bars, flow-test every bar and the nozzle release (module build sections 3 and 4); (2) build the throttled-inlet rig; (3) Gate A on the stock controller, then Gate B on the sacrificial engine with the own controller; (4) cold-flow nozzle Cv test (about $2.2 to 2.8 k, 2 to 3 weeks); (5) only then cut flight hardware. A bill of materials of $32.55 k ($40.7 k with contingency) covers the rig and module; Gate A is about month 9 on the stock engine controller in the Round 1 programme estimate ($43 k P50, 14 months P50).

**Structure build for G.2.** The 24-ply up-fin patch and the solid root plug, the 3-ply tank shell, the external saddle doublers at the gear ring and wing-root frames (engine-bay skin recut to casing + 8 mm), the dorsal chute-pack doubler and the buried X10 elevon servo cut-out with a 2-ply doubler (y 0.14 m, 0.8 mm clearance) are specified in 9.0; the F.2 layup cards (23.1a) are the base.

::fig pf:customengine/abm/figG3_ga.png | General arrangement of the module and engine in the G.2 tail (afterburner thread FIG G.3). | Source: customengine/abm/figG3_ga.png (PR #92)
::fig pf:customengine/abm/figs/figD3_nozzle.png | One-shot petal nozzle of the ABM-1 (dry throat 72.5 mm, wet throat 91.5 mm in the Round 1 drawing; the R-lite nozzle is Ø90 mm wet, Cv 0.99 target). | Source: customengine/abm/figs/figD3_nozzle.png (PR #92, Round 1)

## 23.0b Rev G.2 rc8: build additions since rc2c

Sources: <code>docs/revG/REV_G2_RC8_GEAR.md</code>, <code>structure_rc8/REV_G2_RC8_WINGROOT_STRUCTURE.md</code> (PR #124), <code>cadasm/g2/part_set_rc8/REPORT_RC8_PART_SET.md</code> (draft PR 138), <code>gear_f</code> mechanism report (PR #123), <code>structure_wellfe/WELL_FE_REPORT.md</code>, <code>cadasm/g2/REPORT_GEAR_D3.md</code>, <code>REPORT_PIVOT.md</code>, <code>REPORT_RIB_WELL.md</code>, <code>REV_G2_RC6.md</code>, <code>REV_G2_RC7.md</code>, <code>avionics_f/G2_RC6_AVIONICS.md</code>. Hand-typed. Bill {{rc5.bill_c01}} incl. C01; fuel load {{g2c.tank}}.

**Order of work at rc8.**
1. *Weigh the engine on receipt.* The bill books 5.00 kg for the P550 (datasheet 4.9 kg incl. ECU, pump, two solenoids, filter, spark, EGT probe, plus 0.10 kg tolerance); the GL variant is 5.305 kg (+0.305 kg, about −10 points of P(≤ 25 kg)). Check the variant on the order before anything is built around it.
2. *Wheel-well coupons before root panels are cut.* Three root-panel coupons, 0.37 × 0.30 m, four-point bending to 125 N·m plus 600 N shear, with the 56 mm **round** hole, the 12-ply doubler and the 24 mm 6-ply rim; record strain at 2 mm from the well corner, pass below 0.55 × 7,600 microstrain. A fail means 18 plies (+0.039 kg both sides); belly stowage was dropped in rc8 and is no longer the fallback. The CAD doubler MG-117 is drawn square 110 × 120 mm with a square hole in the rc6 set: build to the round-hole drawing once CAD issues it.
3. *Fuselage tool with the belt-band joggle* at x 1.74 m: 20 mm wide, 0.8 mm deep groove with 4 mm ramps (11°), the 0.4 mm laminate following the step; the band (7075 or Ti, bonded with 0.2 mm DP460) is flush. Saddle hat and doubler footprint at least 100 × 80 mm; pivot standoff 8 mm.
4. *Gear d3h6 assembly* follows the rc8 gear sheet D-RC8-GEAR-01 and the d3 kinematics sheets D-G2-GEAR-01 to 03 (the d3 sheets show the 18 mm leg and 8 mm axis of rc7, so use them for sequence and swing only): down-lock hard stop MG-113 and the over-centre toggle, PTFE-bronze bushings spaced at least 0.12 m (breakout test), clearances at least 3 mm vertical each side, 3 mm fore-aft, 4 mm to the spars, brake stop before retract. rc8 leg: 7075-T6 tube 16 × 1.5 mm (hard-anodised), 10 mm Ti-6Al-4V rod with gland insert, strut MG-106 (needs 0.5 mm relief at its pivot end), pedestal MG-110 50 × 50 × 8 mm with R3 lug bosses on 4 mm pins, pivot axis 7 mm over the skin, hole position and radius ±0.1 mm, bonded 0.2 mm PTFE or Kapton wear strip along the stowed path, uplock preload. Proofs before first flight, none run yet: **830 N lateral at the axle** (strut MG-106 load path), **1.0 kN lug pull** on each lug, joint stiffness above 40 N/mm (47 to 52 N/mm calculated against 32 required; first leg is measured), oval-tube buckling test T19 (the oval leg was dropped, so check what T19 now covers), saddle band 10:1 ramp. Servo torque 4.1 against 4 N·m is a bench item.
4a. *Fairing shell d3h6*: 1.4 mm sandwich (0.51 kg/m²), 591 cm² per side, 5 ribs per side cut around the stowed hardware, 8 mm bonded flange, wheel door and leg-slot door. Check the fit on the real part against the CAD clearances before bonding: housing 0.35, pedestal 0.58, wheel 0.89 and strut 0.93 mm are under the 1.0 mm rule, so shell position and thickness are the tolerance to hold; local 1 mm aerogel relief under the 100 × 80 mm doubler. The saddle and band lie 0.3 to 1.5 mm proud of the teardrop and the drag booking carries +2 N for them. The shell mould follows the CAD faceted shape until a lofted STEP is issued. The low-speed CFD is final; the mould is cut from this faceted shape until a lofted STEP is issued.
5. *Fin*: 235 mm straight fin with an aft-only 16-ply patch from y 0.15 m; rc8 has no rudders (elevon yaw damper), so the aft-32 % split of rc6 is not built.
6. *Aft skin*: Ti-6Al-4V 0.30 mm over x 1.85 to 2.45 m, IN625 0.25 mm over the last 0.12 m, rings at x 2.15, 2.30 and 2.45 m, fixed at x 2.00 m and free at the tail.
7. *Avionics* (rc6.1 firm set, 14.0a): FPV blister at x 0.99 m, engine-controller boards ahead of the engine face (x 1.30 to 1.43 m), air-data nodes at the nose (x 0.10 to 0.20 m), three separate 8 V rails, gear controller J33 on its own rail.
8. *Weighing plan for the mass recovery*: the 0.707 kg booked in G23 is each checked against a source, not against a weighed part; weigh every sub-assembly against the bill row (aft skin, engine group, rim caps absent, tailpipe sleeve) and report P01 and P08 first, because replacing ASSUMED rows by weighed parts is the largest lever on P(≤ 25 kg) after the fuel row.

::fig pf:cadasm/g2/oml3d/gear_d3/D-G2-GEAR-03_assembly.pdf | Gear d3 assembly sequence sheet D-G2-GEAR-03 (gear CAD thread, rc7 leg; sequence only, rc8 dimensions are in 4 above). | Source: cadasm/g2/oml3d/gear_d3/D-G2-GEAR-03_assembly.pdf (REPORT_GEAR_D3.md, PR #96)
::fig pf:cadasm/g2/oml3d/gear_d3/gear_d3_fig1.png | Gear d3 pivot, leg and stowed wheel in the wing root (rc7 geometry; the d3h6 fairing and 16 mm leg of rc8 differ in detail). | Source: cadasm/g2/oml3d/gear_d3/gear_d3_fig1.png (REPORT_GEAR_D3.md)

**Not available yet.** A Rev G.2 layup schedule, part cards for the 202-part rc8 set, a hatch part for the chute pack (it pierces shells Z3 and Z4), the fixed elevon servo bay (the outboard servo does not fit the outboard panel), an engine-installation and hot-section procedure, a lofted fairing STEP, and the 0.5 mm strut relief and doubler blanket relief in the full assembly. The CAD thread is revising these (17.0a to 17.0c). Other open build items: MR1 duct leak coupon (+0.11 kg if it fails), GL engine variant (+0.305 kg, unbooked), servo back-drive test, ABM-1 petals unproven, dead-stick pattern is a flight-code item, not a build item.

::md pf:cadasm/g2/part_set_rc8/REPORT_RC8_PART_SET.md | rc8 part set, d3h6 gear fit and interference (CAD thread, draft PR 138)
::md pf:cadasm/g2/REPORT_GEAR_D3.md | gear d3 parts, sheets and checks (CAD thread, PR #96; rc7 leg)
::md pf:cadasm/g2/REPORT_PIVOT.md | gear pivot against the engine casing (CAD thread, round 2)
::md pf:cadasm/g2/REPORT_RIB_WELL.md | rib 1 and the wheel pocket (CAD thread, round 2)
::md pf:structure_wellfe/WELL_FE_REPORT.md | wheel-well converged sub-model and pivot checks (structure thread 4)

## 23.0a ABM-1 R-lite module build (afterburner build pack, DRAFT)

::md pf:customengine/abm/buildpack/10_MODULE_BUILD.md | ABM-1 module build (PR #92)
::md pf:customengine/abm/buildpack/20_RIG_BUILD.md | throttled-inlet rig build (PR #92)
::md pf:customengine/abm/buildpack/30_GATE_A.md | Gate A burner test procedure (PR #92)
::md pf:customengine/abm/buildpack/40_GATE_B.md | Gate B rating test procedure (PR #92)
::md pf:customengine/abm/buildpack/70_NOZZLE_CV_TEST.md | cold-flow nozzle Cv test (PR #92)

## 23.1 Structure: amateur-workshop review (F.2 text; G.2 delta in 23.0 and 9.0)

The structure workstream reviewed each lever and part for processes available to an amateur: hand layup, vacuum bagging, prepreg in a home oven, hot-wire foam, waterjet or hobby CNC, and 3D printing, with no autoclave.

::md struct:structlight/DFM.md | structure DFM review (PR #76)
::md struct:structlight/LEVERS.md | structural lever list (PR #76)

## 23.1a Build-ready structure instructions (Rev F.2 text, with the Rev G.0 and G.2 deltas in its sections 10.1 to 10.9)

::md struct:structbuild/BUILD_STRUCTURE.md | structure build instructions (PR #76, structbuild/)

## 23.2 Avionics installation (F.2 packaging and wiring; G.2 firm set in 14.0)

::md avi:avionics_f/PACKAGING.md | pod packaging (PR #78)
::md avi:avionics_f/WIRING.md | wiring (PR #78)
::md pf:avionics_f/G2_AVIONICS_FIRM.md | Rev G.2 firm avionics set (avionics thread, DRAFT REV A)

::open GAP: engine installation and hot-section procedure beyond the rig installation notes.

## 23.3 Rev G.0 changes to the build (summary, sources in 9.13, 13.6 and 14.8 to 14.9; G.2 changes in 23.0)

The structure build instructions above are the F.2 text; the structure thread's Rev G.0 delta (section 10 of the same file) changes: fin attachment (24-ply patch and a load limiter in place of the 8-ply patch), a titanium spar frame at each of the two hot-module frames, a 2 mm aerogel blanket on the SS321 aft module shell, a pod cut-out corner radius of at least 10 mm with a 2-ply doubler, the slip doubler back to 4 plies, and the chute hardpoint on the x 1.85 m frame. The gear then added two external main blisters with doors (751 mm long each) and a nose-gear bay in the pod (history; rc8 uses the wing-root d3h6 fairing); the avionics add an engine controller, reheat pump, igniters and a nozzle actuator, and either a ventral pod or a body swell that CFD has not yet ranked. The ground-run and shutdown rules of structure section 9 (fan at 25 m/s, 60 s cool-down) apply to every run.

::open Awaiting rerun: the layup schedules, moulds and part cards of 23.1a are the F.2 set (wing 0.25 m²); the 0.20 m² wing changes every layup area and the prepreg quantity, and the Rev G part cards are not yet issued. Engine installation and hot-section procedure remain a gap (see above).
