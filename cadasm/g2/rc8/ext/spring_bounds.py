"""Torque bounds for the assist spring from leg_model: lower L(psi) = max(0, 1.25 dem(V_e) - T_srv) (extension), upper U(psi) from retraction at V_r (aero help + servo - friction - gravity opposing), N m at the leg, psi from the down stop. usage: python3 spring_bounds.py -> spring_bounds.json"""
import json, numpy as np, leg_model as L, ext_cases as C, ext_load as E
A = C.A; TS = 1.029*0.9*0.8*91.0/113.16
def bounds(Ve=126, alpha_e=11.0, Vr=150, band_e="best", faired=True, band_r="best", margin_e=1.25, margin_r=1.0):
    M, G, dem = L.curve(Ve, alpha_e, faired, band_e); low = np.maximum(0, margin_e*dem-TS)
    Mr, Gr, _ = L.curve(Vr, 6.0 if Vr <= 150 else 3.0, faired, band_r); fr = dict(best=0.2, hi=0.3, lo=0.1)[band_r]
    up = (Mr+TS)/margin_r-fr-np.maximum(-Gr, 0)
    return low, up
if __name__ == "__main__":
    out = {"psi_deg": np.degrees(A).round(2).tolist()}
    for nm, kw in (("f126_best", {}), ("f140_best", dict(Ve=140, alpha_e=9.0)), ("f126_hi", dict(band_e="hi"))):
        lo, up = bounds(**kw); out[nm] = dict(low=lo.round(3).tolist(), up=up.round(3).tolist(), E_low_J=round(float(np.trapezoid(lo, A)), 2))
        print(nm, "E_low %.2f J" % out[nm]["E_low_J"], "low@0,20,40,60,80,95,113:", [round(float(np.interp(np.radians(p), A, lo)), 2) for p in (0, 20, 40, 60, 80, 95, 113)], "up:", [round(float(np.interp(np.radians(p), A, up)), 2) for p in (0, 20, 40, 60, 80, 95, 113)])
    json.dump(out, open("spring_bounds.json", "w"))
