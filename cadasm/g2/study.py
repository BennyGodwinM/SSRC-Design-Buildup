"""Rev G.2 packaging study: strict recut vs fuel volume, bump trade, optimised bump, nose-gear stowage, drag screening. Writes cadasm/g2/out/study.json"""
import os, sys, json, time
import numpy as np
from scipy.optimize import minimize
from .oml import G2, ROOT
from . import area as A
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); os.makedirs(OUT, exist_ok=True)
V_NEED = 6.87; M_DASH, H_DASH = 1.05, 8000.0

def evaluate(g, nose=True):
    n_prof, ninfo = A.nose_gear(g)
    c = A.components(g, n_prof if nose else None)
    D, DoQ = A.D_screen(c, M_DASH, H_DASH, nphi=5)
    f = g.fuel()
    return c, dict(D_N=D, DoQ=DoQ, fuel=dict((k, v) for k, v in f.items() if k != "gap"), nose=ninfo, spine_dA_cm2=float(np.max(c["S_spine"])*1e4),
                   max_r_mm=float(g.oml.max()*1e3), S_max_cm2=float(total(c).max()*1e4) if False else float(A.total(c).max()*1e4))

def bump_knots(g, vals):
    x = g.x; x0, x1 = g.pk["x_bump0"], min(1.4, g.tank_end())
    kx = np.linspace(x0, x1, len(vals))
    return np.interp(x, kx, vals, left=vals[0], right=vals[-1])

def run():
    t0 = time.time(); R = {}
    # 0. frozen master G.2 (engine at 0.65, shell_bump 0, 8 mm wall rule), for reference
    g0 = G2()
    c0 = A.components(g0, None); c0["S_net"] = np.maximum(np.pi*g0.r_master0**2-c0["A_cap"], 0)
    c0["S_spine"] = c0["S_spine"]*0; c0["S_gear"] = c0["S_gear"]*0
    c0["S_wing"] = A.cut_area(c0["planforms"][0], g0.x, g0.r_master0); c0["S_canard"] = A.cut_area(c0["planforms"][1], g0.x, g0.r_master0)
    D0, _ = A.D_screen(c0, M_DASH, H_DASH, nphi=5)
    R["master_frozen"] = dict(D_N=D0, max_r_mm=float(g0.r_master0.max()*1e3), fuel_geo_L_same_walls=g0.fuel(oml=g0.r_master0)["geo_L"], fuel_usable_L=g0.fuel(oml=g0.r_master0)["usable_L"])
    # 1. strict recut (bump 1.6 mm)
    c1, r1 = evaluate(g0); R["strict_recut"] = r1
    # 2. bump sweep (uniform)
    sw = []
    for b in (1.6, 3, 5, 8, 10, 12, 15, 18, 20, 24):
        g = G2(bump=b*1e-3); c, r = evaluate(g); sw.append(dict(bump_mm=b, usable_L=r["fuel"]["usable_L"], geo_L=r["fuel"]["geo_L"], D_N=r["D_N"], dD_vs_strict_N=r["D_N"]-R["strict_recut"]["D_N"], spine_cm2=r["spine_dA_cm2"], max_r_mm=r["max_r_mm"]))
    R["bump_sweep"] = sw
    # solve uniform bump for the need
    bu = float(np.interp(V_NEED, [s["usable_L"] for s in sw], [s["bump_mm"] for s in sw]))
    g = G2(bump=bu*1e-3); c, r = evaluate(g); R["uniform_fit"] = dict(bump_mm=bu, **r)
    # 3. optimised bump shape (8 knots), min D subject to usable >= need
    K = 8
    def f_D(v):
        g = G2(bump_override=bump_knots(G2.__new__(G2), v) if False else None)
        return 0
    base = G2()
    def build(v):
        gg = G2(); x = gg.x; x0, x1 = gg.pk["x_bump0"], min(1.4, gg.tank_end())
        kx = np.linspace(x0, x1, K); prof = np.interp(x, kx, v)
        up = np.clip((x-(x0-0.05))/0.05, 0, 1); dn = np.clip((x1+0.05-x)/0.05, 0, 1)
        gg = G2(bump_override=prof*up*dn); return gg
    def obj(v):
        gg = build(v*1e-3); n, _ = A.nose_gear(gg); c = A.components(gg, n); return A.D_screen(c, M_DASH, H_DASH, nphi=3)[0]
    def con(v):
        return build(v*1e-3).fuel()["usable_L"]-V_NEED
    v0 = np.full(K, bu); res = minimize(obj, v0, method="SLSQP", bounds=[(1.0, 40.0)]*K, constraints=[dict(type="ineq", fun=con)], options=dict(maxiter=40, ftol=1e-3, eps=0.5))
    gg = build(res.x*1e-3); c, r = evaluate(gg)
    R["optimised_fit"] = dict(knots_mm=res.x.tolist(), x_knots=np.linspace(0.30, min(1.4, base.tank_end()), K).tolist(), success=bool(res.success), **r)
    R["need_L"] = V_NEED; R["tank_x"] = [0.30, base.tank_end()]; R["x_engine_face"] = base.xf; R["x_flange"] = base.xe
    R["runtime_s"] = time.time()-t0
    json.dump(R, open(os.path.join(OUT, "study.json"), "w"), indent=1, default=float)
    return R

if __name__ == "__main__":
    R = run()
    print(json.dumps({k: v for k, v in R.items() if k not in ("bump_sweep",)}, indent=1, default=float)[:3500])
    for s in R["bump_sweep"]: print(s)
