#!/usr/bin/env python3
"""Render README.md from gantt/README.template.md + gantt/data/schedule.json.
Usage: python3 gantt/build_readme.py [--check]   (--check exits 1 if README.md is stale)"""
import json, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((root / "gantt/data/schedule.json").read_text())
T = D["tasks"]; G = {g["id"]: g["name"] for g in D["groups"]}
cnt = lambda s: sum(t["status"] == s for t in T)
mean = round(sum(t["percent"] for t in T) / len(T))
nxt = [m for m in D["milestones"] if m["status"] != "done"]
bar = lambda p: "█" * round(p / 10) + "░" * (10 - round(p / 10))
esc = lambda s: str(s).replace("|", "/")
prs = lambda t: ", ".join(f"#{p}" for p in t["pr"]) or "-"

status = [f"Status date **{D['meta']['status_date']}** (data updated {D['meta']['updated']}). Baseline: {D['meta']['baseline']}", "",
 f"- Tasks: **{cnt('done')} of {len(T)} done**, {cnt('in-progress')} in progress, {cnt('on-hold')} on hold, {cnt('planned')} planned, {cnt('cancelled')} cancelled. Mean completion {mean} %.",
 f"- Next milestone: **{nxt[0]['date']} {nxt[0]['name']}**." if nxt else "- All milestones reached.", ""]
ip = [t for t in T if t["status"] in ("in-progress", "on-hold")]
status += ["**Active now**", "", "| ID | Task | Status | % | Owner |", "|---|---|---|---|---|"]
status += [f"| {t['id']} | {esc(t['name'])} | {t['status']} | {t['percent']} | {esc(t['owner'])} |" for t in ip]
status += ["", "**Decisions** (latest first)", ""]
status += [f"- {d['date']}: {d['text']} ({d['by']})" for d in sorted(D["decisions"], key=lambda d: d["date"], reverse=True)]

sch = ["Interactive version: [Gantt chart](https://bennygodwinm.github.io/SSRC-Design-Buildup/). Dates after the status date are estimates.", "",
       "**Milestones**", "", "| Date | Milestone | Status |", "|---|---|---|"]
sch += [f"| {m['date']} | {esc(m['name'])} | {m['status']} |" for m in D["milestones"]]
for g in D["groups"]:
    ts = [t for t in T if t["group"] == g["id"]]
    sch += ["", f"**{g['name']}**", "", "| ID | Task | Start | End | Progress | Status | Depends on | PRs |", "|---|---|---|---|---|---|---|---|"]
    sch += [f"| {t['id']} | {esc(t['name'])} | {t['start']} | {t['end']} | `{bar(t['percent'])}` {t['percent']} % | {t['status']} | {', '.join(t['deps']) or '-'} | {prs(t)} |" for t in ts]
sch += ["", "**Risks**", "", "| ID | Risk | Likelihood / impact | Mitigation |", "|---|---|---|---|"]
sch += [f"| {r['id']} | {esc(r['name'])} | {r['likelihood']} / {r['impact']} | {esc(r['mitigation'])} |" for r in D["risks"]]

out = (root / "gantt/README.template.md").read_text()
for k, v in (("status", status), ("schedule", sch)):
    a, b = f"<!-- BEGIN GENERATED:{k} -->", f"<!-- END GENERATED:{k} -->"
    out = out.replace(a + "\n" + b, a + "\n" + "\n".join(v) + "\n" + b)
dst = root / "README.md"
if "--check" in sys.argv:
    if not dst.exists() or dst.read_text() != out: print("README.md is stale: run python3 gantt/build_readme.py"); sys.exit(1)
    print("README.md up to date")
else:
    dst.write_text(out); print("wrote README.md")
