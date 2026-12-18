"""Run all gear analyses and write analysis/gear/summary.json (+ params/gear.json for other workstreams)."""
import json, os
import numpy as np
from . import common as C, geometry, runway, loads, trade, fea, cad
from .common import GP, G0

def run():
    out = {}
    C.AERO_MODE = 'dust'
    g = geometry.run(m_main=0.45, m_nose=0.25); out["geometry"] = {k: g[k] for k in ("theta_tailstrike_deg", "worst", "checks", "roll_clear_deg", "jet_clear_ground_m", "cases")}
    S = loads.size_main(); json.dump(dict(tube=S["tube"], governing=S["governing"], cases=S["cases"], tip=S["tip_defl_limit_m"], leg_len=S["leg_len"], W=S["loads"]["W"]), open(os.path.join(C.OUT, "loads.json"), "w"), indent=1)
    out["loads"] = dict(governing=S["governing"], tube=S["tube"], tip_defl_limit_m=S["tip_defl_limit_m"], cases={k: v for k, v in S["cases"].items()},
                        stroke_m={f"n{n}": loads.energy_stroke(24.9, 2.14, n) for n in (3, 4, 5, 6)}, stroke_reserve_m=loads.energy_stroke(24.9, 3.05, 5.0))
    rows = loads.mass_buildup(S["tube"], S["leg_len"]); out["mass"] = dict(rows=rows, totals=loads.totals(rows), skid_baseline=0.35, margin_RevE=0.30, cap=24.9)
    out["trade"] = trade.run()
    # takeoff: cap-mass (24.9 kg) with 0.65 kg gear allowance for CG
    TO = {}
    base = runway.takeoff(0.65, Vr=30, dmax_deg=30.0); TO["base"] = base
    TO["authority"] = [dict(dmax=d, xm=xm, V_nose=r["V_nose_lift"], V_lof=r["V_lof"], x_lof=r["x_lof"], dist50=r["dist50"], th_lof=r["theta_lof_deg"])
                       for xm in (2.05, 2.12, 2.20) for d in (25, 30, 35) for r in [runway.takeoff(0.65, Vr=30, xm=xm, dmax_deg=float(d))]]
    TO["fuel"] = [dict(f=f, V_nose=r["V_nose_lift"], V_lof=r["V_lof"], x_lof=r["x_lof"], dist50=r["dist50"]) for f in (1.0, 0.6, 0.3) for r in [runway.takeoff(0.65, Vr=30, fuel_frac=f, dmax_deg=30.0)]]
    TO["site"] = [dict(h=h, dT=dT, mu=mu, wind=w, V_lof=r["V_lof"], x_lof=r["x_lof"], dist50=r["dist50"]) for (h, dT, mu, w) in
                  ((0, 0, 0.025, 0), (0, 20, 0.025, 0), (1500, 20, 0.025, 0), (0, 0, 0.07, 0), (0, 0, 0.025, 5.0), (0, 0, 0.025, -5.0)) for r in [runway.takeoff(0.65, Vr=30, h=h, dT=dT, mu_roll=mu, headwind=w, dmax_deg=30.0)]]
    rng = np.random.default_rng(7); mc = []
    for i in range(60):
        r = runway.takeoff(0.65, Vr=30, dmax_deg=30.0, CLscale=rng.normal(1, 0.10), Cmd_scale=rng.normal(1, 0.15), thrust_scale=rng.normal(0.97, 0.04), mu_roll=float(rng.uniform(0.02, 0.05)), dt=0.004)
        mc.append(dict(V_lof=r["V_lof"], x_lof=r["x_lof"], dist50=r["dist50"], V_nose=r["V_nose_lift"]))
    arr = {k: np.array([m[k] for m in mc if m[k] is not None], float) for k in mc[0]}
    TO["mc"] = {k: dict(mean=float(v.mean()), p5=float(np.percentile(v, 5)), p95=float(np.percentile(v, 95))) for k, v in arr.items()}; TO["mc_n"] = len(mc)
    out["takeoff"] = TO
    # landing
    LD = {}
    LD["alpha"] = [dict(alpha=a, chute=c, **{k: v for k, v in r.items() if k in ("V_td", "Vs_td", "roll", "E_brake_J", "peak_decel_g")}) for a in (12, 14, 16, 18, 20) for c in (False, True) for r in [runway.landing(0.65, alpha_td_deg=float(a), chute=c)]]
    LD["conds"] = [dict(name=n, **{k: v for k, v in r.items() if k in ("V_td", "roll", "E_brake_J")}) for n, r in
                   (("dry, chute", runway.landing(0.65)), ("dry, no chute", runway.landing(0.65, chute=False)), ("wet, chute", runway.landing(0.65, mu_brake=0.25)),
                    ("wet, no chute", runway.landing(0.65, mu_brake=0.25, chute=False)), ("abort, full fuel, chute", runway.landing(0.65, fuel_frac=1.0)), ("hot 1500 m +20 K, chute", runway.landing(0.65, h=1500, dT=20)),
                    ("5 m/s headwind, chute", runway.landing(0.65, headwind=5.0)))]
    LD["wheels_brakes"] = loads.wheels_brakes(22.3, LD["conds"][0]["V_td"], 0.4, LD["conds"][0]["E_brake_J"]); LD["steering"] = loads.steering(24.9)
    out["landing"] = LD
    cmp = {}
    for m in ("dust", "polhamus"):
        C.AERO_MODE = m; t = runway.takeoff(0.65, Vr=30, dmax_deg=30.0); a = runway.landing(0.65); b2 = runway.landing(0.65, chute=False)
        cmp[m] = dict(V_nose=t["V_nose_lift"], V_lof=t["V_lof"], x_lof=t["x_lof"], dist50=t["dist50"], V_td=a["V_td"], roll_chute=a["roll"], roll_nochute=b2["roll"], E_chute=a["E_brake_J"], E_nochute=b2["E_brake_J"])
    C.AERO_MODE = "dust"; out["aero_model_compare"] = cmp
    out["landing"]["E_nochute_J"] = cmp["dust"]["E_nochute"]
    out["fea"] = fea.run(); out["cad"] = cad.export()
    out["params_published"] = dict(x_main_m=GP["geometry"]["x_main"], x_nose_m=GP["geometry"]["x_nose"], H_cl_m=GP["geometry"]["H_cl"], half_track_m=GP["geometry"]["half_track"],
                                   tail_scrape_deg=g["theta_tailstrike_deg"], tipback_deg=g["worst"]["tipback"], turnover_deg=g["worst"]["turn"], nose_load_frac=[g["worst"]["nose_min"], g["worst"]["nose_max"]],
                                   gear_mass_kg_nominal=out["mass"]["totals"]["nom"], gear_mass_kg_range=[out["mass"]["totals"]["lo"], out["mass"]["totals"]["hi"]],
                                   blister_drag_N_M1p1_3km=out["trade"]["blister_D3km_N"], V_td_mps_12deg=LD["alpha"][0]["V_td"], V_nose_lift_mps=base["V_nose_lift"], V_lof_mps=base["V_lof"],
                                   takeoff_ground_roll_m=base["x_lof"], takeoff_dist50_m=base["dist50"], landing_roll_chute_m=LD["conds"][0]["roll"], landing_roll_nochute_m=LD["conds"][1]["roll"], chute_CdA_m2=GP["chute"]["CdA_m2"],
                                   aero_model="DUST potential-flow CL (PR #20 lowspeed/), no vortex lift", source="src/ssrc/gear/analyze.py; analysis/gear/summary.json")
    json.dump(out["params_published"], open(os.path.join(C.ROOT, "params", "gear.json"), "w"), indent=1)
    json.dump(out, open(os.path.join(C.OUT, "summary.json"), "w"), indent=1, default=float)
    return out

if __name__ == "__main__":
    o = run(); print(json.dumps(o["params_published"], indent=1, default=float))
