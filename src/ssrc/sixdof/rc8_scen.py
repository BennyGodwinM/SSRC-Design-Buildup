"""rc8 six-DOF scenarios (thread "Rerun flight simulation on rc8"), successor of rc6/rc7 studies.
Fuel Monte-Carlo with the rc7 draw set (seed 900+i, same unc/re/k_fuel/turbulence draws as revg_mc_fuel_rc7_d*), parameterised by env:
  RC8_DRAG   extra dash drag N (same meaning as DRAGN in revg.py: constant delta-CD ramped over M0.80-0.95, force quoted at M1.05 / 8 km)
  RC8_AP     JSON dict of autopilot overrides on top of BEST (e.g. {"M_rh":0.90,"accel_dh":300})
  RC8_IDX    comma list of draw indices (default 0..23); RC8_TAG output tag
  RC8_ENG    JSON dict of DeckEngine overrides (e.g. engine-out fault is separate, see rc8_engout)
Run (from repo root): SSRC_RC6=1 SSRC_REV=G SSRC_CFDLS=1 PYTHONPATH=src RC6G=up RC6CSV=rc7_cg_curve.csv RC6DRY=18.233 FUEL0F=0.89091 MCTURB=lt python3 -m ssrc.sixdof.rc8_scen mcfuel
Output analysis/sixdof/rc8_mc_<tag>.json"""
import os, sys, json, time
import numpy as np
from multiprocessing import Pool
os.environ.setdefault("DRAGN", "0")
from .revg import make
from .revg_scen import BEST, metrics
from .scenarios import save, draw_unc

def job(a):
    i, seed, h = a; rng = np.random.default_rng(seed); unc = draw_unc(rng); re = "full" if rng.random() < 0.5 else "none"; kf = float(np.exp(rng.normal(0, 0.08)))
    turb = str(rng.choice(["none", "light", "moderate"])); turb = (str(rng.choice(["none", "light"])) if os.environ.get("MCTURB") == "lt" else turb); wind = (float(rng.uniform(0, 10)), float(rng.uniform(0, 360)))
    apx = json.loads(os.environ.get("RC8_AP", "{}")); engx = json.loads(os.environ.get("RC8_ENG", "{}")); faults = json.loads(os.environ["RC8_FAULT"]) if "RC8_FAULT" in os.environ else None
    ap_kw = dict(BEST, h_dash=h); ap_kw.update(apx)
    s, ap = make(ap_kw=ap_kw, seed=seed, unc=unc, turb=turb, wind=wind, noise=True, re=re, eng_kw=dict(k_fuel=kf, **engx), faults=faults); s.init_ground(float(os.environ.get("FUEL0F", "1.0")), 0.0)
    eo = os.environ.get("RC8_ENGOUT"); eot = float(os.environ.get("RC8_ENGOUT_T", "2.0")); hit = {}
    def _stop(S):       # engine failure injection: RC8_ENGOUT=core (engine dead, windmill) or rh (reheat lost, dry thrust only), eot seconds after the dash phase starts
        if eo and "t" not in hit and S.ctrl.phase == "dash" and S.ctrl.dash_t >= eot:
            hit["t"] = float(S.t); hit["M"] = float(S.mach) if hasattr(S, "mach") else None; hit["fuel"] = float(S.fuel)
            if eo == "core": S.eng.out = True
            else: S.eng.rh_limit = -1.0
            if os.environ.get("RC8_ABORT") == "1": S.ctrl.dash_t = 99.0      # failure detected: abort the dash at once (decel, idle, return)
        return S.ctrl.phase == "done" or S.fail
    r = s.run(float(os.environ.get("RC8_TMAX", "1000")), every=1.0, stop=_stop); m = metrics(s, ap, r); mk = m["marks"]
    kk = r["M"] > 0.95; bmax = float(np.abs(r["beta"][kk]).max()) if kk.any() else None
    M = r["M"]; t = r["t"]; kd = M > 1.0
    if os.environ.get("RC8_TRACE"):
        kk = np.arange(0, len(t), 5); json.dump({k: [float(x) for x in r[k][kk]] for k in ("t", "h", "V", "M", "xN", "yE", "alpha", "thr", "fuel", "psi") if k in r}, open("/tmp/trace_%s_%d.json" % (os.environ["RC8_TRACE"], i), "w"))
    trim = dict(can_dash=[float(np.degrees(r["d_can"][kd].min())), float(np.degrees(r["d_can"][kd].max()))], elL_dash=[float(np.degrees(r["d_elL"][kd].min())), float(np.degrees(r["d_elL"][kd].max()))], alpha_dash=[float(np.degrees(r["alpha"][kd].min())), float(np.degrees(r["alpha"][kd].max()))], nz_dash=[float(r["nz"][kd].min()), float(r["nz"][kd].max())]) if kd.any() else None
    return dict(i=i, h=h, re=re, kf=kf, turb=turb, beta_max_dash=bmax, q_max=float(r["qbar"].max()), wind=wind[0], k_thrust=unc["k_thrust"], k_cd=unc["k_cd"], ratio=unc["k_thrust"]/unc["k_cd"], burn=m["burn"], landed=m["landed"],
                sink=(-m["touchdown"]["sink"] if m["touchdown"] else None), t_M102=m["t_M102"], max_M=m["max_M"], reheat_s=m["reheat_s"], fuel_end=m["fuel_end"], t_end=m["t_end"], range_km=m["max_range_m"]/1e3, fail=m["fail"],
                boom=bool(m["t_M102"] >= 5.0), fuel_accel=mk.get("accel", {}).get("fuel"), fuel_dash=mk.get("dash", {}).get("fuel"), fuel_decel=mk.get("decel", {}).get("fuel"), t_accel=mk.get("accel", {}).get("t"), t_dash=mk.get("dash", {}).get("t"), t_decel=mk.get("decel", {}).get("t"),
                h_min_dash=m["dash_dh_m"], trim=trim, eng_out=hit, touchdown=m["touchdown"], events=m["events"], ap_events=m["phases"])

def mcfuel():
    tag = os.environ.get("RC8_TAG", "test"); idx = [int(x) for x in os.environ["RC8_IDX"].split(",")] if "RC8_IDX" in os.environ else list(range(24)); t0 = time.time()
    with Pool(4) as p: d = p.map(job, [(i, 900+i, 8000.0) for i in idx], chunksize=1)
    save("rc8_mc_"+tag, d)
    n = len(d); print(tag, "n", n, "boom(>=5s)", sum(x["boom"] for x in d), "boom&land", sum(x["boom"] and x["landed"] for x in d), "burn P50/P90", np.percentile([x["burn"] for x in d], [50, 90]).round(2), "wall", round(time.time()-t0), flush=True)
    return d

if __name__ == "__main__":
    for g in sys.argv[1:]:
        if g == "mcfuel": mcfuel()
