"""Moment about the skew (retract) axis for the PR 149 gear load cases. Sign: + = torque tending to rotate the leg toward stow (f increasing). mm, N."""
import json, numpy as np
from .. import shell as S
P, kk, Th, We = S.P, S.kk, S.Th, S.We
TC = We+np.array([0, 0, -25.0]); r = (TC-P)/1000
def rot(v, f):
    th = f*Th; return v*np.cos(th)+np.cross(kk, v)*np.sin(th)+kk*(kk@v)*(1-np.cos(th))
cases = {"V (0,0,578)": [0, 0, 578], "V+side out (0,257,578)": [0, 257, 578], "V+side in (0,-257,578)": [0, -257, 578], "V+drag (289,0,578)": [289, 0, 578], "spin-up drag fwd (-289,0,578)": [-289, 0, 578],
         "V+side+drag (289,257,578)": [289, 257, 578], "rear drag only (0? )": [289, 0, 0], "side out only": [0, 257, 0], "side in only": [0, -257, 0]}
out = {}
for k, F in cases.items():
    M = float(kk@np.cross(r, np.array(F, float))); out[k] = round(M, 1)
    # same but with leg rotated slightly past extended (contact point position unchanged at f=0)
print(out)
# rotation sense: direction the contact point moves at f=0 for +f
v = np.cross(kk, r); print("contact point velocity dir for +f (per rad*m):", np.round(v, 3), "vertical comp", round(v[2], 3))
json.dump(out, open("cadasm/g2/rc8/lock/loads.json", "w"), indent=1)
