"""Render the design report (REPORT_ABM + R2 + R3) and the build pack as benny-brand HTML (light mode, embedded figures).  -> SSRC1_ABM_Design_Report_G2.html, SSRC1_ABM_Build_Pack_G2.html"""
import os, re, base64, datetime, markdown
HERE = os.path.dirname(os.path.abspath(__file__)); TODAY = datetime.date.today().isoformat()
CSS = """:root{--bg:#fff;--s:#F6F7F9;--b:#E3E5E9;--t:#0B0C0E;--m:#5B6068;--bl:#1F5FD0;--am:#A85F00}*{box-sizing:border-box}body{font:14px/1.45 'IBM Plex Sans',system-ui,sans-serif;color:var(--t);background:var(--bg);margin:0}main{max-width:920px;margin:0 auto;padding:40px 24px}
h1{font:500 30px/1.2 'IBM Plex Serif',Georgia,serif;margin:.2em 0 .6em}h2{font:500 22px/1.25 'IBM Plex Serif',Georgia,serif;margin:1.6em 0 .5em;border-top:1px solid var(--b);padding-top:18px}h3{font:600 15px 'IBM Plex Sans',sans-serif;margin:1.2em 0 .3em}code{font:12px 'IBM Plex Mono',ui-monospace,monospace}
p>code:only-child{display:block;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--bl);border-top:1px solid var(--b);padding-top:18px;margin-top:28px}table{border-collapse:collapse;width:100%;margin:10px 0;font-size:12.5px}th,td{border-bottom:1px solid var(--b);padding:4px 8px;text-align:left;vertical-align:top}th{color:var(--m);font:500 11px 'IBM Plex Mono',monospace;text-transform:uppercase}img{max-width:100%;margin:10px 0}em{color:var(--m)}
.tag{display:inline-block;font:500 11px 'IBM Plex Mono',monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--bl);border:1px solid var(--bl);border-radius:999px;padding:1px 9px;margin-right:6px}.warn{border-left:3px solid var(--am);padding:6px 14px;margin:18px 0;background:var(--s);border-radius:0 8px 8px 0}.warn b{color:var(--am)}
footer{margin-top:40px;border-top:1px solid var(--b);padding-top:10px;font:11px 'IBM Plex Mono',monospace;color:var(--m)}pre{background:var(--s);padding:8px;border-radius:8px;overflow:auto}
@media (prefers-reduced-motion:no-preference){main>*{animation:rise .5s ease both}@keyframes rise{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}}"""
def conv(text):
    """add US customary in parentheses after SI lengths and masses (outside code spans and image lines); remaining SI values are covered by the key table"""
    out = []
    for line in text.split("\n"):
        if line.startswith("![") or line.startswith("|---") or line.startswith("#"): out.append(line); continue
        parts = line.split("`")
        for i in range(0, len(parts), 2):
            p = parts[i]
            p = re.sub(r"(?<![\w/.\-])(\d+(?:\.\d+)?) mm(?![\w/²³\(])", lambda m: f"{m.group(1)} mm ({float(m.group(1))/25.4:.3g} in)" if float(m.group(1)) < 5000 else m.group(0), p)
            p = re.sub(r"(?<![\w/.\-])(\d+(?:\.\d+)?) kg(?![\w/\(])", lambda m: f"{m.group(1)} kg ({float(m.group(1))*2.2046:.3g} lb)", p)
            p = re.sub(r"(?<![\w/.\-])(\d+(?:\.\d+)?) m(?![\w/²³\.\(m])", lambda m: f"{m.group(1)} m ({float(m.group(1))*3.2808:.3g} ft)" if float(m.group(1)) < 200 else m.group(0), p)
            parts[i] = p
        out.append("`".join(parts))
    return "\n".join(out)
KEY = """
## Key figures in US customary units
| Quantity | SI | US customary |
|---|---|---|
| Module bore, burner | 127 mm | 5.00 in |
| Diffuser / burner / nozzle length | 0.15 / 0.40 / 0.17 m | 5.9 / 15.7 / 6.7 in (total 28.3 in) |
| Liner gauge | 0.5 mm IN625 | 0.020 in |
| Wet throat | 90 mm | 3.54 in |
| Engine exit plane / module end (fuselage station) | 1.85 / 2.57 m | 72.8 / 101.2 in |
| Reheat temperature | 2,000 K (fallback 2,100 K) | 3,140 F (3,320 F) |
| Burner pressure (flight, 9 km) | 115 kPa | 16.8 psia |
| Altitude of the dash | 9,000 m | 29,500 ft |
| Net thrust at M1.05, 9 km, P50 (current / R-lite) | 446 N / 470 N | 100 lbf / 106 lbf |
| Reheat fuel flow at 2,000 K | 17.4 g/s | 2.3 lb/min |
| Module net mass (booked) | 3.00 kg | 6.6 lb |
| Rating rpm (6 % / 8 %) | 88,000 / 89,600 | same |
| Wall limits (nominal / hot) | 1,300 / 1,400 K | 1,880 / 2,060 F |
"""
BANNER = "<div class='warn'><b>Unproven: nozzle Cv 0.99 and the C-D section.</b> The static stand runs the nozzle at pressure ratio about 1.15 (unchoked); flight is 3.3-3.9. Gate A cannot prove either. A cold-flow scale-nozzle test at pressure ratio 3-4 from rental air (about $2.2-2.8k, 2-3 weeks, doc 70 of the build pack) is the low-cost way to bound Cv. Units: dimensions in SI with US customary added in parentheses; other quantities see the key-figures table.</div>"
def emb_figs(html, bases):
    def f(m):
        for b in bases:
            p = os.path.join(b, m.group(1))
            if os.path.exists(p): return "src='data:image/png;base64,"+base64.b64encode(open(p, "rb").read()).decode()+"'"
        return m.group(0)
    return re.sub(r"src=\"([^\"]+\.png)\"", f, html)
def page(title, label, body):
    return f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{title}</title><link href='https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Serif:wght@500&family=Instrument+Sans:wght@700&display=swap' rel='stylesheet'><style>{CSS}</style></head><body><main><span class='tag'>{label}</span><span class='tag'>DRAFT REV B</span><span class='tag'>G.2 LAYOUT</span>{body}<footer><b style=\"font-family:'Instrument Sans';letter-spacing:-.025em;font-size:13px\">Benny</b> &nbsp; {TODAY} &nbsp; Sources: NASA TN D-7212, NACA RM E53H15, JetCat P550 datasheet V1.1, Cantera 3.2; see each section.</footer></main></body></html>"
def md2(t): return markdown.markdown(t, extensions=["tables"])
strip = lambda s: s.split("---", 2)[2] if s.startswith("---") else s
# ---------- design report
r1 = strip(open(os.path.join(HERE, "REPORT_ABM.md")).read()); r2 = open(os.path.join(HERE, "REPORT_ABM_R2.md")).read(); r3 = open(os.path.join(HERE, "REPORT_ABM_R3.md")).read()
r1 = r1.replace("# SSRC-1 P550 reheat module (ABM-1) and throttled-inlet test rig: detail, verification, procedures", "# SSRC-1 afterburner (ABM-1) and engine test rig: design report, G.2 layout")
r1 += "\n\n*Note: FIG D1-D4 above show the round-1 layout (diffuser 200, burner 400, nozzle 120 mm, 6 mm blanket). The current dimensioned drawings are FIG G.1-G.3 in Part III.*\n"
r2 = "\n\n# Part II. Round 2: held-flame options, outer layer, insulation, flange, stuck-open nozzle, tail envelope\n" + re.sub(r"^# .*\n", "", r2, count=1) + "\n![FIG E1](figs/figE1_envelope.png)\n*FIG E1 Envelope variants against the CAD skin (round-2 linear skin; superseded by the actual table in Part III).*\n"
r3 = "\n\n# Part III. Round 3: thrust levers, R-lite, Gate B, G.2 drawings and fit\n" + re.sub(r"^# .*\n", "", r3, count=1)
r3 += "\n\n## Figures\n![FIG L1 levers 9 km](figs/figL1_levers.png)\n*FIG L1 Thrust levers at M1.05, 9 km.*\n\n![FIG L1b levers 8 km](figs/figL1_levers_8000.png)\n*FIG L1b Thrust levers at M1.05, 8 km.*\n\n![FIG G3](figs/figG3_ga.png)\n*FIG G.3 General arrangement, G.2 layout.*\n\n![FIG G1](figs/figG1_g2_tail.png)\n*FIG G.1 Required radius against the actual G.2 skin.*\n\n![FIG G2](figs/figG2_details.png)\n*FIG G.2 Spray face and Cv 0.99 nozzle section.*\n"
body = md2(conv(r1)) + md2(conv(r2)) + md2(conv(r3))
body = body.replace("<h1>SSRC-1 afterburner", BANNER + md2(KEY) + "<h1>SSRC-1 afterburner", 1) if False else BANNER + md2(KEY) + body
html = emb_figs(page("SSRC-1 afterburner and engine test rig: design report (G.2)", "AFTERBURNER REPORT", body), [HERE])
open(os.path.join(HERE, "SSRC1_ABM_Design_Report_G2.html"), "w").write(html); print("report", len(html))
# ---------- build pack
BP = os.path.join(HERE, "buildpack"); docs = sorted(f for f in os.listdir(BP) if f.endswith(".md"))
parts = [BANNER, md2(KEY)]
for d in docs: parts.append(md2(conv(open(os.path.join(BP, d)).read())))
import csv
rows = list(csv.reader(open(os.path.join(BP, "60_BOM.csv")))); t = "<h2>60 · Bill of materials</h2><table><tr>"+"".join(f"<th>{h}</th>" for h in rows[0])+"</tr>"+"".join("<tr>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in rows[1:])+"</table>"
parts.insert(-1, t)
fig = "<h2>Drawings</h2>" + "".join(f"<img src=\"figs/{f}\" alt=\"{f}\">" for f in ("figG3_ga.png", "figG1_g2_tail.png", "figG2_details.png", "figR1_rig.png", "figC1_sequence.png"))
parts.insert(1, fig)
html = emb_figs(page("SSRC-1 afterburner build pack (G.2)", "BUILD PACK", "".join(parts)), [HERE, os.path.join(HERE, "figs")])
open(os.path.join(HERE, "SSRC1_ABM_Build_Pack_G2.html"), "w").write(html); print("pack", len(html))
