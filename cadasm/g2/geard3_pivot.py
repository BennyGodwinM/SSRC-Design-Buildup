"""Pivot sweep for the gear_d3 pivot vs engine casing + 4.1 mm blanket. python3 -m cadasm.g2.geard3_pivot -> out/oml3d/gear_d3/pivot_sweep.json
Clearance = min over the leg tube (r 9 mm, s 0.01-0.19 m along the extended leg) and down-lock strut (r 4 mm, +0.02 m aft) of (radial distance from engine axis - radius - blanket outer radius)."""
import os, sys, json, subprocess, itertools, numpy as np
from . import oml3d as O
rows = []
for xp, yp, so in itertools.product((1.66, 1.70, 1.74, 1.78), (0.060, 0.082, 0.100), (0.0, 0.008, 0.012)):
    env = dict(os.environ, G3_XP=str(xp), G3_YP=str(yp), G3_SO=str(so), G3_TAG="_sweep")
    r = subprocess.run([sys.executable, "-m", "cadasm.g2.geard3_kin"], env=env, capture_output=True, text=True)
    try: k = json.load(open(os.path.join(O.OUT, "gear_d3", "gear_d3_kin_sweep.json")))
    except Exception: continue
    from .. import ctx as C
    P = np.array(k["P"]); W = np.array(k["W_ext"]); le = (W-P)/np.linalg.norm(W-P)
    c = _c if "_c" in globals() else None
    if c is None: _c = c = C.Ctx(refresh_master=False)
    rb = lambda x: c.r_env(x)+0.0041
    cl = 1e9
    for s in np.linspace(0.01, 0.19, 19):
        p = P+s*le; cl = min(cl, np.hypot(p[1], p[2])-0.009-rb(p[0]))
        q = P+np.array([0.02, 0, 0])+s*le*0.84; cl = min(cl, np.hypot(q[1], q[2])-0.004-rb(q[0]))
    pr = float(np.hypot(P[1], P[2])); drop = float(P[2]-W[2])
    rows.append(dict(xp=xp, yp=yp, so=so, P=P.round(4).tolist(), pivot_radial_mm=pr*1000, drop_mm=drop*1000, leg_mm=k["leg_len_ext"]*1000, hub_fold=k["hub_fold_deg"], swept_body_clear_mm=k["swept_min_clearance_to_body_mm"], stow_err=k["wheel_stow_error_mm"], casing_clear_mm=cl*1000))
json.dump(rows, open(os.path.join(O.OUT, "gear_d3", "pivot_sweep.json"), "w"), indent=0)
for r in rows: print("xp %.2f yp %.3f so %.3f | drop %5.0f leg %5.0f fold %4.1f swept %5.1f stowerr %.1f casing clear %5.1f" % (r["xp"], r["yp"], r["so"], r["drop_mm"], r["leg_mm"], r["hub_fold"], r["swept_body_clear_mm"], r["stow_err"], r["casing_clear_mm"]))
