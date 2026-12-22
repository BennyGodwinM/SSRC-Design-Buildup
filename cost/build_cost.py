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
R = dict(start=START, n_mc=N, options={}, dist={k: dict(lo=v[0], mode=v[1], hi=v[2], label=v[3]) for k, v in DIST.items()}, events={k: dict(p=EVENTS[k], doc=EVENT_DOC[k]) for k in EVENTS}, stages=STAGES)
SCHED = {}
def summarize(cfg, mc):
    ok = mc["ok"] > 0.5
    o = dict(p_success=float(mc["ok"].mean()), flights_p50=pc(mc["flights"], 50), losses_mean=float(mc["losses"].mean()),
        cost=dict(mean=float(mc["cost"].mean()), **{"p%d" % q: pc(mc["cost"], q) for q in (5, 10, 20, 50, 80, 90, 95)}),
        end=dict(mean=float(mc["end"].mean()), **{"p%d" % q: pc(mc["end"], q) for q in (5, 10, 20, 50, 80, 90, 95)}),
        hours=dict(**{"p%d" % q: pc(mc["hours"], q) for q in (10, 50, 80)}))
    o["end"]["dates"] = {k: date(o["end"][k]) for k in ("p10", "p50", "p80", "p90")}
    o["cost_per_success"] = o["cost"]["mean"]/max(o["p_success"], 1e-9)
    if ok.sum() > 10: o["end_given_success"] = dict(p50=pc(mc["end"][ok], 50), p80=pc(mc["end"][ok], 80), d50=date(pc(mc["end"][ok], 50)), d80=date(pc(mc["end"][ok], 80)))
    return o
for oid, eng, lev, name, A in OPTS:
    ab = eng == "A"; cfg = (lev, ab, A); p0 = M.base_p(cfg); s0, c0, g0, k0 = M.evaluate(p0, cfg)
    mc = M.run_mc(cfg, N, seed=5+len(R["options"])); bom_nom = sum(r[3] for r in M.nominal_cost(cfg))
    o = dict(name=name, engine=eng, level=lev, ab=ab, airframes=A, bom_nominal=bom_nom, det_cost=c0, det_end=s0["end"], det_groups=g0, camp_det=k0, **summarize(cfg, mc))
    o["hours"]["det"] = sum(s0["effort"].values()); o["hours"]["crew_det"] = sum(s0["hours"].values())
    o["milestones"] = {m: {"det": s0["fin"][ids[0]], **{"p%d" % q: pc(mc["ms"][m], q) for q in (10, 50, 80)}} for m, ids in M.MILESTONES.items()}
    for m in o["milestones"]:
        for k in ("det", "p10", "p50", "p80"): o["milestones"][m][k+"_date"] = date(o["milestones"][m][k])
    o["crit_path"] = s0["crit"]; o["crit_index"] = mc["crit"]
    tn = M.tornado(cfg); o["tornado"] = tn; sp = []
    for j, k in enumerate(mc["keys"]):
        if k == "p_abloss" and not ab: continue
        label = DIST[k][3] if k in DIST else "Event: "+EVENT_DOC[k]
        sp.append(dict(key=k, label=label, rho_cost=M.spearman(mc["X"][:, j], mc["cost"]), rho_end=M.spearman(mc["X"][:, j], mc["end"]), rho_ok=M.spearman(mc["X"][:, j], mc["ok"])))
    o["spearman"] = sp; sw = []
    for h in (5, 10, 15, 20, 30, 40, 60):
        p = dict(p0); p["hrs_wk"] = h; s, c, _, kk = M.evaluate(p, cfg); sw.append(dict(hrs_wk=h, end=s["end"], date=date(s["end"]), cost=c))
    o["sweep_hours"] = sw; tl = []
    for t in s0["tasks"]:
        i = t["id"]
        tl.append(dict(id=i, name=t["name"], wp=t["wp"], skill=t["skill"], preds=t["preds"], hands=t["hands"], maxp=t["maxp"], skilled_h=t["h"], effort_h=s0["effort"][i], crew_h=s0["hours"][i],
            det_start=s0["ready"][i], det_finish=s0["fin"][i], det_start_date=date(s0["ready"][i]), det_finish_date=date(s0["fin"][i]),
            f10=pc(mc["tf"][i], 10), f50=pc(mc["tf"][i], 50), f80=pc(mc["tf"][i], 80), s50=pc(mc["tready"][i], 50),
            f10_date=date(pc(mc["tf"][i], 10)), f50_date=date(pc(mc["tf"][i], 50)), f80_date=date(pc(mc["tf"][i], 80)),
            h50=pc(mc["teff"][i], 50), h80=pc(mc["teff"][i], 80), crit=mc["crit"].get(i, 0.0), det_crit=i in s0["crit"]))
    o["tasks"] = tl; ld = {}
    for tt, used in s0["load"]:
        w = int(tt); ld.setdefault(w, {k: 0.0 for k in PEOPLE})
        for k, v in used.items(): ld[w][k] += v
    o["loading"] = {str(w): v for w, v in sorted(ld.items())}
    np.savez_compressed(os.path.join(OUT, "mc_%s.npz" % oid), cost=mc["cost"], end=mc["end"], hours=mc["hours"], ok=mc["ok"])
    R["options"][oid] = o
    print(oid, "cost P50 %.0f P80 %.0f | end P50 %.1f P80 %.1f wk | P(success) %.2f | effort %.0f h" % (o["cost"]["p50"], o["cost"]["p80"], o["end"]["p50"], o["end"]["p80"], o["p_success"], o["hours"]["p50"]), flush=True)
# airframe-count trade (dry engine)
R["airframe_trade"] = []
for lev in LEVELS:
    for A in range(1, 6):
        cfg = (lev, False, A); mc = M.run_mc(cfg, min(N, 2000), seed=40+A); o = summarize(cfg, mc); o.update(level=lev, airframes=A, det_cost=M.evaluate(M.base_p(cfg), cfg)[1])
        R["airframe_trade"].append(o); print("trade", lev, A, "P(success) %.2f cost P50 %.0f cost/success %.0f end P50 %s" % (o["p_success"], o["cost"]["p50"], o["cost_per_success"], o["end"]["dates"]["p50"]), flush=True)
def modal_success(A, n=4000):
    p = M.base_p(("F", False, A)); rng = np.random.default_rng(3); cs = [M.campaign(rng, p, A) for _ in range(n)]
    return float(np.mean([c["ok"] for c in cs])), float(np.median([c["flights"] for c in cs])), float(np.median([c["weeks"] for c in cs]))
for o in R["airframe_trade"]: o["p_success_modal"], o["flights_modal"], o["weeks_modal"] = modal_success(o["airframes"])
R["extras"] = dict(m12_rig=32000, labour_rate_shadow=35, ab_delta_cost={l: R["options"]["A-"+l]["cost"]["p50"]-R["options"]["D-"+l]["cost"]["p50"] for l in LEVELS}, ab_delta_wk={l: R["options"]["A-"+l]["end"]["p50"]-R["options"]["D-"+l]["end"]["p50"] for l in LEVELS})
R["recommended"] = "D-F"
for oid, o in R["options"].items():
    SCHED[oid] = dict(name=o["name"], start=START, p_success=o["p_success"], tasks=[dict(id=t["id"], name=t["name"], group=t["wp"], skill=t["skill"], depends_on=t["preds"], start=date(t["s50"]), finish_p10=t["f10_date"], finish_p50=t["f50_date"], finish_p80=t["f80_date"],
        det_start=t["det_start_date"], det_finish=t["det_finish_date"], effort_h=round(t["effort_h"]), criticality=round(t["crit"], 3)) for t in o["tasks"]],
        milestones=[dict(name=m, p10=v["p10_date"], p50=v["p50_date"], p80=v["p80_date"]) for m, v in o["milestones"].items()], total_cost_usd=dict(p10=o["cost"]["p10"], p50=o["cost"]["p50"], p80=o["cost"]["p80"]))
json.dump(dict(generated="2026-12-22", note="Dates from week 0 = %s. start = median ready date; finish = Monte-Carlo percentile; det_* = resource-levelled run at modal inputs. Flight campaign from flighttest_f/mc.py logic." % START, options=SCHED), open(os.path.join(OUT, "schedule.json"), "w"), indent=1)
import scenarios; R["scenarios"] = scenarios.run(R, N)
json.dump(R, open(os.path.join(OUT, "results.json"), "w"), indent=1, default=float)
import build_xlsx; build_xlsx.build(R)
print("saved")
