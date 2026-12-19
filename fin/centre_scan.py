"""Cheaper lever: keep ONE centre fin but lower aspect ratio at equal Cn_beta (fin side-force term at M1.1 / M0.25 / M0.9). Cl_beta ~ area x centroid height.
PYTHONPATH=src python3 -m fin.centre_scan -> fin/results/centre_scan.json"""
import os, json, copy, numpy as np
from ssrc.reve import load_E, RevE
from ssrc.design import Design
from ssrc.fin_family import K_CFD
from . import sizing, tipfins as T
HERE = os.path.dirname(os.path.abspath(__file__))
P0 = load_E(); STATES = T.STATES
def derivs(P):
    out = {}
    for k, (M, h, fr) in STATES.items():
        R = RevE(P, 0.0); R.set_fuel(0.0, fr); D = R.st.derivs(M, h); out[k] = dict(Cn_b_v=float(D["Cn_b_v"]), Cn_b=float(D["Cn_b"]), Cl_b=float(D["Cl_b"]), z_v=float(R.st.z_v))
    return out
base = derivs(P0); rows = []
for ar in (2.4, 2.0, 1.6, 1.3, 1.0):
    lo, hi = 0.05, 0.6
    for _ in range(40):
        a = 0.5*(lo+hi); q = sizing.with_fin(P0, area=a, ar=ar); d = derivs(q)
        if all(d[k]["Cn_b_v"] >= base[k]["Cn_b_v"] for k in STATES): hi = a
        else: lo = a
    q = sizing.with_fin(P0, area=hi, ar=ar); d = derivs(q); v = Design(q).vtail
    rows.append(dict(ar=ar, area_m2=hi, area_ratio=hi/0.11, span_m=float(v["span"]), chord_root_m=float(v["cr"]), Cl_b_dash=d["dash"]["Cl_b"], Cn_b_dash=d["dash"]["Cn_b"], Cn_b_land=d["landing"]["Cn_b"], z_v=d["dash"]["z_v"], drag_extra_N=110.0*(hi/0.11-1)))
json.dump(dict(rows=rows), open(os.path.join(HERE, "results", "centre_scan.json"), "w"), indent=1)
for r in rows: print({k: round(v, 3) for k, v in r.items()})
