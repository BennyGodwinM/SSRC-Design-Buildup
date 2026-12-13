#!/usr/bin/env python3
"""Validate gantt/data/schedule.json (ids, dates, dependency refs, cycles). Exit 1 on error."""
import json, sys, datetime as dt
p = sys.argv[1] if len(sys.argv) > 1 else "gantt/data/schedule.json"
D = json.load(open(p)); err = []
ids = {t["id"] for t in D["tasks"]}; gs = {g["id"] for g in D["groups"]}; rs = {r["id"] for r in D["risks"]}
if len(ids) != len(D["tasks"]): err.append("duplicate task id")
st = {"done", "in-progress", "planned", "on-hold", "cancelled"}
for t in D["tasks"]:
    try: a, b = dt.date.fromisoformat(t["start"]), dt.date.fromisoformat(t["end"])
    except Exception as e: err.append(f'{t["id"]}: bad date {e}'); continue
    if b < a: err.append(f'{t["id"]}: end before start')
    if t["group"] not in gs: err.append(f'{t["id"]}: unknown group')
    if t["status"] not in st: err.append(f'{t["id"]}: bad status')
    if not 0 <= t["percent"] <= 100: err.append(f'{t["id"]}: percent')
    if t["status"] == "done" and t["percent"] != 100: err.append(f'{t["id"]}: done but not 100%')
    for d in t["deps"]:
        if d not in ids: err.append(f'{t["id"]}: unknown dep {d}')
    for r in t.get("risks", []):
        if r not in rs: err.append(f'{t["id"]}: unknown risk {r}')
# cycles
g = {t["id"]: t["deps"] for t in D["tasks"]}; seen = {}
def dfs(n):
    if seen.get(n) == 1: err.append(f"cycle at {n}"); return
    if seen.get(n) == 2: return
    seen[n] = 1
    for m in g.get(n, []): dfs(m)
    seen[n] = 2
for n in g: dfs(n)
for m in D["milestones"]:
    for t in m["tasks"]:
        if t not in ids: err.append(f'{m["id"]}: unknown task {t}')
print("\n".join(err) or f"OK: {len(ids)} tasks"); sys.exit(1 if err else 0)
