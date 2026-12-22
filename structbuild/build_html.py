"""Render BUILD_STRUCTURE.md to a branded single-file HTML (figures embedded) -> structbuild/SSRC1_RevF2_Structure_Build.html.  python3 -m structbuild.build_html"""
import base64, os, re, markdown
H = os.path.dirname(os.path.abspath(__file__)); md = open(os.path.join(H, "BUILD_STRUCTURE.md")).read()
figs = {"3.1": "fig3_1_planform", "4.1": "fig4_1_stacks", "4.2": "fig4_2_zones", "3.4": "fig3_4_finfit", "3.6": "fig3_6_canard_stub", "5.1": "fig5_1_tooling", "6.1": "fig6_1_cure", "7.1": "fig7_1_whiffle"}
where = {"### 3.1": ["3.1"], "### 3.2": ["3.4"], "### 3.5": ["3.6"], "### 4.1": ["4.1"], "### 4.4": ["4.2"], "## 5.": ["5.1"], "**6.3": ["6.1"], "**7.2": ["7.1"]}
out = []
for line in md.split("\n"):
    out.append(line)
    for k, v in where.items():
        if line.startswith(k):
            for f in v:
                b = base64.b64encode(open(os.path.join(H, "figs", figs[f]+".png"), "rb").read()).decode(); out.append(f'\n<figure><img src="data:image/png;base64,{b}" alt="FIG {f}"><figcaption>FIG {f}</figcaption></figure>\n')
body = markdown.markdown("\n".join(out), extensions=["tables"])
body = re.sub(r"<h1>(.*?)</h1>", r'<div class="tag">REV F.2 STRUCTURE</div><h1>\1</h1>', body)
css = """:root{--bg:#fff;--s:#F6F7F9;--bd:#E3E5E9;--tx:#0B0C0E;--mu:#5B6068;--bl:#1F5FD0}
body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:var(--tx);background:var(--bg);max-width:860px;margin:40px auto;padding:0 20px}
h1{font:500 30px 'IBM Plex Serif',Georgia,serif}h2{font:500 22px 'IBM Plex Serif',Georgia,serif;margin-top:2em;border-top:1px solid var(--bd);padding-top:.6em}h3{font-size:15px;font-weight:600}
.tag,code{font-family:'IBM Plex Mono',ui-monospace,monospace}.tag{font-size:11px;letter-spacing:.08em;color:var(--bl)}code{font-size:12px;color:var(--bl)}
table{border-collapse:collapse;width:100%;font-size:12.5px;margin:1em 0}th,td{border-bottom:1px solid var(--bd);padding:5px 8px;text-align:left;vertical-align:top}th{color:var(--mu);font-weight:600}
figure{margin:1.2em 0}img{max-width:100%}figcaption{font:11px 'IBM Plex Mono',monospace;color:var(--mu)}"""
fonts = '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=IBM+Plex+Mono&family=Instrument+Sans:wght@700&display=swap" rel="stylesheet">'
open(os.path.join(H, "SSRC1_RevF2_Structure_Build.html"), "w").write(f"<!doctype html><meta charset=utf-8><title>SSRC-1 Rev F.2 structure and build</title>{fonts}<style>{css}</style>{body}")
print("ok")
