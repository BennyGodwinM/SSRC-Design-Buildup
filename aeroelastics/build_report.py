"""Build the branded HTML chapter (benny-brand, light) from REPORT.md and figs/.  python3 build_report.py"""
import os, re, markdown
HERE = os.path.dirname(os.path.abspath(__file__))
md = open(os.path.join(HERE, "REPORT.md")).read()
FIGS = [("figs/fig9_6_modes.png", "FIG 9.6", "First Ritz mode of each exposed panel."), ("figs/fig9_1_vg_fin.png", "FIG 9.1", "Fin V-g and V-f, sea level."),
        ("figs/fig9_2_fin_attach.png", "FIG 9.2", "Fin margin versus installed stiffness."), ("figs/fig9_3_envelope.png", "FIG 9.3", "Envelope, placard and fin flutter speed."),
        ("figs/fig9_4_canard.png", "FIG 9.4", "Canard aero hinge stiffness and pitch mode."), ("figs/fig9_5_sas.png", "FIG 9.5", "Fuselage modes and SAS loop gain.")]
body = markdown.markdown(md, extensions=["tables"])
gal = "".join(f'<figure><img src="{p}" alt="{n}"><figcaption><span class="tag">{n}</span> {c}</figcaption></figure>' for p, n, c in FIGS)
html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>SSRC-1 Rev E aeroelastics</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet">
<style>:root{{--bg:#fff;--surf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0}}
body{{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:var(--tx);background:var(--bg);max-width:860px;margin:40px auto;padding:0 20px}}
h1{{font:500 30px 'IBM Plex Serif',Georgia,serif;margin:6px 0 18px}}h2{{font:500 22px 'IBM Plex Serif',Georgia,serif;margin-top:34px;border-top:1px solid var(--bd);padding-top:14px}}h3{{font-size:15px;font-weight:600}}
table{{border-collapse:collapse;width:100%;font-size:12.5px;margin:10px 0}}th,td{{border-bottom:1px solid var(--bd);padding:5px 8px;text-align:left;vertical-align:top}}th{{font:11px 'IBM Plex Mono',monospace;color:var(--mu);text-transform:uppercase;letter-spacing:.06em}}
code{{font-family:'IBM Plex Mono',monospace}}figure{{margin:22px 0}}img{{max-width:100%;border:1px solid var(--bd);border-radius:12px}}figcaption{{font:11px 'IBM Plex Mono',monospace;color:var(--mu);margin-top:6px}}
.tag{{color:var(--bl);border:1px solid var(--bd);border-radius:99px;padding:1px 8px;margin-right:6px}}.lab{{font:11px 'IBM Plex Mono',monospace;letter-spacing:.08em;color:var(--bl)}}
.foot{{margin-top:40px;border-top:1px solid var(--bd);padding-top:10px;font:11px 'IBM Plex Mono',monospace;color:var(--mu)}}.foot b{{font:700 13px 'Instrument Sans',system-ui;letter-spacing:-.025em;color:var(--tx)}}</style></head>
<body><div class="lab">SECTION 9 · AEROELASTICITY · REV E · DRAFT</div>{body}<h2>Figures</h2>{gal}
<div class="foot"><b>Benny</b> · 2026-12-18 · aeroelastics/ae_run.py, ae_figs.py · units US customary, SI in parentheses where given</div></body></html>"""
open(os.path.join(HERE, "flutter_chapter.html"), "w").write(html); print("ok")
