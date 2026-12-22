"""Scenario library + batch driver.  `python3 -m ssrc.sixdof.scenarios [group ...]` writes analysis/sixdof/<group>.json (+ traces).  Groups: mission, linear, margins, response, failures, mc."""
import json, os, sys, math, time, numpy as np
from multiprocessing import Pool
from .sim import Sim
from .env import Env
from .aero import Veh, DEG, static_margin
from .ctrl import Hold, Cmd, SAS
from .mission import Autopilot
from .analysis import linearize, modes, loop_margins
from . import vehicle as V
ROOT = V.ROOT; OUT = os.path.join(ROOT, "analysis", "sixdof"); os.makedirs(OUT, exist_ok=True)
# flight conditions (same names/M/h/fuel as ssrc.sas.plant.ENVELOPE so margins compare 1:1 with the linear SAS results)
CONDS = [("takeoff", 0.25, 0.0, 1.00), ("climb_0.4", 0.40, 1500.0, 0.95), ("landing_app", 0.28, 0.0, 0.15), ("climb_0.6", 0.60, 3000.0, 0.90), ("accel_0.8", 0.80, 3000.0, 0.80),
         ("trans_0.9", 0.90, 3000.0, 0.75), ("trans_0.95", 0.95, 3000.0, 0.70), ("trans_1.0", 1.00, 3000.0, 0.65), ("dash_1.05_60", 1.05, 3000.0, 0.60), ("dash_1.1_60", 1.10, 3000.0, 0.60),
         ("dash_1.1_30", 1.10, 3000.0, 0.30), ("dash_1.1_5km", 1.10, 5000.0, 0.60), ("dash_1.2_60", 1.20, 3000.0, 0.60), ("dash_1.2_5km_30", 1.20, 5000.0, 0.30), ("approach_125kt", 0.19, 300.0, 0.15)]
def _dec(r, n=600, keys=None):
    k = max(len(r["t"])//n, 1); keys = keys or r.keys(); return {a: np.round(np.asarray(r[a])[::k], 4).tolist() for a in keys}
def _clean(o):
    if isinstance(o, dict): return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [_clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)): return o.item()
    if isinstance(o, complex): return [o.real, o.imag]
    return o
def save(name, obj): json.dump(_clean(obj), open(os.path.join(OUT, name+".json"), "w")); return obj

# ------------------------------------------------------------------ mission
def run_mission(fuel=1.0, seed=1, noise=True, turb="none", wind=(0.0, 0.0), unc=None, T=700.0, ap_kw=None, dt=0.0025, faults=None, record=1.0):
    ap = Autopilot(**(ap_kw or {})); env = Env(wind_speed=wind[0], wind_from_deg=wind[1], turb=turb, seed=seed, dt=dt)
    s = Sim(ctrl=ap, env=env, dt=dt, noise=noise, seed=seed, unc=unc, faults=faults); s.init_ground(fuel, 0.0)
    r = s.run(T, every=record, stop=lambda S: S.ctrl.phase == "done" or S.fail)
    return s, ap, r
def summarize_mission(s, ap, r):
    M = r["M"]; t = r["t"]; ok = (M >= 1.02); dash = 0.0
    if ok.any(): dt_ = np.diff(t, prepend=t[0]); lvl = (np.abs(r["h"]-np.median(r["h"][ok])) < 400) | True; dash = float(np.sum(dt_[ok & lvl]))
    td = ap.td_marks or {}
    return dict(phases=[(float(a), b) for a, b in ap.events], marks={k: {a: float(b) for a, b in v.items()} for k, v in ap.mark.items()}, t_end=float(t[-1]), max_M=float(M.max()), time_above_M102=dash, max_alpha=float(np.abs(r["alpha"]).max()),
                max_nz=float(r["nz"].max()), min_nz=float(r["nz"].min()), max_beta=float(np.abs(r["beta"]).max()), max_phi=float(np.abs(r["phi"]).max()), fuel_end=float(s.fuel), touchdown={k: float(v) for k, v in td.items()},
                landed=bool(ap.phase == "done" and td), roll_out_m=float(abs(r["xN"][-1]-td.get("x", r["xN"][-1]))) if td else None, max_q=float(r["qbar"].max()), m0=float(r["m"][0]), takeoff_roll_m=float(ap.mark.get("rotate", {}).get("x", 0)),
                lof_V=float(ap.mark.get("climb", {}).get("V", 0)), dash_end_fuel=float(ap.mark.get("decel", {}).get("fuel", 0)), fail=s.fail, events=[(float(a), b) for a, b in s.events])
def job_mission(args):
    name, kw = args; t0 = time.time(); s, ap, r = run_mission(**kw); S = summarize_mission(s, ap, r); S["wall_s"] = time.time()-t0; return name, S, _dec(r, 900)
def mission_group():
    jobs = [("nominal_4p5kg", dict(fuel=1.0, noise=False)), ("nominal_extended_fuel", dict(fuel=1.35, noise=False)), ("noisy_calm", dict(fuel=1.35, noise=True, seed=3)),
            ("moderate_turbulence_wind", dict(fuel=1.35, noise=True, seed=4, turb="moderate", wind=(6.0, 20.0))), ("hot_day_headwind", dict(fuel=1.35, noise=True, seed=5, turb="light", wind=(8.0, 0.0)))]
    with Pool(4) as p: res = p.map(job_mission, jobs)
    out = {n: S for n, S, tr in res}; save("mission", out); save("mission_traces", {n: tr for n, S, tr in res}); return out

# ------------------------------------------------------------------ linear modes + margins
def job_linear(c):
    n, M, h, f = c; s = Sim(noise=False); hh = max(h, 150.0); A, B, x0, tr = linearize(s, M, hh, f); m = modes(A)
    s2 = Sim(noise=False); s2.init_flight(M, hh, f); xcg = s2.veh.mass_props(s2.fuel)["x_cg"]
    d = dict(name=n, M=M, h=h, fuel=f, alpha_trim=math.degrees(tr["alpha"]), canard_trim=math.degrees(tr["dc"]), thr_trim=tr["thr"], SM=static_margin(s2.veh, M, xcg), xcg=xcg, m=s2.veh.mass_props(s2.fuel)["m"])
    for k in ("sp", "ph", "dr"):
        if k in m: d[k] = {a: float(b) for a, b in m[k].items()}
    d["roll_tau"] = float(m.get("roll_tau", float("nan"))); d["spiral"] = float(m.get("spiral", float("nan"))); return d
def job_margin(c):
    n, M, h, f = c; out = dict(name=n, M=M, h=h, fuel=f)
    for loop in ("pitch", "lat"):
        r = loop_margins(M, max(h, 150.0), f, loop); out[loop] = {k: r[k] for k in ("Ms", "PM_deg", "GM_up_dB", "GM_dn_dB", "wc", "min_dist")}; out[loop+"_resp"] = dict(w=r["w"], mag=r["mag"], ph=r["phase_deg"])
    return out
def margins_group():
    with Pool(4) as p: lin = p.map(job_linear, CONDS); mar = p.map(job_margin, CONDS)
    # compare with the linear SAS analysis (analysis/sas/linear_checks.json, 150 rad/s servo)
    lc = {p["name"]: p for p in json.load(open(os.path.join(ROOT, "analysis", "sas", "linear_checks.json")))["points_150"]}
    for m in mar:
        k = m["name"]
        if k in lc: pl = lc[k]["A"]["plants"]["nom"]; m["linear_pitch"] = dict(GM_up_dB=pl["GM_up_dB"], PM_deg=pl["PM_deg"], Ms=pl["Ms"], wc=pl["wc"])
    save("linear_modes", lin); save("margins", mar); return lin, mar

# ------------------------------------------------------------------ time responses at conditions
def job_resp(args):
    name, M, h, f, cmd_kind, kw = args; t0 = time.time()
    if cmd_kind == "nz_step": cmd = Cmd(nz=lambda t: 1.0+(kw.get("dnz", 1.0) if t > 1.0 else 0.0))
    elif cmd_kind == "bank": cmd = Cmd(phi=lambda t: math.radians(kw.get("phi", 30.0)) if t > 1.0 else 0.0)
    else: cmd = Cmd()
    env = Env(turb=kw.get("turb", "none"), seed=kw.get("seed", 1), wind_speed=kw.get("wind", 0.0)); ctrl = Hold(cmd=cmd, M_target=M if kw.get("hold_M", True) else None)
    s = Sim(ctrl=ctrl, env=env, noise=kw.get("noise", False), seed=kw.get("seed", 1)); tr = s.init_flight(M, h, f); ctrl.thr = tr["thr"]; ctrl.Mt = None
    if kw.get("gust"): s.env.gust_body = (lambda hh, V, g=kw["gust"], orig=s.env.gust_body: (0.0, 0.0, (g[1]*0.5*(1-math.cos(2*math.pi*(s.t-g[0])/g[2])) if g[0] <= s.t <= g[0]+g[2] else 0.0)))
    r = s.run(kw.get("T", 8.0), every=0.01); r["nzc"] = np.array([cmd.nz(t) for t in r["t"]]); r["phic"] = np.array([math.degrees(cmd.phi(t)) if cmd.phi else 0.0 for t in r["t"]])
    return name, dict(M=M, h=h, fuel=f, kind=cmd_kind, max_alpha=float(np.abs(r["alpha"]).max()), max_nz=float(r["nz"].max()), min_nz=float(r["nz"].min()), max_beta=float(np.abs(r["beta"]).max()), max_p=float(np.abs(r["p"]).max()),
                      max_canard=float(np.abs(r["d_can"]).max()), max_elevon=float(max(np.abs(r["d_elL"]).max(), np.abs(r["d_elR"]).max())), end_M=float(r["M"][-1])), _dec(r, 500)
def response_group():
    J = [("dash nz step +1 g, M1.1 3 km 60% fuel", 1.1, 3000.0, 0.6, "nz_step", dict(dnz=1.0)), ("dash nz step +1 g, M1.1 5 km 30% fuel", 1.1, 5000.0, 0.3, "nz_step", dict(dnz=1.0)),
         ("dash 30 deg bank step, M1.1", 1.1, 3000.0, 0.6, "bank", dict(phi=30.0)), ("dash vertical gust 4 m/s (1-cos 0.5 s)", 1.1, 3000.0, 0.6, "gust", dict(gust=(1.0, 4.0, 0.5))),
         ("dash moderate turbulence", 1.1, 3000.0, 0.6, "turb", dict(turb="moderate", T=20.0, noise=True)), ("transonic nz step M0.95", 0.95, 3000.0, 0.7, "nz_step", dict(dnz=1.0)),
         ("approach 125 kt nz step +0.3 g", 0.19, 300.0, 0.15, "nz_step", dict(dnz=0.3)), ("approach 125 kt 20 deg bank", 0.19, 300.0, 0.15, "bank", dict(phi=20.0)),
         ("approach light turbulence + 6 m/s wind", 0.19, 300.0, 0.15, "turb", dict(turb="light", wind=6.0, T=20.0, noise=True)), ("climb M0.6 bank 60 deg", 0.6, 3000.0, 0.9, "bank", dict(phi=60.0))]
    with Pool(4) as p: res = p.map(job_resp, [(f"{j[0]}", *j[1:]) for j in J])
    save("response", {n: s for n, s, t in res}); save("response_traces", {n: t for n, s, t in res}); return res
if __name__ == "__main__":
    g = sys.argv[1:] or ["mission", "margins", "response"]
    for x in g: t0 = time.time(); {"mission": mission_group, "margins": margins_group, "response": response_group}[x](); print(x, "done", round(time.time()-t0, 1), flush=True)
