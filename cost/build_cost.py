"""Rev F program cost and schedule.  Run from repo root:  python3 cost/build_cost.py [n_mc]   then  python3 cost/build_report.py
Writes cost/out/results.json, cost/out/schedule.json, cost/SSRC1_RevF_Cost_Schedule_Workbook.xlsx (live formulas)."""
import json, os, sys, datetime
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from data import *
import model as M
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
d0 = datetime.date.fromisoformat(START)
def date(w): return (d0+datetime.timedelta(days=round(float(w)*7))).isoformat()
pc = lambda a, q: float(np.percentile(a, q))
R = dict(start=START, n_mc=N, options={}, dist={k: dict(lo=v[0], mode=v[1], hi=v[2], label=v[3]) for k, v in DIST.items()}, events={k: dict(p=EVENTS[k], doc=EVENT_DOC[k]) for k in EVENTS})
SCHED = {}
for oid, eng, lev, name in OPTS:
    ab = eng == "A"; p0 = M.det_p(lev, ab); s0, c0, g0 = M.evaluate(p0, lev, ab)
    mc = M.run_mc(lev, ab, N, seed=5 + len(R["options"]))
    bom_nom = sum(r[3] for r in M.nominal_cost(lev, ab))
    eff = mc["hours"]; o = dict(name=name, engine=eng, level=lev, ab=ab, bom_nominal=bom_nom, det_cost=c0, det_end=s0["end"], det_groups=g0,
        cost=dict(mean=float(mc["cost"].mean()), **{"p%d" % q: pc(mc["cost"], q) for q in (5, 10, 20, 50, 80, 90, 95)}),
        end=dict(mean=float(mc["end"].mean()), **{"p%d" % q: pc(mc["end"], q) for q in (5, 10, 20, 50, 80, 90, 95)}),
        hours=dict(det=sum(s0["effort"].values()), crew_det=sum(s0["hours"].values()), **{"p%d" % q: pc(eff, q) for q in (10, 50, 80)}),
        milestones={m: {"det": s0["fin"][ids[0]], **{"p%d" % q: pc(mc["ms"][m], q) for q in (10, 50, 80)}} for m, ids in M.MILESTONES.items()},
        crit_path=s0["crit"], crit_index=mc["crit"])
    for m in o["milestones"]:
        for k in ("det", "p10", "p50", "p80"): o["milestones"][m][k+"_date"] = date(o["milestones"][m][k])
    o["end"]["dates"] = {k: date(o["end"][k]) for k in ("p10", "p50", "p80", "p90")}
    # sensitivities
    tn = M.tornado(lev, ab); o["tornado"] = tn
    sp = []
    for j, k in enumerate(mc["keys"]):
        if k == "p_abloss" and not ab: continue
        label = DIST[k][3] if k in DIST else "Event: "+EVENT_DOC[k]
        sp.append(dict(key=k, label=label, rho_cost=M.spearman(mc["X"][:, j], mc["cost"]), rho_end=M.spearman(mc["X"][:, j], mc["end"])))
    o["spearman"] = sp
    # hours per week sweep (deterministic, expected events)
    sw = []
    for h in (5, 10, 15, 20, 30, 40, 60):
        p = dict(p0); p["hrs_wk"] = h; s, c, _ = M.evaluate(p, lev, ab); sw.append(dict(hrs_wk=h, end=s["end"], date=date(s["end"]), cost=c))
    o["sweep_hours"] = sw
    # tasks
    tl = []
    for t in s0["tasks"]:
        i = t["id"]
        tl.append(dict(id=i, name=t["name"], wp=t["wp"], skill=t["skill"], preds=t["preds"], hands=t["hands"], maxp=t["maxp"],
            skilled_h=t["h"], effort_h=s0["effort"][i], crew_h=s0["hours"][i],
            det_start=s0["ready"][i], det_finish=s0["fin"][i], det_start_date=date(s0["ready"][i]), det_finish_date=date(s0["fin"][i]),
            f10=pc(mc["tf"][i], 10), f50=pc(mc["tf"][i], 50), f80=pc(mc["tf"][i], 80), s50=pc(mc["tready"][i], 50),
            f10_date=date(pc(mc["tf"][i], 10)), f50_date=date(pc(mc["tf"][i], 50)), f80_date=date(pc(mc["tf"][i], 80)),
            h50=pc(mc["teff"][i], 50), h80=pc(mc["teff"][i], 80), crit=mc["crit"].get(i, 0.0), det_crit=i in s0["crit"]))
    o["tasks"] = tl
    # crew loading (deterministic), weekly
    ld = {}
    for tt, used in s0["load"]:
        w = int(tt); ld.setdefault(w, {k: 0.0 for k in PEOPLE})
        for k, v in used.items(): ld[w][k] += v
    o["loading"] = {str(w): v for w, v in sorted(ld.items())}
    # samples for plots
    np.savez_compressed(os.path.join(OUT, "mc_%s.npz" % oid), cost=mc["cost"], end=mc["end"], hours=mc["hours"])
    R["options"][oid] = o
    print(oid, "cost P50 %.0f P80 %.0f | end P50 %.1f P80 %.1f wk | effort %.0f h" % (o["cost"]["p50"], o["cost"]["p80"], o["end"]["p50"], o["end"]["p80"], o["hours"]["p50"]), flush=True)
# extras
R["extras"] = dict(m12_rig=32000, labour_rate_shadow=35, ab_delta_cost={l: R["options"]["A-"+l]["cost"]["p50"]-R["options"]["D-"+l]["cost"]["p50"] for l in LEVELS},
                   ab_delta_wk={l: R["options"]["A-"+l]["end"]["p50"]-R["options"]["D-"+l]["end"]["p50"] for l in LEVELS})
R["recommended"] = "D-F"
json.dump(R, open(os.path.join(OUT, "results.json"), "w"), indent=1, default=float)
# machine-readable schedule for the Gantt thread
for oid, o in R["options"].items():
    SCHED[oid] = dict(name=o["name"], start=START, tasks=[dict(id=t["id"], name=t["name"], group=t["wp"], skill=t["skill"], depends_on=t["preds"], start=date(t["s50"]), finish_p10=t["f10_date"], finish_p50=t["f50_date"], finish_p80=t["f80_date"],
        det_start=t["det_start_date"], det_finish=t["det_finish_date"], effort_h=round(t["effort_h"]), criticality=round(t["crit"], 3)) for t in o["tasks"]],
        milestones=[dict(name=m, p10=v["p10_date"], p50=v["p50_date"], p80=v["p80_date"]) for m, v in o["milestones"].items()], total_cost_usd=dict(p10=o["cost"]["p10"], p50=o["cost"]["p50"], p80=o["cost"]["p80"]))
json.dump(dict(generated="2026-12-22", note="Dates from week 0 = %s. start = median ready date; finish = Monte-Carlo percentile; det_* = resource-levelled expected run." % START, options=SCHED), open(os.path.join(OUT, "schedule.json"), "w"), indent=1)

import scenarios; R['scenarios'] = scenarios.run(R, N)
json.dump(R, open(os.path.join(OUT, 'results.json'), 'w'), indent=1, default=float)
import build_xlsx; build_xlsx.build(R)
print('saved')
