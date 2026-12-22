import os
"""Rev G (OPT-C) scenarios: close-in racetrack profile, return and landing, Monte-Carlo.  `python3 -m ssrc.sixdof.revg_scen <group> ...` -> analysis/sixdof/revg_<group>.json"""
import json, os, sys, math, time, numpy as np
from multiprocessing import Pool
from .revg import make
from .scenarios import save, _dec, draw_unc
from .aero import DEG

def metrics(s, ap, r):
    t = r["t"]; dt = np.diff(t, prepend=t[0]); M = r["M"]; ok = M >= 1.02; h = r["h"]; rng = np.hypot(r["xN"], r["yE"]); td = ap.td_marks or {}
    dash_alt_loss = None
    if ok.any():
        i0 = np.where(ok)[0][0]; i1 = np.where(ok)[0][-1]; dash_alt_loss = float(h[i0:i1+1].max()-h[i0:i1+1][-1]); hmin = float(h[i0:i1+1].min()); dash_dh = float(h[i0:i1+1].max()-hmin)
    else: dash_dh = None
    mk = {k: {a: float(b) for a, b in v.items()} for k, v in ap.mark.items()}
    ta = mk.get("accel", {}).get("t", 1e9); td_ = mk.get("decel", {}).get("t", 1e9); q = r["qbar"]
    q_climb = float(q[t < ta].max()) if (t < ta).any() else None; q_desc = float(q[t > td_+20].max()) if (t > td_+20).any() else None; q_all = float(q.max())
    def fuel_at(ph): return mk.get(ph, {}).get("fuel")
    f0 = float(r["fuel"][0]); fe = float(s.fuel)
    return dict(phases=[(round(float(a), 1), b) for a, b in ap.events], marks=mk, t_end=float(t[-1]), fuel0=f0, fuel_end=fe, burn=f0-fe, max_M=float(M.max()), t_M102=float(np.sum(dt[ok])), reheat_s=float(s.eng.rh_time),
                max_range_m=float(rng.max()), t_above_18kft=float(np.sum(dt[h > 5486.4])), h_max=float(h.max()), dash_dh_m=dash_dh, dash_alt_loss_m=dash_alt_loss, landed=bool(td), touchdown={k: float(v) for k, v in td.items()},
                max_alpha=float(np.abs(r["alpha"]).max()), q_climb_Pa=q_climb, q_descent_Pa=q_desc, q_max_Pa=q_all, max_nz=float(r["nz"].max()), min_nz=float(r["nz"].min()), max_phi=float(np.abs(r["phi"]).max()), fail=s.fail, events=[(round(float(a), 1), b) for a, b in s.events], m0=float(r["m"][0]),
                t_liftoff=mk.get("climb", {}).get("t"), V_lof=mk.get("climb", {}).get("V"), x_dash_start=mk.get("dash", {}).get("x"), y_dash_start=mk.get("dash", {}).get("y"))
def run(kw):
    name, ap_kw, mk = kw; t0 = time.time(); s, ap = make(ap_kw=ap_kw, **mk); s.init_ground(1.0, 0.0)
    r = s.run(1100.0, every=1.0, stop=lambda S: S.ctrl.phase == "done" or S.fail); m = metrics(s, ap, r); m["wall_s"] = time.time()-t0; return name, m, _dec(r, 1500)

BASE = dict(M_dash=1.05, reheat=1.0, pattern=1.0, dash_time=5.0, h_dash=9000.0, M_climb=0.65, R_c=4500.0, bank_orbit=50.0)
def profile_group():
    J = []
    for h in (8000.0, 9000.0):
        J.append((f"racetrack_{int(h/1000)}km", dict(BASE, h_dash=h), dict(noise=False)))
        J.append((f"racetrack_{int(h/1000)}km_noloss", dict(BASE, h_dash=h), dict(noise=False, re="none")))
    with Pool(4) as p: res = p.map(run, J)
    save("revg_profile", {n: m for n, m, t in res}); save("revg_profile_traces", {n: t for n, m, t in res}); return res


# ------------------------------------------------------------------ fuel Monte-Carlo (8 / 9 km racetrack, schedule climb)
BEST = dict(BASE, h_dash=8000.0, sched=1.0, M_rh=0.975, dash_time=8.0, M_c6=0.65, V_desc_hi=0.6, gamma_desc=0.30, flare_k=0.38, M_cut=1.06)
def job_mc_fuel(a):
    i, seed, h = a; rng = np.random.default_rng(seed); unc = draw_unc(rng); re = "full" if rng.random() < 0.5 else "none"; kf = float(np.exp(rng.normal(0, 0.08)))
    turb = str(rng.choice(["none", "light", "moderate"])); turb = (str(rng.choice(["none", "light"])) if os.environ.get("MCTURB") == "lt" else turb); wind = (float(rng.uniform(0, 10)), float(rng.uniform(0, 360)))
    s, ap = make(ap_kw=dict(BEST, h_dash=h), seed=seed, unc=unc, turb=turb, wind=wind, noise=True, re=re, eng_kw=dict(k_fuel=kf)); s.init_ground(float(os.environ.get("FUEL0F", "1.0")), 0.0)
    r = s.run(1000.0, every=1.0, stop=lambda S: S.ctrl.phase == "done" or S.fail); m = metrics(s, ap, r); mk = m["marks"]
    kk = r["M"] > 0.95; bmax = float(np.abs(r["beta"][kk]).max()) if kk.any() else None; qmax = float(r["qbar"].max())
    return dict(i=i, h=h, re=re, kf=kf, turb=turb, beta_max_dash=bmax, q_max=qmax, wind=wind[0], k_thrust=unc["k_thrust"], k_cd=unc["k_cd"], burn=m["burn"], landed=m["landed"], sink=(-m["touchdown"]["sink"] if m["touchdown"] else None), t_M102=m["t_M102"], max_M=m["max_M"], reheat_s=m["reheat_s"],
                climb=5.5-0.1-mk.get("accel", {}).get("fuel", 5.4) if "accel" in mk else None, fuel_end=m["fuel_end"], t_end=m["t_end"], range_km=m["max_range_m"]/1e3, dash_dh=m["dash_dh_m"], q_climb=m["q_climb_Pa"], q_desc=m["q_descent_Pa"], fail=m["fail"], boom=bool(m["t_M102"] >= 5.0))
def mc_fuel_group(n=100, tag=""):
    with Pool(4) as p: d = p.map(job_mc_fuel, [(i, 900+i, h) for h in (8000.0,) for i in range(n)])
    save("revg_mc_fuel"+tag, d); return d


# ------------------------------------------------------------------ landing Monte-Carlo from the return/approach entry (go-around rule on)
def job_land_g(a):
    i, seed, kw, chute, oneshot = a; rng = np.random.default_rng(seed+7); unc = draw_unc(rng); turb = str(rng.choice(["none", "light", "moderate"])); wind = (float(rng.uniform(0, 10)), float(rng.uniform(0, 360)))
    if "DXCG" in os.environ: unc["x_cg_m"] = float(os.environ["DXCG"])+float(rng.normal(0, 0.01))
    if "FTURB" in os.environ: turb = os.environ["FTURB"]; wind = (float(rng.uniform(0, float(os.environ.get("WMAX", "10")))), wind[1])
    ap_kw = dict(BEST, ga_h=1.0, **kw); fuel_kg = float(rng.uniform(0.5, 1.5)); fuel_kg = float(os.environ.get("LANDFUEL", fuel_kg)); s, ap = make(ap_kw=ap_kw, seed=seed, unc=unc, turb=turb, wind=wind, noise=True, eng_kw=dict(oneshot=oneshot), faults=({"servo_canard": ("jam", float(os.environ["LFAULT"]))} if "LFAULT" in os.environ else None)); ap.phase = "return"
    if oneshot: s.eng.nozzle_open = True
    h0 = float(rng.uniform(500, 900)); x0 = 1800.0+2500.0+float(rng.uniform(3000, 6000)); y0 = float(rng.normal(0, 1500)); V0 = float(rng.uniform(78, 95)); psi0 = 180.0+float(rng.normal(0, 25))
    tr = s.init_flight(V0/335.0, h0, fuel_kg/s.veh.fuel_full, psi0, -3.0); s.x[0] = x0; s.x[1] = y0; s.gear_down = 1.0; s.gear_cmd = 1.0; s.fuel = fuel_kg
    def _st(S):
        if ap.td_marks and chute > 0: S.chute_CdA = chute
        return S.ctrl.phase == "done" or S.fail or S.t > 600.0
    r = s.run(600.0, every=0.2, stop=_st); td = ap.td_marks or {}
    if os.environ.get("TRACE") == str(i):
        import json as _j; t_end = r["t"][-1]; k = r["t"] > t_end-45.0; _j.dump({kk: [float(x) for x in r[kk][k]] for kk in ("t","h","V","alpha","theta","q","d_can","d_elL","d_elR","qbar","nz","thr")}|dict(turb=turb, wind=wind[0], td=td.get("t") if td else None, ga=ap.events), open("/tmp/trace_%s.json" % i, "w"), default=str)
    sink = float(-td["sink"]) if td else None
    ok = bool(td) and sink < 2.13 and abs(td["y"]) < 12.0 and td["theta"] < 16.7 and not s.fail
    return dict(i=i, turb=turb, wind=wind[0], landed=bool(td), ok=bool(ok), sink=sink, V_td=td.get("V"), y_td=td.get("y"), x_td=td.get("x"), theta_td=td.get("theta"), n_ga=ap.n_ga, ga_events=[e for e in ap.events if "go-around" in e[1]], fail=s.fail,
                roll_out_m=(float(abs(r["xN"][-1]-td["x"])) if td else None), t_end=float(r["t"][-1]), fuel_end=float(s.fuel), unc_k_cd=unc["k_cd"], unc_k_thrust=unc["k_thrust"], dm=unc["dm_kg"])
def landing_group(n=120, tag="", kw=None, chute=0.31, oneshot=False):
    with Pool(4) as p: d = p.map(job_land_g, [(i, 300+i, kw or {}, chute, oneshot) for i in range(n)])
    save("revg_landing"+tag, d); return d
def job_ga(a):
    i, seed, oneshot = a; rng = np.random.default_rng(seed+7); unc = draw_unc(rng); turb = str(rng.choice(["none", "light", "moderate"])); wind = (float(rng.uniform(0, 10)), float(rng.uniform(0, 360)))
    ap_kw = dict(BEST, ga_h=1.0, ga_force=1.0, thr_k=(2.2 if oneshot else 1.0)); s, ap = make(ap_kw=ap_kw, seed=seed, unc=unc, turb=turb, wind=wind, noise=True, eng_kw=dict(oneshot=oneshot)); ap.phase = "final"
    if oneshot: s.eng.nozzle_open = True
    x0 = 1800.0+250.0/math.tan(4.5*DEG)+float(rng.uniform(-100, 400)); s.init_flight(74.0/335.0, 250.0, float(rng.uniform(0.5, 1.5))/s.veh.fuel_full, 180.0, -4.5); s.x[0] = x0; s.x[1] = float(rng.normal(0, 30)); s.gear_down = 1.0; s.gear_cmd = 1.0
    r = s.run(120.0, every=0.1, stop=lambda S: S.ctrl.phase == "return" or S.t > 110.0 or S.fail); ev = [e for e in ap.events if "go-around" in e[1]]
    if not ev: return dict(i=i, ga=False)
    t0 = ev[0][0]; k = r["t"] >= t0; h = r["h"][k]; t = r["t"][k]-t0; V = r["V"][k]
    return dict(i=i, ga=True, turb=turb, wind=wind[0], h_start=float(h[0]), h_min=float(h.min()), t_h50=float(t[np.argmax(h > h[0]+50)]) if (h > h[0]+50).any() else None, climb_rate=float((h[-1]-h[0])/max(t[-1], 1e-6)), V_min=float(V.min()), V_end=float(V[-1]), alpha_max=float(np.abs(r["alpha"][k]).max()), thr_end=float(r["thr"][-1]), F_end=float(r["F"][-1]), fail=s.fail, t_len=float(t[-1]))
def ga_group():
    out = {}
    for ones in (False, True):
        with Pool(4) as p: d = p.map(job_ga, [(i, 700+i, ones) for i in range(12)])
        out["wide nozzle" if ones else "normal"] = d
    save("revg_goaround", out); return out

# ------------------------------------------------------------------ G.2 takeoff Monte-Carlo (wing 0.20, canard 0.068 saturating at 10 deg, mains x 1.67, CG 11 mm forward, dry P550)
def job_toff_g(a):
    i, seed, prof = a; rng = np.random.default_rng(seed); unc = draw_unc(rng); unc["k_md"] = float(np.exp(rng.normal(0, 0.30))); unc["x_cg_m"] = (float(os.environ["DXCG"])+float(rng.normal(0, 0.01)) if "DXCG" in os.environ else -0.011+float(rng.normal(0, 0.02))); unc["dm_kg"] = float(rng.normal(0, 0.4))
    wind = (float(rng.uniform(0, 8)), 0.0); VR = float(rng.uniform(22.0, 28.0)); th = float(rng.uniform(9.0, 12.0))
    kw = dict(BEST, V_R=VR, theta_rot_deg=th, rot_rate_dps=8.0, thr_roll=1.0)
    if prof == "slow": kw.update(M_c0=0.21)
    if prof == "gear5": kw.update(M_c0=0.21, h_gear=5.0, thr_gear=0.5)
    if prof == "gear5b": kw.update(M_c0=0.21, h_gear=5.0, thr_gear=0.3)
    if prof == "cut0": kw.update(M_c0=0.21, h_gear=2.0, thr_gear=0.0)
    if prof == "cut15": kw.update(M_c0=0.21, h_gear=2.0, thr_gear=0.15)
    if prof == "tr0.6": kw.update(M_c0=0.21, h_gear=3.0, thr_gear=0.35, thr_roll=0.6)
    if prof == "tr0.45": kw.update(M_c0=0.21, h_gear=3.0, thr_gear=0.30, thr_roll=0.45)
    s, ap = make(ap_kw=kw, seed=seed, unc=unc, turb=str(rng.choice(["none", "light"])), wind=wind, noise=True); s.gp["xm"] = float(os.environ.get("XM", "1.67")); s.servos["canard"].lim_override = math.radians(float(os.environ.get("CANLIM", "10.0")))
    dn = float(os.environ.get("NOSEDN", "0.0"))
    if dn > 0.0:
        s.gp["Hn"] = s.gp["H"]+dn; ths = math.atan(dn/(s.gp["xm"]-s.gp["xn"]))
        from .sim import q_from_euler
        s.init_ground(1.0, 0.0); xc = s.veh.mass_props(5.0)["x_cg"]; s.x[2] = math.sin(ths)*(xc-s.gp["xm"])-math.cos(ths)*s.gp["H"]+0.0075; s.x[6:10] = q_from_euler(0, ths, 0.0)
    else: s.init_ground(1.0, 0.0)
    s.fuel = float(os.environ.get("FUEL0", "5.0")); tail = [0]; tinfo = {}
    def _st(S):
        if S.contact[3] > 0 and not tail[0]: tail[0] = 1; tinfo.update(t=float(S.t), V=float(math.sqrt(S.x[3]**2+S.x[4]**2+S.x[5]**2)), theta=float(math.degrees(S.euler()[1])) if hasattr(S, "euler") else None)
        return (S.x[2] < -80.0 and S.gear_down < 0.02) or S.fail or S.t > 45.0
    r = s.run(45.0, every=0.05, stop=_st); t = r["t"]; ro = ap.mark.get("rotate", {}); j = np.where((r["h"] > r["h"][0]+0.04) & (t > ro.get("t", 0.0)))[0]; j = int(j[0]) if len(j) else None
    g = r["gear"]; k0 = np.where(g < 0.999)[0]; k1 = np.where(g < 0.02)[0]
    kt = np.where(r["h"] > 20.0)[0]
    return dict(i=i, prof=prof, V_R=VR, V_rot=ro.get("V"), x_rot=ro.get("x"), V_lof=(float(r["V"][j]) if j is not None else None), x_lof=(float(r["xN"][j]) if j is not None else None), t_lof=(float(t[j]) if j is not None else None),
                Vg_lof=(float(r["V"][j]) - wind[0] if j is not None else None), V_gear_start=(float(r["V"][k0[0]]) if len(k0) else None), V_gear_up=(float(r["V"][k1[0]]) if len(k1) else None), h_gear_up=(float(r["h"][k1[0]]) if len(k1) else None), t_gear=(float(t[k1[0]]-t[k0[0]]) if len(k1) and len(k0) else None),
                V_max_gear=(float(r["V"][:k1[0]+1].max()) if len(k1) else None), max_theta=float(r["theta"].max()), tail=bool(tail[0]), tail_info=tinfo, theta_lof=(float(r['theta'][j]) if j is not None else None), can_lof=(float(r['d_can'][j]) if j is not None and 'd_can' in r else None), fail=s.fail, k_md=unc["k_md"], dx_cg=unc["x_cg_m"], wind=wind[0])
def toff_group(n=64):
    out = {}
    for prof in ("base", "cut0", "cut15"):
        with Pool(4) as p: out[prof] = p.map(job_toff_g, [(i, 1200+i, prof) for i in range(n)])
    save("revg_takeoff", out)
    for prof, d in out.items():
        ok = [r for r in d if r["V_lof"]]; kt = 1.0/0.514444
        f = lambda key, q: np.percentile([r[key] for r in ok if r[key] is not None], q)
        print(prof, len(ok), "of", len(d), "V_lof kt P50/P90/P99", [round(f("V_lof", q)*kt) for q in (50, 90, 99)], "x_lof ft P50/P90", [round(f("x_lof", q)*3.2808) for q in (50, 90)], "Vg_lof kt P90", round(f("Vg_lof", 90)*kt), "V_gear_start kt P50/P90", [round(f("V_gear_start", q)*kt) for q in (50, 90)], "V_gear_up kt P50/P90/P99", [round(f("V_gear_up", q)*kt) for q in (50, 90, 99)], "tail", sum(r["tail"] for r in d), "fail", sum(1 for r in d if r["fail"]), flush=True)
    return out

if __name__ == "__main__":
    for g in sys.argv[1:]:
        t0 = time.time()
        if g == "profile": profile_group()
        elif g == "mcfuel": mc_fuel_group()
        elif g.startswith("land"): landing_group(n=int(g[4:] or 120))
        elif g.startswith("lsw"):
            V_ = {"G k0.38": dict(flare_k=0.38), "H k0.30": dict(flare_k=0.30), "I k0.38 kg1.4": dict(flare_k=0.38, flare_kg=1.4), "J k0.38 hfl11": dict(flare_k=0.38, h_fl=11.0)}; out = {}
            for nm, kw in V_.items():
                d = landing_group(n=int(g[3:] or 40), tag="_sw", kw=kw); L = [r for r in d if r["landed"]]; out[nm] = dict(n=len(d), landed=len(L), ok=sum(r["ok"] for r in d), ga=sum(r["n_ga"] > 0 for r in d), sink_gt=sum(1 for r in L if r["sink"] > 2.13), sink_P50=float(np.median([r["sink"] for r in L])) if L else None); print(nm, out[nm], flush=True)
            save("revg_landing_sweep", out)
        elif g == "ga": ga_group()
        elif g.startswith("tds"):
            out = {}
            for nm, (V_, al_) in {"V62 a14": (62.0, 14.0), "V66 a14": (66.0, 14.0)}.items():
                kw = dict(V_app=V_, V_fin=V_-4.0, a_lim_deg=al_, flare_k=max((V_*math.sin(4.5*DEG)-0.25)/14.0, 0.2)); d = landing_group(n=int(g[3:] or 40), tag="_tds"+os.environ.get("TAGX",""), kw=kw); L = [r for r in d if r["landed"]]
                kt = 1.0/0.514444; out[nm] = dict(n=len(d), landed=len(L), ok=sum(r["ok"] for r in d), ga=sum(r["n_ga"] > 0 for r in d), V_td_kt=[round(float(np.percentile([r["V_td"] for r in L], q))*kt) for q in (1, 50, 99)] if L else None,
                    sink=[round(float(np.percentile([r["sink"] for r in L], q)), 2) for q in (50, 90, 99)] if L else None, sink_gt=sum(1 for r in L if r["sink"] > 2.13), theta=[round(float(np.percentile([r["theta_td"] for r in L], q)), 1) for q in (50, 99)] if L else None,
                    roll_ft=[round(float(np.percentile([r["roll_out_m"] for r in L], q))*3.2808) for q in (50, 90, 100)] if L else None); print(nm, out[nm], flush=True)
            save("revg_touchdown_sweep", out)
        elif g.startswith("toff"): toff_group(int(g[4:] or 64))
        elif g.startswith("wide"): landing_group(n=int(g[4:] or 60), tag="_widenozzle", oneshot=True, kw=dict(thr_k=2.2))
        print(g, "done", round(time.time()-t0, 1), flush=True)
