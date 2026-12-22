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
::status Rev G.2 rc2c adds the ABM-1 R-lite build pack, the structure G.2 delta and the avionics firm set (23.0); layup schedules, moulds and part cards (23.1a) are still the Rev F.2 set for the 0.25 m² wing, and no G.2 drawing set, part cards or engine-installation procedure exist. This section collects the structure build instructions (layups, tooling, bonding, cure, inspection; Rev F.2), the structure DFM review and avionics installation. The whole-aircraft assembly sequence is section 23A, the test ladder is 24A.

## 23.0 Rev G.2 rc2c: build status

Rev G.2 rc2c adds four documents the build must follow, all DRAFT (2026-12-22): the **ABM-1 R-lite build pack** (afterburner thread, PR #92: module build, rig build, Gate A, Gate B, controller, nozzle Cv test, BOM), the **structure G.2 delta** (<code>BUILD_STRUCTURE.md</code> 10.7 to 10.9, 9.0), the **avionics firm set** (14.0) and the **CAD packaging study** (17.0, a fit study, not a drawing set). What does not exist: a Rev G.2 layup schedule for the 0.20 m² wing, G.2 part cards, a G.2 drawing set, and an engine-installation and hot-section procedure (still a gap, below).

**Build order for the propulsion-critical items (afterburner build pack README, layout confirmed 10:27Z).** Engine exit plane x 1.85 m, diffuser 0.15 m, burner 0.40 m (Ø127 mm untapered), nozzle 0.17 m, module ends x 2.57 m; CAD adds 2 mm tail-skin radius over x 2.05 to 2.45 m as build tolerance (drawn clearance on the flat 0.0 mm against the G.2 long OML table, +2.0 mm after that change). Configuration: 2000 K reheat, O6 (26 mm gutter plus staged fuel), 8 % rating for the dash seconds (Gate B), Cv 0.99 nozzle; fallback 2100 K with a tapered liner (+0.04 to +0.14 kg). Sequence: (1) build and weigh the module and bars, flow-test every bar and the nozzle release (module build sections 3 and 4); (2) build the throttled-inlet rig; (3) Gate A on the stock controller, then Gate B on the sacrificial engine with the own controller; (4) cold-flow nozzle Cv test (about $2.2 to 2.8 k, 2 to 3 weeks); (5) only then cut flight hardware. A bill of materials of $32.55 k ($40.7 k with contingency) covers the rig and module; Gate A is about month 9 on the stock engine controller in the Round 1 programme estimate ($43 k P50, 14 months P50).

**Structure build for G.2.** The 24-ply up-fin patch and the solid root plug, the 3-ply tank shell, the external saddle doublers at the gear ring and wing-root frames (engine-bay skin recut to casing + 8 mm), the dorsal chute-pack doubler and the buried X10 elevon servo cut-out with a 2-ply doubler (y 0.14 m, 0.8 mm clearance) are specified in 9.0; the F.2 layup cards (23.1a) are the base.

::fig pf:customengine/abm/figG3_ga.png | General arrangement of the module and engine in the G.2 tail (afterburner thread FIG G.3). | Source: customengine/abm/figG3_ga.png (PR #92)
::fig pf:customengine/abm/figs/figD3_nozzle.png | One-shot petal nozzle of the ABM-1 (dry throat 72.5 mm, wet throat 91.5 mm in the Round 1 drawing; the R-lite nozzle is Ø90 mm wet, Cv 0.99 target). | Source: customengine/abm/figs/figD3_nozzle.png (PR #92, Round 1)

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

The structure build instructions above are the F.2 text; the structure thread's Rev G.0 delta (section 10 of the same file) changes: fin attachment (24-ply patch and a load limiter in place of the 8-ply patch), a titanium spar frame at each of the two hot-module frames, a 2 mm aerogel blanket on the SS321 aft module shell, a pod cut-out corner radius of at least 10 mm with a 2-ply doubler, the slip doubler back to 4 plies, and the chute hardpoint on the x 1.85 m frame. The gear adds two external main blisters with doors (751 mm long each) and a nose-gear bay in the pod; the avionics add an engine controller, reheat pump, igniters and a nozzle actuator, and either a ventral pod or a body swell that CFD has not yet ranked. The ground-run and shutdown rules of structure section 9 (fan at 25 m/s, 60 s cool-down) apply to every run.

::open Awaiting rerun: the layup schedules, moulds and part cards of 23.1a are the F.2 set (wing 0.25 m²); the 0.20 m² wing changes every layup area and the prepreg quantity, and the Rev G part cards are not yet issued. Engine installation and hot-section procedure remain a gap (see above).
