"""NTRS-style technical report (single HTML, print-ready) + PDF."""
from .common import *
import re
CSS = open(os.path.join(os.path.dirname(__file__), "brand.css")).read()
def chapter_html(c, ref_index):
    h = [f'<section id="ch-{c["id"]}"><h2>{c["num"]} &nbsp;{e(c["title"])}</h2>']
    h.append(f'<div class="meta"><span class="pill {"am" if c["status"]=="skeleton" else ""}">{c["status"].upper()}</span><span class="tag">Owner: {e(c.get("owner","-"))}</span>'
             + (f' <span class="tag">PR #{c["source"]["pr"]}</span>' if c.get("source", {}).get("pr") else "") + '</div>')
    if c.get("banner"): h.append(f'<p class="banner">{e(c["banner"])}</p>')
    if c["status"] == "skeleton": h.append(f'<p class="scope"><b>Scope when complete:</b> {e(c["scope"])}</p>')
    if c.get("abstract"): h.append(f'<p class="abs">{e(c["abstract"])}</p>')
    if c.get("results"):
        h.append(f'<h3>{c["num"]}.1 &nbsp;Key results</h3>' + table(["Quantity", "US customary", "SI", "Basis / source"],
                 [[r["name"], r.get("us", ""), r.get("si", ""), r.get("source", "")] for r in c["results"]]))
    if c.get("body_md"): h.append(md(c["body_md"]))
    for i, t in enumerate(c.get("tables", [])): h.append(f'<div class="cap">TBL {c["num"]}.{i+1} &nbsp;{e(re.sub(r"^(TBL|Table)\s*[\d.]+[:.]?\s*", "", t["caption"]))}</div>' + table(t["head"], t["rows"]))
    for i, f in enumerate(c.get("figures", [])):
        u = data_uri(c, f["path"])
        if u: h.append(f'<figure><img src="{u}" alt="{e(f["caption"])}"><div class="cap">FIG {c["num"]}.{i+1} &nbsp;{e(re.sub(r"^(FIG|Figure)\s*[\d.]+[:.]?\s*", "", f["caption"]))}' + (f' &nbsp;[{e(f["source"])}]' if f.get("source") else "") + '</div></figure>')
    if c.get("open_items"): h.append('<h3>Open items</h3><ul>' + "".join(f"<li>{e(x)}</li>" for x in c["open_items"]) + "</ul>")
    h.append("</section>"); return "".join(h)
def build_report(chs, outdir, meta):
    refs = []; seen = set()
    for c in chs:
        for s in c.get("sources", []):
            k = s.get("key") or s["cite"]
            if k not in seen: seen.add(k); refs.append(s)
    toc = "".join(f'<li><a href="#ch-{c["id"]}">{c["num"]} &nbsp;{e(c["title"])}</a> <span class="st {c["status"]}">{c["status"]}</span></li>' for c in chs)
    st = summary_stats(chs)
    body = "".join(chapter_html(c, None) for c in chs)
    rl = "".join(f'<li><span class="k">[{e(s.get("key", i+1))}]</span> {e(s["cite"])}' + (f' <a href="{e(s["url"])}">{e(s["url"])}</a>' if s.get("url") else "") + "</li>" for i, s in enumerate(refs))
    html_ = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>SSRC-1 Rev E.6 Technical Report</title><style>{CSS}</style></head><body><main>
<div class="docpage"><div class="tag">SSRC-1 TECHNICAL REPORT · REV E.6 · {e(meta["date"])}</div><h1>SSRC-1 Supersonic RC Aircraft: Rev E.6 Per-Component Design</h1><div class="rule"></div>
<table class="ntrs"><tr><th>Report no.</th><td>SSRC1-TR-E-{meta["date"].replace("-","")}</td><th>Status</th><td>DRAFT, {st["complete_pct"]} % of chapters complete</td></tr>
<tr><th>Author</th><td>Benny (chief engineer) with Claude workstreams</td><th>Units</th><td>US customary, SI in parentheses</td></tr>
<tr><th>Repository</th><td colspan="3">BennyGodwinM/SSRC-Design-Buildup, deliver/ pipeline build {e(meta["build"])}</td></tr></table>
<h3>Abstract</h3><p>{e(meta["abstract"])}</p>
<h3>Contents</h3><ol class="toc">{toc}</ol></div>{body}
<section id="refs"><h2>References</h2><ol class="refs">{rl or "<li>No sources registered yet.</li>"}</ol></section>
<footer>Generated {e(meta["date"])} by deliver/pipeline/build.py from chapter.json files. {st["by_status"]}</footer></main></body></html>'''
    p = os.path.join(outdir, "report.html"); open(p, "w").write(html_); return p
def to_pdf(htmlp, pdfp):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=["--no-sandbox"]); pg = b.new_page(); pg.goto("file://" + htmlp); pg.pdf(path=pdfp, format="Letter", margin=dict(top="18mm", bottom="18mm", left="16mm", right="16mm"), print_background=True); b.close()
