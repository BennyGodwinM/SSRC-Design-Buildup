# Propulsion workstream handoff (2026-12-18)

Files: `p1000_deck.py` (calibrated cycle, `P1000`, `rig_point`), `run_all.py` (deck CSV/xlsx/summary JSON, ensemble, figures), `build_docs.py` (HTML report + SOURCES.md), `build_rig_plan.py` (writes docs/thrust_rig_test_plan.md), `chapter.json` (for deliver/ pipeline; regenerate numbers if drag changes). Run order: run_all, build_docs, build_rig_plan. Needs numpy scipy matplotlib openpyxl; reads params/ssrc1_revE.json and analysis/revE_perf.json (drag).

Key findings: EGT 842 C = total temperature; datasheet 750 C is probe; offset ~112 K unmeasured. Engine pinned at EGT cap at 100 % rpm. Compressor-flow-exponent uncertainty (1.15-1.6) gives up to -15 % thrust. JetCat envelope: 0.9 Mach. Part-throttle is a datasheet power law (the matched model fails below ~80 % rpm).
Open: vendor statement, rig, tail-cone drawing, replace one-parameter map, accessories mass double-count check (Rev E thread owns mass). engine.py untouched; if Rev E should adopt the calibrated deck, swap in `propulsion/p1000_deck.py` behaviour (not done to avoid touching shared files).
