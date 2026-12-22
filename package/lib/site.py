"""Master HTML site: index (master page + search), one page per section, requirements matrix, figure gallery, stale list."""
import os, re, json, html, shutil, base64
from . import doc, facts, refs, brand
CSS = brand.TOK + brand.BASE + """
nav.top{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(6px);border-bottom:1px solid var(--bd);padding:10px 24px;display:flex;gap:18px;align-items:center}
nav.top a{font:500 11px 'IBM Plex Mono',monospace;letter-spacing:.07em;text-transform:uppercase;color:var(--mu)}nav.top a.on,nav.top a:hover{color:var(--bl);text-decoration:none}
nav.top .wm{margin-right:auto;color:var(--tx)}
.wrap{display:grid;grid-template-columns:250px minmax(0,780px);gap:34px;max-width:1200px;margin:0 auto;padding:22px 24px 60px}
.side{position:sticky;top:60px;align-self:start;max-height:calc(100vh - 80px);overflow:auto;font-size:13px}.side a{display:block;padding:4px 8px;border-radius:8px;color:var(--mu)}.side a.on{background:var(--sf);color:var(--bl)}.side .g{font:500 10px 'IBM Plex Mono',monospace;letter-spacing:.1em;text-transform:uppercase;color:var(--mu);margin:14px 8px 3px}
.main{min-width:0}.hero{max-width:1000px;margin:0 auto;padding:40px 24px 10px}
.keys{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:0;margin:14px 0;border-top:1px solid var(--bd)}.keys div{padding:12px 14px 12px 0;border-bottom:1px solid var(--bd)}.keys b{display:block;font:500 22px 'IBM Plex Serif',serif;color:var(--am)}.keys span{font:11px 'IBM Plex Mono',monospace;color:var(--mu);text-transform:uppercase}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:0 28px}.grid a.it{display:block;padding:10px 0;border-bottom:1px solid var(--bd);color:var(--tx)}.grid a.it:hover{text-decoration:none;background:var(--sf)}.grid a.it small{display:block;color:var(--mu);font-size:12px}
input.q{width:100%;padding:9px 12px;border:1px solid var(--bd);border-radius:8px;background:var(--sf);color:var(--tx);font:13px 'IBM Plex Mono',monospace}#res a{display:block;padding:6px 0;border-bottom:1px solid var(--bd)}#res small{color:var(--mu)}
.sectionkeys{margin:10px 0 18px}footer{margin:60px 0 0;padding-top:14px;border-top:1px solid var(--bd);color:var(--mu);font:11px 'IBM Plex Mono',monospace;display:flex;gap:12px;align-items:baseline}
#lb{position:fixed;inset:0;background:#000d;display:none;align-items:center;justify-content:center;z-index:9;cursor:zoom-out}#lb img{max-width:95vw;max-height:94vh;background:#fff;border-radius:8px}
.cite{font-size:.8em;vertical-align:super}.btn{display:inline-block;border:1px solid var(--bl);border-radius:99px;padding:3px 12px;margin:3px 8px 3px 0;font:12px 'IBM Plex Mono',monospace}
@media(max-width:900px){.wrap{grid-template-columns:1fr}.side{display:none}}
"""
JS = """const lb=document.getElementById('lb');document.querySelectorAll('figure img:not(.anim)').forEach(i=>i.onclick=()=>{lb.firstChild.src=i.src;lb.style.display='flex'});lb.onclick=()=>lb.style.display='none';
const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting)x.target.classList.add('in')}));document.querySelectorAll('.reveal').forEach(e=>io.observe(e));
const md=document.documentElement;const sm=localStorage.getItem('mode');if(sm)md.dataset.mode=sm;
document.getElementById('mode').onclick=()=>{md.dataset.mode=md.dataset.mode=='light'?'dark':'light';localStorage.setItem('mode',md.dataset.mode)};"""
def page(title, body, on="", root="", extra=""):
    nav = [("index.html", "Master"), ("matrix.html", "Requirements"), ("figures.html", "Figures"), ("status.html", "Stale &amp; open"), ("report/report.html", "Report"), ("decks.html", "Decks")]
    n = f'<nav class="top"><a class="wm" href="{root}index.html">Benny</a>' + "".join(f'<a href="{root}{h}" class="{"on" if h==on else ""}">{t}</a>' for h, t in nav) + '<a id="mode" href="#" style="cursor:pointer">◐</a></nav>'
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>{brand.FONTS}<style>{CSS}</style></head><body>{n}{body}<div id="lb"><img alt=""></div><script>{JS}{extra}</script></body></html>'
def copyfig(p, outdir, seen):
    if p in seen: return seen[p]
    name = re.sub(r"[^A-Za-z0-9_.-]", "_", os.path.relpath(p, refs.PKG if p.startswith(refs.PKG) else refs.ROOT))[-90:]
    os.makedirs(os.path.join(outdir, "img"), exist_ok=True); shutil.copy(p, os.path.join(outdir, "img", name)); seen[p] = "img/" + name; return seen[p]
def build(secs, cited, ctx, outdir):
    os.makedirs(os.path.join(outdir, "s"), exist_ok=True); seen = {}; idx = []; allfigs = []
    groups = []
    for s in secs:
        g = s.meta.get("group", "")
        if g not in [x[0] for x in groups]: groups.append((g, []))
        dict(groups)[g].append(s)
    def side(cur, root):
        h = '<input class="q" id="q" placeholder="search all sections">' if False else ""
        for g, ss in groups:
            h += f'<div class="g">{g}</div>' + "".join(f'<a href="{root}s/{x.id}.html" class="{"on" if x is cur else ""}">{x.num} {html.escape(x.title)}</a>' for x in ss)
        return h
    for k, s in enumerate(secs):
        body = ""; keys = [b for b in s.blocks if b["t"] == "key"]
        for b in s.blocks:
            if b["t"] == "fig" and not b["missing"]: allfigs.append((s, b))
            body += doc.block_html(b, cited, lambda p: ("../" + copyfig(p, outdir, seen)), animsrc=lambda p: "../" + copyfig(p, outdir, seen))
            if b["t"] in ("p", "h2", "h3", "open", "note", "status"): idx.append({"id": s.id, "t": s.title, "x": re.sub("<[^>]+>", " ", doc.md(b["md"]) if "md" in b else b.get("text", ""))[:400]})
        kh = '<div class="keys">' + "".join(f'<div><b>{html.escape(b["val"])}</b><span>{html.escape(b["label"])}</span></div>' for b in keys) + "</div>" if keys else ""
        prev = f'<a href="{secs[k-1].id}.html">← {secs[k-1].title}</a>' if k else ""; nxt = f'<a href="{secs[k+1].id}.html">{secs[k+1].title} →</a>' if k + 1 < len(secs) else ""
        cr = "".join(f'<li><a href="{r.id}.html">{r.title}</a></li>' for r in [x for x in secs if x.id in s.meta.get("links", [])])
        ws = ctx["workstreams"].get(s.id, "")
        pg = f'<div class="wrap"><aside class="side">{side(s, "../")}</aside><main class="main"><div class="tag">SECTION {s.num} · {s.meta.get("group","")} · <span class="pill {"warn" if s.meta.get("status","draft")!="verified" else "ok"}">{s.meta.get("status","draft").upper()}</span></div><h1>{html.escape(s.title)}</h1><div class="rule"></div>{kh}{body}{("<h2>Related sections</h2><ul>"+cr+"</ul>") if cr else ""}{ws}<footer><span class="wm" style="font-size:13px;color:var(--tx)">Benny</span><span>{ctx["date"]}</span><span>SSRC-1 {ctx["rev"]} · build {ctx["build"]}</span><span style="margin-left:auto">{prev} &nbsp; {nxt}</span></footer></main></div>'
        open(os.path.join(outdir, "s", s.id + ".html"), "w", encoding="utf-8").write(page(f"{s.num} {s.title}", pg, "", "../"))
    # ---- master page
    summ = ctx["keys"]
    cards = "".join(f'<div><b>{html.escape(v)}</b><span>{html.escape(l)}</span></div>' for l, v in summ)
    gh = ""
    for g, ss in groups:
        gh += f'<h2>{g}</h2><div class="grid">' + "".join(f'<a class="it reveal" href="s/{x.id}.html"><span class="tag">{x.num}</span> {html.escape(x.title)}<small>{html.escape(x.meta.get("blurb",""))}</small></a>' for x in ss) + "</div>"
    honest = "".join(f"<li>{x}</li>" for x in ctx["honest"])
    body = f'''<div class="hero"><div class="tag">SSRC-1 · {ctx["rev"]} · detailed design package · {ctx["date"]}</div><h1>Supersonic RC jet: detailed design</h1><div class="rule"></div>
<p style="max-width:680px">Master page for the SSRC-1 design package: one page per discipline and subsystem, with theory, method, inputs, results with uncertainty, and open items. Every number on these pages is read from the workstream outputs at build time (<code>python3 package/build.py</code>). Units are US customary with SI in parentheses.</p>
<div class="keys">{cards}</div>
<h2>What does not close yet</h2><ul>{honest}</ul>
<p><a class="btn" href="report/report.html">NTRS-style report (HTML)</a><a class="btn" href="report/SSRC1_RevF_Detailed_Design_Report.pdf">Report (PDF)</a><a class="btn" href="decks.html">Slide decks</a><a class="btn" href="matrix.html">Requirements to evidence</a><a class="btn" href="status.html">Stale and conflicting numbers</a></p>
<input class="q" id="q" placeholder="search the package (mass, T/D, flutter, gear...)"><div id="res"></div>
{gh}
<footer><span class="wm" style="font-size:13px;color:var(--tx)">Benny</span><span>{ctx["date"]}</span><span>build {ctx["build"]}</span></footer></div>'''
    js = f'const IDX={json.dumps(idx)};const q=document.getElementById("q"),res=document.getElementById("res");q.oninput=()=>{{const v=q.value.toLowerCase().trim();if(v.length<2){{res.innerHTML="";return}}const h=IDX.filter(x=>(x.t+" "+x.x).toLowerCase().includes(v)).slice(0,12);res.innerHTML=h.map(x=>`<a href="s/${{x.id}}.html"><b>${{x.t}}</b><br><small>${{x.x.slice(0,160)}}</small></a>`).join("")}};'
    open(os.path.join(outdir, "index.html"), "w", encoding="utf-8").write(page("SSRC-1 detailed design package", body, "index.html", "", js))
    # ---- matrix, figures, status, decks
    rows = "".join(f'<tr><td><b>{r["id"]}</b></td><td>{html.escape(r["text"])}</td><td>{html.escape(r["src"])}</td><td><span class="pill {r["cls"]}">{r["status"]}</span></td><td>{html.escape(r["detail"])}</td><td>{" ".join(f"<a href=\"s/{e}.html\">{e}</a>" for e in r["ev"])}</td></tr>' for r in ctx["matrix"])
    open(os.path.join(outdir, "matrix.html"), "w", encoding="utf-8").write(page("Requirements to evidence", f'<div class="hero"><div class="tag">REQUIREMENTS TO EVIDENCE</div><h1>Requirements matrix</h1><div class="rule"></div><p>Status is computed from the workstream numbers at build time. Evidence links go to the section that carries the derivation.</p><table><tr><th>ID</th><th>Requirement</th><th>Source</th><th>Status</th><th>Computed check</th><th>Evidence</th></tr>{rows}</table></div>', "matrix.html"))
    gal = "".join(f'<figure class="reveal" style="margin:0"><img loading="lazy" src="{copyfig(b["path"], outdir, seen)}" alt=""><figcaption><span class="tag">FIG {b["n"]}</span> {html.escape(b["cap"])} <a href="s/{s.id}.html">{html.escape(s.title)}</a></figcaption></figure>' for s, b in allfigs)
    open(os.path.join(outdir, "figures.html"), "w", encoding="utf-8").write(page("Figure gallery", f'<div class="hero"><div class="tag">FIGURES · {len(allfigs)}</div><h1>Figure gallery</h1><div class="rule"></div><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px">{gal}</div></div>', "figures.html"))
    st = "".join(f'<tr><td><span class="pill {"bad" if k=="CONFLICT" else "warn"}">{k}</span></td><td>{html.escape(n)}</td><td>{html.escape(d)}</td></tr>' for k, n, d in ctx["stale"])
    op = "".join(f'<tr><td><a href="s/{sid}.html">{sid}</a></td><td>{html.escape(t)}</td></tr>' for sid, t in ctx["opens"])
    open(os.path.join(outdir, "status.html"), "w", encoding="utf-8").write(page("Stale and open", f'<div class="hero"><div class="tag">STATUS</div><h1>Stale and conflicting numbers</h1><div class="rule"></div><p>Found by cross-checking workstream outputs and by provenance of ingested chapters. Owners rerun their stage; nothing here is hand-edited.</p><table><tr><th>Kind</th><th>Item</th><th>Detail</th></tr>{st}</table><h2>Open items collected from all sections</h2><table><tr><th>Section</th><th>Open item</th></tr>{op}</table></div>', "status.html"))
    return idx
