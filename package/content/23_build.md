---
id: build
num: 23
title: Build and assembly procedures
group: Program
status: draft
basis: F2
blurb: Amateur-workshop layup, tooling, joints, gear and avionics installation, as written by the source threads. Gaps marked.
links: [manufacturing, structures, cad]
reqs: [R4]
---
::status This section collects the structure build instructions (layups, tooling, bonding, cure, inspection; Rev F.2), the structure DFM review and avionics installation. The whole-aircraft assembly sequence is section 23A, the test ladder is 24A.

## 23.1 Structure: amateur-workshop review

The structure workstream reviewed each lever and part for processes available to an amateur: hand layup, vacuum bagging, prepreg in a home oven, hot-wire foam, waterjet or hobby CNC, and 3D printing, with no autoclave.

::md struct:structlight/DFM.md | structure DFM review (PR #76)
::md struct:structlight/LEVERS.md | structural lever list (PR #76)

## 23.1a Build-ready structure instructions (Rev F.2)

::md struct:structbuild/BUILD_STRUCTURE.md | structure build instructions (PR #76, structbuild/)

## 23.2 Avionics installation

::md avi:avionics_f/PACKAGING.md | pod packaging (PR #78)
::md avi:avionics_f/WIRING.md | wiring (PR #78)

::open GAP: engine installation and hot-section procedure beyond the rig installation notes.

## 23.3 Rev G changes to the build (summary, sources in 9.13, 13.6 and 14.8 to 14.9)

The structure build instructions above are the F.2 text; the structure thread's Rev G.0 delta (section 10 of the same file) changes: fin attachment (24-ply patch and a load limiter in place of the 8-ply patch), a titanium spar frame at each of the two hot-module frames, a 2 mm aerogel blanket on the SS321 aft module shell, a pod cut-out corner radius of at least 10 mm with a 2-ply doubler, the slip doubler back to 4 plies, and the chute hardpoint on the x 1.85 m frame. The gear adds two external main blisters with doors (751 mm long each) and a nose-gear bay in the pod; the avionics add an engine controller, reheat pump, igniters and a nozzle actuator, and either a ventral pod or a body swell that CFD has not yet ranked. The ground-run and shutdown rules of structure section 9 (fan at 25 m/s, 60 s cool-down) apply to every run.

::open Awaiting rerun: the layup schedules, moulds and part cards of 23.1a are the F.2 set (wing 0.25 m²); the 0.20 m² wing changes every layup area and the prepreg quantity, and the Rev G part cards are not yet issued. Engine installation and hot-section procedure remain a gap (see above).
