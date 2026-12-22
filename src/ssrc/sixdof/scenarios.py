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
    if cmd_kind == "nz_step": cmd = Cmd(nz=lambda t: 1.0+(kw.get("dnz", 1.0) if t > 1.0 else 0.0), phi=lambda t: 0.0)
    elif cmd_kind == "bank": cmd = Cmd(phi=lambda t: math.radians(kw.get("phi", 30.0)) if t > 1.0 else 0.0)
    else: cmd = Cmd(phi=lambda t: 0.0)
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
# ------------------------------------------------------------------ fuel-profile study (reconcile with mission/ thread: 4.5 kg load)
FUEL_VARIANTS = {"baseline 4 km, 12 s dash": dict(), "5 km, 12 s dash": dict(h_dash=5000.0), "4 km, 7 s dash": dict(dash_time=7.0), "5 km, 7 s dash": dict(h_dash=5000.0, dash_time=7.0),
                 "5 km, 7 s dash, return M0.8": dict(h_dash=5000.0, dash_time=7.0, speed_cap_M=0.8), "5 km, 7 s dash, short final": dict(h_dash=5000.0, dash_time=7.0, iaf_dist=2500.0)}
def job_fuel(a):
    n, kw = a; s, ap, r = run_mission(fuel=1.6, noise=False, ap_kw=kw); S = summarize_mission(s, ap, r); full = s.veh.fuel_full*1.6
    ph = {k: v for k, v in ap.mark.items()}; S["fuel_burn_kg"] = float(full-s.fuel)
    S["burn_to_dash_kg"] = float(full-ph.get("dash", {}).get("fuel", full)); S["burn_dash_to_final_kg"] = float(ph.get("dash", {}).get("fuel", 0)-ph.get("final", {}).get("fuel", 0)); S["burn_final_kg"] = float(ph.get("final", {}).get("fuel", 0)-s.fuel)
    S["idle_s"] = float(sum(1 for th in r["thr"] if th < 0.06))*float(r["t"][1]-r["t"][0]); return n, S
def fuel_group():
    with Pool(4) as p: res = p.map(job_fuel, list(FUEL_VARIANTS.items()))
    save("fuel_study", {n: S for n, S in res}); return res


# ------------------------------------------------------------------ failure cases
def job_fail(a):
    name, M, h, f, faults, dnz, T = a; cmd = Cmd(nz=lambda t: 1.0+(dnz if t > 3.0 else 0.0), phi=lambda t: 0.0); ctrl = Hold(cmd=cmd, M_target=None); s = Sim(ctrl=ctrl, noise=True, seed=2, faults=faults, env=Env(turb="light", seed=2))
    tr = s.init_flight(M, h, f); ctrl.thr = tr["thr"]; r = s.run(T, every=0.02)
    div = bool(s.fail or np.abs(r["alpha"]).max() > 16 or np.abs(r["beta"]).max() > 15 or r["nz"].max() > 7 or r["nz"].min() < -3 or np.abs(r["phi"]).max() > 60)
    return name, dict(M=M, h=h, fuel=f, fault=str(faults), max_alpha=float(np.abs(r["alpha"]).max()), max_beta=float(np.abs(r["beta"]).max()), max_nz=float(r["nz"].max()), min_nz=float(r["nz"].min()), max_phi=float(np.abs(r["phi"]).max()),
                      max_q=float(np.abs(r["q"]).max()), end_alpha=float(r["alpha"][-1]), end_nz=float(r["nz"][-1]), departed=div), _dec(r, 400, ["t", "M", "h", "alpha", "beta", "nz", "p", "q", "phi", "d_can", "d_elL", "d_elR"])
def job_fail_mission(a):
    name, kw = a; s, ap, r = run_mission(**kw); S = summarize_mission(s, ap, r); return name, S, _dec(r, 600)
def failures_group():
    D = (1.1, 3000.0, 0.6); L = (0.19, 300.0, 0.15); J = []
    for tag, (M, h, f), dnz in (("dash", D, 1.0), ("approach", L, 0.3)):
        J += [(f"{tag}: pitch gyro dead at 2 s", M, h, f, {"gyro": {"gyro_q": (0.0, 0.0)}}, dnz, 12.0), (f"{tag}: pitch gyro bias +3 deg/s", M, h, f, {"gyro": {"gyro_q": (1.0, np.radians(3.0))}}, dnz, 12.0),
              (f"{tag}: roll gyro dead", M, h, f, {"gyro": {"gyro_p": (0.0, 0.0)}}, dnz, 12.0), (f"{tag}: canard jammed at trim at 2 s", M, h, f, {"servo_canard": ("jam", 2.0, 0.0)}, dnz, 12.0),
              (f"{tag}: canard hardover +5 deg at 2 s", M, h, f, {"servo_canard": ("hardover", 2.0, 5.0)}, dnz, 12.0), (f"{tag}: left elevon jammed at 2 s", M, h, f, {"servo_elev_L": ("jam", 2.0, 0.0)}, dnz, 12.0),
              (f"{tag}: right elevon hardover +5 deg", M, h, f, {"servo_elev_R": ("hardover", 2.0, 5.0)}, dnz, 12.0), (f"{tag}: canard servo slow (0.2x rate)", M, h, f, {"servo_canard": ("slow", 2.0, 0.0)}, dnz, 12.0),
              (f"{tag}: alpha vane frozen", M, h, f, {"vane": "freeze"}, dnz, 12.0), (f"{tag}: engine flameout at 2 s", M, h, f, {"flameout": 2.0}, dnz, 20.0)]
    with Pool(4) as p:
        res = p.map(job_fail, J); mj = [("flameout at dash start, then glide and land", dict(fuel=1.35, noise=False, faults={"flameout": 60.0})), ("flameout on final approach", dict(fuel=1.35, noise=False, faults={"flameout": 230.0})),
                                      ("pitch gyro lost at dash start (mission continues)", dict(fuel=1.35, noise=False, faults={"gyro": {"gyro_q": (0.0, 0.0)}})), ("canard jam at 100 s (decel), mission continues", dict(fuel=1.35, noise=False, faults={"servo_canard": ("jam", 100.0, 0.0)}))]
        mres = p.map(job_fail_mission, mj)
    save("failures", {n: S for n, S, t in res}); save("failure_traces", {n: t for n, S, t in res}); save("failures_mission", {n: S for n, S, t in mres}); save("failures_mission_traces", {n: t for n, S, t in mres}); return res, mres

# ------------------------------------------------------------------ Monte-Carlo
def draw_unc(rng):
    sg = V.SIGMA; return dict(dSM=rng.normal(0, sg["dSM"]), k_cla=rng.normal(1, sg["k_cla"]), k_md=rng.normal(1, sg["k_md"]), k_mq=max(rng.normal(1, sg["k_mq"]), 0.3), k_lat=rng.normal(1, sg["k_lat"]), k_da=rng.normal(1, sg["k_da"]),
                                k_cd=rng.normal(1, sg["k_cd"]), k_thrust=rng.normal(1, sg["k_thrust"]), cm0=rng.normal(0, sg["cm0"]), x_cg_m=rng.normal(0, sg["x_cg_m"]), dm_kg=rng.normal(0.3, 0.3))

_ENG = {}
def engine_mult(i, h, n=96, seed=11, M=1.1):
    """Thrust multiplier of dispersed engine i (propulsion uncertainty module, PR #82: propulsion/weight/engine_uncertainty.py) relative to the baseline installed deck at (M, h).  One distribution for every thread."""
    import sys as _s; _s.path.insert(0, os.path.join(ROOT, "propulsion", "weight")); _s.path.insert(0, os.path.join(ROOT, "propulsion"))
    from engine_uncertainty import draw; from p1000_deck import P1000, duct_revE
    if "S" not in _ENG: _ENG["S"] = draw(n, seed); _ENG["base"] = {}
    if h not in _ENG["base"]: _ENG["base"][h] = float(P1000(duct=duct_revE).point(M, h)["F"])*0.935
    S = _ENG["S"]; return float(S["eng"][i % S["n"]](M, h)["F"]*S["inst"][i % S["n"]]/_ENG["base"][h])
def job_mc_dash(a):
    i, seed = a[:2]; h_over = a[2] if len(a) > 2 else None; rng = np.random.default_rng(seed); unc = draw_unc(rng); h_d = float(rng.choice([3000.0, 4000.0, 5000.0])); h_d = h_over or h_d; unc["k_thrust"] = (lambda m: m if np.isfinite(m) else 0.85)(engine_mult(i, h_d)); turb = str(rng.choice(["light", "moderate"])); wind = (float(rng.uniform(0, 10)), float(rng.uniform(0, 360)))
    ap = Autopilot(h_dash=h_d, dash_time=12.0); ap.phase = "accel"; s = Sim(ctrl=ap, env=Env(wind_speed=wind[0], wind_from_deg=wind[1], turb=turb, seed=seed), noise=True, seed=seed, unc=unc)
    s.init_flight(0.95, h_d, (0.55 if h_over is None else 0.6), 0.0); r = s.run(130.0, every=0.1, stop=lambda S: S.ctrl.phase in ("return", "done") or S.fail or S.fuel <= 0.0); M = r["M"]; dt = float((r["t"][-1]-r["t"][0])/(len(r["t"])-1))
    t_above = float(np.sum(M >= 1.02)*dt)
    return dict(i=i, h_dash=h_d, turb=turb, wind=wind[0], unc=unc, t_M102=t_above, max_M=float(M.max()), dash_ok=bool(ap.dash_done), max_alpha=float(np.abs(r["alpha"]).max()), max_beta=float(np.abs(r["beta"]).max()), max_nz=float(r["nz"].max()), min_nz=float(r["nz"].min()),
                max_phi=float(np.abs(r["phi"]).max()), fuel_end=float(s.fuel), fail=s.fail, departed=bool(s.fail or np.abs(r["alpha"]).max() > 16), fuel_out=bool(s.fuel <= 0.0), boom=bool(t_above >= 5.0), T_end=float(r["t"][-1]), canard_max=float(np.abs(r["d_can"]).max()), elevon_max=float(max(np.abs(r["d_elL"]).max(), np.abs(r["d_elR"]).max())))
def job_mc_land(a):
    i, seed = a[:2]; chute = a[2] if len(a) > 2 else 0.0; rng = np.random.default_rng(seed+7); unc = draw_unc(rng); turb = str(rng.choice(["none", "light", "moderate"])); wind = (float(rng.uniform(0, 10)), float(rng.uniform(150, 210)))
    ap = Autopilot(); ap.phase = "final"; s = Sim(ctrl=ap, env=Env(wind_speed=wind[0], wind_from_deg=wind[1], turb=turb, seed=seed), noise=True, seed=seed, unc=unc)
    f = float(rng.uniform(0.2, 0.4)); tr = s.init_flight(64.0/340.0, 250.0, f, 180.0, -4.5); s.x[0] = 1800.0+250.0/math.tan(4.5*DEG); s.x[1] = float(rng.normal(0, 15.0)); s.gear_down = 1.0; s.gear_cmd = 1.0
    def _st(S):
        if ap.td_marks and chute > 0: S.chute_CdA = chute
        return S.ctrl.phase == "done" or S.fail
    r = s.run(150.0, every=0.1, stop=_st); td = ap.td_marks or {}
    ok = bool(td) and td["sink"] > -3.7 and td["sink"] < 0.5 or False
    if td: sink = float(-td["sink"]); ok = sink < 2.13 and abs(td["y"]) < 12.0 and td["theta"] < 14.0 and td["V"] > 50.0 and not s.fail
    return dict(i=i, turb=turb, wind=wind[0], fuel_frac=f, landed=bool(td), ok=bool(ok), V_td=td.get("V"), sink=(float(-td["sink"]) if td else None), theta_td=td.get("theta"), y_td=td.get("y"), x_td=td.get("x"), psi_td=td.get("psi"),
                max_alpha=float(np.abs(r["alpha"]).max()), roll_out_m=(float(abs(r["xN"][-1]-td["x"])) if td else None), fail=s.fail, unc=unc)
def mc_group(n=96):
    with Pool(4) as p:
        d = p.map(job_mc_dash, [(i, 100+i) for i in range(n)]); l = p.map(job_mc_land, [(i, 500+i, 0.0) for i in range(2*n)]); lc = p.map(job_mc_land, [(i, 500+i, 0.4) for i in range(2*n)])
    save("mc_dash", d); save("mc_land", l); save("mc_land_chute", {"0.0": l, "0.4": lc}); return d, l

# ------------------------------------------------------------------ takeoff and landing field study (settles the two gear-PR touchdown models)
def job_land(a):
    V_app, fuel_frac, brake_mu_on = a
    ap = Autopilot(V_app=V_app, **({} if brake_mu_on else dict(t_brake=1e9))); env = Env(turb="none", seed=1, dt=0.0025); s = Sim(ctrl=ap, env=env, dt=0.0025, noise=False, seed=1)
    d_td = ap.P["x_td"]; h0 = 220.0; x0 = d_td+h0/math.tan(ap.P["gs_deg"]*DEG); M0 = V_app/340.0
    s.init_flight(M0, h0, fuel_frac, heading_deg=180.0, gamma_deg=-ap.P["gs_deg"]); s.x[0] = x0; s.gear_down = s.gear_cmd = 1.0; ap.set("final", 0.0); ap.gear = 1.0
    r = s.run(120.0, every=0.1, stop=lambda S: S.ctrl.phase == "done" or S.fail); td = ap.td_marks or {}
    return dict(V_app=V_app, fuel=fuel_frac, landed=bool(td), V_td=td.get("V"), sink=(float(-td["sink"]) if td else None), theta=td.get("theta"), y=td.get("y"), x_td=td.get("x"),
                roll_m=(float(abs(r["xN"][-1]-td["x"])) if td else None), brakes=bool(brake_mu_on), m=float(r["m"][0]), alpha_max=float(np.abs(r["alpha"][:len(r["alpha"])//2]).max()))
def job_toff(a):
    V_R, th, rate, thr = a
    ap = Autopilot(V_R=V_R, theta_rot_deg=th, rot_rate_dps=rate, thr_roll=thr); s = Sim(ctrl=ap, env=Env(turb="none", seed=1, dt=0.0025), dt=0.0025, noise=False, seed=1); s.init_ground(1.0, 0.0)
    r = s.run(25.0, every=0.05, stop=lambda S: S.ctrl.phase == "accel" or S.fail or S.t > 24.0)
    ro = ap.mark.get("rotate", {}); j = np.where((r["h"] > r["h"][0]+0.04) & (r["t"] > ro.get("t", 0.0)))[0]; j = int(j[0]) if len(j) else None
    return dict(V_R=V_R, theta_rot=th, rate=rate, thr_roll=thr, V_rot=ro.get("V"), x_rot=ro.get("x"), V_lof=(float(r["V"][j]) if j is not None else None), x_lof=(float(r["xN"][j]) if j is not None else None), t_lof=(float(r["t"][j]) if j is not None else None), max_theta=float(r["theta"].max()), fail=s.fail, m=float(r["m"][0]))
def field_group():
    with Pool(4) as p:
        L = p.map(job_land, [(v, f, True) for v in (54.0, 57.0, 60.0, 64.0, 68.0) for f in (0.15,)]+[(60.0, 0.15, False), (64.0, 0.15, False)])
        T = p.map(job_toff, [(v, th, rt, tr) for v in (50.0, 55.0) for (th, rt, tr) in ((11.0, 8.0, 1.0), (11.0, 8.0, 0.6), (11.0, 8.0, 0.45), (13.0, 14.0, 0.6))])
    save("field", dict(landing=L, takeoff=T)); return L, T

# ------------------------------------------------------------------ study 2: minimum-fuel profile, gear station, landing options (coordinator request 05:55Z)
def job_sens(a):
    n, kw = a; return job_fuel((n, kw))
SENS_BASE = dict(h_dash=5000.0, dash_time=7.0, iaf_dist=2500.0)
def sens_variants():
    v = {"base (5 km, 7 s dash, IAF 8,200 ft)": dict(SENS_BASE)}
    for k, vals in (("h_dash", (3000.0, 4000.0)), ("dash_time", (5.0, 10.0, 12.0)), ("iaf_dist", (1500.0, 4000.0)), ("speed_cap_M", (0.5, 0.8)), ("phi_max_turn", (45.0,)), ("V_app", (60.0, 70.0)), ("M_dash", (1.1,)), ("M_climb", (0.7, 0.9))):
        for x in vals: kw = dict(SENS_BASE); kw[k] = x; v[f"{k} = {x:g}"] = kw
    return v
def job_gear(a):
    xm, = a; ap = Autopilot(V_R=50.0, theta_rot_deg=11.0, rot_rate_dps=8.0); s = Sim(ctrl=ap, env=Env(turb="none", seed=1, dt=0.0025), dt=0.0025, noise=False, seed=1); s.gp["xm"] = xm; s.init_ground(1.0, 0.0)
    r = s.run(20.0, every=0.05, stop=lambda S: S.ctrl.phase == "accel" or S.fail or S.t > 19.0); ro = ap.mark.get("rotate", {}); j = np.where((r["h"] > r["h"][0]+0.04) & (r["t"] > ro.get("t", 0.0)))[0]; j = int(j[0]) if len(j) else None
    xcg = float(r["xcg"][0]); return dict(x_main=xm, arm_m=float(xm-xcg), V_lof=(float(r["V"][j]) if j is not None else None), x_lof=(float(r["xN"][j]) if j is not None else None), tipback_deg=math.degrees(math.atan2(xm-xcg, s.gp["H"])))
def job_land2(a):
    V_app, mu, chute = a
    ap = Autopilot(V_app=V_app); s = Sim(ctrl=ap, env=Env(turb="none", seed=1, dt=0.0025), dt=0.0025, noise=False, seed=1); s.brake_mu = mu
    h0 = 220.0; s.init_flight(V_app/340.0, h0, 0.15, heading_deg=180.0, gamma_deg=-ap.P["gs_deg"]); s.x[0] = ap.P["x_td"]+h0/math.tan(ap.P["gs_deg"]*DEG); s.gear_down = s.gear_cmd = 1.0; ap.set("final", 0.0); ap.gear = 1.0
    def stop(S):
        if ap.td_marks and chute > 0: S.chute_CdA = chute
        return S.ctrl.phase == "done" or S.fail
    r = s.run(150.0, every=0.1, stop=stop); td = ap.td_marks or {}
    return dict(V_app=V_app, mu=mu, chute=chute, landed=bool(td), V_td=td.get("V"), roll_m=(float(abs(r["xN"][-1]-td["x"])) if td else None), sink=(float(-td["sink"]) if td else None))
def study2_group():
    with Pool(4) as p:
        sv = sens_variants(); S = p.map(job_sens, list(sv.items()))
        G = p.map(job_gear, [(x,) for x in (1.80, 1.90, 2.00, 2.08)])
        Ld = p.map(job_land2, [(v, mu, c) for v in (57.0, 60.0, 64.0) for mu in (0.45, 0.7) for c in (0.0, 0.4)])
    save("study2", dict(sens={n: s_ for n, s_ in S}, gear=G, land=Ld)); return S, G, Ld

if __name__ == "__main__":
    g = sys.argv[1:] or ["mission", "margins", "response"]
    for x in g: t0 = time.time(); {"mission": mission_group, "margins": margins_group, "response": response_group, "fuel": fuel_group, "failures": failures_group, "mc": mc_group, "field": field_group, "study2": study2_group}[x](); print(x, "done", round(time.time()-t0, 1), flush=True)

