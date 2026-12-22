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


## Rev G.0 (thread "Model Rev G in CAD", 2026-12-22)
Branch claude/project-thread-u0tt57 has PR #74's G.0 freeze merged in. `SSRC_REV=G python3 -m cadasm.build` builds G.0 (139 parts). Gear input is now G.0 (`inputs/gear_cad_input.json`, `xm_override` 1.67 in stations.json, `inputs/gear_fairings_G0.json`).
- `p_g0.py`: ABM-1 reheat module (`RHT-1xx`, from `inputs/abm1_geometry.json` = customengine/abm/out/geometry.json: 127 mm liner, diffuser 0.20, burner 0.40, nozzle 0.12 m, from engine exit x 1.85), main gear ogive fairings (GER-501/502, 5:1 ramps), nose gear folding aft (GER-301/302/403/504, 55 x 280 mm belly door), avionics boxes in the swell annulus (`AVN-*`, azimuth placement), FPV blister at x 1.10, fit tables written to model.json key `g0` (fit, avionics_fit, fuel).
- Swell (ctx.py, `inputs/g0_swell.json`): option B-prime +30 mm, plateau 0.45-0.80 m. The coordinator CANCELLED it at 09:19Z (area rule +69-84 N). `G0_SWELL_DR=0.02` sets another height (shape is still the old symmetric one). `G0_OPT=fwd` moves engine+module 0.07 m forward and fills the tail (see `out/tail_option_fwd.json`; inlet duct diffuser not re-cut).
- `g0_alt/nofswell_layout.py` (+ .json): no-swell layout study (fuel volume vs swell height and tank length, gap table, area curve, nose smoothing).
- `export_oml.py <dir>`: outer mould line with externals (fuselage OML, gear fairings, FPV blister, chute canister, lifting-surface skins) as STEP and STL.
- checks.py interference is now serial in-process with a SIGALRM per pair (`INTF_TIMEOUT` s, default 25): the forked pool deadlocked in this container (all pairs timed out). Takes about 13 min.
- Findings: docs in `cadasm/G0_FIT_REPORT.md`.
