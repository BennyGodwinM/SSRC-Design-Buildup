import json, os, datetime
from tex import m, eq, r as texr
HERE = os.path.dirname(__file__); SITE = os.path.join(HERE, "..", "site"); DATA = os.path.join(HERE, "..", "data")
J = lambda n: json.load(open(os.path.join(DATA, n)))
DATE = "2026-12-13"
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:ital,wght@0,400;0,600;1,400&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet">'
def nav(depth, active):
    p = "../" * depth
    items = [("Report", "index.html", "report"), ("Wiki", "wiki/index.html", "wiki"), ("Gantt", "../", "gantt")]
    a = "".join(f'<a href="{p}{h}" class="{"on" if k == active else ""}">{n.upper()}</a>' for n, h, k in items)
    return f'<header class="top"><span class="wm">Benny</span><nav>{a}</nav><button class="tg" id="tg">LIGHT</button></header>'
def page(title, body, depth=0, active="report", toc=None, extra_head="", extra_js="", sub="SSRC-1 layout trade study"):
    p = "../" * depth
    tocs = ""
    if toc:
        tocs = '<aside class="toc">' + "".join((f'<div class="g">{t[1]}</div>' if t[0] == "g" else f'<a href="{t[0] if (".html" in t[0]) else "#"+t[0]}">{t[1]}</a>') for t in toc) + "</aside>"
        layout = f'<div class="wrap">{tocs}<main>{body}</main></div>'
    else: layout = f'<div class="wrap one"><main>{body}</main></div>'
    return f'''<!DOCTYPE html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · SSRC-1</title>{FONTS}
<link rel="stylesheet" href="{p}assets/style.css">{extra_head}<script src="{p}assets/app.js"></script></head><body>{nav(depth, active)}{layout}
<footer class="foot"><span class="wm">Benny</span><span>{DATE}</span><span>{sub}</span><span style="margin-left:auto">REV A · DRAFT</span></footer>{extra_js}</body></html>'''
_fig = {}
def fig(chap, svg, cap, note=None, extra=""):
    _fig[chap] = _fig.get(chap, 0) + 1; n = f"{chap}.{_fig[chap]}"
    nt = f'<div class="fn2">{note}</div>' if note else ""
    return f'<figure class="rv"><div>{svg}</div>{extra}<figcaption><b>FIG {n}</b>{cap}</figcaption>{nt}</figure>'
_tb = {}
def tbl(chap, html, cap, note=None):
    _tb[chap] = _tb.get(chap, 0) + 1; n = f"{chap}.{_tb[chap]}"
    nt = f'<div class="fn2">{note}</div>' if note else ""
    return f'<figure class="rv"><div class="tw">{html}</div><figcaption><b>TBL {n}</b>{cap}</figcaption>{nt}</figure>'
def photo(src, cap, credit, chap="P"):
    _fig[chap] = _fig.get(chap, 0) + 1
    return f'<figure class="rv"><img src="{src}" alt="{cap}" loading="lazy"><figcaption><b>PHOTO</b>{cap} <span class="mu">{credit}</span></figcaption></figure>'
def step(cap, tex): return f'<div class="step">{eq(tex, cap)}</div>'
def sec(id_, tag, title, body): return f'<section id="{id_}" class="rv"><div class="tag">{tag}</div><h2>{title}</h2>{body}</section>'
def callout(k, t): return f'<div class="callout"><b class="k">{k}</b>{t}</div>'
# units
def lb(kg): return kg*2.20462
def ft2(m2): return m2*10.7639
def lbf(n): return n*0.224809
def inlbf(nm): return nm*8.85075
def ft(m_): return m_*3.28084
def inch(m_): return m_*39.3701
def both(us, si): return f'{us} ({si})'
