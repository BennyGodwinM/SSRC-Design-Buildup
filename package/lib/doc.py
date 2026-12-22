"""Content parser: content/*.md -> Section objects with typed blocks (shared by site, report and deck renderers).
Directives (one per line):  ::fig REF | caption | source     ::gen NAME | caption | source     ::key label | {{fact}} or text
                            ::anim REF.gif|.mp4|.webm | caption | source   (needs REF stem + "_still.png" beside it; site plays it, report and decks use the still)
                            ::open text     ::note text     $$ latex $$ (single line or multi-line)     [@key] citations
Everything else is Markdown. {{fact.key}} placeholders resolve through lib/facts.py."""
import re, os, glob, json, html, importlib, sys
import markdown as MD
from . import facts, refs, tex
PKG = refs.PKG
CITES = json.load(open(os.path.join(PKG, "content", "citations.json")))
for _f in sorted(glob.glob(os.path.join(PKG, "content", "citations_*.json"))): CITES.update(json.load(open(_f)))
def md(t): return MD.markdown(t, extensions=["tables", "sane_lists"])
class Sec:
    def __init__(s, meta, blocks, path): s.meta = meta; s.blocks = blocks; s.path = path; s.id = meta["id"]; s.num = meta["num"]; s.title = meta["title"]; s.cited = []
def parse_front(t):
    m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S); meta = {}
    for ln in m.group(1).splitlines():
        k, _, v = ln.partition(":"); v = v.strip()
        meta[k.strip()] = [x.strip() for x in v[1:-1].split(",") if x.strip()] if v.startswith("[") else v
    return meta, m.group(2)
def gen_fig(name):
    sys.path.insert(0, PKG)
    mod = importlib.import_module(f"figs_gen.{name.split('.')[0]}")
    return mod.make(name.split(".")[1] if "." in name else None)
def load_section(path, missing):
    meta, body = parse_front(open(path, encoding="utf-8").read())
    if not re.search(r"^::status[^\n]*UNDER REVIEW", body, flags=re.M) and re.search(r"g2c\.(dash|joint|D8|D9|drag|k\b)|gd\.bill|gj\.bill|rc4\.(dash|joint)", body) or "x1.87" in body or "1.87" in body:
        body = re.sub(r"^::status ", "::status DRAG BASIS UNDER REVIEW: the drag, dash-probability and joint numbers in this section (rc2c / rc4, including the x1.87 recalibration) are NOT headline numbers; a second CFD thread found that part of the 3-D Euler pressure drag was suction on closed blunt bases (a modelling artefact), and corrected numbers are expected as Rev G.2 rc5. Mass, subsystem and procedure content stands. ", body, count=1, flags=re.M)
    body = facts.resolve(body, missing, meta.get("basis")); blocks = []; buf = []; sec = Sec(meta, blocks, path); n = {"fig": 0, "tbl": 0, "eq": 0}
    def flush():
        t = "\n".join(buf).strip(); buf.clear()
        if not t: return
        parts = []; cur = []; tab = None
        for ln in t.splitlines():
            is_t = ln.startswith("|")
            if cur and is_t != tab: parts.append(("\n".join(cur), tab)); cur = []
            tab = is_t; cur.append(ln)
        if cur: parts.append(("\n".join(cur), tab))
        for part, is_t in parts:
            part = part.strip()
            if not part: continue
            if is_t: blocks.append({"t": "table", "md": part})
            elif part.startswith("### "): blocks.append({"t": "h3", "text": part[4:]})
            elif part.startswith("## "): blocks.append({"t": "h2", "text": part[3:]})
            else: blocks.append({"t": "p", "md": part})
    lines = body.splitlines(); i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("## ") or ln.startswith("### "): flush(); buf.append(ln); flush()
        elif ln.startswith("::"):
            flush(); d, _, rest = ln[2:].partition(" "); parts = [x.strip() for x in rest.split("|")]
            if d in ("fig", "gen", "anim"):
                n["fig"] += 1
                p = refs.path(parts[0]) if d in ("fig", "anim") else gen_fig(parts[0]); anim = None
                if d == "anim" and p and p.lower().endswith((".gif", ".mp4", ".webm", ".webp")):
                    anim = p; st = os.path.splitext(p)[0] + "_still.png"; p = st if os.path.exists(st) else None
                if p and p.lower().endswith(".pdf"):
                    png = p[:-4] + "_p1.png"
                    if not os.path.exists(png): refs.sh("pdftoppm", "-r", "90", "-png", "-singlefile", p, png[:-4])
                    p = png
                blocks.append({"t": "fig", "n": f'{sec.num}.{n["fig"]}', "path": p, "cap": parts[1] if len(parts) > 1 else "", "src": parts[2] if len(parts) > 2 else "", "missing": p is None or not os.path.exists(p or ""), "anim": anim})
                if blocks[-1]["missing"]: missing.append(parts[0])
            elif d == "key": blocks.append({"t": "key", "label": parts[0], "val": parts[1]})
            elif d == "open": blocks.append({"t": "open", "text": rest})
            elif d == "note": blocks.append({"t": "note", "text": rest})
            elif d == "status": blocks.append({"t": "status", "text": rest})
            elif d == "md":
                txt = refs.read(parts[0]); mx = int(parts[2]) if len(parts) > 2 else 12000
                if txt is None: missing.append(parts[0]); blocks.append({"t": "note", "text": f"[source missing: {parts[0]}]"})
                else:
                    txt = re.sub(r"^#{1,3} ", "#### ", txt, flags=re.M)[:mx]
                    blocks.append({"t": "note", "text": f"Source: {parts[0]} ({parts[1] if len(parts)>1 else ''})"}); blocks.append({"t": "p", "md": facts.resolve(txt, missing) if False else txt})
            elif d == "refs": blocks.append({"t": "refs"})
        elif ln.strip().startswith("$$"):
            flush(); s = ln.strip()[2:]
            while not s.rstrip().endswith("$$"): i += 1; s += " " + lines[i].strip()
            n["eq"] += 1; blocks.append({"t": "eq", "tex": s.rstrip()[:-2].strip(), "n": f'{sec.num}.{n["eq"]}'})
        elif ln.strip() == "": flush(); 
        else: buf.append(ln)
        i += 1
    flush(); t = 0
    bs = meta.get("basis")
    if bs == "F2" and facts.PKG_REV != "F2":
        blocks.insert(0, {"t": "note", "text": f"Rev F.2 reference. This section still describes the Rev F.2 (P1000) subsystems and its numbers are read from the f2 fact set. It is awaiting its {facts.REV_LABEL} rerun; the {facts.REV_LABEL} baseline candidate is described in sections 1 and 11B."})
    elif bs in ("G", "G1", "mixed") and facts.PKG_REV == "G2":
        blocks.insert(0, {"t": "note", "text": "Awaiting Rev G.2 rerun. This section's numbers are from Rev G.0/G.1 workstream results (g1 fact set; parts marked Rev F.2 are older) and have not been rerun on Rev G.2 (provisional). They are not wrong as a Rev G.1 reference, but they do not describe the G.2 vehicle (ABM-1 afterburner, 5.0 kg tank, up fins only, 28 kPa cap). The G.2 baseline candidate is in sections 1 and 11B."})
    for b in blocks:
        if b["t"] == "table": t += 1; b["n"] = f'{sec.num}.{t}'
    return sec
def load_all():
    missing = []; secs = []
    for p in sorted(glob.glob(os.path.join(PKG, "content", "[0-9]*.md"))): secs.append(load_section(p, missing))
    cited = []
    for s in secs:
        for b in s.blocks:
            for k in [x for g in re.findall(CITE_RE, b.get("md", "") + b.get("text", "") + b.get("src", "") + b.get("cap", "")) for x in re.findall(r"[A-Za-z0-9_]+", g)]: 
                if k not in cited: cited.append(k)
    return secs, cited, missing
CITE_RE = r"\[@([A-Za-z0-9_]+(?:;\s*@[A-Za-z0-9_]+)*)\]"
def inline(text, cited):
    def c(m):
        ks = re.findall(r"[A-Za-z0-9_]+", m.group(1)); out = []
        for k in ks:
            if k not in CITES or k not in cited: out.append("?"); continue
            out.append(f'<a class="cite" href="#ref-{k}">{cited.index(k)+1}</a>')
        return '<span class="cite">[' + ", ".join(out) + "]</span>"
    return re.sub(CITE_RE, c, text)
def block_html(b, cited, figsrc=lambda p: p, link_prefix="", animsrc=None):
    t = b["t"]
    if t == "p": return inline(md(b["md"]), cited)
    if t == "h2": return f'<h2 id="{re.sub("[^a-z0-9]+","-",b["text"].lower()).strip("-")}">{html.escape(b["text"])}</h2>'
    if t == "h3": return f'<h3>{html.escape(b["text"])}</h3>'
    if t == "table": return f'<div class="tblwrap"><div class="tag">TBL {b["n"]}</div>' + inline(md(b["md"]), cited) + "</div>"
    if t == "eq": return tex.block(b["tex"], b["n"])
    if t == "fig":
        if b["missing"]: return f'<div class="figmiss">FIG {b["n"]} missing: {html.escape(b["cap"])}</div>'
        if b.get("anim") and animsrc:
            a = animsrc(b["anim"]); tagn = "ANIM"
            media = f'<video controls loop muted autoplay playsinline poster="{figsrc(b["path"])}" src="{a}"></video>' if a.lower().endswith((".mp4", ".webm")) else f'<img loading="lazy" class="anim" src="{a}" alt="{html.escape(b["cap"])}">'
            return f'<figure>{media}<figcaption><span class="tag">ANIM {b["n"]}</span> {inline(html.escape(b["cap"]), cited)}<span class="src">{inline(html.escape(b["src"]), cited)}</span></figcaption></figure>'
        return f'<figure><img loading="lazy" src="{figsrc(b["path"])}" alt="{html.escape(b["cap"])}"><figcaption><span class="tag">FIG {b["n"]}</span> {inline(html.escape(b["cap"]), cited)}<span class="src">{inline(html.escape(b["src"]), cited)}</span></figcaption></figure>'
    if t == "open": return f'<div class="open"><span class="tag am">OPEN</span> {inline(html.escape(b["text"]), cited)}</div>'
    if t == "note": return f'<div class="note">{inline(html.escape(b["text"]), cited)}</div>'
    if t == "status": return f'<div class="status">{inline(html.escape(b["text"]), cited)}</div>'
    if t == "refs": return "<ol class='refs'>" + "".join(f'<li id="ref-{k}">{html.escape(CITES[k]["cite"])} {("<a href=" + CITES[k]["url"] + ">" + CITES[k]["url"] + "</a>") if CITES[k].get("url") else ""}</li>' for k in cited if k in CITES) + "</ol>"
    if t == "key": return ""
    return ""
