"""Unswept-family fin trade after the CFD scan (analysis/fin_scan.json): fin wave drag ~ k*area*(t/c)^2 (calibrated on CFD), Cn_beta floor, flutter screen, mass."""
import copy, json, numpy as np
from .design import Design, load
from .stability import Stab
from .flutter import screen, fin_mass
K_CFD = 127.5/(0.124*0.055**2)       # N per (m2 * tc^2) at M1.1, 3 km, CFD fin-on-cylinder at 12.5 mm cells (6 % high vs 6 mm cells)

def make(P, area, tc, ts_mm, spar_mm=0.6, ar=2.182, taper=0.3):
    q = copy.deepcopy(P); v = q["vtail"]; L = q["fuselage"]["length"]
    v.update(area=area, tc=tc, aspect_ratio=ar, taper=taper); v.pop("sweep_le_deg", None)
    q["fin_structure"].update(ts_mm=ts_mm, spar_cap_mm=spar_mm)
    cr = Design(q).vtail["cr"]; v["x_le_root_frac"] = float((L-cr-0.01)/L)
    return q

def min_ts(P, area, tc, ratio_req, ar=2.182, taper=0.3):
    lo, hi = 0.3, 4.0
    for _ in range(30):
        m = 0.5*(lo+hi); q = make(P, area, tc, m, ar=ar, taper=taper); s = screen(q)
        r = min(c["ratio"] for c in s["cases"].values())
        if r >= ratio_req: hi = m
        else: lo = m
    return hi

def row(P, area, tc, ratio_req=1.30, ar=2.182, taper=0.3):
    ts = min_ts(P, area, tc, ratio_req, ar, taper); q = make(P, area, tc, ts, ar=ar, taper=taper); d = Design(q); S = Stab(d)
    cn = {M: S.derivs(M)["Cn_b"] for M in (0.3, 0.6, 0.9, 1.02, 1.1, 1.2, 1.3)}
    return dict(area=area, tc=tc, ts_mm=ts, mass_kg=fin_mass(q)["total"], Cn_b_min=min(cn.values()), Cn_b_03=cn[0.3], Cn_b_11=cn[1.1],
                fin_wave_N_M11=K_CFD*area*tc**2, ratio=min(c["ratio"] for c in screen(q)["cases"].values()))

if __name__ == "__main__":
    P = load(); rows = []
    print("area tc | ts_mm mass Cn_b_min Cn_b_0.3 Cn_b_1.1 | wave_N ratio")
    for area in (0.07, 0.08, 0.09, 0.10, 0.11, 0.124):
        for tc in (0.040, 0.045, 0.050, 0.055):
            r = row(P, area, tc); rows.append(r)
            print(area, tc, "|", *(round(r[k], 3) for k in ("ts_mm", "mass_kg", "Cn_b_min", "Cn_b_03", "Cn_b_11", "fin_wave_N_M11", "ratio")))
    json.dump(rows, open("../analysis/fin_family.json", "w"), indent=1)
