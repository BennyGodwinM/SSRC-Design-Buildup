"""Rev G.0 (P550 + dash reheat, gates A and B as probabilistic branches).  Cost and schedule model: deterministic evaluator + Monte-Carlo (incl. flight-test campaign) + sensitivity.  Used by build_cost.py.
Configuration cfg = (T, ab, A): test level 'L'/'F', afterburner flag, number of airframe sets built up front."""
import math, numpy as np
from data import *

SCEN = {}
def derive(p):
    p["g_stop"] = 1-(1-p["g_eff"])*(1-p["g_flame"])*(1-p["g_wall"]); p.setdefault("g_amber", 0.0)
    p["g_rate"] = min(1.0, p["g_r4"]+p["g_r0"])
    p["pdash"] = PDASH_G*(1-(1-AMBER_X)*p["g_amber"])*(1-(1-R4_X)*p["g_r4"])*(1-(1-R0_X)*p["g_r0"])
    return p
def active(cfg):
    T, ab, A = cfg; ts = []
    for t in TASKS:
        if t["opt"] == "all" or (t["opt"] == "F" and T == "F") or (t["opt"] == "AB" and ab): ts.append(t)
    ids = {t["id"] for t in ts}; out = []
    for t in ts:
        d = dict(t); pr = []
        for p in [q for q in t["preds"] if q not in SCEN.get("pred_drop", {}).get(t["id"], ())]+list(SCEN.get("pred_add", {}).get(t["id"], ())):
            if p == "T25x":
                if "T25" in ids: pr.append("T25")
            elif p in ids: pr.append(p)
        d["preds"] = pr
        if t["id"] in AIRTASKS: h = t["hL"]+(A-1)*(t["hF"]-t["hL"])
        else: h = t["hL"] if T == "L" else t["hF"]
        d["h"] = h*SCEN.get("task_mult", {}).get(t["id"], 1.0); out.append(d)
    return [d for d in out if d["h"] > 0 or d["post"] or d.get("camp")]

def bom_active(ab): return [r for r in BOM if (r["opt"] == "core" or ab) and r["id"] not in SCEN.get("bom_drop", ())]
def qty(r, cfg):
    T, ab, A = cfg
    if r["id"] == "M01": return math.ceil(fab_yd()*(1.25+0.85*(A-1)))
    if r["id"] == "M02": return foam_L()*(1.25+0.75*(A-1))
    if r["grp"] in AIRGROUPS: return r["qL"]+(A-1)*(r["qF"]-r["qL"])
    return r["qL"] if T == "L" else r["qF"]
def unit(r, cfg):
    if r["id"] == "M01": return 76.59 if qty(r, cfg) >= 5 else 81.79
    if r["grp"] in AIRGROUPS: return r["uL"]
    return r["uL"] if cfg[0] == "L" else r["uF"]
def mult(r, p):
    if r["drv"]: return p[r["drv"]]
    return {"SOURCED": p["m_S"], "CLASS": p["m_C"], "ASSUMED": p["m_A"]}[r["st"]]
def nominal_cost(cfg, ab=None):
    return [(r, qty(r, cfg), unit(r, cfg), qty(r, cfg)*unit(r, cfg)) for r in bom_active(cfg[1])]

# ---------------------------------------------------------------- flight-test campaign (port of flighttest_f/mc.py, PR #89)
def campaign(rng, p, A):
    derive(p); capable = rng.random() < p["pdash"]; fails7 = 0
    flights = 0; losses = 0; weeks = 0.0; af = A; stage = 0; need = [s[1] for s in STAGES]; cur = list(need); t_s8 = None; f_s8 = None; eng = 0
    wk_per_flight = 1.0/(p["rate"]*p["fpd"])
    while True:
        name, req, pl, pr = STAGES[stage]
        if stage == 8 and t_s8 is None: t_s8 = weeks; f_s8 = flights
        succ = 0; broke = False
        while succ < cur[stage]:
            flights += 1; weeks += wk_per_flight
            if rng.random() < min(0.95, pl*p["loss_mult"]):
                losses += 1; af -= 1
                if rng.random() < p["p_engloss"] if p["p_engloss"] <= 1.0 else False: eng += 1
                if af <= 0:
                    return dict(flights=flights, losses=losses, weeks=weeks, ok=False, pre_weeks=weeks if t_s8 is None else t_s8, pre_flights=flights if f_s8 is None else f_s8, eng=eng)
                weeks += p["rebuild_wk"]; cur = [max(1, int(math.ceil(n*RETEST_FRAC))) for n in need]; stage = 0 if stage == 0 else 1; broke = True; break
            if stage >= 7:
                ok = capable and rng.random() < P_DASH and rng.random() >= P_FUEL_SHORT   # fuel-short flight is a reflown abort (adequacy 0.80 at the P80 load)
                if not capable:
                    fails7 += 1
                    if fails7 >= 3: return dict(flights=flights, losses=losses, weeks=weeks, ok=False, pre_weeks=weeks, pre_flights=flights, eng=eng)
            else: ok = rng.random() > min(0.9, pr*p["repeat_mult"])
            if ok: succ += 1
        if broke: continue
        weeks += REVIEW_WK
        if stage == len(STAGES)-1:
            return dict(flights=flights, losses=losses, weeks=weeks, ok=True, pre_weeks=t_s8 if t_s8 is not None else weeks, pre_flights=f_s8 if f_s8 is not None else flights, eng=eng)
        stage += 1

def camp_pack(c, p):
    pre_days = c["pre_flights"]/p["fpd"]; s8_days = (c["flights"]-c["pre_flights"])/p["fpd"]
    return dict(pre_weeks=c["pre_weeks"], s8_weeks=max(0.0, c["weeks"]-c["pre_weeks"]), pre_days=pre_days, s8_days=s8_days, losses=c["losses"], eng=c["eng"], ok=1.0 if c["ok"] else 0.0, flights=c["flights"], weeks=c["weeks"])
_CAMP_CACHE = {}
def camp_det(p, A, n=500):
    key = (A, round(p["rate"], 4), round(p["fpd"], 4), round(p["loss_mult"], 4), round(p["repeat_mult"], 4), round(p["rebuild_wk"], 3), round(p["thrust_f"], 4), round(p["p_engloss"], 4), round(derive(p)["pdash"], 4))
    if key in _CAMP_CACHE: return _CAMP_CACHE[key]
    rng = np.random.default_rng(99); cs = [camp_pack(campaign(rng, p, A), p) for _ in range(n)]
    out = {k: float(np.median([c[k] for c in cs])) for k in cs[0]}
    for k in ("losses", "ok", "eng"): out[k] = float(np.mean([c[k] for c in cs]))
    _CAMP_CACHE[key] = out; return out

# ---------------------------------------------------------------- cost
def cost_eval(p, cfg, weeks, noise=None):
    T, ab, A = cfg; tot = 0.0; g = {}; camp = p["camp"]; days = camp["pre_days"]+camp["s8_days"]
    for i, r in enumerate(bom_active(ab)):
        q = days if r["id"] in ("F01a", "F01b") else qty(r, cfg); u = unit(r, cfg)
        c = q*u*mult(r, p)*(noise[i] if noise is not None else 1.0)
        if r["grp"] in TAXED: c *= 1+p["tax"]
        g[r["grp"]] = g.get(r["grp"], 0)+c; tot += c
    for nm, usd_, drv in SCEN.get("extra", []):
        c_ = usd_*(p["m_S"] if drv == "S" else p["m_A"])*(1+p["tax"]); g["Scenario: bought assemblies and outsourced labour"] = g.get("Scenario: bought assemblies and outsourced labour", 0)+c_; tot += c_
    eng = [r for r in bom_active(ab) if r["id"] == "P01"][0]; ev = {}
    ev["Loss repair and requalification"] = camp["losses"]*REPAIR_PER_LOSS*p["m_A"]
    ev["Engine replacement after losses"] = camp["eng"]*qty(eng, cfg)*unit(eng, cfg)*p["engine"]*(1+p["tax"])
    m1 = [r for r in bom_active(ab) if r["id"] == "M01"][0]
    ev["Prepreg scrap (first cure)"] = p["p_cure"]*SCRAP_FRAC*qty(m1, cfg)*unit(m1, cfg)*p["m_S"]*(1+p["tax"])
    ev["Reheat module loss"] = p["p_abloss"]*g.get("Afterburner", 0.0) if ab else 0.0
    ev["Programme overhead"] = p["ovh"]*weeks
    for k, v in ev.items(): g[k] = v; tot += v
    return tot, g
def spent_at(g, p, s, t):
    """Cash spent by time t (weeks): group floors raised by the share of mapped task effort finished by t, plus overhead."""
    tot = 0.0; fl = dict(STOP_FRAC)
    if SCEN.get("early"): fl.update({"Materials": 0.6, "Outsourced": 0.5, "Avionics": 0.6, "Gear": 0.5, "Tooling": 1.0, "Test articles": 0.2})
    for k, v in g.items():
        f = fl.get(k, 0.0)
        if k in GROUP_TASKS:
            ids = [i for i in GROUP_TASKS[k] if i in s["effort"]]; den = sum(s["effort"][i] for i in ids)
            if den > 0: f = max(f, sum(s["effort"][i] for i in ids if s["fin"].get(i, 1e9) <= t)/den)
        tot += f*v
    return tot+p["ovh"]*t

# ---------------------------------------------------------------- schedule
def wait_of(t, p):
    w = p[t["post"]] if t.get("post") else 0.0
    if t.get("rework"): w += p[t["rework"][0]]*p[t["rework"][1]]
    return w
def task_effort(t, p):
    if t.get("camp"):
        c = p["camp"]; d = c["pre_days"] if t["camp"] == "pre" else c["s8_days"]
        return d*FLIGHT_DAY_H+(c["losses"]*REBUILD_H*p["learn"] if t["camp"] == "pre" else 0.0)
    h = t["h"]*p["eff"]*(p["learn"] if t["hands"] else 1.0)*p.get("_n_"+t["id"], 1.0)
    if t.get("rework"): h += p[t["rework"][0]]*t["rework"][2]*h
    return h
def mind_of(t, p):
    if t.get("camp"): return p["camp"]["pre_weeks"] if t["camp"] == "pre" else max(1.0, p["camp"]["s8_weeks"])
    return t.get("mind", 0.0)
def priorities(tasks, p):
    dur = {t["id"]: task_effort(t, p)/(t["maxp"]*3*0.5*p["hrs_wk"])+wait_of(t, p)+mind_of(t, p)*0.0 for t in tasks}
    succ = {t["id"]: [] for t in tasks}
    for t in tasks:
        for q in t["preds"]: succ[q].append(t["id"])
    pr = {}
    def f(i):
        if i in pr: return pr[i]
        pr[i] = dur[i]+max([f(s) for s in succ[i]], default=0); return pr[i]
    for t in tasks: f(t["id"])
    return pr

def simulate(p, cfg, dt=0.5):
    derive(p)
    tasks = active(cfg); byid = {t["id"]: t for t in tasks}
    pr = priorities(tasks, p); order = sorted(tasks, key=lambda t: (-(1 if t.get("post") else 0), -pr[t["id"]]))
    rem = {t["id"]: task_effort(t, p) for t in tasks}; wait = {t["id"]: wait_of(t, p) for t in tasks}
    people = list(PEOPLE.items()); H = p["hrs_wk"]*dt; t_now = 0.0; step = 0
    ready_t = {}; eff_done = {}; fin = {}; hours = {t["id"]: 0.0 for t in tasks}; load = []
    while len(fin) < len(tasks) and step < 1200:
        for t in tasks:
            i = t["id"]
            if i not in ready_t and all(q in fin and fin[q] <= t_now+1e-9 for q in t["preds"]): ready_t[i] = t_now
        free = {k: H for k, _ in people}; used = {k: 0.0 for k, _ in people}
        for t in order:
            i = t["id"]
            if i not in ready_t or i in eff_done: continue
            if rem[i] <= 1e-9: eff_done[i] = ready_t[i]; continue
            cand = sorted([k for k, s in people if free[k] > 1e-9], key=lambda k: 0 if PEOPLE[k] == t["skill"] else 1)[:t["maxp"]]
            if not cand: continue
            prog = 0.0; crew = []
            for k in cand:
                e = 1.0 if PEOPLE[k] == t["skill"] else OFF_EFF; prog += H*e; crew.append((k, H))
            if rem[i] <= prog:
                frac = rem[i]/prog; eff_done[i] = t_now+frac*dt
                for k, h in crew: free[k] -= h*frac; used[k] += h*frac; hours[i] += h*frac
                rem[i] = 0.0
            else:
                rem[i] -= prog
                for k, h in crew: free[k] -= h; used[k] += h; hours[i] += h
        load.append((t_now, dict(used))); t_now += dt; step += 1
        for t in tasks:
            i = t["id"]
            if i in eff_done and i not in fin: fin[i] = max(eff_done[i]+wait[i], ready_t[i]+mind_of(t, p))
    end = max(fin.values())
    out = dict(fin=fin, ready=ready_t, end=end, hours=hours, effort={t["id"]: task_effort(t, p) for t in tasks}, load=load, tasks=tasks)
    path = []; cur = max(fin, key=fin.get)
    while cur:
        path.append(cur); pr_ = byid[cur]["preds"]; cur = max(pr_, key=lambda q: fin[q]) if pr_ else None
    out["crit"] = path[::-1]; return out

# ---------------------------------------------------------------- parameters
def tri_q(lo, mo, hi, q, n=60000):
    rng = np.random.default_rng(11)
    if hi <= lo: return mo
    return float(np.quantile(rng.triangular(lo, mo, hi, n), q))
def base_p(cfg):
    p = {k: v[1] for k, v in DIST.items()}; p.update(EVENTS); p["g_eff"] = p["g_flame"] = p["g_wall"] = 0.0   # modal run is conditional on passing gate A; the stop branch is reported separately
    derive(p)
    p["camp"] = camp_det(p, cfg[2]); return p
def evaluate(p, cfg):
    p = derive(dict(p)); p["camp"] = camp_det(p, cfg[2]); s = simulate(p, cfg); c, g = cost_eval(p, cfg, s["end"]); return s, c, g, p["camp"]
def sample_p(rng, cfg):
    p = {k: (rng.triangular(v[0], v[1], v[2]) if v[2] > v[0] else v[1]) for k, v in DIST.items()}
    for k, v in EVENTS.items():
        if k not in ("p_engloss", "g_r4", "g_r0"): p[k] = 1.0 if rng.random() < v else 0.0
    p["p_engloss"] = EVENTS["p_engloss"]
    u = rng.random(); p["g_r0"] = 1.0 if u < EVENTS["g_r0"] else 0.0; p["g_r4"] = 1.0 if EVENTS["g_r0"] <= u < EVENTS["g_r0"]+EVENTS["g_r4"] else 0.0; derive(p)
    for t in TASKS: p["_n_"+t["id"]] = rng.triangular(0.9, 1.0, 1.25)
    c = campaign(rng, p, cfg[2]); p["camp"] = camp_pack(c, p); return p

MILESTONES = {"Design release (drawings, BOM, POs)": ["T02"], "Engine on hand": ["T03"], "Rig Phase A complete, engine accepted": ["T21"], "Gate A: burner bench decision": ["T25"], "Gate B: rating test decision": ["T27"], "Airframe structures proof-tested": ["T37"],
              "Ground tests complete, aircraft ready": ["T43"], "Flight campaign through dash build-up (S0-S7)": ["T50"], "Boom attempt flown or program ended": ["T52"]}
def run_mc(cfg, n=1500, seed=5):
    rng = np.random.default_rng(seed); keys = list(DIST)+list(EVENTS); X = np.zeros((n, len(keys)))
    cost = np.zeros(n); end = np.zeros(n); hrs = np.zeros(n); ok = np.zeros(n); flights = np.zeros(n); losses = np.zeros(n); stop = np.zeros(n); dec_t = np.zeros(n); dec_c = np.zeros(n); nog = np.zeros(n)
    milestones = {m: np.zeros(n) for m in MILESTONES}; tf = {}; tready = {}; crit = {}; teff = {}; nb = len(bom_active(cfg[1]))
    for j in range(n):
        p = sample_p(rng, cfg); noise = rng.triangular(0.9, 1.0, 1.15, nb)
        s = simulate(p, cfg); c, g = cost_eval(p, cfg, s["end"], noise); stop[j] = p["g_stop"]
        gates = [i for i in ("T25", "T27") if i in s["fin"]]; fails = []
        if p["g_stop"] > 0.5: fails.append(s["fin"]["T25"])
        if SCEN.get("nogo_rating0") and p["g_r0"] > 0.5: fails.append(s["fin"]["T27"])
        nogo = bool(fails); tstop = min(fails) if fails else max(s["fin"][i] for i in gates)
        dec_t[j] = tstop; dec_c[j] = spent_at(g, p, s, tstop); nog[j] = 1.0 if nogo else 0.0
        if nogo:
            c = dec_c[j]; s = dict(s, end=tstop, effort={i: v for i, v in s["effort"].items() if s["fin"].get(i, 1e18) <= tstop}, fin={i: v for i, v in s["fin"].items() if v <= tstop}); p["camp"] = dict(p["camp"], ok=0.0, flights=0, losses=0)
        X[j] = [p[k] for k in keys]; cost[j] = c; end[j] = s["end"]; hrs[j] = sum(s["effort"].values()); ok[j] = p["camp"]["ok"]; flights[j] = p["camp"]["flights"]; losses[j] = p["camp"]["losses"]
        for m, ids in MILESTONES.items(): milestones[m][j] = s["fin"][ids[0]] if ids[0] in s["fin"] else (s["end"] if ids[0] == "T52" else np.nan)
        for i, v in s["fin"].items(): tf.setdefault(i, []).append(v); tready.setdefault(i, []).append(s["ready"][i])
        for i, v in s["effort"].items(): teff.setdefault(i, []).append(v)
        for i in s["crit"]: crit[i] = crit.get(i, 0)+1
    return dict(dec_t=dec_t, dec_c=dec_c, nogo=nog, stop=stop, keys=keys, X=X, cost=cost, end=end, hours=hrs, ok=ok, flights=flights, losses=losses, ms=milestones, tf={k: np.array(v) for k, v in tf.items()}, tready={k: np.array(v) for k, v in tready.items()}, crit={k: v/n for k, v in crit.items()}, teff={k: np.array(v) for k, v in teff.items()}, n=n)
def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    if rx.std() == 0 or ry.std() == 0: return 0.0
    return float(np.corrcoef(rx, ry)[0, 1])
def tornado(cfg):
    p0 = base_p(cfg); s0, c0, _, k0 = evaluate(p0, cfg); rows = []
    for k in list(DIST)+list(EVENTS):
        if k in ("g_eff", "g_flame", "g_wall"): continue
        res = []
        for q in ((0.1, 0.9) if k in DIST else (0, 1)):
            p = dict(p0)
            if k in DIST: p[k] = tri_q(*DIST[k][:3], q)
            else: p[k] = min(1.0, p0[k]*(0.5 if q == 0 else 1.5)); derive(p)
            s, c, _, kk = evaluate(p, cfg); res.append((p[k], c, s["end"], kk["ok"]))
        label = DIST[k][3] if k in DIST else "Probability: "+EVENT_DOC[k]
        rows.append(dict(key=k, label=label, lo_val=res[0][0], hi_val=res[1][0], cost_lo=res[0][1], cost_hi=res[1][1], end_lo=res[0][2], end_hi=res[1][2], ok_lo=res[0][3], ok_hi=res[1][3]))
    return dict(base_cost=c0, base_end=s0["end"], base_ok=k0["ok"], rows=rows)
