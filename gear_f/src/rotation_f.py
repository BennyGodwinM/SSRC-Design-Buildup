"""Rotation-speed scan: main-gear station, height and rotation-thrust fraction. Canard authority calibrated to the 6-DOF result
(PR #80: nose cannot rotate until ~165 kt with mains at 2.08 m, full thrust). PYTHONPATH=src python3 gear_f/src/rotation_f.py"""
import json, os, sys, itertools
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src")); sys.path.insert(0, os.path.dirname(__file__))
from ssrc.gear import runway, common as C
from geom_f import evaluate, ok
KT = 0.514444; OUT = os.path.join(os.path.dirname(__file__), "..", "out")
def vn(xm, H, thr, cmd, xn=0.30, m_gear=1.5):
    r = runway.takeoff(m_gear, Vr=60.0, xm=xm, xn=xn, H=H, thrust_scale=thr, Cmd_scale=cmd, dmax_deg=30.0, dt=0.004)
    return r
if __name__ == "__main__":
    base = lambda c: vn(2.08, 0.28, 1.0, c)
    lo, hi = 0.05, 1.0
    for _ in range(14):
        mid = 0.5*(lo+hi); v = base(mid)["V_nose_lift"]; v = v/KT if v else 999
        if v > 165: lo = mid
        else: hi = mid
    cmd = 0.5*(lo+hi); b = base(cmd); print("calibrated Cmd_scale", cmd, "baseline V_nose kt", b["V_nose_lift"]/KT, "V_lof", (b["V_lof"] or 0)/KT)
    rows = []
    for xm, H, thr in itertools.product((1.99, 2.03, 2.08, 2.12), (0.24, 0.28, 0.32), (1.0, 0.6, 0.4, 0.25)):
        r = vn(xm, H, thr, cmd); g = evaluate(xm, 0.30, H); o = ok(g)
        rows.append(dict(xm=xm, H=H, thr=thr, V_nose_kt=None if r["V_nose_lift"] is None else r["V_nose_lift"]/KT, V_lof_kt=None if r["V_lof"] is None else r["V_lof"]/KT, x_lof_ft=None if r["x_lof"] is None else r["x_lof"]*3.28084,
                         tipback=g["tipback"], nose_min=g["nose_min"], nose_max=g["nose_max"], scrape=min(g["ts_body"], g["ts_fin"]), geom_ok=all(o.values())))
    json.dump(dict(cmd_scale=cmd, rows=rows), open(os.path.join(OUT, "rotation_f.json"), "w"), indent=1, default=float)
    for r in rows: print(r["xm"], r["H"], r["thr"], None if r["V_nose_kt"] is None else round(r["V_nose_kt"]), None if r["V_lof_kt"] is None else round(r["V_lof_kt"]), None if r["x_lof_ft"] is None else round(r["x_lof_ft"]), round(r["tipback"]), round(r["nose_min"], 3), round(r["nose_max"], 3), round(r["scrape"], 1), r["geom_ok"])
