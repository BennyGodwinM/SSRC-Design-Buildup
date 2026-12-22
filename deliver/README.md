# Deliverables pipeline

One command builds the Rev E report (HTML + PDF, NASA NTRS-style layout), slide deck (.pptx and HTML viewer), Excel workbook and the interactive review site from per-workstream **chapters**:

    python3 -m deliver.pipeline.build --ingest --publish /mnt/project-files/ssrc1e/

`--ingest` pulls `chapter.json` from every open PR head; `--publish DIR` copies outputs (also in `deliver/site/`, which GitHub Pages should serve as `/design/`). Needs `pip install markdown scipy matplotlib openpyxl python-pptx playwright`.

## How a workstream plugs in
Commit `<your subfolder>/chapter.json` (or several `chapter_<name>.json` files, one chapter id each) (plus the figure files it references, relative paths) in your PR. Schema:

    {"id": "aero",                      # one of deliver/pipeline/registry.py ids (see list there) or a new id
     "title": "...", "owner": "thread name", "status": "draft|review|final",
     "abstract": "2-4 sentences, US units with SI in parentheses",
     "results": [{"name": "CD0 at M1.1", "us": "0.0210", "si": "", "source": "analysis/x.json or citation key"}],
     "tables":  [{"caption": "...", "head": [..], "rows": [[..]]}],
     "figures": [{"path": "figs/a.png", "caption": "...", "source": "script"}],
     "animations": [{"path": "anim.mp4|gif", "caption": "..."}],
     "body_md": "markdown prose, equations as plain text",
     "sources": [{"key": "Katz", "cite": "full citation", "url": ""}],
     "open_items": ["..."]}

Chapters not yet published render as skeletons showing their scope. Rev E base chapters are seeded by `pipeline/seed_reve.py` (owner "integration seed"; replaced when a workstream publishes the same id). `pipeline/geometry.py` refreshes `deliver/data/geometry.json` (drives the interactive planform) when params change.
Outputs: report.html, SSRC1_RevE_Technical_Report.pdf, SSRC1_RevE_Design_Review.pptx, SSRC1_RevE_Workbook.xlsx, index.html (the airplane), review.html (explorer), deck.html.

## Handoff (2026-12-19, paused by Benny until Wednesday; resume only in a NEW thread)
State: PR #31 (branch claude/project-thread-3ks86p, base claude/project-thread-7fbkyc) holds the pipeline, 30 chapters, E.6 banners (`deliver/overrides.json`), roll-up chapters (`pipeline/rollup.py`: aero, structures, systems), E.6 planform. Outputs also in /mnt/project-files/ssrc1e/deliver/.
Refresh: merge the Rev E branch, then `python3 -m deliver.pipeline.build --ingest --prs --publish /mnt/project-files/ssrc1e/deliver/` (needs pip markdown scipy matplotlib openpyxl python-pptx playwright; PDF uses /opt/pw-browsers/chromium).
Open: Pages workflow must copy deliver/site to _site/design/ (Gantt thread owns pages.yml); remove banners from overrides.json as owners re-run chapters on E.6; resolve the 26.77 vs 27.92 kg mass-bill difference; PDF fonts fall back (Plex not installed); only index page and sampled PDF/deck pages were visually checked.
