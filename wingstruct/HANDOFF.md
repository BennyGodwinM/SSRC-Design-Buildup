# Wing structure workstream handoff (Rev E)

Branch `claude/project-thread-j22e06`, stacked on PR #12 (`claude/project-thread-7fbkyc`). Everything is in `wingstruct/`; nothing else edited.

## Run
    pip install scipy matplotlib cadquery openpyxl ; apt install calculix-ccx
    python3 -m wingstruct.analysis --sweep   # FE static + modal + hand checks + layup sweep -> out/wing_structure_results.json (about 3 min)
    python3 -m wingstruct.figures            # figs/*.png
    python3 -m wingstruct.cad                # cad/*.step, wing_geometry.json
    python3 -m wingstruct.build_docs         # docs/WING_STRUCTURE_REPORT.md, chapter.json, out/*.xlsx

## Files
geometry.py (planform/stations from params/ssrc1_revE.json + params_ws.json), laminate.py (CLT, ply failure), loads.py (V-n, cases), fem.py (CalculiX deck writer/parser), run_static.py, run_modal.py, analysis.py (hand checks, flutter screen, mass, sweep), figures.py, cad.py, freecad/WingStructure.FCMacro (untested), build_docs.py.

## Results (8-ply skin baseline)
Min FE margin +1.80, min hand-check margin +1.71, wing 1B 291 Hz, flutter ratio 1.18 SL M1.2 / 1.30 at 3 km M1.3, structure 1.00 kg vs 1.124 kg budget.

## Non-obvious
- Elevon shell stresses are NOT credible (hinge-line reaction zig-zag, TE slivers); elevon strength is analytic. Do not "fix" by trusting those FIs.
- Hinge ties: x,z tied along the whole lower hinge line, y only at the middle station; tying y everywhere forces the elevon to follow wing spanwise strain (spurious stress). Point ties at 3 hinges gave singular stresses.
- Spanwise load = 75 % chord + 25 % elliptic; Schrenk (50/50) puts a 3x tip pressure on a 0.07 m tip chord.
- Flutter sets the skin (8 plies); strength alone would allow 6 plies.
- Hinge moment is capped (4.5 N-m, schedule) and servo stall 6 N-m: 8 deg at SL M1.1 would be 23 N-m. All ASSUMED.
- CadQuery loft: XZ workplane normal is -Y, origin sets y; OK as used.

## Open
Solid hinge/horn model; thermal check at wing root; CFD surface pressures to replace analytic loads; DLM flutter + GVT; fuselage frames; FreeCAD macro test.

## Rev E.3 pivoting-panel rework (2026-12-18)
- Baseline now PR #12 @ 6d46dd4: balanced pivoting panel, 38 % chord, y 0.12-0.307 m, pivot 75 % c, 3 bearings, +-5 deg, DA 26 (5 N.m peak).
- Layout: spars 30 % and 62 % (slot front), pivot beam 75 %, bearing ribs; skin 12 plies [45,-45,45,-45,0,0,0,0,-45,45,-45,45] (flutter screen drives the +-45 plies; 8-ply screens 0.99 at SL M1.2).
- Results: FE min MS +1.04 (LC5 rib), hand checks min +1.27 (lug bearing), flutter ratio 1.36 SL / 1.51 at 3 km, wing 1B ~229 Hz (panel-on-servo 167 Hz), mass 1.151 kg vs 1.124 kg line (+0.027).
- Exposed panel is 0.0186 m2/side; roll-model panel area 0.038 m2 is ~2x too large. Hinge moment at +-5 deg M1.1 4 km: 4.3 N.m nominal / 7.3 with CP shift > DA 26 peak.
- Rerun: `python3 -m wingstruct.analysis --sweep`, then figures, cad, build_docs. Modal sweep takes ~10 min.

## Tip-fin pair interface (2026-12-18, PR 40)
- params_ws.json: elevon.slot_m [0.214,0.228], 2 bearings/panel, structure.tipfin (loads, masses, root 10-62 % c). FEM: `pv()`, `fin_loads()`, `fin_masses()`; run_static adds FIN+LC2/LC3/LC8.
- Result: FIN+LC8 MS ~ -0.01 (upper skin beside slot), FIN+LC3 +0.41, FIN+LC2 +0.27; needs +2 0-deg plies / fin doubler in the FE skin and a root fitting design. Elements within 0.03 m of the fin station and sub-1.5 mm-deep LE/TE skin slivers are excluded from FI.
- Modal with fin mass: panels 183/194 Hz, wing 1B ~201-229 Hz.
- CAD split into elevon_panel_0/1 with the slot open; fin patch (4 extra 0-deg plies y 0.19-0.25) in FE; fitting = 4 M3 per slot edge. FIN+LC8 MS +0.55. Mass 1.306 kg, 4 servos.
- 2026-12-18 late: lightest layup search (PR 46 flutter margins 2.1 for 6 plies): skin 6 plies + fin patch (patch_extra 6 zeros, y 0.10-0.25, new FE kind patch_u/l) + doubler 1.625 mm; min MS +0.20 (FIN+LC2), mass 1.215 kg. Trial driver idea: vary layup.skin/patch_extra/tipfin.patch and run run_static.run.
- Fin variant b (PR 40, 16:00Z): attach 40-62 % c, net Mx 131 N.m; patch_extra now 8 zeros, FIN+LC2/LC8 +0.17, FIN+LC3 +0.35, mass 1.249 kg.
