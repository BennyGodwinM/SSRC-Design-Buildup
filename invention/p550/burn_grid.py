"""Mission burn of the single P550 + 2000 K dash reheat vs thrust multiplier kt and drag multiplier kd, at 8/9/10 km, M1.1, 10 s dash.  -> out/burn_grid.json
Run: SSRC_REV=F2 python3 invention/p550/burn_grid.py"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mission550 import *
KT = [0.8, 0.9, 1.0, 1.1, 1.2, 1.3]; KD = [0.94, 1.0, 1.1]; HS = [8000, 9000, 10000]
R = {}
for h in HS:
    for kd in KD:
        for kt in KT:
            tb = p550_tables(T0, G, reheat=True, method=2); tb.kt = kt; tb.kd = kd
            r = mm.fly(6.5, tb, m_dry=18.8, h_dash=h, M_dash=1.1, t_dash=10.0, t_ground=40.0)
            s = seg(r)
            R[f"{h}_{kd}_{kt}"] = dict(ok=bool(r["ok"]), burn=float(r["burn_kg"]) if r["ok"] else None, burn_at_dash=float(r.get("burn_at_dash") or 0), t_accel=float(r.get("t_accel_s") or 0),
                t_climb=float(r.get("t_climb_s") or 0), descent=s.get("descent", {}).get("burn"), t_desc=s.get("descent", {}).get("t"), glide_ok=bool(r.get("desc_ok")), pw_ret=float(r.get("burn_power_return") or 0), why=r["why"],
                burn_climb=s.get("climb", {}).get("burn"), burn_accel=s.get("accel", {}).get("burn"), burn_dash=s.get("dash", {}).get("burn"))
            print(h, kd, kt, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in R[f"{h}_{kd}_{kt}"].items() if k in ("ok", "burn", "burn_at_dash", "t_accel", "descent")}, flush=True)
json.dump(dict(KT=KT, KD=KD, HS=HS, R=R), open(os.path.join(OUT, "burn_grid.json"), "w"), indent=1, default=float)
