"""Slide decks (.pptx), one per section group so no deck gets unwieldy. Built from the same blocks as the site and report."""
import os, re, io, html
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
BG, TX, MU, BL, AM, BD = RGBColor(0xFF,0xFF,0xFF), RGBColor(0x0B,0x0C,0x0E), RGBColor(0x5B,0x60,0x68), RGBColor(0x1F,0x5F,0xD0), RGBColor(0xA8,0x5F,0x00), RGBColor(0xE3,0xE5,0xE9)
SERIF, SANS, MONO = "IBM Plex Serif", "IBM Plex Sans", "IBM Plex Mono"
def tex_png(t):
    t = t.replace("\\tfrac", "\\frac").replace("\\!", "").replace("\\left", "").replace("\\right", "").replace("\\mathbf{1}", "1").replace("\\quad", "\\ \\ ").replace("\\qquad", "\\ \\ \\ ").replace("\\,", "\\ ")
    t = re.sub(r"<[^>]+>", "", t)
    fig = plt.figure(figsize=(8, 1.0)); fig.text(0.02, 0.5, f"${t}$", fontsize=22, va="center", color="#0B0C0E")
    b = io.BytesIO()
    try: fig.savefig(b, format="png", dpi=150, bbox_inches="tight", pad_inches=.05, facecolor="white")
    except Exception: plt.close(fig); return None
    plt.close(fig); b.seek(0); return b
def txt(sl, x, y, w, h, text, size=14, color=TX, font=SANS, bold=False, align=None):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    for i, ln in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); r = p.add_run(); r.text = ln; r.font.size = Pt(size); r.font.color.rgb = color; r.font.name = font; r.font.bold = bold
        if align: p.alignment = align
    return tb
def frame(prs, tag, title, date, n, build):
    sl = prs.slides.add_slide(prs.slide_layouts[6]); sl.background.fill.solid(); sl.background.fill.fore_color.rgb = BG
    txt(sl, .5, .25, 9, .3, tag.upper(), 10, BL, MONO); txt(sl, .5, .5, 12.3, .7, title, 26, TX, SERIF)
    ln = sl.shapes.add_connector(1, Inches(.5), Inches(7.0), Inches(12.83), Inches(7.0)); ln.line.color.rgb = BD; ln.line.width = Pt(.75)
    txt(sl, .5, 7.05, 2, .3, "Benny", 11, TX, "Instrument Sans", True); txt(sl, 1.5, 7.07, 3, .3, f"{date} · build {build}", 9, MU, MONO); txt(sl, 11.6, 7.07, 1.3, .3, f"{n}", 9, MU, MONO, align=PP_ALIGN.RIGHT)
    return sl
def plain(md): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", __import__("markdown").markdown(re.sub(r"\[@[^\]]+\]", "", md)))).strip())
def short(t, n=520): return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " …"
MAIN_FIG, MAIN_EQ, MAIN_TBL, MAIN_TXT = 3, 1, 1, 3
def build_group(gname, secs, ctx, outdir, fname):
    """Main deck = per section: title/key numbers, a few text, equation, figure and table slides, open items.
    Everything else follows a BACKUP divider (full theory, all equations, all figures and tables)."""
    prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5); cnt = [0]
    def F(tag, title):
        cnt[0] += 1; return frame(prs, tag, title, ctx["date"], cnt[0], ctx["build"])
    main, back = [], []
    def title_slide():
        sl = F(f"SSRC-1 {ctx['rev']} · detailed design", f"{gname}"); txt(sl, .5, 2.2, 12, 1, "Section deck: main slides, then backup slides with the full detail", 18, MU, SANS); txt(sl, .5, 3.1, 12, 3.6, "\n".join(f"{s.num}  {s.title}" for s in secs), 14, TX, MONO)
    main.append(title_slide)
    for s in secs:
        def head(s=s):
            sl = F(f"Section {s.num} · {s.meta.get('status','draft')}", s.title)
            keys = [b for b in s.blocks if b["t"] == "key"]; y = 1.6
            for i, k in enumerate(keys[:6]):
                txt(sl, .5 + (i % 3) * 4.1, y + (i // 3) * 1.3, 3.9, .6, k["val"], 20, AM, SERIF); txt(sl, .5 + (i % 3) * 4.1, y + (i // 3) * 1.3 + .6, 3.9, .4, k["label"].upper(), 10, MU, MONO)
            st = next((b for b in s.blocks if b["t"] == "status"), None)
            if st: txt(sl, .5, 4.4, 12.3, 2.2, short(plain(st["text"]), 700), 16, TX)
        main.append(head)
        used = dict(fig=0, eq=0, tbl=0, txt=0); cur_h = None; pending = []
        def put(kind, fn):
            used[kind] += 1; (main if used[kind] <= {"fig": MAIN_FIG, "eq": MAIN_EQ, "tbl": MAIN_TBL, "txt": MAIN_TXT}[kind] else back).append(fn)
        def flush_text():
            nonlocal pending
            if pending:
                h = cur_h or s.title; body = short("\n\n".join(pending), 1400)
                def f(h=h, body=body, s=s):
                    sl = F(f"{s.num} · {h}", h); txt(sl, .5, 1.5, 12.3, 5.3, body, 16)
                put("txt", f); pending = []
        for b in s.blocks:
            t = b["t"]
            if t == "h2": flush_text(); cur_h = b["text"]
            elif t == "p": pending.append(plain(b["md"]))
            elif t == "eq":
                lead = short(" ".join(pending), 600); pending = []; png = tex_png(b["tex"])
                if png:
                    def f(b=b, lead=lead, png=png, h=cur_h or s.title, s=s):
                        sl = F(f"{s.num} · equation ({b['n']})", h)
                        if lead: txt(sl, .5, 1.4, 12.3, 1.6, lead, 15)
                        _im = Image.open(png); _w, _h = _im.size; png.seek(0); _hh = min(1.4, 11.8 * _h / _w)
                        sl.shapes.add_picture(png, Inches(.8), Inches(3.4), height=Inches(_hh)); txt(sl, .8, 5.6, 11, .5, f"Eq. {b['n']}", 11, MU, MONO)
                    put("eq", f)
            elif t == "fig" and not b["missing"]:
                lead = short(" ".join(pending), 380); pending = []
                def f(b=b, lead=lead, h=cur_h or s.title, s=s):
                    sl = F(f"{s.num} · FIG {b['n']}", h)
                    if lead: txt(sl, .5, 1.25, 12.3, 1.0, lead, 13)
                    top = 2.3 if lead else 1.4; w, hh = Image.open(b["path"]).size; sc = min(12.3 / w, (6.0 - top) / hh); iw, ih = w * sc, hh * sc
                    sl.shapes.add_picture(b["path"], Inches(.5 + (12.3 - iw) / 2), Inches(top), width=Inches(iw)); txt(sl, .5, 6.1, 12.3, .8, short(b["cap"] + ("  Source: " + b["src"] if b["src"] else ""), 300), 11, MU)
                put("fig", f)
            elif t == "table":
                flush_text(); rows = [[re.sub(r"\*\*", "", c.strip()) for c in ln.strip().strip("|").split("|")] for ln in b["md"].splitlines() if not re.match(r"^\|[-\s|:]+\|$", ln.strip())]
                if not rows or len(rows) > 16: continue
                def f(b=b, rows=rows, h=cur_h or s.title, s=s):
                    sl = F(f"{s.num} · TBL {b['n']}", h); nr, nc = len(rows), max(len(r) for r in rows)
                    tb = sl.shapes.add_table(nr, nc, Inches(.5), Inches(1.5), Inches(12.3), Inches(.38 * nr)).table
                    for i, r in enumerate(rows):
                        for j in range(nc):
                            c = tb.cell(i, j); c.text = r[j] if j < len(r) else ""
                            for p_ in c.text_frame.paragraphs:
                                for rr in p_.runs: rr.font.size = Pt(12 if nc < 6 else 9); rr.font.name = SANS; rr.font.bold = i == 0
                put("tbl", f)
        flush_text()
        ops = [b["text"] for b in s.blocks if b["t"] == "open"]
        if ops:
            def f(ops=ops, s=s):
                sl = F(f"{s.num} · open items", "What remains open"); txt(sl, .5, 1.5, 12.3, 5.3, "\n\n".join("• " + short(o, 330) for o in ops[:6]), 14, TX)
            main.append(f)
    for fn in main: fn()
    if back:
        sl = F("Backup", "Backup slides: full theory, equations, figures and tables"); txt(sl, .5, 2.4, 12, 1.5, "Everything below supports the main slides and is in the section pages of the master site.", 18, MU)
        for fn in back: fn()
    p = os.path.join(outdir, fname); prs.save(p); return p, cnt[0]
