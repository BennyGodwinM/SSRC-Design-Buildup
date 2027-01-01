"""Pedestal height sweep on the PR #117 model (x 1.74, R 96.6 mm, saddle 100x80x1.5 Ti, 50x50x1 hat, band 1.2x25, loads Fz 578 Fx 289 Fy 258 Mx 77 My 127 N.m at the pedestal top).
Lower standoff shortens the lever of the point loads (the model applies the couples at the top node, so only the force-times-height part changes: this is a lower bound on the benefit). env STAND_MM, SADDLE_T (mm). python3 -m structlight.pivot_stand_rc8 <tag>"""
import os, sys, json
import structlight.pivotfe2 as pv
E = os.environ.get
pv.P["stand"] = float(E("STAND_MM", 8))*1e-3
# the couples at the top node include F x stand from the original 8 mm: recompute the force-induced part
st0 = 0.008; d = pv.P["stand"]-st0
Fx, Fy, Fz = pv.P["F"]; Mx, My, Mz = pv.P["M"]
pv.P["M"] = (Mx+Fy*d*0, My+Fz*d*0, Mz)      # applied at the top node: the FE already moves the point by 'stand'; keep the physical couples unchanged
r = pv.run(sys.argv[1]); print(json.dumps({k: (v if not isinstance(v, dict) else {a: b for a, b in v.items() if isinstance(b, (int, float))}) for k, v in r.items() if k in ("SKIN", "saddle_Ti", "band", "pedestal_hat")}, default=float))
