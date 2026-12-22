"""Route geometry and lean-ops ladder -> mission/out/extra.json (run after study.py)."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import study as S
out = {}
for name, kw in (("orbit (idealised)", dict(orbit=True)), ("straight out and back", dict(orbit=False))):
    for h in (4000.0, 5000.0):
        k = dict(h_dash=h, M_dash=1.1, t_dash=10.0, t_ground=90.0, gamma_max=45.0, n_climb=1.0, **kw); s = S.solve(k, "B", 0.0); r = s["run"]
        out[f"{name}|{int(h)}"] = dict(F_min=s["F_min"], F_mission=s["F_mission"], F_stab=s["F_stab"], burn=r["burn_kg"], R_req_km=r["R_req_km"], glide_km=r["glide_range_km"], M_desc=r["M_desc"], power_return=r["burn_power_return"], x_out_km=r["x_out_km"], x_track_km=r["x_track_km"], x_climb_km=r["x_climb_km"], t_total=r["t_total_s"])
lean = {}; base = dict(h_dash=5000.0, M_dash=1.1, t_dash=10.0, t_ground=45.0, gamma_max=45.0, n_climb=2.0)
for name, kw in (("5 km, 45 s ground idle", base), ("+ engine-off descent", dict(base, desc_idle_scale=0.0)), ("+ 60 deg climb cap", dict(base, desc_idle_scale=0.0, gamma_max=60.0)), ("+ 5 s dash", dict(base, desc_idle_scale=0.0, gamma_max=60.0, t_dash=5.0))):
    s = S.solve(kw, "B", 0.0); lean[name] = dict(F_mission=s["F_mission"], F_stab=s["F_stab"], F_min=s["F_min"]); lean[name]["F_min_floor_m5"] = S.solve(kw, "B", -5.0)["F_min"]
json.dump(dict(geometry=out, lean=lean), open(os.path.join(HERE, "out", "extra.json"), "w"), indent=1, default=float)
