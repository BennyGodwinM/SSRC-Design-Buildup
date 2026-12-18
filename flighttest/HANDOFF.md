# Flight test and Boom compliance workstream (Rev E)

Branch claude/project-thread-o5oprc, stacked on PR #12. Everything is generated: `python3 -m flighttest.build` (needs numpy, matplotlib, openpyxl) from `flighttest/data.py` and `params/ssrc1_revE.json`, `analysis/revE_perf.json`, `analysis/revE_mc.json`.

Outputs: `out/plan.html` (branded plan), `out/Rev_E_Flight_Test_Compliance.xlsx` (compliance, airspace, FMEA, risks, ground, ladder, M&V, boom), `chapter.json` (id test), `chapter_requirements.json`, `chapter_risks.json` (deliver pipeline; the pipeline reads one chapter.json per folder, so the last two need copying or an id-per-file option), `figs/`.

Key findings: no known authorization path for supersonic flight at 4-5 km AGL (91.817/91.818, 44809, Part 107); boom estimate 1.2-1.9 psf at M1.1 (order of magnitude, Whitham on a Sears-Haack body) vs 0.11 psf NPRM limit; both-flight probability 33/46/60 % at 3/4/5 km if independent; launch Option B legality and gas-start engines may violate 3.1/3.2; mass margin 0.30 kg.

Not done / open: legal opinion, range candidates are search-listing only (unverified), boom with real area distribution and focusing, Part 107 waivable-sections list unverified, FMEA scores are judgement. Boom was not contacted.
