"""Workstream chapters: collect chapter*.json from the working tree and every aliased PR branch; render as 'Workstream results' blocks.
Provenance (source, commit date, baseline revision detected in the text) feeds the stale list. Nothing here edits another workstream's numbers."""
import os, json, re, html
from . import refs, doc
def scan():
    found = []
    for dp, dn, fn in os.walk(refs.ROOT):
        dn[:] = [d for d in dn if d not in (".git", "package", "deliver", "node_modules", "cache", "out")]
        for f in fn:
            if f == "chapter.json" or (f.startswith("chapter_") and f.endswith(".json")):
                found.append(("base", os.path.relpath(os.path.join(dp, f), refs.ROOT)))
    for a, b in refs.ALIASES.items():
        r = refs.sh("git", "ls-tree", "-r", "--name-only", f"origin/{b}")
        for f in r.stdout.decode().splitlines():
            bn = os.path.basename(f)
            if (bn == "chapter.json" or (bn.startswith("chapter_") and bn.endswith(".json"))) and not f.startswith(("deliver/", "package/")):
                found.append((a, f))
    return found
def rev_of(text):
    revs = re.findall(r"Rev(?:ision)?\s+([A-F])(?:[.\d]*)", text)
    return max(revs) if revs else "?"
def load():
    chs = {}
    for a, f in scan():
        try: d = json.loads(refs.read(f"{a}:{f}") or "null")
        except Exception: continue
        if not d: continue
        d["_ref"] = (a, f); d["_date"] = refs.commit_date(f"{a}:{f}"); d["_rev"] = rev_of(d.get("abstract", "") + d.get("body_md", "") + d.get("title", ""))
        cur = chs.get(d["id"])
        if cur is None or (a != "base" and cur["_ref"][0] == "base" and d["_date"] > cur["_date"]) or (a == "base" and cur["_ref"][0] == "base"): chs[d["id"]] = d
    return chs
def render(ch, cited, figsrc):
    a, f = ch["_ref"]; base = os.path.dirname(f); h = ""
    rev = ch["_rev"]; bad = rev != "?" and rev < "F"
    h += f'<div class="note"><span class="tag">WORKSTREAM RESULT</span> {html.escape(ch.get("title",ch["id"]))} · owner {html.escape(str(ch.get("owner","-")))} · <code>{a}:{f}</code> · {ch["_date"]} · baseline revision in text: {rev} {"<span class=\"pill warn\">STALE: predates Rev F</span>" if bad else ""}</div>'
    if ch.get("abstract"): h += doc.md(ch["abstract"])
    if ch.get("results"):
        h += '<div class="tblwrap"><table><tr><th>Quantity</th><th>Value</th><th>SI</th><th>Source</th></tr>' + "".join(f'<tr><td>{html.escape(str(r["name"]))}</td><td>{html.escape(str(r.get("us","")))}</td><td>{html.escape(str(r.get("si","")))}</td><td>{html.escape(str(r.get("source","")))}</td></tr>' for r in ch["results"]) + "</table></div>"
    for t in ch.get("tables", []):
        h += f'<div class="tblwrap"><div class="tag">{html.escape(t["caption"])}</div><table><tr>' + "".join(f"<th>{html.escape(str(x))}</th>" for x in t["head"]) + "</tr>" + "".join("<tr>" + "".join(f"<td>{html.escape(str(x))}</td>" for x in r) + "</tr>" for r in t["rows"]) + "</table></div>"
    body = ch.get("body_md", "")
    body = re.sub(r"^#{1,2} ", "#### ", body, flags=re.M)
    bh = doc.md(body)
    def _fix(m):
        rp = refs.path(f"{a}:{os.path.normpath(os.path.join(base, m.group(1)))}")
        return f'src="{figsrc(rp)}"' if rp else m.group(0)
    bh = re.sub(r'src="(?!https?:|/|\.\./img|data:)([^"]+)"', _fix, bh)
    h += bh
    for fg in ch.get("figures", []):
        p = refs.path(f"{a}:{os.path.join(base, fg['path'])}")
        if p: h += f'<figure><img loading="lazy" src="{figsrc(p)}" alt=""><figcaption>{html.escape(fg.get("caption",""))}<span class="src">{html.escape(fg.get("source",""))}</span></figcaption></figure>'
    for fg in ch.get("animations", []):
        p = refs.path(f"{a}:{os.path.join(base, fg['path'])}")
        if p: h += (f'<video controls loop muted style="max-width:100%" src="{figsrc(p)}"></video>' if p.endswith((".mp4", ".webm")) else f'<img style="max-width:100%" src="{figsrc(p)}">') + f'<div class="cap">{html.escape(fg.get("caption",""))}</div>'
    if ch.get("open_items"): h += "<h3>Open items (workstream)</h3><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in ch["open_items"]) + "</ul>"
    if ch.get("sources"): h += "<h3>Workstream sources</h3><ul>" + "".join(f'<li>{html.escape(s.get("cite",""))}</li>' for s in ch["sources"]) + "</ul>"
    return h
