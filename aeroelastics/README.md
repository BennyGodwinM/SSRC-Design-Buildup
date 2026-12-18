# aeroelastics/ (Rev E flutter, divergence, reversal, servo-SAS coupling)

Owner thread: "Clear Rev E flutter and aeroelastics". Results, plots and requirements: `REPORT.md` (HTML: `flutter_chapter.html`), test plan: `GVT_PLAN.md`, deliverable entry: `chapter.json`, raw numbers: `analysis/aeroelastics/results.json`.

Run (from the repo root; needs numpy, scipy, matplotlib, markdown; geometry comes from `params/ssrc1_revE.json` through `src/ssrc/reve.py`):

    cd aeroelastics
    python3 ae_run.py --mc 150     # about 65 s, writes analysis/aeroelastics/results.json
    python3 ae_figs.py             # figs/*.png
    python3 build_report.py        # flutter_chapter.html
    python3 build_chapter.py       # chapter.json (reads REPORT.md and results.json)

Modules: `ae_core.py` (Ritz plate modes, piston and line-load flutter, divergence), `surfaces.py` (loads Rev E geometry and CalculiX equivalent properties), `ae_cases.py` (fin, wing, canard, elevon panels, canard hinge statics), `ae_beam.py` (fuselage beam and SAS loop), `ae_run.py` (case runner, Monte-Carlo), `ae_figs.py`, `build_report.py`, `build_chapter.py`.
Change a Rev E parameter in `params/ssrc1_revE.json` (or rebuild it with `python3 -m ssrc.reve build` from `src/`), then rerun `ae_run.py`: surfaces, masses and SAS gains flow down automatically.
