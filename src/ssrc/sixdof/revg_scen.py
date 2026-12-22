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
    def fuel_at(ph): return mk.get(ph, {}).get("fuel")
    f0 = float(r["fuel"][0]); fe = float(s.fuel)
    return dict(phases=[(round(float(a), 1), b) for a, b in ap.events], marks=mk, t_end=float(t[-1]), fuel0=f0, fuel_end=fe, burn=f0-fe, max_M=float(M.max()), t_M102=float(np.sum(dt[ok])), reheat_s=float(s.eng.rh_time),
                max_range_m=float(rng.max()), t_above_18kft=float(np.sum(dt[h > 5486.4])), h_max=float(h.max()), dash_dh_m=dash_dh, dash_alt_loss_m=dash_alt_loss, landed=bool(td), touchdown={k: float(v) for k, v in td.items()},
                max_alpha=float(np.abs(r["alpha"]).max()), max_nz=float(r["nz"].max()), min_nz=float(r["nz"].min()), max_phi=float(np.abs(r["phi"]).max()), fail=s.fail, events=[(round(float(a), 1), b) for a, b in s.events], m0=float(r["m"][0]),
                t_liftoff=mk.get("climb", {}).get("t"), V_lof=mk.get("climb", {}).get("V"), x_dash_start=mk.get("dash", {}).get("x"), y_dash_start=mk.get("dash", {}).get("y"))
def run(kw):
    name, ap_kw, mk = kw; t0 = time.time(); s, ap = make(ap_kw=ap_kw, **mk); s.init_ground(1.0, 0.0)
    r = s.run(mk.get("T", 1500.0) if False else 1500.0, every=1.0, stop=lambda S: S.ctrl.phase == "done" or S.fail); m = metrics(s, ap, r); m["wall_s"] = time.time()-t0; return name, m, _dec(r, 1500)

BASE = dict(M_dash=1.05, reheat=1.0, pattern=1.0, dash_time=5.0, h_dash=9000.0)
def profile_group():
    J = []
    for h in (8000.0, 9000.0):
        J.append((f"racetrack_{int(h/1000)}km", dict(BASE, h_dash=h), dict(noise=False)))
        J.append((f"racetrack_{int(h/1000)}km_noloss", dict(BASE, h_dash=h), dict(noise=False, re="none")))
    with Pool(4) as p: res = p.map(run, J)
    save("revg_profile", {n: m for n, m, t in res}); save("revg_profile_traces", {n: t for n, m, t in res}); return res

if __name__ == "__main__":
    for g in sys.argv[1:]: t0 = time.time(); {"profile": profile_group}[g](); print(g, "done", round(time.time()-t0, 1), flush=True)
