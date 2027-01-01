"""Length change of a straight line from a fixed point to the elbow E over the stroke, and the relative-chord change between two points on the elbow hinge (Bowden cable ends).
usage: SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.unlock_take"""
import json, numpy as np
from .. import brace as B
dz = B.design(np.array(json.load(open("cadasm/g2/rc8/brace_design.json"))["x"]))
pts = {"servo horn (CAD assumed)": np.array([1700.0, 90.8, -39.7]), "pivot P (coaxial point)": B.P, "anchor A": dz["A"]}
FS = np.linspace(0, 1, 11); out = {}
Es = [B.brace_pts(dz, f, -1 if f == 0 else 1)[2] for f in FS]
for k, p in pts.items():
    d = [float(np.linalg.norm(E-p)) for E in Es]; out[k] = dict(min=round(min(d), 1), max=round(max(d), 1), change=round(max(d)-min(d), 1)); print(k, out[k])
# Bowden ends on the elbow hinge: sleeve end on link 1, tab on link 2, both at radius r from the elbow axis
for r in (6.0, 10.0):
    print("Bowden ends at r", r, "mm: max cable-length change", 2*r, "mm (chord between two points on a circle)")
# unlock geometry: interior angle 177.8 -> crossing straight -> +2.2 deg: elbow rotation needed
L1, L2, h = dz["L1"], dz["L2"], 2.0
dth = 2*np.degrees(np.arctan(h/L1*(1+L1/L2)))   # approximate total elbow angle change from -h to +h
print("elbow angle change for -2 mm to +2 mm offset (deg, approx):", round(dth, 1), " dh/dtheta (mm/rad):", round(L1*L2/(L1+L2), 1))
k_series = {"support 1 kN/mm": 1000, "support 3 kN/mm": 3000, "links only 6.4 kN/mm": 6400}
c = (1/L1+1/L2)/2
for n, k in k_series.items():
    hs = np.linspace(0, 2, 401); dl = c*(4-hs**2)          # mm of elastic shortening of the path at offset h
    Fe = np.abs(k*dl*(2*c*hs)); Fmax = Fe.max(); Mh = Fmax*(L1*L2/(L1+L2))/1000
    print(n, "peak transverse force at E", round(Fmax, 1), "N, elbow-hinge moment", round(Mh, 3), "N m")
