"""Fin planform trade study: mid-chord sweep, aspect ratio, taper, area. Metrics: Cn_beta (min over M, low-speed criterion >= 0.07), lever arm,
mid-chord normal Mach, linear-theory fin wave drag (Mach-cut area rule, optimistic), fin friction drag area, fin mass."""
import copy, json, numpy as np
from .design import Design, load
from .stability import Stab
from .areaRule import wave_drag_DoQ
from .aero import Aero
from .flutter import fin_mass

def variant(P, ar, taper, mid_deg, area, tc=None):
    q = copy.deepcopy(P); v = q["vtail"]; L = q["fuselage"]["length"]
    v.update(area=area, aspect_ratio=ar, taper=taper)
    if tc: v["tc"] = tc
    d0 = Design(q).vtail; semi, cr, ct = d0["semi"], d0["cr"], d0["ct"]
    tle = np.tan(np.radians(mid_deg)) + (cr-ct)/(2*semi); v["sweep_le_deg"] = float(np.degrees(np.arctan(tle)))
    reach = max(cr, tle*semi+ct)
    v["x_le_root_frac"] = float((L-0.01-reach)/L)
    return q

def metrics(q):
    d = Design(q); v = d.vtail; S = Stab(d); A = Aero(d)
    cn = {M: S.derivs(M)["Cn_b"] for M in (0.3, 0.6, 0.9, 1.02, 1.1, 1.2, 1.3)}
    pf = d.planforms()[2]
    wd = {M: (wave_drag_DoQ(M, d.L, d.x, A.S_net_closed, [pf], nphi=7)-wave_drag_DoQ(M, d.L, d.x, A.S_net_closed, [], nphi=7)) for M in (1.1, 1.2)}
    q_ = {1.1: 59400.0, 1.2: 70700.0}
    return dict(area=v["area"], ar=v["ar"], taper=v["taper"], span=v["semi"], cr=v["cr"], ct=v["ct"], sweep_le=float(np.degrees(v["sweep_le"])), sweep_mid=float(np.degrees(v["sweep_mid"])),
                x_le=v["x_le"], lever=S.x_v-S.x_cg, Cn_b_min=min(cn.values()), Cn_b_03=cn[0.3], Cn_b_11=cn[1.1], Cn_b_12=cn[1.2],
                Mn11=1.1*np.cos(v["sweep_mid"]), Mn12=1.2*np.cos(v["sweep_mid"]),
                wave_lin_N_M11=wd[1.1]*q_[1.1], wave_lin_N_M12=wd[1.2]*q_[1.2], mass_kg=fin_mass(q)["total"])
def size_area(P, ar, taper, mid, cn_req=0.10, lo=0.08, hi=0.40):
    f = lambda a: Stab(Design(variant(P, ar, taper, mid, a))).derivs(0.3)["Cn_b"] - cn_req
    # Cn_b_min is the min over Mach; evaluate fully in metrics. Bisect on the low-speed value, then verify.
    for _ in range(30):
        m = 0.5*(lo+hi)
        if f(m) > 0: hi = m
        else: lo = m
    return hi

if __name__ == "__main__":
    P = load(); rows = []
    keys = ("area", "sweep_le", "sweep_mid", "span", "cr", "ct", "x_le", "lever", "Cn_b_03", "Cn_b_11", "Cn_b_12", "Cn_b_min", "Mn11", "Mn12", "wave_lin_N_M11", "wave_lin_N_M12", "mass_kg")
    print("ar taper mid |", *keys)
    for ar, tp, mid in [(2.18, .3, 13.9), (2.0, .3, 26), (1.8, .3, 26), (1.6, .3, 30), (1.6, .25, 35), (1.4, .25, 35), (1.4, .3, 40), (1.2, .25, 40)]:
        area = size_area(P, ar, tp, mid) if mid > 14 else 0.124
        m = metrics(variant(P, ar, tp, mid, area)); m.update(ar=ar, taper=tp, mid=mid); rows.append(m)
        print(ar, tp, mid, "|", *(round(float(m[k]), 3) for k in keys))
    json.dump(rows, open("../analysis/fin_trade.json", "w"), indent=1, default=float)
