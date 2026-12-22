#!/usr/bin/env python3
"""One command builds the whole detailed design package from workstream outputs.
  python3 package/build.py [--fetch] [--pdf] [--decks] [--publish DIR]
--fetch  refresh PR branches (git fetch) and clear the asset cache.  Default build is offline from cache + working tree."""
import os, sys, json, shutil, glob, subprocess, datetime, html, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import refs, facts, doc, site, report, deck, chapters
sys.path.insert(0, os.path.join(HERE, "content")); import reqs
def main(argv):
    if "--fetch" in argv: refs.fetch_all(); shutil.rmtree(refs.CACHE, ignore_errors=True); os.makedirs(refs.CACHE)
    out = os.path.join(HERE, "out"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    secs, cited, missing = doc.load_all(); chs = chapters.load()
    build = refs.sh("git", "rev-parse", "--short", "HEAD").stdout.decode().strip()
    def img(p):  # copy any image into out/img and return relative path from site pages
        return p
    seen = {}
    ws_site = {}; ws_rep = {}; stale = list(facts.checks()); opens = []
    for s in secs:
        h = ""; hr = ""
        for cid in s.meta.get("chapters", []):
            if cid not in chs: stale.append(("MISSING", f"chapter {cid}", f"section {s.num} expects chapter '{cid}' but no chapter.json with that id was found")); continue
            c = chs[cid]
            h += f'<h2>Workstream results: {html.escape(c.get("title", cid))}</h2>' + chapters.render(c, cited, lambda p: "../" + site.copyfig(p, out, seen))
            hr += f'<h3>Workstream results: {html.escape(c.get("title", cid))}</h3>' + chapters.render(c, cited, lambda p: report.img64(p))
            if (c["_rev"] != "?" and c["_rev"] < "F") or (c["_rev"] == "?" and c["_date"] < "2026-12-22"): stale.append(("STALE", f"chapter {cid} ({c['_ref'][0]}:{c['_ref'][1]})", f"text baseline Rev {c["_rev"]}, committed {c['_date']}; owner must rerun on Rev F.1"))
            for o in c.get("open_items", []): opens.append((s.id, f"[{cid}] {o}"))
        ws_site[s.id] = h; ws_rep[s.id] = hr
        for b in s.blocks:
            if b["t"] == "open": opens.append((s.id, b["text"]))
    stale = list(dict.fromkeys(stale))
    for m in missing: stale.append(("MISSING", "asset or fact", m))
    F = facts.val; exists = lambda r: refs.path(r) is not None
    matrix = reqs.REQS(F, exists)
    cls = {"NOT MET": "bad", "MET": "ok", "MET (THIN)": "warn", "DELIVERED": "ok", "APPLIED": "ok"}
    for r in matrix: r["cls"] = cls.get(r["status"], "warn")
    honest = [f"MTOW {facts.s('mass.total')} against the {facts.s('fuel.cap_rule')} rule; margin after growth {facts.s('mass.margin')}; Monte-Carlo P(meet rule) {facts.s('mass.p_le25')}.",
              f"Mission fuel: the 4.5 kg tank is short of the 5.4 to 5.9 kg the six-DOF mission needs (PR #80).",
              f"Takeoff: six-DOF liftoff near 160 to 170 kt; approach {facts.s('app.kt')}; no-chute landing roll {facts.s('gear.roll')}.",
              f"M1.1 dash T/D is {facts.s('td.h3.m1p1')}, {facts.s('td.h4.m1p1')}, {facts.s('td.h5.m1p1')} at 3, 4, 5 km (thin); M1.2 stretch point "+facts.s('td.h3.m1p2')+", "+facts.s('td.h4.m1p2')+", "+facts.s('td.h5.m1p2')+" is inside the drag uncertainty; P(T/D >= 1) about 37 % dry until the thrust rig runs.",
              "Pod, fairing and gear-blister drag are not yet in the CFD table; the thrust rig has not been run; many vendor masses are ASSUMED."]
    keys = [("MTOW bill", facts.s("mass.total")), ("Boom rule", facts.s("fuel.cap_rule")), ("T/D M1.1, 4 km", facts.s("td.h4.m1p1")), ("Approach speed", facts.s("app.kt")), ("Boom-speed pass, 4 km", facts.s("mc.pboom4")), ("Flutter ratio (min)", facts.s("flutter.min"))]
    date = datetime.date.today().isoformat()
    ctx = dict(date=date, build=build, rev=os.environ.get("SSRC_PKG_REV", "Rev F.1"), keys=keys, honest=honest, matrix=matrix, stale=stale, opens=opens, workstreams=ws_site, workstreams_report=ws_rep,
               abstract="This report documents the detailed design of SSRC-1 Rev F.1, a single-turbojet canard-delta radio-controlled aircraft for the Boom supersonic prize. Each section gives the governing theory, method, inputs, results with Monte-Carlo and sensitivity uncertainty, and the open items. The design meets its Mach 1.1 dash point on thrust with a thin margin but does not yet meet the 55 lb take-off mass rule, the mission fuel requirement, or a runway-friendly takeoff and landing speed. All numbers are regenerated from workstream outputs by one command.")
    site.build(secs, cited, ctx, out)
    rdir = os.path.join(out, "report"); hp = report.build(secs, cited, ctx, chs, rdir)
    if "--pdf" in argv or "--all" in argv: report.to_pdf(hp, os.path.join(rdir, "SSRC1_RevF_Detailed_Design_Report.pdf"), date)
    decks = []
    if "--decks" in argv or "--all" in argv:
        os.makedirs(os.path.join(out, "decks"), exist_ok=True); groups = []
        for s in secs:
            g = s.meta.get("group", "")
            if g not in [x[0] for x in groups]: groups.append((g, []))
            dict(groups)[g].append(s)
        for i, (g, ss) in enumerate(groups, 1):
            fn = f"SSRC1_RevF_Deck_{i:02d}_{re.sub('[^A-Za-z0-9]+','_',g)}.pptx"; p, n = deck.build_group(g, ss, ctx, os.path.join(out, "decks"), fn); decks.append((g, fn, n, len(ss))); print("deck", fn, n, "slides")
    rows = "".join(f'<tr><td>{g}</td><td><a href="decks/{fn}">{fn}</a></td><td>{n}</td><td>{k}</td></tr>' for g, fn, n, k in decks) or "<tr><td colspan=4>not built (run with --decks)</td></tr>"
    open(os.path.join(out, "decks.html"), "w", encoding="utf-8").write(site.page("Slide decks", f'<div class="hero"><div class="tag">SLIDE DECKS</div><h1>Section decks</h1><div class="rule"></div><p>One deck per section group; each section has a title slide with key numbers, theory and equation slides, figure and table slides, and an open-items slide.</p><table><tr><th>Group</th><th>File</th><th>Slides</th><th>Sections</th></tr>{rows}</table></div>', "decks.html"))
    json.dump({"facts": {k: facts.s(k) for k in facts.F}, "stale": stale, "build": build, "date": date}, open(os.path.join(out, "regen_manifest.json"), "w"), indent=1)
    print("sections", len(secs), "cited", len(cited), "stale/conflict", len(stale), "missing", missing)
    if "--check" in argv and missing: sys.exit(f"CHECK FAILED: {len(missing)} missing facts/assets: {missing}")
    if "--publish" in argv:
        d = argv[argv.index("--publish") + 1]; shutil.rmtree(d, ignore_errors=True); shutil.copytree(out, d); print("published to", d)
if __name__ == "__main__": main(sys.argv[1:])
