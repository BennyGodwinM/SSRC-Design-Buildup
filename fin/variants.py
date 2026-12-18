"""Low-interference tip-fin variants sized for equal E.4 Cn_b (dash, M0.9, landing) with structure/flutter screen.
(a) up fin taper 0.20 (straight TE, LE sweep ~34 deg); (b) fin root limited to the aft 60 % of the local wing chord (kappa 0.6, taper 0.4);
(c) = (a) at t/c 3.5 %.  Down fin 0.14 m, taper 0.4 unchanged except in (b) (kappa 0.6).  PYTHONPATH=src python3 -m fin.variants -> fin/results/variants.json, params/tipfins_variants.json"""
import os, json, copy, numpy as np
from ssrc.reve import load_E
from . import tipfins as T, tipbase as B, hybrid as H, tipfin_struct as TS
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
def mkfins(P, h_up, kappa, lam_up, tc, h_dn=0.14, lam_dn=0.4):
    W = T.wing(P); out = []; old = (T.KAPPA, T.LAMBDA_F); T.KAPPA = kappa
    try:
        for role, h, lam in (("up", h_up, lam_up), ("down", h_dn, lam_dn)):
            T.LAMBDA_F = lam; g = T.fin_geom(W, B.ETA, h, role == "up")
            for side in (-1, 1):
                out.append(dict(role=role, side=side, y_station_m=side*g["y"], height_m=h, root_chord_m=g["c"], tip_chord_m=g["ct"], area_m2=g["S"], taper=lam, tc=tc, sweep_le_deg=float(np.degrees(g["sweep"])), x_le_root_m=W["x_le"]+W["cr"]-0.01-g["c"], vertical_sign=1 if role == "up" else -1, mass_kg=(0.075 if role == "up" else 0.06)+3.5*g["S"]))
    finally: T.KAPPA, T.LAMBDA_F = old
    return out
def cn_all(P, fins):
    out = {}
    for k, (M, h, fr) in T.STATES.items():
        D, R = H.derivs(P, fins, M, h, fr); out[k] = (float(D["Cn_b"]), float(D["Cl_b"]))
    return out
def solve(P, e4, kappa, lam_up, tc):
    lo, hi = 0.15, 0.60
    for _ in range(14):
        m = 0.5*(lo+hi); cn = cn_all(P, mkfins(P, m, kappa, lam_up, tc))
        if all(cn[k][0] >= e4[k]["Cn_b"] for k in cn): hi = m
        else: lo = m
    return hi
def struct(P, fins, tc):
    r = {}
    for role in ("up", "down"):
        f = next(x for x in fins if x["role"] == role); g = dict(cr=f["root_chord_m"], ct=f["tip_chord_m"], semi=f["height_m"], tc=tc, area=f["area_m2"], ar=f["height_m"]**2/f["area_m2"], taper=f["taper"], sweep_le=float(np.radians(f["sweep_le_deg"])), x_le=f["x_le_root_m"], mac=(2/3)*f["root_chord_m"]*(1+f["taper"]+f["taper"]**2)/(1+f["taper"]))
        a = TS.analyse_fin(P, g, role == "up"); r[role] = dict(ts_mm=a["ts_mm"], flutter=a["flutter_ratio"], f1_soft=a["f1_soft02"], MS=a["min_MS"], mass_kg=a["mass"]["total"], Fy_ult=a["Fy_ult"], M_root=a["M_root_ult"])
    return r
if __name__ == "__main__":
    P = load_E(); e4, _ = H.evaluate(P, 0.0, 0.27797, 0.14); res = {"E4": e4}; params = {}
    for name, kappa, lam, tc in (("a_taper0.20", 0.9, 0.20, 0.045), ("b_aft60", 0.6, 0.40, 0.045), ("c_a_tc3.5", 0.9, 0.20, 0.035)):
        h = solve(P, e4, kappa, lam, tc); fins = mkfins(P, h, kappa, lam, tc); cn = cn_all(P, fins); st = struct(P, fins, tc)
        A = sum(f["area_m2"] for f in fins); up = fins[0]
        res[name] = dict(h_up=h, area_total=A, root_chord_up=up["root_chord_m"], tip_chord_up=up["tip_chord_m"], sweep_up_deg=up["sweep_le_deg"], sweep_dn_deg=fins[2]["sweep_le_deg"], tc=tc, Cn_Cl=cn, struct=st, mass_fins_kg=2*(st["up"]["mass_kg"]+st["down"]["mass_kg"]), drag_proxy_fin_N=139*(A/0.14004)*(tc/0.045)**2)
        params[name] = fins; print(name, json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in res[name].items() if k in ("h_up", "area_total", "sweep_up_deg", "sweep_dn_deg", "mass_fins_kg", "drag_proxy_fin_N")}), {k: [round(x, 2) for x in v] for k, v in cn.items()}, {r: (round(s["ts_mm"], 2), round(s["flutter"], 2), round(s["f1_soft"])) for r, s in st.items()}, flush=True)
    json.dump(res, open(os.path.join(HERE, "results", "variants.json"), "w"), indent=1, default=float); json.dump(params, open(os.path.join(ROOT, "params", "tipfins_variants.json"), "w"), indent=1, default=float)
