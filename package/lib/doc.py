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
RC8_SKIP = {"exec", "overview", "rc8", "revg", "cost", "requirements", "refs", "references", "aero","cfd","propulsion","sc","sas","structures","aeroelastics","gear","avionics","fuel_thermal","sixdof","cad","manufacturing","test","risks","build","assembly","testplan","flighttest","unconventional"}
RC8_GENERIC = "Revision note (rc8). This section's text was last rewritten on Rev G.2 rc7 or earlier. Rev G.2 rc8 (final, 2026-12-23) changes the main-gear fairing (d3h6, CFD +12.6 N, booked +20 N), the bill (23.179 kg) and the open-item list, but not this subsystem's design basis unless stated here; the rc8 changes and open items are in section 11C and the headline numbers on the executive page come from rc8. Where this section quotes rc7 bill, odds or drag, read the rc8 values from 11C. Numbers that are pulled from the headline fact keys (bill, MTOW P50, P(<= 25 kg), dash and joint odds) now show rc8 values even where the sentence names rc7; the bill differs by 0.026 kg and the odds by less than their rounding. Hand-typed rc7 numbers in the text are unchanged."
RC8_NOTE = {
 "gear": "Revision note (rc8). The gear fairing is now d3h6 (CFD +12.6 N on the true skin, booked +20 N) with a reconciled leg (16 x 1.5 mm round 7075-T6 tube, 10 mm Ti rod, strut MG-106 carrying about 830 N, pedestal 50 x 50 x 8 mm, pivot axis 7 mm over the skin, R3 lugs). Drag, mass and stowage statements below that name the D3 or earlier fairings are history; section 11C.2 and 11C.5 hold the rc8 values. Open: low-speed fairing lift loss and flare retune, 830 N lateral proof, 1.0 kN lug pull, 3-coupon well test.",
 "sixdof": "Revision note (rc8). The six-DOF rc8 rerun (PR #132) supersedes the rc7 dash cliff: the earlier cliff at +50 N was an autopilot light-off setting (Mach 0.975); with light-off at Mach 0.90 to 0.95 the dash is flat to +40 N and 71 % at +85 N. Flameout abort-to-idle lands 8 of 8; a dead core lands 0 of 8; the landing with the fairing's lift loss is 14 of 24 against 17 of 24 and its flare retune is not done. Details in 11C.3, 11C.4 and 11C.6.",
 "risks": "Revision note (rc8). Scores here are the rc7 judgement. rc8 adds or raises: landing flare with the fairing lift loss and nose-up moment, dead-stick return after core loss (0 of 8 in simulation), gear leg joint stiffness and lug pull proofs, hardware clearances under 1 mm in the fairing, GL engine and duct leak coupon unbooked. See 11C.8.",
 "testplan": "Revision note (rc8). Add to the test list: 830 N lateral proof at the gear axle, 1.0 kN lug pull proof, joint stiffness above 40 N/mm, 3-coupon wheel-well test, low-speed fairing CFD and flare retune check, dead-stick pattern and flameout-abort validation in six-DOF and on the bench (11C.6, 11C.8).",
 "cad": "Revision note (rc8). The rc8 CAD part set (draft PR 138, d3h6 gear as solids, shell, 202-part interference pass) is described in 11C.5. The CAD bill (23.209 kg) still carries rc6-era inputs and is not the booked bill.",
}
def load_section(path, missing):
    meta, body = parse_front(open(path, encoding="utf-8").read())
    if not re.search(r"^::status[^\n]*(UNDER REVIEW|rc5)", body, flags=re.M) and re.search(r"g2c\.(dash|joint|D8|D9|drag|k\b)|gd\.bill|gj\.bill|rc4\.(dash|joint)", body) or "x1.87" in body or "1.87" in body:
        body = re.sub(r"^::status ", "::status SUPERSEDED DRAG BASIS: dash, joint and drag figures from rc2c to rc4 in this section (including the x1.87 chain recalibration) are history; the Rev G.2 rc5 figures (CAD jet-on CFD drag, dash and joint) are in section 12.0 and the executive page. Mass, subsystem and procedure content stands. ", body, count=1, flags=re.M)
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
    if sec.meta.get("id") not in RC8_SKIP and facts.PKG_REV == "G2":
        blocks.insert(0, {"t": "note", "text": RC8_NOTE.get(sec.meta.get("id"), RC8_GENERIC)})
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
