import json, os, datetime, base64, html, mimetypes, re
import markdown as _md
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CH = os.path.join(ROOT, "deliver", "chapters")
from .registry import CHAPTERS
STATUS_PCT = {"skeleton": 0, "draft": 40, "review": 75, "final": 100}
def load_all():
    """Return ordered list of chapter dicts (registry order, then extras), skeletons filled from the registry."""
    have = {}
    for cid in sorted(os.listdir(CH)) if os.path.isdir(CH) else []:
        f = os.path.join(CH, cid, "chapter.json")
        if os.path.exists(f): d = json.load(open(f)); d["_dir"] = os.path.join(CH, cid); have[d["id"]] = d
    out = []
    for cid, num, title, scope in CHAPTERS:
        d = have.pop(cid, {"id": cid, "status": "skeleton", "owner": "unassigned", "results": [], "tables": [], "figures": [], "sources": [], "open_items": ["Awaiting workstream results."]})
        d.setdefault("title", title); d["num"] = num; d["scope"] = scope; d.setdefault("status", "draft"); out.append(d)
    ov = json.load(open(os.path.join(ROOT, 'deliver', 'overrides.json')))
    for i, (cid, d) in enumerate(have.items()):
        d["num"] = f"X{i+1}"; d.setdefault("title", cid); d.setdefault("scope", ""); out.append(d)
    for c in out:
        if c['id'] in ov: c['banner'] = ov[c['id']]['banner']
    return out
def md(s):
    h = _md.markdown(s or "", extensions=["tables", "fenced_code"])
    return re.sub(r"<(/?)h([1-6])>", lambda m: f"<{m.group(1)}h{min(int(m.group(2))+2, 6)}>", h)
def data_uri(c, rel):
    p = os.path.join(c["_dir"], rel)
    if not os.path.exists(p): return None
    mt = mimetypes.guess_type(p)[0] or "application/octet-stream"
    return f"data:{mt};base64," + base64.b64encode(open(p, "rb").read()).decode()
def e(s): return html.escape(str(s))
def table(head, rows):
    return "<table><tr>" + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table>"
def today(): return datetime.date.today().isoformat()
def summary_stats(chs):
    n = len(chs); pct = sum(STATUS_PCT.get(c["status"], 0) for c in chs) / n
    return {"chapters": n, "complete_pct": round(pct), "by_status": {s: sum(c["status"] == s for c in chs) for s in STATUS_PCT}}
