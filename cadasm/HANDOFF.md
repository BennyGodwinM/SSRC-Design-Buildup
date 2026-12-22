# CAD assembly and drawing set (thread "Build CAD assembly and drawing set")
Branch claude/project-thread-u0tt57, based on the merged baseline (claude/project-thread-u3c10t, PR #75). Everything is in `cadasm/`.

## One command (repo root)
`python3 -m cadasm.build` (about 6 min: parts 15 s, interference ~3 min, drawings 80 s, STEP). Flags: `--no-step --no-drawings --no-interf`.
Needs `pip install cadquery matplotlib pypdf`. It first regenerates `geom/ssrc_master.json` from `params/ssrc1_revE.json`, so a Rev F params change flows to every part and sheet.
Outputs in `cadasm/out/`: `model.json` (part inventory, mass vs bill, interferences), `step/` (one STEP per part plus SSRC1_RevE_assembly.step), `drawings/D-xxx.pdf`, `SSRC1_RevE_Drawing_Set.pdf` (bookmarked), `drawing_index.json`.

## Layout
ctx.py (single read point: master + params + wingstruct layups), geo.py (Part record, materials, revolve/loft helpers), p_fuselage.py (shells, hatches, frames, lip ring, duct, engine, blankets, fuel bladders), p_aero.py (wing per wingstruct rework: box 0-62 %, 2 pivoting 38 % panels per side split by tip-fin slot, 8 ribs, pins; canard; 4 tip fins), p_sys.py (gear, wing root frames, avionics envelopes, doors), checks.py (mass groups vs bom.py, pairwise interference), hlr.py (OCC polygon HLR), sheet.py (benny-brand light sheets), drawings.py (D-000 index, D-001 GA, D-002 three-view, D-003 inboard, D-004/5 station cuts, D-006 mass, D-007 gaps, D-110..190 assemblies, D-2xx one per part, L hand = mirror).

## Results (Rev E.6 master)
129 parts, 96 sheets. CAD + unmodelled BOM rows 22.50 kg vs bill dry 23.17 kg. 207 interference pairs (most tiny; the large ones are avionics/gear envelopes).
Not done / next:
1. OpenVSP model not regenerated here (no OpenVSP binary; run `python3 -m ssrc.master.gen_vsp` where available). Existing gen_vsp reads the same master.
2. I did not visually review every sheet: check D-001, D-003, D-004/5 for layout, labels overlap, and the D-2xx part scale. Fonts are DejaVu (IBM Plex not installed).
3. Interference list needs triage (designed contacts vs real). Skin/frame/bulkhead touching pairs appear as tiny volumes.
4. Aft-body tube is 0.5 m long now (engine 0.2 m forward): CAD aft tube + tail pipe heavier than bill (see D-006).
5. Wing root bolts/lugs, joints (PR #41), hatch hardware, longerons, hopper, feed line, shock units, retract actuators have no geometry (list in D-006/D-007).
6. Gear positions are the gear thread's E.3 values (main x 2.12 m, ring r 0.112 < engine casing): not re-derived for E.6.
7. Part dedupe: L-hand parts have no sheet (mirror).
