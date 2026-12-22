"""NTRS-style technical report: one HTML file + PDF. Layout follows NASA STI technical-memorandum conventions (title page, report documentation page, abstract, contents, nomenclature, numbered sections, references, appendices). It is not a NASA publication and carries no NASA marks."""
import os, re, html, base64, json
from . import doc, facts, brand, refs, chapters
CSS = brand.TOK.replace(":root{", ":root[data-mode=never]{", 1) + """
:root{--bg:#fff;--sf:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0;--bf:#2F6FEB;--am:#A85F00}
""" + brand.BASE + """
body{max-width:820px;margin:0 auto;padding:0 28px;font-size:11pt}
.cover{min-height:92vh;display:flex;flex-direction:column;justify-content:center;page-break-after:always}.cover h1{font-size:34px;line-height:1.15}.cover .wm{font-size:44px}
.rdp td{border:1px solid var(--tx);padding:7px 9px}.rdp th{border:1px solid var(--tx)}
section.chap{page-break-before:always}section.chap>h2.t{font-size:24px;border:0;margin-top:0}
h2{page-break-after:avoid}h3{page-break-after:avoid}figure,.tblwrap,.eq{page-break-inside:avoid}
.toc a{color:var(--tx)}.toc div{display:flex;gap:10px;padding:2px 0;border-bottom:1px dotted var(--bd)}.toc .n{width:36px;font-family:'IBM Plex Mono',monospace;color:var(--mu)}
@page{size:Letter;margin:.8in .7in}
.refs li{margin:4px 0;font-size:10pt}
nav,.side{display:none}
"""
def img64(p):
    return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode() if p.lower().endswith(".png") else "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()
def build(secs, cited, ctx, chs, outdir, standalone=True):
    os.makedirs(outdir, exist_ok=True); fs = (lambda p: img64(p)) if standalone else (lambda p: p)
    toc = "".join(f'<div><span class="n">{s.num}</span><a href="#sec-{s.id}">{html.escape(s.title)}</a></div>' for s in secs)
    nom = [("AR", "aspect ratio"), ("C_D, C_L", "drag and lift coefficients"), ("C_{L,max}", "trimmed maximum lift coefficient"), ("D", "drag, lbf (N)"), ("T", "net thrust, lbf (N)"), ("M", "Mach number"), ("m, W", "mass (lb, kg); weight"), ("V_s, V_app", "stall and approach speed, kt"),
           ("x_cg", "center of gravity station aft of nose, ft (m)"), ("SM", "static margin, percent mean aerodynamic chord"), ("SAS", "stability augmentation system"), ("MTOW", "maximum take-off mass"), ("EGT", "exhaust gas temperature"),
           ("COTS", "commercial off-the-shelf"), ("CFD", "computational fluid dynamics"), ("FEA", "finite-element analysis"), ("MC", "Monte-Carlo"), ("P10 / P50 / P80 / P90", "percentiles of a sampled distribution"), ("T/D", "thrust divided by drag")]
    nomh = "<table><tr><th>Symbol</th><th>Meaning</th></tr>" + "".join(f"<tr><td>{html.escape(a.replace('_','').replace('{','').replace('}','').replace(chr(0x332),''))}</td><td>{b}</td></tr>" for a, b in nom) + "</table>"
    body = ""
    for s in secs:
        sb = "".join(doc.block_html(b, cited, fs) for b in s.blocks)
        ws = ctx["workstreams"].get(s.id, "")
        if ws and standalone: ws = ctx["workstreams_report"].get(s.id, "")
        body += f'<section class="chap" id="sec-{s.id}"><div class="tag">SECTION {s.num} · {s.meta.get("status","draft").upper()}</div><h2 class="t">{s.num}. {html.escape(s.title)}</h2>{sb}{ws}</section>'
    refs_h = "<ol class='refs'>" + "".join(f'<li id="ref-{k}">{html.escape(doc.CITES[k]["cite"])} {("<a href=%s>%s</a>" % (doc.CITES[k]["url"], doc.CITES[k]["url"])) if doc.CITES[k].get("url") else ""}</li>' for k in cited if k in doc.CITES) + "</ol>"
    facts_t = "<table><tr><th>Key</th><th>Value</th><th>Source file</th></tr>" + "".join(f"<tr><td><code>{k}</code></td><td>{html.escape(facts.s(k))}</td><td><code>{facts.F[k][0]}</code></td></tr>" for k in facts.F if not k.startswith(("tdm.", "pr.", "T.", "D."))) + "</table>"
    stale = "<table><tr><th>Kind</th><th>Item</th><th>Detail</th></tr>" + "".join(f"<tr><td>{k}</td><td>{html.escape(n)}</td><td>{html.escape(d)}</td></tr>" for k, n, d in ctx["stale"]) + "</table>"
    mat = "<table><tr><th>ID</th><th>Requirement</th><th>Status</th><th>Computed check</th></tr>" + "".join(f'<tr><td>{r["id"]}</td><td>{html.escape(r["text"])}</td><td><b>{r["status"]}</b></td><td>{html.escape(r["detail"])}</td></tr>' for r in ctx["matrix"]) + "</table>"
    honest = "<ul>" + "".join(f"<li>{x}</li>" for x in ctx["honest"]) + "</ul>"
    abstract = ctx["abstract"]
    rdp = f'<table class="rdp"><tr><th colspan=2>REPORT DOCUMENTATION PAGE (NTRS-style summary)</th></tr><tr><td>Report date</td><td>{ctx["date"]}</td></tr><tr><td>Report type</td><td>Technical report, detailed design, draft for chief-engineer review</td></tr><tr><td>Title</td><td>SSRC-1 {ctx["rev"]}: Detailed Design of a Supersonic RC Jet for the Boom Prize</td></tr><tr><td>Author</td><td>Benny (project owner and chief engineer), with Claude-generated analysis threads</td></tr><tr><td>Performing organization</td><td>SSRC-Design-Buildup project</td></tr><tr><td>Subject terms</td><td>supersonic RC aircraft, canard-delta, turbojet, Monte-Carlo, sensitivity, retractable gear, stability augmentation</td></tr><tr><td>Distribution</td><td>Project team</td></tr><tr><td>Build</td><td>{ctx["build"]}; generated by <code>python3 package/build.py</code></td></tr></table>'
    cover = f'<div class="cover"><div class="tag">TECHNICAL REPORT · {ctx["rev"]} · DRAFT</div><h1>SSRC-1 {ctx["rev"]}: detailed design of a supersonic RC jet for the Boom prize</h1><div class="rule"></div><p class="mono" style="color:var(--mu)">{ctx["date"]} · build {ctx["build"]}</p><div class="wm" style="margin-top:80px">Benny</div></div>'
    h = f'<!DOCTYPE html><html lang="en" data-mode="light"><head><meta charset="utf-8"><title>SSRC-1 {ctx["rev"]} detailed design report</title>{brand.FONTS}<style>{CSS}</style></head><body>{cover}<section><div class="tag">FRONT MATTER</div>{rdp}<h2>Abstract</h2><p>{html.escape(abstract)}</p><h2>Contents</h2><div class="toc">{toc}<div><span class="n">R</span><a href="#references">References</a></div><div><span class="n">A</span><a href="#appA">Appendix A: Requirements matrix</a></div><div><span class="n">B</span><a href="#appB">Appendix B: Stale and conflicting numbers</a></div><div><span class="n">C</span><a href="#appC">Appendix C: Fact register</a></div></div><h2>Nomenclature</h2>{nomh}<h2>Summary of status</h2>{honest}</section>{body}<section class="chap" id="references"><div class="tag">REFERENCES</div><h2 class="t">References</h2>{refs_h}</section><section class="chap" id="appA"><div class="tag">APPENDIX A</div><h2 class="t">Requirements matrix</h2>{mat}</section><section class="chap" id="appB"><div class="tag">APPENDIX B</div><h2 class="t">Stale and conflicting numbers</h2>{stale}</section><section class="chap" id="appC"><div class="tag">APPENDIX C</div><h2 class="t">Fact register</h2><p>Every number quoted in prose is read from the file named here.</p>{facts_t}</section><div style="margin-top:30px;border-top:1px solid var(--bd);padding-top:8px" class="mono"><span class="wm" style="font-size:13px">Benny</span> {ctx["date"]}</div></body></html>'
    fn = os.path.join(outdir, "report.html"); open(fn, "w", encoding="utf-8").write(h); return fn
def to_pdf(html_path, pdf_path, date):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"]); pg = b.new_page(); pg.goto("file://" + os.path.abspath(html_path)); pg.wait_for_timeout(800)
        pg.pdf(path=pdf_path, format="Letter", print_background=True, display_header_footer=True, margin={"top": "0.8in", "bottom": "0.8in", "left": "0.7in", "right": "0.7in"},
               header_template='<div style="font:8px monospace;color:#5B6068;width:100%;padding:0 .7in">SSRC-1 REV F · DETAILED DESIGN · DRAFT</div>',
               footer_template=f'<div style="font:8px monospace;color:#5B6068;width:100%;padding:0 .7in;display:flex;justify-content:space-between"><span><b style="font-family:sans-serif;font-size:10px;color:#0B0C0E">Benny</b> {date}</span><span>page <span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
        b.close()
