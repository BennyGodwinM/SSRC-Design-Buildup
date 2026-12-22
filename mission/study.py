"""Mission study: baseline, minimum fuel (mission + reserve vs stability floor), sensitivities, Monte-Carlo on T/D. python3 mission/study.py -> mission/out/results.json (about 6 min)."""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mission_model import *
from sm_table import SMTable
OUT = os.path.join(HERE, "out", "results.json")
tb0 = Tables(); sm = SMTable(); FF = float(tb0.T["fuel_full"]); M_DRY = float(tb0.T["m_dry"]); CAP = 24.9
RES = dict(unusable=0.10, idle_s=60.0)     # reserve policy B: 0.10 kg unusable + 60 s idle (go-around/extended pattern); policy A = 10 % of burn; policy C below
def reserve(policy, burn):
    idle = IDLE_MF_SL
    return dict(A=0.10*burn, B=0.10 + 60*idle, C=0.10 + 15*0.035 + 120*idle)[policy]     # C: 0.10 unusable + 15 s at ~80 % thrust (0.035 kg/s) + 120 s idle
def path_sm(r, F):
    """minimum SM [%] over the transonic accel + dash, and SM at touchdown, for fuel load F (burn profile from run r)."""
    mn = 99.0; Mmn = None
    for row in r["log"]:
        ph, t, x, h, V, M, burn = row[:7]
        if ph in ("climb", "accel", "dash") and M >= 0.85:
            v = sm.sm(F - burn, M)
            if v < mn: mn = v; Mmn = M
    return mn, Mmn
def need(r, policy="B"):
    """fuel load needed for this run: mission burn + reserve."""
    return r["burn_kg"] + reserve(policy, r["burn_kg"])
def stab_load(r, floor):
    """smallest F with min path SM >= floor (burn profile fixed from r)."""
    for F in np.arange(1.0, 7.0, 0.05):
        if path_sm(r, F)[0] >= floor: return float(F)
    return np.nan
def solve(kw, policy="B", floor=0.0, m_dry=None, tb=None, F0=4.2):
    """iterate fuel load so that takeoff mass = dry + F is consistent: returns dict with F_mission, F_stab, F_min, run."""
    F = F0
    for _ in range(3):
        r = fly(F + 1.5, tb or tb0, m_dry=m_dry, **kw) if False else fly(F, tb or tb0, m_dry=m_dry, **kw)
        if not r["ok"] and "fuel exhausted" in r["why"]:
            r = fly(8.0, tb or tb0, m_dry=(m_dry if m_dry is not None else M_DRY) - (8.0 - F), **kw)   # keep takeoff mass equal to F case, tank artificially big
        Fm = need(r, policy) if r["ok"] else np.nan; Fs = stab_load(r, floor) if r["ok"] else np.nan
        Fn = np.nanmax([Fm, Fs]) if r["ok"] else np.nan
        if r["ok"] and abs(Fn - F) < 0.05: break
        if not r["ok"]: break
        F = Fn
    return dict(F_mission=float(Fm) if r["ok"] else None, F_stab=float(Fs) if r["ok"] else None, F_min=float(Fn) if r["ok"] else None, run=r)

def flat(r): return {k: (float(v) if isinstance(v, (float, np.floating)) else v) for k, v in r.items() if k not in ("log", "mission")}
def phases(r):
    L = r["log"]; ph = []; last = None
    for row in L:
        if row[0] != last: ph.append([row[0], row[1], row[6], row[2], row[3]]); last = row[0]
    ph.append(["end", L[-1][1], L[-1][6], L[-1][2], L[-1][3]])
    return [dict(phase=ph[i][0], t_s=float(ph[i+1][1]-ph[i][1]), fuel_kg=float(ph[i+1][2]-ph[i][2]), t_start=float(ph[i][1]), x_km=float((ph[i+1][3]-ph[i][3])/1e3)) for i in range(len(ph)-1)]

def main():
    t0 = time.time(); out = {}
    base = dict(h_dash=4000.0, M_dash=1.1, t_dash=10.0, t_ground=90.0, gamma_max=45.0, n_climb=2.0)
    # 1 baseline at the as-modelled dry mass and a few loads
    r = fly(4.5, tb0, **base); out["baseline"] = dict(kw=base, run=flat(r), phases=phases(r))
    out["baseline_log"] = [[(float(v) if not isinstance(v, str) else v) for v in row] for row in r["log"][::2]]
    # 2 minimum fuel vs altitude, t_ground, policies and floors (as-modelled dry mass, takeoff mass = dry + F)
    tab = []
    for h in (4000.0, 5000.0, 6000.0):
        for tg in (45.0, 90.0, 150.0):
            kw = dict(base, h_dash=h, t_ground=tg); s0 = solve(kw, "B", 0.0); rr = s0["run"]
            for pol in ("A", "B", "C"):
                for fl in (None, 0.0, -5.0):
                    Fm = need(rr, pol) if rr["ok"] else None; Fs = stab_load(rr, -99.0 if fl is None else fl) if rr["ok"] else None
                    tab.append(dict(h=h, t_ground=tg, policy=pol, floor=fl, F_mission=Fm, F_stab=Fs, F_min=(max(Fm, Fs) if rr["ok"] else None), ok=rr["ok"], why=rr["why"],
                                    burn=rr["burn_kg"], burn_at_dash=rr.get("burn_at_dash"), m_to=rr["m_to"]))
    out["min_fuel_table"] = tab; print("table", round(time.time()-t0)); sys.stdout.flush()
    # 3 sensitivity (h 4 km and 5 km): kd, kt, gamma, M_dash, t_dash, desc idle, dry mass
    sens = []
    for h in (4000.0, 5000.0):
        for name, vals, f in (("thrust x", (0.85, 0.9, 0.95, 1.0, 1.05), lambda v: dict(tb=Tables(kt=v))), ("drag x", (0.9, 1.0, 1.1, 1.2, 1.3), lambda v: dict(tb=Tables(kd=v))),
                              ("gamma_max", (30.0, 45.0, 60.0), lambda v: dict(kw=dict(gamma_max=v))), ("M_dash", (1.05, 1.1, 1.15, 1.2), lambda v: dict(kw=dict(M_dash=v))),
                              ("t_dash", (5.0, 10.0, 15.0), lambda v: dict(kw=dict(t_dash=v))), ("descent idle", (0.0, 0.5, 1.0, 1.3), lambda v: dict(kw=dict(desc_idle_scale=v))),
                              ("idle fuel x", (0.7, 1.0, 1.3), lambda v: dict(kw=dict(idle_scale=v))), ("dry mass kg", (21.0, 22.0, 23.18, 24.0), lambda v: dict(m_dry=v))):
            for v in vals:
                a = f(v); kw = dict(base, h_dash=h); kw.update(a.get("kw", {})); s = solve(kw, "B", 0.0, m_dry=a.get("m_dry"), tb=a.get("tb"))
                rr = s["run"]; sens.append(dict(h=h, param=name, value=v, ok=rr["ok"], why=rr["why"], F_mission=s["F_mission"], F_stab=s["F_stab"], F_min=s["F_min"], burn=rr["burn_kg"],
                                               TD_dash=rr.get("TD_dash"), t_accel=rr.get("t_accel_s")))
    out["sensitivity"] = sens; print("sens", round(time.time()-t0)); sys.stdout.flush()
    # 4 stability floor vs calibration offset: fuel on board needed when passing transonic, for several SM offsets
    fl = []
    r = fly(4.5, tb0, **base); passing = [(row[5], row[6]) for row in r["log"] if row[0] in ("climb", "accel", "dash") and row[5] >= 0.85]
    for off in (-10, -5, 0, 5, 10, 20, 30):
        Fs = None
        for F in np.arange(1.0, 7.0, 0.05):
            if min(sm.sm(F - b, M) + off for M, b in passing) >= 0.0: Fs = float(F); break
        fl.append(dict(offset_pts=off, F_stab=Fs, fuel_at_dash_needed=(Fs - r["burn_at_dash"]) if Fs else None))
    out["stab_vs_cal"] = fl
    # SM along baseline at several loads
    out["sm_path"] = [dict(F=F, min_sm=path_sm(r, F)[0], M_at_min=path_sm(r, F)[1]) for F in (3.3, 3.7, 4.2, 4.5, 4.8, 5.2)]
    sm_land = [dict(fuel_left=f, SM_M03=sm.sm(f, 0.3)) for f in (0.4, 0.6, 0.8, 1.0)]; out["sm_landing"] = sm_land
    # 5 Monte-Carlo: required fuel distribution (mission + policy B, and stability floor 0 / -5)
    rng = np.random.default_rng(11); mc = {}
    for h in (4000.0, 5000.0):
        rows = []
        for i in range(250):
            kt = rng.normal(1.0, 0.06); kd = float(np.exp(rng.normal(0, 0.12))); mm = rng.normal(1, 0.02); idl = float(np.exp(rng.normal(0, 0.15))); tg = float(rng.uniform(45, 150))
            tbm = Tables(kt=kt, kd=kd); kw = dict(base, h_dash=h, t_ground=tg, idle_scale=idl, mass_scale=mm, dt=0.2)
            rr = fly(8.0, tbm, m_dry=M_DRY - 3.8, **kw)     # takeoff mass = dry + 4.2 (representative); tank oversize so the run completes
            if rr["ok"]:
                rows.append(dict(kt=kt, kd=kd, tg=tg, burn=rr["burn_kg"], F_B=need(rr, "B"), F_0=stab_load(rr, 0.0), F_5=stab_load(rr, -5.0), ok=True))
            else: rows.append(dict(kt=kt, kd=kd, tg=tg, ok=False, why=rr["why"]))
        mc[str(int(h))] = rows; print("mc", h, round(time.time()-t0)); sys.stdout.flush()
    out["mc"] = mc
    out["meta"] = dict(m_dry=M_DRY, cap=CAP, fuel_full=FF, runtime_s=time.time()-t0)
    json.dump(out, open(OUT, "w"), indent=1, default=float); print("done", round(time.time()-t0))
if __name__ == "__main__": main()
