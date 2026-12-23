"""Main-gear station options for rotation speed + landing/chute check. PYTHONPATH=src python3 gear_f/src/station_f.py (after rotation_f.py)."""
import json, os, sys, itertools
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src")); sys.path.insert(0, os.path.dirname(__file__))
from geom_f import evaluate
from rotation_f import vn, OUT
from ssrc.atmos import G0
XN = float(os.environ.get("XN", 0.30)); KT = 0.514444; FT = 3.28084; RHO = 1.225
cmd = json.load(open(os.path.join(OUT, "rotation_f.json")))["cmd_scale"]
rows = []
for xm, H in itertools.product(np.arange(float(os.environ.get('XM0', 1.93)), float(os.environ.get('XM1', 2.011)), 0.01), (0.28, 0.30, 0.32, 0.34)):
    g = evaluate(float(xm), XN, float(H)); r = vn(float(xm), float(H), 1.0, cmd, xn=XN)
    rows.append(dict(xm=round(float(xm), 3), H=H, V_nose_kt=r["V_nose_lift"]/KT if r["V_nose_lift"] else None, V_lof_kt=r["V_lof"]/KT if r["V_lof"] else None, x_lof_ft=r["x_lof"]*FT if r["x_lof"] else None,
                     tipback_light=g["tipback"], nose_min=g["nose_min"], nose_max=g["nose_max"], scrape=min(g["ts_body"], g["ts_fin"]), turn=g["turn"]))
feas = [r for r in rows if r["tipback_light"] >= 15.0 and r["nose_max"] <= 0.20 and r["scrape"] >= 14.0 and r["turn"] <= 63.0 and r["nose_min"] >= 0.03]
# landing with chute (1-D, 22.9 kg, 15 % fuel)
def roll(Vkt, m=22.9, S=0.25, CL0=0.05, CD0=0.026, mu=0.35, t_delay=0.5, chute=0.0, t_ch=1.0, dt=0.005, idle=30.0):
    V = Vkt*KT; x = t = E = 0.0; W = m*G0
    while V > 0.5:
        q = 0.5*RHO*V*V; N = max(W-q*S*CL0, 0); Fb = mu*N if t >= t_delay else 0.015*N
        Dch = q*chute*min(1.0, max(0.0, (t-t_ch))) if chute else 0.0
        dec = (q*S*CD0+idle+Fb+Dch)/m; E += Fb*V*dt; V -= dec*dt; x += V*dt; t += dt
    return dict(roll_ft=x*FT, E_kJ=E/1e3)
land = []
for V, mu, td, ch in itertools.product((125.0, 137.0), (0.35, 0.25), (0.5, 1.5), (0.0, 0.4, 0.8)):
    land.append(dict(V_td_kt=V, mu=mu, t_delay=td, chute_CdA=ch, **roll(V, mu=mu, t_delay=td, chute=ch)))
json.dump(dict(rot_rows=rows, feasible=feas, landing=land), open(os.path.join(OUT, "station_f%s.json" % os.environ.get("SSRC_REV", "E")), "w"), indent=1, default=float)
for r in feas[:40]: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
print("--- landing")
for r in land: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
