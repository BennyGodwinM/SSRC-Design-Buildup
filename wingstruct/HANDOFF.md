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
