"""rc8 dead-stick (core engine loss) pattern study.  Thread "Design dead-stick landing pattern".
Run: . env (see sixdof/HANDOFF.md) ; DS_SCEN=<json> DS_TAG=<tag> DS_N=<n> python3 -m ssrc.sixdof.rc8_deadstick
Scenario json keys: h (m), dN, dE (position relative to the runway frame, x North y East, m), M, psi (deg, default toward home), t_det (s), ap (autopilot overrides), wmax, turb, fuel (kg), pre.
Output analysis/sixdof/rc8_ds_<tag>.json"""
import os, json, math, time, numpy as np
from multiprocessing import Pool
from .revg import make
from .revg_scen import BEST
from .scenarios import save, draw_unc

DSAP = dict(ds=1.0, shutdown=1.0, V_app=90.0, V_fin=90.0, a_lim_deg=12.0, flare_k=0.20, flare_kg=2.0, y_gain=0.02, ds_V=80.0, ds_h_fl=100.0, ds_nzmax=2.2, ds_weave=1.0, ds_wxr=2800.0, ds_wh=300.0, ds_yl=250.0, ds_sched=1.0, ds_Lg=3.6, ds_Lgt=3.1, ds_gub=0.0, ds_est=1.0, ds_margin=1.3, ds_Wf=300.0, ds_thf=0.5)  # rc8 successor: gear-as-airbrake, in-flight L/D estimate, measured glide ratios (3.6 straight, 3.1 turn, gear up), wide S-turn weave
def job(a):
    i, seed, sc = a; rng = np.random.default_rng(seed); unc = draw_unc(rng); turb = str(rng.choice(["none", "light"])) if sc.get("turb", "lt") == "lt" else sc["turb"]
    wind = (float(rng.uniform(0, sc.get("wmax", 10.0))), float(rng.uniform(0, 360)))
    ap_kw = dict(BEST, **DSAP); ap_kw.update(sc.get("ap", {})); s, ap = make(ap_kw=ap_kw, seed=seed, unc=unc, turb=turb, wind=wind, noise=True, re="none", eng_kw=dict(k_fuel=1.0))
    x0, y0 = sc.get("dN", 2700.0), sc.get("dE", 8100.0); psi0 = sc.get("psi", math.degrees(math.atan2(-y0, -x0))); fuel = sc.get("fuel", 2.0)
    s.init_flight(sc.get("M", 1.03), sc.get("h", 8000.0), fuel/s.veh.fuel_full, psi0, sc.get("gamma", 0.0)); s.x[0] = x0; s.x[1] = y0; s.fuel = fuel
    ap.phase = "climb"; ap.mark = {}; ap.P["ds"] = 1.0; hit = {}; tdet = sc.get("t_det", 0.5)
    def _st(S):
        if "t" not in hit: hit["t"] = float(S.t); S.eng.out = True; S.eng.n = 0.0
        if "t_ds" not in hit and S.t >= tdet: hit["t_ds"] = float(S.t); ap.set("ds", S.t); ap.ds_mode = "direct"
        if ap.td_marks and sc.get("chute", 0.31) > 0: S.chute_CdA = sc.get("chute", 0.31)
        return S.ctrl.phase == "done" or S.fail or S.t > sc.get("tmax", 900.0)
    r = s.run(sc.get("tmax", 900.0)+5.0, every=0.5, stop=_st); td = ap.td_marks or {}; hm = r["h"]
    sink = float(-td["sink"]) if td else None
    ok = bool(td) and sink < 2.13 and abs(td["y"]) < 12.0 and td["theta"] < 16.7 and not s.fail
    roll = float(abs(r["xN"][-1]-td["x"])) if td else None
    long_ = float(1800.0-td["x"]) if td else None
    strip_ok = bool(td) and long_ > -150.0 and long_+roll < 884.0
    msk = (r["t"] > 5.0) & (hm > 5.0)
    Vmin = float(r["V"][msk].min()) if msk.any() else None; amax = float(r["alpha"][msk].max()) if msk.any() else None
    if os.environ.get("DS_TRACE"):
        kk = np.arange(0, len(r["t"]), 4); json.dump({kx: [float(x) for x in r[kx][kk]] for kx in ("t", "h", "V", "xN", "yE", "alpha", "phi", "nz") if kx in r}, open("/tmp/ds_%s_%d.json" % (os.environ["DS_TRACE"], i), "w"))
    return dict(i=i, turb=turb, wind=wind[0], landed=bool(td), ok=bool(ok), strip_ok=bool(strip_ok and ok), sink=sink, y_td=td.get("y"), x_td=td.get("x"), V_td=td.get("V"), theta_td=td.get("theta"), roll_m=roll, V_min=Vmin, alpha_max=amax, t_end=float(r["t"][-1]), fail=s.fail, events=[(round(float(a_), 1), b) for a_, b in ap.events], h_end=float(hm[-1]), x_end=float(r["xN"][-1]), y_end=float(r["yE"][-1]))

def main():
    sc = json.loads(os.environ.get("DS_SCEN", "{}")); tag = os.environ.get("DS_TAG", "test"); n = int(os.environ.get("DS_N", "8")); idx = [int(v) for v in os.environ["DS_IDX"].split(",")] if "DS_IDX" in os.environ else list(range(n)); t0 = time.time()
    with Pool(4) as p: d = p.map(job, [(i, 900+i, sc) for i in idx], chunksize=1)
    save("rc8_ds_"+tag, d); L = [x for x in d if x["landed"]]
    print(tag, sc, "n", len(d), "landed", len(L), "ok", sum(x["ok"] for x in d), "strip_ok", sum(x["strip_ok"] for x in d), "sink P50/P90", [round(float(np.percentile([x["sink"] for x in L], q)), 2) for q in (50, 90)] if L else None, "Vmin", round(min((x["V_min"] for x in d if x["V_min"]), default=0), 1), "wall", round(time.time()-t0), flush=True)
    return d
if __name__ == "__main__": main()
