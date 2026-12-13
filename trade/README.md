# SSRC-1 layout trade study: report and wiki

Live: https://bennygodwinm.github.io/SSRC-Design-Buildup/trade/ (report) and `/trade/wiki/` (concept wiki).

- `site/` is the deployed output (static HTML, CSS, JS, photos). `.github/workflows/pages.yml` copies it to `/trade/` on the Pages site.
- `build/` regenerates `site/index.html` and `site/wiki/*.html`: `python3 trade/build/build.py` (Python 3, standard library only).
- `data/` holds the trade-study results the pages read: `layout_trade.json`, `trade_score.json`, `acd_trade.json`, `layout_study.json`, copied from branch `claude/project-thread-men1xh` (`analysis/`). The analysis itself is not duplicated here.
- `build/tex.py` renders LaTeX-subset equations to HTML/CSS in IBM Plex Sans (brand rule: no TeX math font).

Styling follows Benny's brand (dark default, light toggle, Plex fonts, FIG/TBL numbering). Photos are public domain or openly licensed, from Wikimedia Commons, credited in captions.
