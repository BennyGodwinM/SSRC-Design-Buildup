"""Interactive review site: index.html (the airplane), review.html (chapter explorer + lightbox), report.html (full web report), plus downloads."""
import shutil
from .common import *
SITECSS = open(os.path.join(os.path.dirname(__file__), "brand.css")).read() + """
nav.top{position:sticky;top:0;background:#fffe;backdrop-filter:blur(6px);border-bottom:1px solid var(--bd);padding:10px 24px;display:flex;gap:20px;align-items:center;z-index:5}
nav.top a{color:var(--mu);text-decoration:none;font:12px 'IBM Plex Mono',monospace;text-transform:uppercase;letter-spacing:.06em}nav.top a:hover,nav.top a.on{color:var(--bl)}
.wm{font:700 18px 'Instrument Sans',system-ui,sans-serif;letter-spacing:-.025em;margin-right:auto}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:18px 0}.card{border:1px solid var(--bd);border-radius:12px;padding:14px;background:var(--sf)}
.card b{display:block;font:500 28px 'IBM Plex Serif',serif;color:var(--bl)}.card span{font:11px 'IBM Plex Mono',monospace;color:var(--mu);text-transform:uppercase}
.bar{height:8px;background:var(--bd);border-radius:9px;overflow:hidden}.bar i{display:block;height:100%;background:var(--bf);width:0;transition:width 1.2s ease}
.plan{border:1px solid var(--bd);border-radius:12px;background:#fff;padding:8px}.plan svg{width:100%;height:auto}.ctl{display:flex;gap:12px;align-items:center;font:12px 'IBM Plex Mono',monospace;margin:6px 0 14px}.ctl input{flex:1}
.grid{display:grid;grid-template-columns:240px 1fr;gap:24px;max-width:1180px;margin:0 auto;padding:24px}.side a{display:block;padding:6px 8px;border-radius:8px;color:var(--tx);text-decoration:none;font-size:13px}.side a:hover,.side a.on{background:var(--sf);color:var(--bl)}
.gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}.gal img{width:100%;border:1px solid var(--bd);border-radius:10px;cursor:zoom-in}
#lb{position:fixed;inset:0;background:#000d;display:none;align-items:center;justify-content:center;z-index:9;cursor:zoom-out}#lb img{max-width:94vw;max-height:92vh;border-radius:8px;background:#fff}
.reveal{opacity:0;transform:translateY(14px);transition:all .6s}.reveal.in{opacity:1;transform:none}input.q{width:100%;padding:8px 10px;border:1px solid var(--bd);border-radius:8px;font:13px 'IBM Plex Mono',monospace}
.dl a{display:inline-block;margin:4px 10px 4px 0;padding:6px 12px;border:1px solid var(--bl);border-radius:99px;color:var(--bl);text-decoration:none;font:12px 'IBM Plex Mono',monospace}
"""
def nav(on):
    L = [("index.html", "The airplane"), ("review.html", "Review explorer"), ("report.html", "Full report"), ("deck.html", "Slides")]
    return '<nav class="top"><span class="wm">Benny</span>' + "".join(f'<a href="{h}" class="{"on" if h==on else ""}">{t}</a>' for h, t in L) + "</nav>"
def page(on, title, body, js=""):
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{SITECSS}</style></head><body>{nav(on)}{body}<div id="lb"><img alt=""></div><script>{js}</script></body></html>'
LB_JS = "const lb=document.getElementById('lb');document.querySelectorAll('.gal img,figure img').forEach(i=>i.onclick=()=>{lb.firstChild.src=i.src;lb.style.display='flex'});lb.onclick=()=>lb.style.display='none';const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting)x.target.classList.add('in')}));document.querySelectorAll('.reveal').forEach(e=>io.observe(e));"
def build_site(chs, out, meta):
    os.makedirs(out, exist_ok=True)
    g = json.load(open(os.path.join(ROOT, "deliver", "data", "geometry.json"))); st = summary_stats(chs)
    summ = next(c for c in chs if c["id"] == "summary")
    # --- the airplane page
    cards = "".join(f'<div class="card reveal"><b>{e(r.get("us","")).split(" ")[0]}<small style="font-size:13px"> {e(" ".join(r.get("us","").split(" ")[1:]))}</small></b><span>{e(r["name"])}</span></div>' for r in summ.get("results", []))
    prog = "".join(f'<tr><td><a href="review.html#{c["id"]}">{c["num"]} {e(c["title"])}</a></td><td style="width:40%"><div class="bar"><i data-w="{STATUS_PCT[c["status"]]}"></i></div></td><td>{c["status"]}</td></tr>' for c in chs)
    gal = "".join(f'<img loading="lazy" src="{data_uri(c, f["path"])}" alt="{e(f["caption"])}" title="{e(f["caption"])}">' for c in chs for f in c.get("figures", []) if data_uri(c, f["path"]))
    body = f'''<main><div class="tag">SSRC-1 · Rev E.6 · canard-delta · {meta["date"]}</div><h1>The airplane</h1><div class="rule"></div>
<p>{e(summ.get("abstract",""))}</p><div class="cards">{cards}</div>
<h2>Interactive planform: shock angle vs Mach</h2><p>Drag the slider. The Mach lines from the nose and canard show the shock cone half-angle, μ = asin(1/M), against the wing leading edge: a leading edge inside the Mach cone is subsonic-edge (lower wave drag). Geometry is read from <code>params/ssrc1_revE.json</code>.</p>
<div class="plan"><svg id="svg" viewBox="-0.1 -0.8 3.3 1.6"></svg></div>
<div class="ctl">Mach <input id="m" type="range" min="1.0" max="1.5" step="0.01" value="1.1"><b id="mv">1.10</b><span id="ang"></span> <button id="play" style="font:12px 'IBM Plex Mono';border:1px solid var(--bl);color:var(--bl);background:#fff;border-radius:99px;padding:3px 12px">animate</button></div>
<h2>Design report progress</h2><table>{prog}</table><p class="cap">Each bar is a chapter; skeletons fill in as workstream PRs land (deliver/pipeline/ingest.py).</p>
<h2>Figures</h2><div class="gal">{gal}</div>
<h2>Downloads</h2><div class="dl"><a href="SSRC1_RevE_Design_Review.pptx">Slide deck (.pptx)</a><a href="SSRC1_RevE_Technical_Report.pdf">Report (.pdf)</a><a href="SSRC1_RevE_Workbook.xlsx">Workbook (.xlsx)</a></div>
<footer>Units: US customary, SI in parentheses. Build {meta["build"]}.</footer></main>'''
    js = f'''const G={json.dumps(g)};const svg=document.getElementById('svg');const NS='http://www.w3.org/2000/svg';
function poly(pts,fill,st){{const p=document.createElementNS(NS,'polygon');p.setAttribute('points',pts.map(q=>q.join(',')).join(' '));p.setAttribute('fill',fill);p.setAttribute('stroke',st||'#0B0C0E');p.setAttribute('stroke-width',.006);svg.appendChild(p)}}
function surf(s,sem,xle){{const c=s.cr,t=s.ct,sw=sem*Math.tan(s.sweep_le);return [[xle,0],[xle+sw,sem],[xle+sw+t,sem],[xle+c,0]]}}
function mir(pts){{return pts.map(q=>[q[0],-q[1]])}}
function draw(M){{svg.innerHTML='';const mu=Math.asin(1/M);
const f=G.fus.map(q=>[q[0],q[1]]).concat(G.fus.slice().reverse().map(q=>[q[0],-q[1]]));poly(f,'#F6F7F9');
for(const k of [['wing',G.wing],['canard',G.canard]]){{const s=k[1],sem=s.span/2,p=surf(s,sem,s.x_le);poly(p,'#dbe7fb','#1F5FD0');poly(mir(p),'#dbe7fb','#1F5FD0')}}
poly([[G.fin.x_le,-.01],[G.fin.x_le+G.fin.cr,-.01],[G.fin.x_le+G.fin.cr,.01],[G.fin.x_le,.01]],'#A85F00','#A85F00');
for(const o of [[0,0,'#1F5FD0'],[G.canard.x_le,G.canard.span/2,'#2F6FEB']]){{for(const sg of [1,-1]){{const l=document.createElementNS(NS,'line');l.setAttribute('x1',o[0]);l.setAttribute('y1',sg*o[1]*0);l.setAttribute('x2',o[0]+1.4);l.setAttribute('y2',sg*(o[1]+1.4*Math.tan(mu)));l.setAttribute('stroke',o[2]);l.setAttribute('stroke-width',.008);l.setAttribute('stroke-dasharray','.04 .03');svg.appendChild(l)}}}}
const c=document.createElementNS(NS,'circle');c.setAttribute('cx',G.x_cg);c.setAttribute('cy',0);c.setAttribute('r',.03);c.setAttribute('fill','#A85F00');svg.appendChild(c);
document.getElementById('mv').textContent=M.toFixed(2);document.getElementById('ang').textContent='  Mach angle '+(mu*180/Math.PI).toFixed(1)+' deg; wing LE sweep '+(G.wing.sweep_le*180/Math.PI).toFixed(1)+' deg ('+((Math.PI/2-G.wing.sweep_le)<mu?'inside Mach cone: subsonic edge':'outside: supersonic edge')+')'}}
const m=document.getElementById('m');m.oninput=()=>draw(+m.value);draw(1.1);let t=null;document.getElementById('play').onclick=()=>{{if(t){{clearInterval(t);t=null;return}}let d=1;t=setInterval(()=>{{let v=+m.value+.01*d;if(v>=1.5||v<=1.0)d=-d;m.value=v;draw(v)}},40)}};
document.querySelectorAll('.bar i').forEach(i=>setTimeout(()=>i.style.width=i.dataset.w+'%',200));{LB_JS}'''
    open(os.path.join(out, "index.html"), "w").write(page("index.html", "SSRC-1 Rev E: the airplane", body, js))
    # --- review explorer
    side = "".join(f'<a href="#{c["id"]}" data-id="{c["id"]}">{c["num"]} {e(c["title"])} <small>({c["status"]})</small></a>' for c in chs)
    secs = ""
    for c in chs:
        sec = f'<section id="{c["id"]}" class="reveal"><h2>{c["num"]} {e(c["title"])}</h2><span class="pill {"am" if c["status"]=="skeleton" else ""}">{c["status"]}</span><span class="tag">{e(c.get("owner","-"))}</span>'
        if c.get("banner"): sec += f'<p class="banner">{e(c["banner"])}</p>'
        sec += f'<p class="scope">{e(c["scope"])}</p>' if c["status"] == "skeleton" else f'<p>{e(c.get("abstract",""))}</p>'
        if c.get("results"): sec += table(["Quantity", "US", "SI", "Source"], [[r["name"], r.get("us", ""), r.get("si", ""), r.get("source", "")] for r in c["results"]])
        for t in c.get("tables", []): sec += f'<div class="cap">{e(t["caption"])}</div>' + table(t["head"], t["rows"])
        sec += md(c.get("body_md", ""))
        for f in c.get("animations", []):
            u = data_uri(c, f["path"])
            if u: sec += (f'<video controls loop muted src="{u}" style="width:100%"></video>' if f["path"].endswith((".mp4", ".webm")) else f'<img src="{u}" style="width:100%">') + f'<div class="cap">{e(f["caption"])}</div>'
        sec += '<div class="gal">' + "".join(f'<figure style="margin:0"><img src="{data_uri(c, f["path"])}" alt=""><div class="cap">{e(f["caption"])}</div></figure>' for f in c.get("figures", []) if data_uri(c, f["path"])) + "</div>"
        if c.get("open_items"): sec += "<h3>Open items</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in c["open_items"]) + "</ul>"
        secs += sec + "</section>"
    rb = f'<div class="grid"><div class="side"><input class="q" id="q" placeholder="filter results..."><div style="margin-top:10px">{side}</div></div><div>{secs}</div></div>'
    js2 = LB_JS + "document.getElementById('q').oninput=e=>{const v=e.target.value.toLowerCase();document.querySelectorAll('section tr').forEach((r,i)=>{if(r.querySelector('th'))return;r.style.display=r.textContent.toLowerCase().includes(v)?'':'none'})};"
    open(os.path.join(out, "review.html"), "w").write(page("review.html", "SSRC-1 Rev E review explorer", rb, js2))
    # deck page: slides as HTML scroll-snap viewer
    slides = ""
    for c in chs:
        items = "".join(f'<li>{e(r["name"])}: <b>{e(r.get("us",""))}</b> {e(r.get("si",""))}</li>' for r in c.get("results", [])[:8])
        slides += f'<div class="sl"><div class="tag">{c["num"]} · {c["status"]}</div><h2 style="border:0;margin:4px 0">{e(c["title"])}</h2><p>{e(c.get("abstract") or c["scope"])}</p>{('<p class="banner">'+e(c["banner"])+'</p>') if c.get("banner") else ""}<ul>{items}</ul></div>'
        for f in c.get("figures", []):
            u = data_uri(c, f["path"])
            if u: slides += f'<div class="sl"><div class="tag">{c["num"]} · figure</div><h3>{e(f["caption"])}</h3><img src="{u}" style="max-height:70vh;max-width:100%"></div>'
    db = '<style>.deck{height:calc(100vh - 50px);overflow-y:auto;scroll-snap-type:y mandatory}.sl{height:calc(100vh - 50px);scroll-snap-align:start;padding:6vh 10vw;border-bottom:1px solid var(--bd)}</style>' + f'<div class="deck">{slides}</div><div class="dl" style="position:fixed;right:16px;bottom:12px"><a href="SSRC1_RevE_Design_Review.pptx">Download .pptx</a></div>'
    open(os.path.join(out, "deck.html"), "w").write(page("deck.html", "SSRC-1 Rev E slides", db, ""))
