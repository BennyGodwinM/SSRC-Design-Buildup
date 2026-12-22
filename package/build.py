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
            if (c["_rev"] != "?" and c["_rev"] < ("G" if facts.PKG_REV == "G" else "F")) or (c["_rev"] == "?" and c["_date"] < "2026-12-22"): stale.append(("STALE", f"chapter {cid} ({c['_ref'][0]}:{c['_ref'][1]})", f"text baseline Rev {c["_rev"]}, committed {c['_date']}; owner must rerun on {facts.REV_LABEL}"))
            for o in c.get("open_items", []): opens.append((s.id, f"[{cid}] {o}"))
        ws_site[s.id] = h; ws_rep[s.id] = hr
        for b in s.blocks:
            if b["t"] == "open": opens.append((s.id, b["text"]))
    stale = list(dict.fromkeys(stale))
    for m in missing: stale.append(("MISSING", "asset or fact", m))
    F = facts.val; exists = lambda r: refs.path(r) is not None
    matrix = reqs.REQS(F, exists, facts.PKG_REV)
    cls = {"NOT MET": "bad", "MET": "ok", "MET (THIN)": "warn", "MET ON BILL": "warn", "DELIVERED": "ok", "APPLIED": "ok", "GATED": "warn"}
    for r in matrix: r["cls"] = cls.get(r["status"], "warn")
    G = facts.PKG_REV == "G"
    if G:
        honest = [f"Mass: the booked Rev G.0 bill is {facts.s('mass.total')} against the {facts.s('fuel.cap_rule')} rule, but the margin after the growth allowance is {facts.s('mass.margin')}. Monte-Carlo P50 {facts.s('mass.mc_p50')}, P(MTOW <= 25 kg) {facts.s('mass.p_le25')} (lever shortfall included); the Rev G thread's 63 to 77 % joint claim needs about 1 kg of unbooked levers (docs/revG/REV_G0.md).",
                  f"Dash: Mach 1.05 at 9 km with the P550 and 2000 K reheat has P(T/D >= 1) {facts.s('g.pdash.1p05.h9')} ({facts.s('g.pdash.1p05.h8')} at 8 km, {facts.s('g.pdash.1p05.h10')} at 10 km) after the Reynolds-index loss; Mach 1.1 {facts.s('g.pdash.1p1.h9')} at 9 km. Joint with the mass rule on booked numbers: about {facts.s('g.jointbooked.1p05.h9')}.",
                  "Two gates must pass before Rev G.0 is real: the afterburner bench test (reheat gain is unvalidated; the model sampled 0.75 to 1.08 of nominal) and the engine rating test (6 % over-rating of the P550 with a vendor controller).",
                  f"Mission fuel: the tank is {facts.s('fuel.tank')}; the six-DOF run burns 5.0 kg to Mach 1.05 at 9 km but the reheat lasts about 13 s against a 30 s budget.",
                  f"Takeoff and landing: chain approach {facts.s('app.kt')} (110 kt alpha-limiter floor, about 125 kt as F.2); six-DOF liftoff near 160 to 170 kt (Rev F.2 run, not rerun); Rev F.2 no-chute roll {facts.s('gear.roll')}.",
                  "Most subsystem sections (3 to 10, 14 to 21, 23, 24) still describe Rev F.2 and are marked 'awaiting Rev G.0 rerun'; 3-D CFD, FEA, flutter on the new wing, SAS plant, CAD master and the cost estimate are not rerun."]
        keys = [("MTOW bill", facts.s("mass.total")), ("Boom rule", facts.s("fuel.cap_rule")), ("P(MTOW <= 25 kg)", facts.s("mass.p_le25")), ("P(dash) M1.05, 9 km", facts.s("g.pdash.1p05.h9")), ("Joint, booked", facts.s("g.jointbooked.1p05.h9")), ("Flutter ratio (min)", facts.s("flutter.min"))]
    else:
        honest = [f"MTOW {facts.s('mass.total')} against the {facts.s('fuel.cap_rule')} rule; margin after growth {facts.s('mass.margin')}; Monte-Carlo P(meet rule) {facts.s('mass.p_le25')}.",
              f"Mission fuel: the 4.5 kg tank is short of the 5.4 to 5.9 kg the six-DOF mission needs (PR #80).",
              f"Takeoff: six-DOF liftoff near 160 to 170 kt; approach {facts.s('app.kt')}; no-chute landing roll {facts.s('gear.roll')}.",
              f"M1.1 dash T/D is {facts.s('td.h3.m1p1')}, {facts.s('td.h4.m1p1')}, {facts.s('td.h5.m1p1')} at 3, 4, 5 km (thin); M1.2 stretch point "+facts.s('td.h3.m1p2')+", "+facts.s('td.h4.m1p2')+", "+facts.s('td.h5.m1p2')+" is inside the drag uncertainty; P(T/D >= 1) about 37 % dry until the thrust rig runs.",
              "Pod, fairing and gear-blister drag are not yet in the CFD table; the thrust rig has not been run; many vendor masses are ASSUMED."]
        keys = [("MTOW bill", facts.s("mass.total")), ("Boom rule", facts.s("fuel.cap_rule")), ("T/D M1.1, 4 km", facts.s("td.h4.m1p1")), ("Approach speed", facts.s("app.kt")), ("Boom-speed pass, 4 km", facts.s("mc.pboom4")), ("Flutter ratio (min)", facts.s("flutter.min"))]
    if G:
        for s in secs:
            if s.meta.get("basis") == "F2": stale.append(("AWAITING G.0", f"section {s.num} {s.title}", "describes Rev F.2 subsystems (f2 fact set); awaiting its Rev G.0 rerun, not wrong as a Rev F.2 reference"))
        stale = [x if x[0] != "STALE" or not x[1].startswith("chapter") else ("AWAITING G.0",) + x[1:] for x in stale]
    date = datetime.date.today().isoformat()
    ctx = dict(date=date, build=build, rev=os.environ.get("SSRC_PKG_REV", facts.REV_LABEL + " baseline candidate"), keys=keys, honest=honest, matrix=matrix, stale=stale, opens=opens, workstreams=ws_site, workstreams_report=ws_rep,
               abstract=(("This report documents the detailed design of SSRC-1 Rev G.0, the baseline candidate for the Boom supersonic prize: one JetCat P550 with a 2000 K dash reheat module and a 6 % engine rating, a 0.20 m2 canard-delta, dashing at Mach 1.05 at 8 to 9 km. Rev F.2 (P1000) is kept as the reference that cannot meet the 55 lb rule (" + facts.s("f2.mass.total") + "). The booked bill is " + facts.s("mass.total") + ", but the margin after growth is " + facts.s("mass.margin") + ", Monte-Carlo P(MTOW <= 25 kg) is " + facts.s("mass.p_le25") + " and the joint probability with the dash is about " + facts.s("g.jointbooked.1p05.h9") + "; two test gates (afterburner bench, engine rating) decide whether Rev G.0 is real. Sections whose subsystems have not been rerun are marked as Rev F.2 reference awaiting Rev G.0. Each section gives theory, method, inputs, results with Monte-Carlo and sensitivity uncertainty, and open items. All numbers are regenerated from workstream outputs by one command.") if G else "This report documents the detailed design of SSRC-1 Rev F.2, a single-turbojet canard-delta radio-controlled aircraft for the Boom supersonic prize. Each section gives the governing theory, method, inputs, results with Monte-Carlo and sensitivity uncertainty, and the open items. The design meets its Mach 1.1 dash point on thrust with a thin margin but does not yet meet the 55 lb take-off mass rule, the mission fuel requirement, or a runway-friendly takeoff and landing speed. All numbers are regenerated from workstream outputs by one command."))
    site.build(secs, cited, ctx, out)
    rdir = os.path.join(out, "report"); hp = report.build(secs, cited, ctx, chs, rdir)
    if "--pdf" in argv or "--all" in argv: report.to_pdf(hp, os.path.join(rdir, "SSRC1_Detailed_Design_Report.pdf"), date)
    decks = []
    if "--decks" in argv or "--all" in argv:
        os.makedirs(os.path.join(out, "decks"), exist_ok=True); groups = []
        for s in secs:
            g = s.meta.get("group", "")
            if g not in [x[0] for x in groups]: groups.append((g, []))
            dict(groups)[g].append(s)
        for i, (g, ss) in enumerate(groups, 1):
            fn = f"SSRC1_Deck_{i:02d}_{re.sub('[^A-Za-z0-9]+','_',g)}.pptx"; p, n = deck.build_group(g, ss, ctx, os.path.join(out, "decks"), fn); decks.append((g, fn, n, len(ss))); print("deck", fn, n, "slides")
    rows = "".join(f'<tr><td>{g}</td><td><a href="decks/{fn}">{fn}</a></td><td>{n}</td><td>{k}</td></tr>' for g, fn, n, k in decks) or "<tr><td colspan=4>not built (run with --decks)</td></tr>"
    open(os.path.join(out, "decks.html"), "w", encoding="utf-8").write(site.page("Slide decks", f'<div class="hero"><div class="tag">SLIDE DECKS</div><h1>Section decks</h1><div class="rule"></div><p>One deck per section group; each section has a title slide with key numbers, theory and equation slides, figure and table slides, and an open-items slide.</p><table><tr><th>Group</th><th>File</th><th>Slides</th><th>Sections</th></tr>{rows}</table></div>', "decks.html"))
    json.dump({"facts": {k: facts.s(k) for k in facts.F}, "stale": stale, "build": build, "date": date}, open(os.path.join(out, "regen_manifest.json"), "w"), indent=1)
    print("sections", len(secs), "cited", len(cited), "stale/conflict", len(stale), "missing", missing)
    if "--check" in argv and missing: sys.exit(f"CHECK FAILED: {len(missing)} missing facts/assets: {missing}")
    if "--publish" in argv:
        d = argv[argv.index("--publish") + 1]; shutil.rmtree(d, ignore_errors=True); shutil.copytree(out, d); print("published to", d)
if __name__ == "__main__": main(sys.argv[1:])
