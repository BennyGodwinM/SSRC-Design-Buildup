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

## Update 06:50Z (coordinator round 2)
Added sections 23 (build procedures) and 24 (test procedures) that include source-thread markdown via `::md REF | note`; `pf:` refs read /mnt/project-files. T/D 86 % vs 37 % shown as model-nominal vs pre-rig uncertainty. NEXT for a successor (this thread is near its context budget): bring sections 4, 5, 6, 8, 9, 10, 14, 15, 17, 18, 19, 20, 21 to the depth of 11 to 13 (derivations, Rev F pictures, MC and sensitivity), ingest PR #82 propulsion/weight, structlight MC_SENSITIVITY, gear TEST_PROCEDURES and cost out/ data as fact rows, replace hand-typed six-DOF numbers with facts from analysis/sixdof/*.json once PR #80 is merged, add animations and credited reference photos, wire the site into Pages.

## State at handoff
22 sections drafted; sections 11, 12, 13 are the complete pattern (theory, method, inputs, MC/sensitivity, open items). Others are shorter and attach Rev E workstream chapters flagged STALE. Not done: deeper theory in 4, 5, 8, 9, 10 (derivations beyond the key equations), six-DOF and CFD Rev F results (moving), CAD Rev F set, structure build procedures (successor thread), animations (none yet), reference photos with credit, GitHub Pages hook (Gantt thread owns pages.yml), checking all deck slides visually (only a sample checked).
Known conflicts listed on status.html: revF_eval mass 26.44 vs bill 26.60 kg; params name field says Rev E; P(T/D>=1) 86 % (revF_perf, M1.02 3 km) vs coordinator's 37 % dry; six-DOF boom-pass 64/75/100 % vs revF_mc 82/92/92 % (different definitions).

## Update 08:00Z (thread "Deepen design package sections")
Baseline is now Rev F.2 (facts.py reads analysis/revF2_*.json, params/ssrc1_revF2.json; ladder stays revF_ladder as F.1 history). Sections 3-10, 14-21 rewritten to 12/13 depth by four parallel authors, each with own figure module (figs_gen/aero.py, prop.py, avi.py, struct.py, prog.py) and citation file (content/citations_*.json, auto-merged). Added: 11.7 closure study (docs/revF/CLOSURE_STUDY.md), 23.1a structure build instructions (structbuild/, PR #76 branch), 23A assembly and 24A flight-test ladder (flighttest_f/, PR #89 merged), 25 reserved for custom-engine and Rev G studies. tex.py now handles \tfrac, \dfrac, \mathbf X, \bar X.
Source conflicts surfaced in ::open lines: tank volume 6.8 L (F.2 closure) vs 4.18 L (PR #82); fuel 5.2 kg bill vs ~5.6 kg six-DOF; outboard servo torque margin 0.74; link margin -7 dB at 11 km vs BT-10 +10 dB; wing flutter DLM 0.54 vs chapter 0.48; fuselage 1B 69 vs 58.6 Hz; servo bandwidth 60/100/150 rad/s; dutch-roll damping; CAD model.json 123 parts/28.36 kg vs HANDOFF 129 parts/Rev E.6; six-DOF boom pass 64/75/100 vs revF_mc 82/92/92 %; params name still "Rev E"; revF2_eval fin 0.11 vs 0.097 m2 tip fins; P(T/D>=1) 81 % vs 37 %.
Still to do: cost estimate rerun on F.2 (section 19 is F.1 data), CFD on Rev F geometry (section 5 uses Rev E sweep), CAD set on F.2, six-DOF F.2 (PR #80), custom-engine and Rev G sections, reference photos and animations, visual check of all deck slides (decks grew to 500+ slides; consider trimming), GitHub Pages hook via Gantt thread, authors' prose over 12 KB in 04/05/06/07/09/14.

## Rev G.0 (revision switch)
Baseline candidate is Rev G.0 (single P550, 2000 K dash reheat, 6 % rating, wing 0.20 m2, Mach 1.05 dash at 8 to 9 km; docs/revG/REV_G0.md). `lib/facts.py` has `PKG_REV` from env `SSRC_PKG_FACTS=F2|G` (default G): `{{key}}` reads `analysis/revG_*.json` (or revF2 when F2) and the F.2 set is always available as `{{f2.key}}` (e.g. `f2.mass.total`, `f2.td.h4.m1p1`, `f2.mc.pboom4`; `mc.*` exists only for F.2). New facts `g.pdash.*`, `g.td50.*`, `g.joint.*`, `g.jointbooked.*` (calc: P(dash) x P(MTOW<=25)) read engine_survey/out/revG_mc.json. Sections 3 to 24A carry front matter `basis: F2` and use `f2.` keys; doc.py adds a "Rev F.2 reference" banner and build.py lists them on status.html as AWAITING G.0. When a subsystem is rerun on G.0: switch its keys back from `f2.` to plain, delete `basis: F2`. New section 11B (content/11b_revg.md, figs_gen/revg.py, 6 figures); sections 1, 2, 25 rewritten; reqs.py status computed per revision (GATED, MET ON BILL). Report/deck file names are now SSRC1_Detailed_Design_Report.pdf and SSRC1_Deck_NN_*.pptx. Conflicts listed on status.html: two Rev G Monte-Carlos (P<=25 kg 43 % vs 26 %), revG_mc_sens dash_dry_vs_reheat still F.2 numbers, revG name fields say Rev E.
