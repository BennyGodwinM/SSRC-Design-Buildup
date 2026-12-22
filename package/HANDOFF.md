# Detailed design package: handoff (thread "Assemble detailed design package")

Branch claude/project-thread-rvo7e9, draft PR #87, base claude/project-thread-u3c10t (PR #74 Rev F.1 merged in).

## One command
    pip install markdown scipy matplotlib openpyxl python-pptx playwright pillow
    python3 package/build.py --fetch --all [--publish DIR]     # --fetch refreshes PR branches (git fetch) and the asset cache
    python3 package/build.py --check                           # offline smoke check, exits non-zero if any fact or figure is missing
Needs chromium (PDF) and poppler `pdftoppm` (drawing sheets). Outputs in `package/out/` (not committed): `index.html` master, `s/<id>.html` sections, `matrix.html`, `figures.html`, `status.html`, `decks.html`, `report/report.html` + PDF, `decks/*.pptx`, `regen_manifest.json`. Reviewable copy: /mnt/project-files/package/site/.

## How it works
- `content/NN_id.md`: one file per section (front matter: id, num, title, group, chapters, links, reqs). Directives: `::key`, `::status`, `::open`, `::fig REF | caption | source`, `::gen module.name | caption | source`, `::refs`, `$$ latex $$` equations, `[@Key]` citations (content/citations.json), `{{fact.key}}` numbers.
- Numbers: `lib/facts.py` register F (key -> file, path, unit kind). Also `{{ch:<chapter id>:<result name>}}` (from a chapter.json result row) and `{{j:<ref>#<path>|kind|digits}}` (any JSON). Never type a model number into content; the few hand-typed ones come from workstream HANDOFF prose and are labelled as such (gear, six-DOF, rig thresholds).
- Refs: `alias:path` (alias in `lib/refs.py` = PR head branch; `base:` = working tree). Add a new PR by adding an alias.
- Figures: images from workstreams, or generated in `figs_gen/` from JSON (brand colours).
- Chapters: any `chapter*.json` in the tree or alias branches is appended to the section whose `chapters:` lists its id, with provenance, and flagged STALE if its text names a revision older than F or predates 2026-12-22.
- Requirements matrix: `content/reqs.py`, status computed from facts.
- Stale/conflict list: `facts.checks()` (cross-file consistency) + chapter provenance; shown on status.html and report Appendix B.
- Renderers: `lib/site.py`, `lib/report.py` (NTRS-style layout; not a NASA publication, no NASA marks), `lib/deck.py` (one deck per group).

## Rev F.2 flow
Update workstream outputs (analysis/revF_*.json or the F.2 file names in `lib/facts.py`), set `SSRC_PKG_REV="Rev F.2"`, run the build, read status.html. If F.2 writes `analysis/revF2_*.json`, change the file names in `facts.F` (one place) and in `figs_gen/*`.

## State at handoff
22 sections drafted; sections 11, 12, 13 are the complete pattern (theory, method, inputs, MC/sensitivity, open items). Others are shorter and attach Rev E workstream chapters flagged STALE. Not done: deeper theory in 4, 5, 8, 9, 10 (derivations beyond the key equations), six-DOF and CFD Rev F results (moving), CAD Rev F set, structure build procedures (successor thread), animations (none yet), reference photos with credit, GitHub Pages hook (Gantt thread owns pages.yml), checking all deck slides visually (only a sample checked).
Known conflicts listed on status.html: revF_eval mass 26.44 vs bill 26.60 kg; params name field says Rev E; P(T/D>=1) 86 % (revF_perf, M1.02 3 km) vs coordinator's 37 % dry; six-DOF boom-pass 64/75/100 % vs revF_mc 82/92/92 % (different definitions).
