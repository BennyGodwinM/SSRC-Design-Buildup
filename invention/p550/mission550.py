"""Vehicle-level mission for the single P550 + reheat: takeoff roll, climb, transonic acceleration with reheat, dash, idle return.  Uses prop550 tables.
Run: SSRC_REV=F2 python3 invention/p550/mission550.py -> invention/p550/out/mission550.json"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prop550 import *
T0 = build_tables(); G = grids(T0); set_idle(); mm.prop = prop550
def run(h=9000, M=1.1, m_dry=18.8, fuel=6.0, t_dash=10.0, **kw):
    tb = p550_tables(T0, G, **{k: kw.pop(k) for k in list(kw) if k in ("reheat", "method", "size_pen", "ab_gain_real", "M_on")})
    r = mm.fly(fuel, tb, m_dry=m_dry, h_dash=h, M_dash=M, t_dash=t_dash, t_ground=kw.pop("t_ground", 40.0), idle_scale=kw.pop("idle_scale", 1.0), **kw)
    return r
def seg(r):
    L = r["log"]; ph = {}
    for a, b in zip(L[:-1], L[1:]):
        p = a[0]; ph.setdefault(p, [0.0, 0.0]); ph[p][0] += b[1]-a[1] if b[1] > a[1] else 0; ph[p][1] += max(b[6]-a[6], 0)
    return {k: dict(t=v[0], burn=v[1]) for k, v in ph.items()}
if __name__ == "__main__":
    R = {}
    for lab, kw in (("M2 reheat", dict(method=2)), ("M1 reheat", dict(method=1)), ("M2 dry only", dict(method=2, reheat=False))):
        for h in (8000, 9000):
            r = run(h=h, **kw); s = seg(r)
            keys = ("ok", "why", "roll_m", "V_lo", "t_climb_s", "x_climb_km", "t_accel_s", "burn_at_dash", "TD_dash", "dash_burn", "burn_kg", "glide_range_km", "R_req_km", "desc_ok", "burn_power_return", "t_total_s", "M_max")
            R[f"{lab} {h}"] = dict({k: r.get(k) for k in keys}, seg=s)
            print(lab, h, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in R[f"{lab} {h}"].items() if k != "seg"}); print("   ", {k: (round(v["t"], 1), round(v["burn"], 3)) for k, v in s.items()})
    json.dump(R, open(os.path.join(OUT, "mission550.json"), "w"), indent=1, default=float)
