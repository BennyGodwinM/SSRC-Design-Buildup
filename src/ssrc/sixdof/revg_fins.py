"""Rev G down-tip-fin deletion check (proposal T1: -0.15 kg, -37 N drag).  Down fins are 0.031 m2 of 0.097 m2 total tip-fin area (32 %, params/tipfins_variants.json b_aft60).
Lateral derivatives Cy_b, Cn_b, Cn_r (fin-driven) scaled by f_fin; Cl_b scaled by f_cl (the up fins keep the dihedral effect; the down fins lowered it, so removing them can raise |Cl_b|).
Evaluated at the dash (M1.05, 8 km) and approach: open-loop dutch roll, SAS lateral loop margins, closed-loop bank step and sideslip authority."""
import json, sys, math, copy, numpy as np
from multiprocessing import Pool
from . import vehicle as V
_orig = V.load
def patched(f_fin, f_cl):
    def load(*a, **k):
        db = copy.deepcopy(_orig(*a, **k))
        for key, f in (("Cy_b", f_fin), ("Cn_b", f_fin), ("Cn_r", f_fin), ("Cl_b", f_cl)): db["tab"][key] = [v*f for v in db["tab"][key]]
        return db
    return load
CASES = {"baseline (4 tip fins)": (1.0, 1.0), "down fins deleted, nominal (fin terms x0.80, Cl_b x1.05)": (0.80, 1.05), "down fins deleted, pessimistic (fin terms x0.68, Cl_b x0.95)": (0.68, 0.95)}
POINTS = [("dash M1.05 8 km", 1.05, 8000.0, 0.35), ("accel M0.95 8 km", 0.95, 8000.0, 0.40), ("climb M0.65 5 km", 0.65, 5000.0, 0.75), ("approach 125 kt", 0.19, 300.0, 0.10)]
def job(a):
    name, (ff, fc) = a; V.load = patched(ff, fc)
    from .sim import Sim; from .analysis import linearize, modes, loop_margins
    from .aero import Veh; from .ctrl import Hold, Cmd; from .env import Env
    out = dict(case=name, f_fin=ff, f_cl=fc, pts=[])
    for pn, M, h, f in POINTS:
        s = Sim(noise=False); A, B, x0, tr = linearize(s, M, h, f); m = modes(A); d = dict(point=pn, M=M, h=h, fuel_frac=f, dr=m.get("dr"), roll_tau=m.get("roll_tau"), spiral=m.get("spiral"))
        r = loop_margins(M, h, f, "lat"); d["lat_margin"] = {k: r[k] for k in ("Ms", "PM_deg", "GM_up_dB", "GM_dn_dB", "wc")}
        # closed loop: 30 deg bank step then 4 m/s lateral gust (authority): max beta, max elevon, roll rate
        cmd = Cmd(phi=lambda t: math.radians(30.0) if t > 1.0 else 0.0); ctrl = Hold(cmd=cmd, M_target=M); sim = Sim(ctrl=ctrl, env=Env(turb="light", seed=3), noise=True, seed=3); t2 = sim.init_flight(M, h, f); ctrl.thr = t2["thr"]
        rr = sim.run(10.0, every=0.02); d["bank30"] = dict(max_beta_deg=float(np.abs(rr["beta"]).max()), max_elevon_deg=float(max(np.abs(rr["d_elL"]).max(), np.abs(rr["d_elR"]).max())), max_p_dps=float(np.abs(rr["p"]).max()), phi_end=float(rr["phi"][-1]), departed=bool(sim.fail or np.abs(rr["beta"]).max() > 12))
        out["pts"].append(d)
    return out
def stab_group():
    with Pool(3) as p: res = p.map(job, list(CASES.items()))
    from .scenarios import save; save("revg_fins", res)
    for r in res:
        print(r["case"])
        for d in r["pts"]: print("  ", d["point"], "DR", {k: round(v, 3) for k, v in (d["dr"] or {}).items() if k in ("wn", "zeta")}, "PM", d["lat_margin"]["PM_deg"], "GMup", d["lat_margin"]["GM_up_dB"], "bank", {k: round(v, 2) if isinstance(v, float) else v for k, v in d["bank30"].items()})

# ------------------------------------------------------------------ fin side-load scatter Monte-Carlo (structure requirement: about 8 % one-sigma, up fins only, 28 kPa cap)
def job_load(a):
    i, name, ff, fc, M, h, turb = a; V.load = patched(ff, fc)
    from .sim import Sim; from .ctrl import Hold, Cmd; from .env import Env; from .scenarios import draw_unc
    rng = np.random.default_rng(1000+i); unc = draw_unc(rng); phi_c = float(rng.choice([0.0, 20.0, 30.0]))
    cmd = Cmd(phi=lambda t: math.radians(phi_c) if t > 2.0 else 0.0); ctrl = Hold(cmd=cmd, M_target=M); sim = Sim(ctrl=ctrl, env=Env(turb=turb, seed=2000+i, wind_speed=float(rng.uniform(0, 8)), wind_from_deg=float(rng.uniform(0, 360))), noise=True, seed=i, unc=unc)
    tr = sim.init_flight(M, h, 0.35); ctrl.thr = tr["thr"]; r = sim.run(14.0, every=0.02); k = r["t"] > 1.0
    load = r["qbar"][k]*np.abs(r["beta"][k]); q = r["qbar"][k]
    return dict(i=i, case=name, turb=turb, phi_c=phi_c, peak_beta_deg=float(np.abs(r["beta"][k]).max()), peak_q=float(q.max()), peak_load=float(load.max()), rms_beta=float(np.sqrt(np.mean(r["beta"][k]**2))), departed=bool(sim.fail))
def load_group(n=48):
    jobs = [(i, nm, ff, fc, 1.05, 8000.0, tb) for nm, (ff, fc) in (("4 tip fins", (1.0, 1.0)), ("up fins only", (0.80, 1.05))) for tb in ("light", "moderate") for i in range(n)]
    with Pool(4) as p: res = p.map(job_load, jobs)
    from .scenarios import save; save("revg_fin_load", res); out = {}
    for nm in ("4 tip fins", "up fins only"):
        for tb in ("light", "moderate"):
            x = [r for r in res if r["case"] == nm and r["turb"] == tb]; L = np.array([r["peak_load"] for r in x]); B = np.array([r["peak_beta_deg"] for r in x])
            out[f"{nm}/{tb}"] = dict(n=len(x), load_mean=float(L.mean()), load_sigma_pct=float(100*L.std()/L.mean()), beta_P50=float(np.median(B)), beta_P99=float(np.percentile(B, 99)), load_P99_over_mean=float(np.percentile(L, 99)/L.mean()), departed=int(sum(r["departed"] for r in x)))
            print(nm, tb, {k: round(v, 3) for k, v in out[f"{nm}/{tb}"].items()})
    save("revg_fin_load_summary", out); return out

if __name__ == "__main__":
    {"stab": stab_group, "load": load_group}[sys.argv[1]]()
