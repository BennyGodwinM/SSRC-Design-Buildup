"""Slide deck: title, chapter status board, then per chapter one summary slide + one slide per figure/table."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from .common import *
BL, AM, TX, MU, GR = RGBColor(0x1F,0x5F,0xD0), RGBColor(0xA8,0x5F,0), RGBColor(0x0B,0x0C,0x0E), RGBColor(0x5B,0x60,0x68), RGBColor(0x1B,0x7F,0x4B)
def txt(sl, x, y, w, h, lines, font="IBM Plex Sans", size=14, bold=False, color=TX):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    for i, l in enumerate(lines if isinstance(lines, list) else [lines]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.text = l; p.space_after = Pt(4)
        for r in p.runs: r.font.name = font; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
def base(prs, tag, title, meta):
    sl = prs.slides.add_slide(prs.slide_layouts[6]); txt(sl, .5, .3, 9, .3, tag.upper(), "IBM Plex Mono", 10, color=BL); txt(sl, .5, .55, 12.3, .8, title if len(title) < 120 else title[:117] + "...", "IBM Plex Serif", 24 if len(title) < 55 else 18 if len(title) < 90 else 14)
    r = sl.shapes.add_shape(1, Inches(.5), Inches(1.35), Inches(.7), Emu(19050)); r.fill.solid(); r.fill.fore_color.rgb = RGBColor(0x2F,0x6F,0xEB); r.line.fill.background()
    txt(sl, .5, 7.05, 8, .3, f"Benny   {meta['date']}   SSRC-1 Rev E.6 · DRAFT", "IBM Plex Mono", 9, color=MU); return sl
def build_deck(chs, outdir, meta):
    prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
    sl = prs.slides.add_slide(prs.slide_layouts[6]); txt(sl, .8, 2.2, 11, 1, "Benny", "Instrument Sans", 48, True)
    txt(sl, .8, 3.5, 11.5, 1, "SSRC-1 Rev E.6: full design report", "IBM Plex Serif", 32); txt(sl, .8, 4.5, 11, .5, f"Canard-delta supersonic RC aircraft · {meta['date']} · DRAFT", "IBM Plex Mono", 12, color=MU)
    st = summary_stats(chs); sl = base(prs, "Status", f"Report status: {st['complete_pct']} % complete", meta)
    txt(sl, .5, 1.6, 12, 5, [f"{c['num']:>3}  {c['title']}   [{c['status']}]" for c in chs], "IBM Plex Mono", 12)
    for c in chs:
        sl = base(prs, f"{c['num']} · {c['status']}", c["title"], meta)
        res = [f"{r['name']}: {r.get('us','')} ({r.get('si','')})" if r.get("si") else f"{r['name']}: {r.get('us','')}" for r in c.get("results", [])]
        txt(sl, .5, 1.6, 12.2, 1.2, [c.get("abstract") or c["scope"]], size=13 if len(c.get("abstract") or "") < 500 else 11)
        if c.get("banner"): txt(sl, .5, 6.1, 12.2, .8, [c["banner"]], "IBM Plex Mono", 9, color=AM)
        for k in range(0, len(res), 9):
            tgt = sl if k == 0 else base(prs, f"{c['num']} · results (cont.)", c["title"], meta)
            txt(tgt, .5, 3.0 if k == 0 else 1.6, 12.2, 3.1, res[k:k+9], size=12)
        if c.get("open_items"): txt(sl, .5, 6.6, 12.2, .4, ["Open: " + "; ".join(c["open_items"][:2])[:230]], size=9, color=MU)
        for f in c.get("figures", []):
            p = os.path.join(c["_dir"], f["path"])
            if not os.path.exists(p): continue
            s2 = base(prs, f"{c['num']} · figure", f["caption"], meta); pic = s2.shapes.add_picture(p, Inches(1), Inches(1.6), height=Inches(5.3))
            if pic.width > Inches(11.3): r_ = Inches(11.3) / pic.width; pic.width = Inches(11.3); pic.height = int(pic.height * r_)
        for t in c.get("tables", []):
            for k in range(0, len(t["rows"]), 12):
                rows = t["rows"][k:k+12]; cap = t["caption"] + (f" (rows {k+1}-{k+len(rows)})" if len(t["rows"]) > 12 else "")
                s2 = base(prs, f"{c['num']} · table", cap, meta); nc = len(t["head"])
                tb = s2.shapes.add_table(len(rows)+1, nc, Inches(.5), Inches(1.6), Inches(12.3), Inches(.3)*(len(rows)+1)).table
                for j, h in enumerate(t["head"]): tb.cell(0, j).text = str(h)[:40]
                for i, r in enumerate(rows):
                    for j, v in enumerate(r[:nc]): tb.cell(i+1, j).text = str(v)[:120]
                for ri, row in enumerate(tb.rows):
                    for cell in row.cells:
                        cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor(0x2F,0x6F,0xEB) if ri == 0 else RGBColor(0xFF,0xFF,0xFF) if ri % 2 else RGBColor(0xF6,0xF7,0xF9)
                        for p_ in cell.text_frame.paragraphs:
                            for r_ in p_.runs: r_.font.size = Pt(9 if nc > 5 else 10); r_.font.name = "IBM Plex Mono" if ri == 0 else "IBM Plex Sans"; r_.font.color.rgb = RGBColor(255,255,255) if ri == 0 else TX
    p = os.path.join(outdir, "SSRC1_RevE_Design_Review.pptx"); prs.save(p); return p
