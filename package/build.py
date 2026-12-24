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
            if (c["_rev"] != "?" and c["_rev"] < ("G" if facts.IS_G else "F")) or (c["_rev"] == "?" and c["_date"] < "2026-12-22"): stale.append(("STALE", f"chapter {cid} ({c['_ref'][0]}:{c['_ref'][1]})", f"text baseline Rev {c["_rev"]}, committed {c['_date']}; owner must rerun on {facts.REV_LABEL}"))
            for o in c.get("open_items", []): opens.append((s.id, f"[{cid}] {o}"))
        ws_site[s.id] = h; ws_rep[s.id] = hr
        for b in s.blocks:
            if b["t"] == "open": opens.append((s.id, b["text"]))
    stale = list(dict.fromkeys(stale))
    for m in missing: stale.append(("MISSING", "asset or fact", m))
    F = facts.val; exists = lambda r: refs.path(r) is not None
    matrix = reqs.REQS(F, exists, facts.PKG_REV)
    cls = {"NOT MET": "bad", "MET": "ok", "MET (THIN)": "warn", "MET ON BILL": "warn", "DELIVERED": "ok", "APPLIED": "ok", "GATED": "warn", "UNDER REVIEW": "warn"}
    for r in matrix: r["cls"] = cls.get(r["status"], "warn")
    G = facts.IS_G; RL = facts.REV_LABEL
    if facts.PKG_REV == "G2":
        S = facts.s
        honest = [f"Rev G.2 rc8 is a candidate, not a closed design. Bill {S('rc5.bill_c01')} including the contingency ({S('mass.total')} ex-C01) against the {S('fuel.cap_rule')} rule; MTOW P50 {S('mass.mc_p50')} with P(<= 25 kg) {S('mass.p_le25')} on the project growth policy, and {S('g2c.aud.p50')} with {S('g2c.aud.p_le25')} on the audited growth basis. Both bases are shown wherever a mass probability appears.",
                  f"Drag and dash (rc5 CFD basis carried into rc8, plus the d3h6 gear fairing booked at +20 N, CFD +12.6 N on the true skin): dash drag at Mach 1.05, 8 km is {S('rc5.drag8')} booked ({S('rc5.drag8exp')} expected, band top {S('rc5.drag8top')}) from CAD jet-on 3-D Euler CFD; P(dash) {S('rc5.dash.a.mid')} at k 1.0 ({S('rc5.dash.k11.a.mid')} at k 1.1, {S('rc5.dash.k124.a.mid')} at the old chain bound k 1.24); joint with mass and the burner rig priors {S('rc5.joint.k10.a.mid.pol')} policy / {S('rc5.joint.k10.a.mid.aud')} audited ex-fuel ({S('rc7.attempt.pol')} / {S('rc7.attempt.aud')} per attempt with fuel adequacy 0.90). The earlier rc2c to rc4 figures rested on a chain calibrated to CFD that contained closed-base suction and are history.",
                  f"Gates: the ABM-1 afterburner (R-lite {S('g2c.module')}) is unproven (flame 0.85, wall 0.99 and efficiency 0.92 are rig priors) and the 6 % rating (8 % for the dash seconds) still needs a vendor controller. Fuel load {S('g2c.tank')} (light-air P90 plus reserve); the landing CG sits 0.03 to 0.05 m aft of the neutral point (SAS flight-critical); the engine weighing gate (GL variant +0.305 kg) and the aft-skin gauge can move the mass probability; the nose and inlet drag band is plus or minus 30 to 50 N.",
                  "Revision map: sections 0, 1, 2, 11B, 12.0 and the requirements matrix are on Rev G.2 rc8; subsystem sections (4 to 10, 13 to 21, 23 to 25) carry rc6/rc7 subsections with a revision note pointing to section 11C for what rc8 changed; 3, 11 and parts of 7, 8 and 10 carry Rev F.2, G.0 or G.1 bodies with banners. The rc8 CAD part set (d3h6 gear as solids, draft PR 138) and drawings exist but the CAD bill still carries rc6 inputs; the cost estimate is on rc8 (draft PR #136); no G.2 flutter or SAS-margin rerun exists."]
        keys = [("MTOW bill incl. C01 (rc8)", S("rc5.bill_c01")), ("Boom rule", S("fuel.cap_rule")), ("P(MTOW <= 25 kg), policy / audited", S("mass.p_le25") + " / " + S("g2c.aud.p_le25")), ("P(dash) / joint (policy)", S("rc5.dash.a.mid") + " / " + S("rc5.joint.k10.a.mid.pol")), ("Tank", S("g2c.tank")), ("Reheat module (R-lite)", S("g2c.module"))]
    elif G:
        honest = [f"Mass: the booked {RL} bill is {facts.s('mass.total')} against the {facts.s('fuel.cap_rule')} rule, but the margin after the growth allowance is {facts.s('mass.margin')}. On the reconciled mass basis F (growth lumpy, mean equal to the project policy {facts.s('mb.growth')}) the MTOW P50 is {facts.s('mass.mc_p50')} and P(MTOW <= 25 kg) is {facts.s('mass.p_le25')}. The earlier 57 % (basis A, stale F.2 constant) and 30 % (basis B, wrong mechanism) are retired (docs/revG/MASS_BASIS.md).",
                  f"Dash and joint: Mach 1.05 at 8 km has P(T/D >= 1) {facts.s('gd.bill.none')} / {facts.s('gd.bill.mid')} / {facts.s('gd.bill.full')} for no / mid / full Reynolds-index loss. Joint with the mass rule, booked: {facts.s('gj.bill.none')} / {facts.s('gj.bill.mid')} / {facts.s('gj.bill.full')}; {facts.s('gj.fins.mid')} (mid) with the structure input and down fins out; {facts.s('gj.m5.mid')} (mid) with the unproven short reheat module M5. The earlier claims of 43 to 52 % (basis A) and 63 to 77 % (Rev G.0 thread, unbooked levers) are optimistic and shown beside the reviewed numbers.",
                  "Two gates must pass before the candidate is real: the afterburner bench test (reheat gain is unvalidated; the model sampled 0.75 to 1.08 of nominal) and the engine rating test (6 % over-rating of the P550 with a vendor controller). The M6 module (0.7 m duct, 3.32 kg) is a 20 % sigma row; the lighter M5 (0.5 m) needs burner efficiency of at least 0.72 on a throttled-inlet bench.",
                  f"Mission fuel: the tank is {facts.s('fuel.tank')}; the six-DOF racetrack needs 5.4 to 6.0 kg, and 7.08 L of fuel does not fit the 4.74 L annulus without a shell bump or swell (GP1); tank cuts are not credible levers until the fuel need is closed.",
                  f"Takeoff and landing: chain approach {facts.s('app.kt')} (alpha-limiter floor, about 125 kt as F.2); six-DOF liftoff near 160 to 170 kt (Rev F.2 run, not rerun); Rev F.2 no-chute roll {facts.s('gear.roll')}.",
                  f"Most subsystem sections (3 to 10, 14 to 21, 23, 24) still describe Rev F.2 and are marked 'awaiting {RL} rerun'; 3-D CFD, FEA, flutter on the new wing, SAS plant, CAD master and the cost estimate are not rerun."]
        keys = [("MTOW bill", facts.s("mass.total")), ("Boom rule", facts.s("fuel.cap_rule")), ("P(MTOW <= 25 kg), basis F", facts.s("mass.p_le25")), ("P(dash) M1.05, 8 km, mid", facts.s("gd.bill.mid")), ("Joint, booked, mid", facts.s("gj.bill.mid")), ("Flutter ratio (min)", facts.s("flutter.min"))]
    else:
        honest = [f"MTOW {facts.s('mass.total')} against the {facts.s('fuel.cap_rule')} rule; margin after growth {facts.s('mass.margin')}; Monte-Carlo P(meet rule) {facts.s('mass.p_le25')}.",
              f"Mission fuel: the 4.5 kg tank is short of the 5.4 to 5.9 kg the six-DOF mission needs (PR #80).",
              f"Takeoff: six-DOF liftoff near 160 to 170 kt; approach {facts.s('app.kt')}; no-chute landing roll {facts.s('gear.roll')}.",
              f"M1.1 dash T/D is {facts.s('td.h3.m1p1')}, {facts.s('td.h4.m1p1')}, {facts.s('td.h5.m1p1')} at 3, 4, 5 km (thin); M1.2 stretch point "+facts.s('td.h3.m1p2')+", "+facts.s('td.h4.m1p2')+", "+facts.s('td.h5.m1p2')+" is inside the drag uncertainty; P(T/D >= 1) about 37 % dry until the thrust rig runs.",
              "Pod, fairing and gear-blister drag are not yet in the CFD table; the thrust rig has not been run; many vendor masses are ASSUMED."]
        keys = [("MTOW bill", facts.s("mass.total")), ("Boom rule", facts.s("fuel.cap_rule")), ("T/D M1.1, 4 km", facts.s("td.h4.m1p1")), ("Approach speed", facts.s("app.kt")), ("Boom-speed pass, 4 km", facts.s("mc.pboom4")), ("Flutter ratio (min)", facts.s("flutter.min"))]
    if G:
        for s in secs:
            bs = s.meta.get("basis"); tag = "AWAITING " + RL.replace("Rev ", "").replace(" (provisional)", "")
            if bs == "F2": stale.append((tag, f"section {s.num} {s.title}", "describes Rev F.2 subsystems (f2 fact set); awaiting its "+RL+" rerun, not wrong as a Rev F.2 reference"))
            elif bs in ("G", "G1", "mixed") and facts.PKG_REV == "G2": stale.append((tag, f"section {s.num} {s.title}", "numbers from Rev G.0/G.1 results (g1 fact set); awaiting its Rev G.2 (provisional) rerun, not wrong as a Rev G.1 reference"))
        stale = [x if x[0] != "STALE" or not x[1].startswith("chapter") else (tag,) + x[1:] for x in stale]
    date = datetime.date.today().isoformat()
    ctx = dict(date=date, build=build, rev=os.environ.get("SSRC_PKG_REV", facts.REV_LABEL + " baseline candidate"), keys=keys, honest=honest, matrix=matrix, stale=stale, opens=opens, workstreams=ws_site, workstreams_report=ws_rep,
               abstract=((facts.s("mass.total") and "This report documents the detailed design of SSRC-1 Rev G.2 (rc7), the baseline candidate for the Boom supersonic prize: one JetCat P550 with a 127 mm dash afterburner (R-lite: 6 % engine rating, 8 % for the dash seconds), a 0.20 m2 canard-delta, a 2.57 m fuselage and retractable gear, aimed at Mach 1.05 at 8 km. Rev F.2 (P1000, Mach 1.1) is kept as the reference design. The booked bill is " + facts.s("rc5.bill_c01") + " including the contingency; MTOW P50 is " + facts.s("mass.mc_p50") + " with P(MTOW <= 25 kg) of " + facts.s("mass.p_le25") + " on the project growth policy, and " + facts.s("g2c.aud.p50") + " with " + facts.s("g2c.aud.p_le25") + " on the audited growth basis. Dash drag at Mach 1.05, 8 km is " + facts.s("rc5.drag8") + " booked from CAD jet-on 3-D Euler CFD, which gives a dash probability of " + facts.s("rc5.dash.a.mid") + " and a joint probability with the mass rule and the burner rig priors of " + facts.s("rc5.joint.k10.a.mid.pol") + " (policy growth) to " + facts.s("rc5.joint.k10.a.mid.aud") + " (audited growth), and " + facts.s("rc7.attempt.pol") + " to " + facts.s("rc7.attempt.aud") + " per attempt with fuel adequacy. The main gear sits under a wing-root teardrop fairing (d3h6, CFD +12.6 N, booked +20 N). Two test gates, the afterburner bench and the engine rating test, decide whether the candidate is real; the fairing's low-speed lift loss (recovered in simulation by a 5 degree elevon reflex, 41 of 48 landings, flight code R5 still to build), the dead-stick pattern for core loss, engine weight, landing CG margin and the aft skin are open items. Each section names the revision its numbers come from. Each section gives theory, method, inputs, results with Monte-Carlo and sensitivity where they exist, and open items. All numbers are regenerated from workstream outputs by one command.") if facts.PKG_REV == "G2" else ("This report documents the detailed design of SSRC-1 " + RL + ", the baseline candidate for the Boom supersonic prize: one JetCat P550 with a 2000 K dash reheat module (M6, 0.7 m) and a 6 % engine rating, a 0.20 m2 canard-delta, dashing at Mach 1.05 at 8 to 9 km. The story runs from the Rev F.2 reference (P1000, " + facts.s("f2.mass.total") + ", cannot meet the 55 lb rule), through the closure study and engine survey and the altitude insight, to Rev G.0 and Rev G.1. The booked " + RL + " bill is " + facts.s("mass.total") + " with a margin after growth of " + facts.s("mass.margin") + ". On the reconciled mass basis the MTOW P50 is " + facts.s("mass.mc_p50") + " and P(MTOW <= 25 kg) is " + facts.s("mass.p_le25") + "; the joint probability with the Mach 1.05 dash at 8 km is about " + facts.s("gj.bill.mid") + " booked, " + facts.s("gj.fins.mid") + " with the structure input, and " + facts.s("gj.m5.mid") + " if the short reheat module is proven. Two test gates (afterburner bench, engine rating) decide whether the candidate is real. Sections whose subsystems have not been rerun are marked as Rev F.2 reference. Each section gives theory, method, inputs, results with Monte-Carlo and sensitivity uncertainty, and open items. All numbers are regenerated from workstream outputs by one command.") if G else "This report documents the detailed design of SSRC-1 Rev F.2, a single-turbojet canard-delta radio-controlled aircraft for the Boom supersonic prize. Each section gives the governing theory, method, inputs, results with Monte-Carlo and sensitivity uncertainty, and the open items. The design meets its Mach 1.1 dash point on thrust with a thin margin but does not yet meet the 55 lb take-off mass rule, the mission fuel requirement, or a runway-friendly takeoff and landing speed. All numbers are regenerated from workstream outputs by one command."))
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
