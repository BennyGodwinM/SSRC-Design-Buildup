# Manufacturing, cost and build plan (Rev E.3)
Run `python3 mfg/build_mfg.py` from repo root (needs scipy matplotlib openpyxl). Outputs: mfg/SSRC1_RevE_Manufacturing_Plan.html, ..._Workbook.xlsx, chapter.json (id `manufacturing`), out/*.png, out/mfg.json.
All data tables (PARTS, TOOLS, BUY, TESTS, SCHED, UNC) are at the top of build_mfg.py; areas and ply counts flow from params/ssrc1_revE.json. Edit a CLASS/ASSUMED price with a quote and rerun.
Only prepreg (Rock West) and Rohacell (Easy Composites) prices are SOURCED. Engine price ($13.5k) and Phase B air supply are ASSUMED. Masses are static from massprops (re-sync if it changes).
Result: cash lean/base/full about $39k / $74k / $167k; baseline P80 $99k; critical path 41/36/31 weeks.
