# CAD assembly and drawing set (threads "Build CAD assembly and drawing set", then "Model Rev G in CAD")
Branch claude/project-thread-u0tt57, draft PR #77 (base claude/project-thread-u3c10t). Everything in `cadasm/`; one small edit in `src/ssrc/master/interface.py` (reads `params/ssrc1_rev$SSRC_REV.json`).

## Run (repo root)
`SSRC_REV=G python3 -m cadasm.build` (default SSRC_REV is F2 in cadasm/ctx.py; E, F, F2, G all load). Flags `--no-step --no-drawings --no-interf`. Needs `pip install cadquery matplotlib pypdf`. About 3 min for parts, up to 10-15 min for the interference check, 2 min drawings.
It regenerates `geom/ssrc_master.json` first, so a params change flows to every part and sheet.
Outputs in `cadasm/out/`: `model.json` (inventory, mass vs bill, interferences), `step/` (STEP per part + assembly), `drawings/D-xxx.pdf`, `SSRC1_RevE_Drawing_Set.pdf` (bookmarked), `cots_register.csv`, `drawing_index.json`.

## Parametric inputs not in the params file
- `cadasm/stations.json`: main-gear x override and canard pivot fraction. Edit when the rotation fix moves the gear.
- `cadasm/inputs/gear_cad_input.json`: copy of the gear thread's `gear_f/cad_input.json` (F.1/F.2 gear: ER-200 retracts, oleo struts, blisters, chute canister, hardpoint, pod keep-out). Replace with the G.0 gear input (ER-150) when published. Positions there are absolute x values: main x from the file overrides; for G.0 set `xm_override` or update the file.
- Avionics layout: `avionics_f/out/packaging.json` (pod x, width, proud heights) plus item sizes in `p_sys.avionics` (ASSUMED sizes, COTS dims not in sources).
- Engine: `master.engine` (face, exit, casing radius from the master). G.0 uses a P550 with an afterburner module, casing radius 0.0875 m: the engine solid is the master envelope; the reheat duct and two-position nozzle are NOT modelled (no geometry in the repo yet, see /mnt/project-files/customengine/p550/).

## Layout
ctx.py, geo.py (Part with sourcing/pn/process/alt fields), cots.py (rule table: COTS with vendor PN, STOCK-cut, CUSTOM + process + COTS alternative; references structlight/DFM.md), p_fuselage.py, p_aero.py (wing per wingstruct rework: box 0-62 %, 2 pivoting 38 % panels per side split by the tip-fin slot, 8 ribs, 4 pins per side; canard; tip fins), p_sys.py (gear, root frames, avionics pod/servos, doors), checks.py, hlr.py, sheet.py, drawings.py.
Sheets: D-000 index, D-001 GA, D-002 three-view, D-003 inboard, D-004/5 station cuts, D-006 mass (vs bom.py and vs Rev F budget), D-007 gaps/fit/interference, D-008 COTS register, D-110..190 assemblies, D-2xx one per part (L hand = mirror).

## Pitfalls found
- OCC boolean on coincident faces (skin vs its foam core) took 209 s: those pairs are exempt (`_laminate_pair`). A worker pool with killed workers deadlocks the queue: the check now forks one child per pair with a 25 s kill.
- `Shape.cut(*tools)` and cutting with a Compound of overlapping tools silently does nothing: fuse the tools, then one cut.
- HLR: use `HLRBRep_PolyAlgo` (the exact algo gave no silhouettes on revolved shells).
- Wing structure thread changed after E.6 (pivot 75 %, rear spar 62 %, slot 0.214-0.228 m): Ctx reads wingstruct/params_ws.json, not the old keys.

## Known fit problems / gaps (F.2 build; check model.json and D-007 for the current list)
- Avionics: pod and annulus too shallow for 21700 packs and FC stack; packs hit the fuel bladders; engine pack (4S1P) has no space.
- Wing servos (HV70 20 mm min dimension) thicker than the wing at their stations.
- Wing root frames cannot be 3 mm in the engine bay: 2-3 mm left between blanket and skin (flange-only doubler modelled).
- Nose gear bay overlaps the first fuel compartment (x 0.30-0.34); pod x 0.40-0.92 sits under the fuel bay.
- No geometry: dorsal FPV fairing size, hardpoints other than doublers, wing-root bolts/lugs, joints PR #41 hardware, longerons, fuel hopper/feed line, 8 V buck, retract controller, reheat duct and nozzle (G.0).
- Amateur workshop (structlight/DFM.md): aft tubes 0.25-0.4 mm (outsource laser-welded blank), Ti mount rings (job-shop machined), fuel bladders (bought), 120 g/m2 prepreg not available (use 150 g/m2): flagged per part in the COTS register process column.
- Sheet layout not yet reviewed visually after the F.2 changes (fonts are DejaVu, IBM Plex not installed).
- OpenVSP model not regenerated (no binary): `python3 -m ssrc.master.build_all` where OpenVSP exists; it reads the same master.

## F.2 final build result (2026-12-22)
`SSRC_REV=F2 python3 -m cadasm.build`: 133 parts, 104 sheets, 543 pairs tested, 1226 s. Interference check now runs serially in-process (forked OCC workers deadlocked). 128 pairs report overlap; 30 are >= 1 cm3, 2 are undecided (volume -1). Largest: FUS-102 vs FUL-102 (1.5 L, fuselage Z2 shell vs fuel bladder 2: check whether the shell is modelled solid there), INL-102 vs AVN-PKE 86 cm3, FUL-102/103 vs the battery packs ~40 cm3. These are the real F.2 fit conflicts. Not run on G.0 (successor "Model Rev G in CAD" does that). OpenVSP not regenerated (no binary). Sheet layouts not visually reviewed since the F.2 changes.


## Rev G.0 (thread "Model Rev G in CAD", 2026-12-22)
`SSRC_REV=G python3 -m cadasm.build` builds G.0 (139 parts); outputs go to cadasm/out, copy them to `cadasm/out_g0/` (cadasm/out keeps F.2). Findings and numbers: `cadasm/G0_FIT_REPORT.md`. Copies and the CFD outer mould line: /mnt/project-files/cadasm_g0/ (oml/ has STEP and STL per body).
- `p_g0.py`: ABM-1 reheat module `RHT-1xx` (inputs/abm1_geometry.json = customengine/abm/out/geometry.json, starts at engine exit x 1.85), main gear ogive fairings GER-501/502, nose gear folding aft GER-301/302/403/504, avionics boxes in the swell annulus, FPV blister x 1.10, fit tables in model.json key `g0`. Gear inputs now G.0 (`inputs/gear_cad_input.json`, `inputs/gear_fairings_G0.json`, xm_override 1.67).
- Swell B' (+30 mm, ctx.py, inputs/g0_swell.json) was CANCELLED by the coordinator (area rule +69-84 N). `G0_SWELL_DR=0.02` changes its height; `G0_OPT=fwd` moves engine and module 0.07 m forward and fills the tail (out_g0/tail_option_fwd.json; inlet diffuser not re-cut). `g0_alt/nofswell_layout.py` is the no-swell study.
- Wall rule: master OML = max(knots, duct radius + 8 mm wall) (interface.py OML_RULES), so the 8 mm gap is a design allowance, not free space. Agreed net wall 2 mm (0.5 skin, 0.25 bladder, 1.25 clearance) plus 1.6 mm bump x 0.3-1.4 m.
- checks.py interference is serial in-process with a SIGALRM per pair (INTF_TIMEOUT s): the forked pool deadlocked here. About 13 min.
- Open: G.2 packaging (avionics layout L: dorsal 21700 cell spine, boards inside x 0.20-0.50 m, buried elevon servos, 127 mm afterburner in fuller tail) is for the successor thread "Model Rev G.2 packaging in CAD". Interferences left in G.0: chute canister vs ABM-1 blanket 47 cm3, Z6 shell vs blanket 19 cm3, wing root frame 2 vs blanket 4 cm3.

## rc8 flush / strut / bill (2027-01-01, thread "Fair gear saddle and band flush")
See `cadasm/g2/REPORT_RC8_FLUSH.md`. Band now 0.8 mm joggle 41.5 mm wide (flush), saddle outside-fairing zones replaced by a 0.8 mm apron; strut hits the slot (widen it); CAD bill = project bill 23.178 kg after importing rc8 params and revf.py from claude/project-thread-tqs8wt. Open: folding brace kinematics, D-006 rebuild on G2H, interferences re-solve, smooth STEP.

## rc8 brace and interferences (2027-01-01, thread "Resolve gear brace and interferences")
See `cadasm/g2/REPORT_RC8_BRACE.md`. The old rigid strut had zero lock moment arm; replaced by a folding brace (anchor x 1845.8 y 81.0 z -44.9, links 171.8/75.5 mm, arm 66.5 mm, 970 N, stowed clearance about 1.0 mm), but it needs 130 deg ball joints at both ends (blocking); planar revolute-only version is 3-8 mm short; fallback is a sector lock at the pivot. Slot +24.5 cm2 per side. Interferences: blanket relief 1.1 mm, rib y >= 0.1426 (or notch), doubler clip y >= 0.0685; 213 pairs classified, 9 undecided. Open: D-006 rebuild on G2H with brace/slot/fixes, smooth STEP, joint design.

## rc8 brace v3 (2027-01-01, thread "Rebuild gear CAD with folding brace")
See `cadasm/g2/REPORT_RC8_BRACE3.md`. Rebuild: `export SSRC_REV=G2E SSRC_SKIN=cadasm/g2/skin_G2_long.json G3_DIR=gear_rc8 G3_RC8=1 G3_SO=0.007 G3_BRACE3=1 G3_STUB=1 PYTHONPATH=.:src; python3 -m cadasm.g2.rc8.lock.stub_rc8; python3 -m cadasm.g2.rc8.lock.brace3_export; python3 -m cadasm.build` (about 17 min; output cadasm/out_g2; `git checkout geom/ssrc_master.json` after). Brace search needs `/tmp/brace_grid.npz` from `cadasm.g2.rc8.brace_grid` (90 s). Open: lanyard, PR 152 interference fixes, smooth STEP, re-run sheets GER-101S (material key fixed), pad re-check by structure.

## rc8 stub sleeve, fixes, lanyard (2027-01-01, thread "Finish gear lanyard and interference fixes")
See `cadasm/g2/REPORT_RC8_BRACE4.md` (sec 7: rib has no cap, pad insert not modelled, bill 23.2995 kg). Rebuild adds `python3 -m cadasm.g2.rc8.lock.lanyard` after brace3_export (stub_rc8 now v4: stub s 10-170 + sleeve 170-195). Fixes are in `cadasm/assemble.py` (G3_FIXES=1 default). CAD bill 23.294 kg. Open: lanyard take-up (175 mm cord length change), pad peel with A at the 42 mm edge, smooth STEP.

## rc8 close-out 2 (2027-01-01, thread "Complete gear CAD for build")
See `cadasm/g2/REPORT_RC8_CLOSEOUT2.md`. Rebuild (about 23 min, after the PR 158 recipe): `python3 -m cadasm.g2.rc8.lock.stub_rc8` (now with the integral fork), `python3 -m cadasm.g2.rc8.lock.unlock_rc8` (design in lock/unlock_design.json; `unlock_rc8 search` regenerates it, needs /tmp/brace_grid.npz), `python3 -m cadasm.g2.rc8.lock.pad_rc8`, then `python3 -m cadasm.build`; checks: `python3 -m cadasm.g2.rc8.lock.closeout_checks`. CAD bill 23.315 kg. Open: well doubler GER-117 is 9-11 mm below the wing lower skin, drive link (25 deg lost motion), servo shaft position, smooth STEP.

## rc8 retract drive (2027-01-01, thread "Design gear retract drive linkage")
See `cadasm/g2/REPORT_RC8_RETRACT_DRIVE.md`. Energy, not fit, blocks it: X10 Pro gives 1.18 J derated over the leg stroke vs 2.3 J needed at 140 kt (extension); Vmax 92-113 kt. Linkage (RSSR, arm r 5.9 / crank r 8.2 / Ø2 wire link) keeps 1.8 mm to the shell but clips housing and pedestal 2-3 mm; not modelled as solids. Decision pending (second servo, air-charged spring, or gear-down speed limit). Open CAD items from PR 149 sec 14: doubler notch distances, stub fork lug merge >= 6 mm, missing lower skin strip y 0.071-0.12 m. Run: env as drive_link.py, `python3 -m cadasm.g2.rc8.lock.drive_synth search 0`, `drive_check /tmp/drive_x_1.json` (needs `/tmp/brace_grid.npz`, pip trimesh manifold3d networkx rtree).
Retract drive, coordinator follow-up (10:40Z): see report sec 8. No single COTS servo <= 12 mm thick beats the X10 Pro; a Bowden-only servo (X12-508) gives 1.55 J (limit ~103 kt), two X10 Pro ~2.7 J (~137 kt) or 3.1 J with a separate Bowden servo. NEXT: find a second 30 x 10 x 33.5 mm bay in the 45 mm fairing (CAD), then solids, 1.0 mm clearance (shell, housing, pedestal; stowed/mid/extended), pin/arm loads, pair mass. Thread ran out of context before that.

## rc8 second retract servo (2027-01-01, thread "Fit second gear retract servo")
See `cadasm/g2/REPORT_RC8_SECOND_SERVO.md`. No second X10 Pro bay within 157 mm of the pivot inside the unchanged d3h6 fairing; aft pocket x 1897-1990 is 209 mm away; near-pivot bay needs a 2-4 mm blister at x 1650-1665 (CFD). Torque ratio bound 0.72 (S1 + free S2) / 0.84 (two free) vs 1.25 needed; passes on the raw x1.0 load. Rebuild: `python3 -m cadasm.g2.rc8.brace_grid` (/tmp/brace_grid.npz), then `rc8.lock.bay_free`, `bay_scan2.py 33.5 250`, `bay_blister DELTA`. Open: X12 bay, solids (only if a bay is chosen), bench load curve, and the PR 149 sec 14 structure items (doubler notch to well edge >= 12 mm, rib lower flange >= 8 mm, Ti stub fork merge >= 6 mm with 1.5 mm fillet, wing lower skin strip y 0.071-0.12 m).

## rc8 structure fixes in CAD (2027-01-01, thread "Apply structure fixes to gear CAD", stacked on PR 162)
Job from PR 149 sec 14: (1) doubler notch distances to the well edge (>= 12 mm or 6-ply pad-up) and rib lower flange (>= 8 mm wide, wholly on the 6-ply rim, >= 5 mm from its outer edge); (2) Ti stub fork lug merge >= 6 mm; (3) wing lower skin strip y 0.071-0.12. Changes: `stub_rc8.py` (STUB_LUG_END=16; STUB_FILLET default 0 because OCC cannot build the concave 1.5 mm junction fillet: drawing note R1.5), `p_aero.py` WNG-112/212 strip (G3_STRIP=1, G3_STRIP_Y0), `assemble.py` well cut includes the strip. Rebuild: env as in /tmp/env.sh of PR 160 (see rc8 close-out 3 section), `python3 -m cadasm.g2.rc8.lock.stub_rc8`, `python3 -m cadasm.build` (about 25-55 min). Report: cadasm/g2/REPORT_RC8_STRUCTURE_FIXES.md. Result: 275/1,325 pairs, CAD bill 23.342 kg (project bill +0.003 kg); open: smooth STEP, lug fillet solid, forward flange tab 6 mm, strip relief.

## rc8 leg fairing and assist spring (2027-01-01, thread "Fit gear leg fairing and assist spring")
See `cadasm/g2/REPORT_RC8_LEG_FAIRING_SPRING.md`. Tail wedge on the aft side of the tube (tube is the leading edge; psi 30 deg, T 9.5 to 22 mm, s 38-190) stows with 1.0 mm; brace collar at s 195-225 blocks all azimuths so the lower leg stays bare; buys about 10 % of extension work (Cd ASSUMED, no fetched table). True leg (tube 16 mm to s 275) needs 3.1 J assist, not 1.5 J. Two COTS Bansbach 3/8 springs (about 80 N each) make the torque but need about 6 mm more depth under the teardrop at the leg exit (3 mm if the leg end moves to s 5-15): a shape change = Benny's decision; one spring cannot (110 N max). Lost spring = 0.74 margin at 126 kt (no redundancy). Spring solids, drive linkage and part-set rebuild NOT done (stop rule). Rebuild: `python3 -m cadasm.g2.rc8.brace_grid` (/tmp/brace_grid.npz), `python3 -m cadasm.g2.rc8.fair.grid2` (/tmp/fair_grid.npz, 90 s; needs pillow), then `fair.envelope2`, `fair.tail`, `fair.build`/`fair.step`/`fair.verify` (set FAIR_ARGS, FAIR_RAMP=22, FAIR_S1=190; argv[1] is taken by shell.py), `fair.spring` (env SP_N, SP_RS, SP_BUMP, SP_SMIN, SP_RMAX; about 5-10 min per run) and `ext/leg_model.py`, `ext/spring_bounds.py`, `ext/servo_margin.py`. Env as the PR 160 recipe.
Open CAD items relayed from structure (PR 149 sec 15), NOT done: (1) replace the inner 6-ply pad-up at the doubler notches with a 12-ply OUTER ring on the lower skin, r 28-40 mm, azimuth 120-250 deg, inside the fairing with 1.0 mm to the shell (+0.0023 kg pair, net +0.0005), report how deep GER-102/103 penetrate the doubler; (2) forward rib tab 6 x 8 mm accepted, keep the aft tab at least 2 mm from the hole edge if possible; (3) stub fork R1.5 fillet is a mandatory drawing requirement; if it cannot be modelled or held use an 8 mm lug merge (+0.0005 kg pair).
