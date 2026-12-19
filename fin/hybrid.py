"""Tip-fin / centre-fin hybrid sizing against E.4 stability, roll hold and CFD-implied drag.
Stability: ssrc.reve.RevE with the E.4 tip-fin overlay (ssrc/stability.py); centre-fin share = (Rev E derivs without the overlay) x area ratio (linear in area, AR unchanged).
Drag proxy (PROVISIONAL, CFD thread data not yet seen): centre fin 110 N / 0.11 m2 (revE fin CFD), tip-fin system 226 N for 0.140 m2 (E.4 CFD +116 N vs centre), both x (t/c / 0.045)^2 (Euler = wave drag) and x q/q(3 km).
Roll hold = Cl_da * de_lim / |Cl_b| with Cl_da -0.048 /rad-deflection ... (analysis/revE_roll.json sizing_exposed: 38 % panel, 2.745 deg at 59 kPa).
Run: PYTHONPATH=src python3 -m fin.hybrid -> fin/results/hybrid.json"""
import os, json, copy, itertools, numpy as np
from ssrc.reve import load_E, RevE
from . import tipfins as T, tipbase as B
HERE = os.path.dirname(os.path.abspath(__file__))
CL_DA, DE_LIM = 0.04799170258852147, 2.7452799910742876
D_CENTRE_N, A_CENTRE0, D_TIP_N, A_TIP0 = 110.0, 0.11, 226.0, 0.14004
def fins_for(P, h_up, h_dn, tc=0.045):
    W = T.wing(P); out = []
    for role, h in (("up", h_up), ("down", h_dn)):
        if h <= 1e-6: continue
        g = T.fin_geom(W, B.ETA, h, role == "up")
        for side in (-1, 1):
            out.append(dict(role=role, side=side, y_station_m=side*g["y"], height_m=h, root_chord_m=g["c"], tip_chord_m=g["ct"], area_m2=g["S"], taper=T.LAMBDA_F, tc=tc, sweep_le_deg=float(np.degrees(g["sweep"])), x_le_root_m=g["x_v"]*0+ (W["x_le"]+W["cr"]-0.01-g["c"]), vertical_sign=1 if role == "up" else -1, mass_kg=(0.075 if role == "up" else 0.06)+3.5*g["S"]))
    return out
def derivs(P, fins, M, h, fr):
    P2 = copy.deepcopy(P)
    if fins is None: P2.pop("tipfins", None)
    else: P2["tipfins"] = dict(P["tipfins"], fins=fins)
    R = RevE(P2, 0.0); R.set_fuel(0.0, fr); D = R.st.derivs(M, h); return D, R
def evaluate(P, Sc, h_up, h_dn, tc_tip=0.045, tc_c=0.045):
    fins = fins_for(P, h_up, h_dn, tc_tip) if (h_up > 0 or h_dn > 0) else None
    out = {}; A_tip = sum(f["area_m2"] for f in fins) if fins else 0.0
    for k, (M, h, fr) in T.STATES.items():
        if fins:
            D, R = derivs(P, fins, M, h, fr)
            Dc, _ = derivs(P, None, M, h, fr); Cn, Cl = float(D["Cn_b"]), float(D["Cl_b"])
            # centre contribution: replace tip-only result by tip result + scaled centre fin term
            Cn_c = float(Dc["Cn_b_v"])*Sc/0.11; Cl_c = (float(Dc["Cl_b"])-float(derivs(P, None, M, h, fr)[0]["Cl_b"])*0)*0
            R2 = R; zv = float(R.st.z_v); b = float(R.d.wing["span"]); lv = float(R.st.x_v-R.ms["x_cg"]); cyv = -float(Dc["Cn_b_v"])*b/lv
            Cl_c = cyv*zv/b*Sc/0.11; out[k] = dict(Cn_b=Cn+Cn_c, Cl_b=Cl+Cl_c)
        else:
            D, R = derivs(P, None, M, h, fr); out[k] = dict(Cn_b=float(D["Cn_b"])-float(D["Cn_b_v"])+float(D["Cn_b_v"])*Sc/0.11, Cl_b=None)
    return out, A_tip
if __name__ == "__main__":
    P = load_E(); res = {}
    e4, _ = evaluate(P, 0.0, 0.27797, 0.14); res["E4"] = e4; print("E4", json.dumps(e4))
    qr = 0.84   # q(4 km)/q(3 km) at M1.1
    rows = []
    for Sc, hu, hd, tc in itertools.product((0.0, 0.02, 0.04, 0.06, 0.08), (0.0, 0.10, 0.15, 0.20, 0.25, 0.278, 0.32), (0.0, 0.14), (0.045, 0.04, 0.035)):
        if hu == 0 and hd > 0: continue
        if Sc == 0 and hu == 0: continue
        try: ev, At = evaluate(P, Sc, hu, hd, tc, tc)
        except Exception as e: continue
        if hu == 0: continue
        d3 = D_CENTRE_N*(Sc/A_CENTRE0)*(tc/0.045)**2 + D_TIP_N*(At/A_TIP0)*(tc/0.045)**2
        ok_cn = all(ev[k]["Cn_b"] >= e4[k]["Cn_b"]-1e-3 for k in ev); hold = CL_DA*DE_LIM/abs(ev["dash"]["Cl_b"])
        rows.append(dict(Sc=Sc, h_up=hu, h_dn=hd, tc=tc, A_tip=At, drag3_N=d3, drag4_N=d3*qr, Cn={k: ev[k]["Cn_b"] for k in ev}, Cl={k: ev[k]["Cl_b"] for k in ev}, ok_Cn=ok_cn, hold_deg=hold, landing_Cl_ok=abs(ev["landing"]["Cl_b"]) <= abs(e4["landing"]["Cl_b"])+1e-3))
    res["scan"] = rows; json.dump(res, open(os.path.join(HERE, "results", "hybrid.json"), "w"), indent=1, default=float)
    good = sorted([r for r in rows if r["ok_Cn"] and r["landing_Cl_ok"]], key=lambda r: r["drag3_N"])
    for r in good[:15]: print("Sc %.2f hu %.3f hd %.2f tc %.3f  A_tip %.3f drag3 %.0f N | Cn %.2f/%.2f/%.2f Cl %.2f/%.2f/%.2f hold %.2f deg" % (r["Sc"], r["h_up"], r["h_dn"], r["tc"], r["A_tip"], r["drag3_N"], *r["Cn"].values(), *r["Cl"].values(), r["hold_deg"]))
    print(len(rows), len(good))
