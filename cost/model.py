"""Cost and schedule model: deterministic evaluator + Monte Carlo + sensitivity.  Used by build_cost.py."""
import math, numpy as np
from data import *

SCEN = {}
def crash_lvl(level): return SCEN.get("crash_level") or level
def active(level, ab):
    ts = []
    for t in TASKS:
        if t["opt"] == "all" or (t["opt"] == "F" and level == "F") or (t["opt"] == "AB" and ab): ts.append(t)
    ids = {t["id"] for t in ts}
    out = []
    for t in ts:
        d = dict(t); pr = []
        for p in t["preds"]:
            if p == "T25x":
                if "T25" in ids: pr.append("T25")
            elif p in ids: pr.append(p)
        d["preds"] = pr; lv = SCEN.get("task_level", {}).get(t["id"], level); d["h"] = (t["hL"] if lv == "L" else t["hF"])*SCEN.get("task_mult", {}).get(t["id"], 1.0)
        out.append(d)
    return [d for d in out if d["h"] > 0 or d["post"]]

def bom_active(ab): return [r for r in BOM if (r["opt"] == "core" or ab) and r["id"] not in SCEN.get("bom_drop", ())]

def qty(r, level):
    level = SCEN.get("bom_level", {}).get(r["id"], level)
    if r["id"] == "M01":
        q = math.ceil(fab_yd()*(1.25 if level == "L" else 2.1)); return q
    if r["id"] == "M02": return foam_L()*(1.25 if level == "L" else 2.0)
    return r["qL"] if level == "L" else r["qF"]
def unit(r, level):
    level = SCEN.get("bom_level", {}).get(r["id"], level)
    if r["id"] == "M01": return 76.59 if qty(r, level) >= 5 else 81.79
    return r["uL"] if level == "L" else r["uF"]
def mult(r, p):
    if r["drv"]: return p[r["drv"]]
    return {"SOURCED": p["m_S"], "CLASS": p["m_C"], "ASSUMED": p["m_A"]}[r["st"]]

def nominal_cost(level, ab):
    rows = []
    for r in bom_active(ab): rows.append((r, qty(r, level), unit(r, level), qty(r, level)*unit(r, level)))
    return rows

def cost_eval(p, level, ab, weeks, noise=None):
    tot = 0.0; g = {}
    for i, r in enumerate(bom_active(ab)):
        q, u = qty(r, level), unit(r, level)
        c = q*u*mult(r, p)*(noise[i] if noise is not None else 1.0)
        if r["grp"] in TAXED: c *= 1+p["tax"]
        g[r["grp"]] = g.get(r["grp"], 0)+c; tot += c
    air = sum(v for k, v in g.items() if k in ("Materials", "Outsourced", "Avionics", "Gear"))
    for nm, usd_, drv in SCEN.get("extra", []):
        c_ = usd_*(p["m_S"] if drv == "S" else p["m_A"])*(1+p["tax"]); g["Scenario: bought assemblies and outsourced labour"] = g.get("Scenario: bought assemblies and outsourced labour", 0)+c_; tot += c_
    cr = CRASH[crash_lvl(level)]; ev = {}
    ev["Airframe loss and rebuild"] = (p["p_crash50"]+p["p_crash51"])*cr["cost_frac"]*air
    eng = [r for r in bom_active(ab) if r["id"] == "P01"][0]
    ev["Engine loss"] = p["p_engloss"]*qty(eng, level)*unit(eng, level)*p["engine"]*(1+p["tax"])
    m1 = [r for r in bom_active(ab) if r["id"] == "M01"][0]
    ev["Prepreg scrap (first cure)"] = p["p_cure"]*SCRAP_FRAC*qty(m1, level)*unit(m1, level)*p["m_S"]*(1+p["tax"])
    ev["Reheat module loss"] = p["p_abloss"]*g.get("Afterburner", 0.0) if ab else 0.0
    ev["Programme overhead"] = p["ovh"]*weeks
    for k, v in ev.items(): g[k] = v; tot += v
    return tot, g

def priorities(tasks, p, level):
    # longest remaining path with expected durations
    byid = {t["id"]: t for t in tasks}; dur = {}
    for t in tasks: dur[t["id"]] = task_effort(t, p, level)/(t["maxp"]*3*0.5*p["hrs_wk"]) + wait_of(t, p)
    succ = {t["id"]: [] for t in tasks}
    for t in tasks:
        for q in t["preds"]: succ[q].append(t["id"])
    pr = {}
    def f(i):
        if i in pr: return pr[i]
        pr[i] = dur[i]+max([f(s) for s in succ[i]], default=0); return pr[i]
    for t in tasks: f(t["id"])
    return pr

def wait_of(t, p):
    w = p[t["post"]] if t.get("post") else 0.0
    if t.get("rework"): w += p[t["rework"][0]]*p[t["rework"][1]]
    return w
def task_effort(t, p, level):
    h = t["h"]*p["eff"]*(p["learn"] if t["hands"] else 1.0)*p.get("_n_"+t["id"], 1.0)
    if t.get("rework"): h += p[t["rework"][0]]*t["rework"][2]*h
    if t.get("crash"):
        for c in t["crash"]: h += p[c]*CRASH[crash_lvl(level)]["rebuild_h"]*p["learn"]
    return h
def mind_of(t, p, level):
    if t["id"] == "T52": return 1.0/p["rate"]+1.0
    if t.get("days"): return t["days"][0 if level == "L" else 1]/p["rate"]
    return t.get("mind", 0.0)

def simulate(p, level, ab, dt=0.5, trace=False):
    tasks = active(level, ab); byid = {t["id"]: t for t in tasks}
    pr = priorities(tasks, p, level); order = sorted(tasks, key=lambda t: (-(1 if t.get("post") else 0), -pr[t["id"]]))
    rem = {t["id"]: task_effort(t, p, level) for t in tasks}
    wait = {t["id"]: wait_of(t, p) for t in tasks}
    for t in tasks:
        if t.get("crash"):
            for c in t["crash"]: wait[t["id"]] += p[c]*p["crash_wait"]
    ready_t = {}; eff_done = {}; fin = {}; hours = {t["id"]: 0.0 for t in tasks}; load = []
    people = list(PEOPLE.items()); H = p["hrs_wk"]*dt; t_now = 0.0; step = 0
    while len(fin) < len(tasks) and step < 800:
        for t in tasks:
            i = t["id"]
            if i not in ready_t and all(q in fin and fin[q] <= t_now+1e-9 for q in t["preds"]): ready_t[i] = t_now
        free = {k: H for k, _ in people}; used = {k: 0.0 for k, _ in people}
        for t in order:
            i = t["id"]
            if i not in ready_t or i in eff_done: continue
            cand = sorted([k for k, s in people if free[k] > 1e-9], key=lambda k: 0 if PEOPLE[k] == t["skill"] else 1)[:t["maxp"]]
            prog = 0.0; crew = []
            for k in cand:
                e = 1.0 if PEOPLE[k] == t["skill"] else OFF_EFF; prog += H*e; crew.append((k, H)); 
            if not cand: continue
            if rem[i] <= prog:
                frac = rem[i]/prog; eff_done[i] = t_now+frac*dt
                for k, h in crew: free[k] -= h*frac; used[k] += h*frac; hours[i] += h*frac
                rem[i] = 0.0
            else:
                rem[i] -= prog
                for k, h in crew: free[k] -= h; used[k] += h; hours[i] += h
        load.append((t_now, dict(used)))
        t_now += dt; step += 1
        for t in tasks:
            i = t["id"]
            if i in eff_done and i not in fin:
                f = max(eff_done[i]+wait[i], ready_t[i]+mind_of(t, p, level))
                if f <= t_now+1e-9 or True: fin[i] = f
    end = max(fin.values())
    out = dict(fin=fin, ready=ready_t, end=end, hours=hours, effort={t["id"]: task_effort(t, p, level) for t in tasks}, load=load, tasks=tasks)
    # critical trace
    path = []; cur = max(fin, key=fin.get)
    while cur:
        path.append(cur); pr_ = byid[cur]["preds"]; cur = max(pr_, key=lambda q: fin[q]) if pr_ else None
    out["crit"] = path[::-1]
    return out

def tri_q(lo, mo, hi, q, n=60000):
    rng = np.random.default_rng(11); return float(np.quantile(rng.triangular(lo, mo, hi, n), q))
def base_p():
    p = {k: v[1] for k, v in DIST.items()}; p.update(EVENTS); p["crash_wait"] = 6.0; return p
def det_p(level, ab):
    p = base_p(); p["crash_wait"] = CRASH[crash_lvl(level)]["wait"][1]
    if not ab: p["p_abloss"] = 0.0
    return p
def evaluate(p, level, ab):
    s = simulate(p, level, ab); c, g = cost_eval(p, level, ab, s["end"]); return s, c, g

def sample_p(rng, level, ab):
    p = {k: rng.triangular(v[0], v[1], v[2]) for k, v in DIST.items()}
    for k, v in EVENTS.items(): p[k] = 1.0 if rng.random() < v else 0.0
    w = CRASH[crash_lvl(level)]["wait"]; p["crash_wait"] = rng.triangular(*w)
    if not ab: p["p_abloss"] = 0.0
    for t in TASKS: p["_n_"+t["id"]] = rng.triangular(0.9, 1.0, 1.25)
    return p

def run_mc(level, ab, n=1500, seed=5):
    rng = np.random.default_rng(seed); keys = list(DIST)+list(EVENTS)
    X = np.zeros((n, len(keys))); cost = np.zeros(n); end = np.zeros(n); hrs = np.zeros(n); crew = np.zeros(n)
    milestones = {m: np.zeros(n) for m in MILESTONES}; tf = {}; tready = {}; crit = {}; teff = {}
    nb = len(bom_active(ab))
    for j in range(n):
        p = sample_p(rng, level, ab); noise = rng.triangular(0.9, 1.0, 1.15, nb)
        s = simulate(p, level, ab); c, g = cost_eval(p, level, ab, s["end"], noise)
        X[j] = [p[k] for k in keys]; cost[j] = c; end[j] = s["end"]; hrs[j] = sum(s["effort"].values()); crew[j] = sum(s["hours"].values())
        for m, ids in MILESTONES.items(): milestones[m][j] = s["fin"][ids[0]] if ids[0] in s["fin"] else np.nan
        for i, v in s["fin"].items(): tf.setdefault(i, []).append(v); tready.setdefault(i, []).append(s["ready"][i])
        for i, v in s["effort"].items(): teff.setdefault(i, []).append(v)
        for i in s["crit"]: crit[i] = crit.get(i, 0)+1
    return dict(keys=keys, X=X, cost=cost, end=end, hours=hrs, crew=crew, ms=milestones, tf={k: np.array(v) for k, v in tf.items()}, tready={k: np.array(v) for k, v in tready.items()}, crit={k: v/n for k, v in crit.items()}, teff={k: np.array(v) for k, v in teff.items()}, n=n)

MILESTONES = {"Design release (drawings, BOM, POs)": ["T02"], "Engine on hand": ["T03"], "Rig Phase A complete, engine accepted": ["T21"], "Airframe structures proof-tested": ["T37"],
              "Ground tests complete, aircraft ready": ["T43"], "Subsonic flight test complete": ["T50"], "Supersonic ladder complete": ["T51"], "Boom attempt complete": ["T52"]}

def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    if rx.std() == 0 or ry.std() == 0: return 0.0
    return float(np.corrcoef(rx, ry)[0, 1])

def tornado(level, ab):
    p0 = det_p(level, ab); s0, c0, _ = evaluate(p0, level, ab); rows = []
    for k in list(DIST)+list(EVENTS):
        if k == "p_abloss" and not ab: continue
        res = []
        for q in ((0.1, 0.9) if k in DIST else (None, None)):
            p = dict(p0)
            if k in DIST: p[k] = tri_q(*DIST[k][:3], q)
            else: p[k] = p0[k]*(0.5 if q is None and len(res) == 0 else 1.5)
            s, c, _ = evaluate(p, level, ab); res.append((p[k], c, s["end"]))
        label = DIST[k][3] if k in DIST else "Probability: "+EVENT_DOC[k]
        rows.append(dict(key=k, label=label, lo_val=res[0][0], hi_val=res[1][0], cost_lo=res[0][1], cost_hi=res[1][1], end_lo=res[0][2], end_hi=res[1][2]))
    return dict(base_cost=c0, base_end=s0["end"], rows=rows)
