"""Minimum (profile-shaped) assist torque: T_req(psi) = max(0, 1.25*demand(V_e) - T_servo); energy, and retraction check at V_r and on the ground.
usage: python3 ext_minspring.py -> ext_minspring.json"""
import json, numpy as np, ext_assist as X, ext_cases as C, ext_load as E
A = X.A; out = {}
for f in (True, False):
    for Ve in (126, 140):
        for band in ("best", "hi"):
            kw = dict(best={}, hi=dict(comp=C.lo_hi("hi"), kv=1.05, fr=0.3, n=0.8))[band]
            M, G, dem = C.curve(Ve, faired=f, **kw)
            T = np.maximum(0, 1.25*dem-X.T_SRV)
            row = dict(E_J=round(float(np.trapezoid(T, A)), 2), T_peak=round(float(T.max()), 2), psi_end_deg=round(float(np.degrees(A[np.where(T > 0)[0].max()])), 0))
            for Vr in (0, 130, 150, 180):
                Mr, Gr, _ = (C.curve(Vr, alpha=6.0 if Vr <= 150 else 3.0, faired=f, **kw) if Vr else (np.zeros_like(A), np.array([E.gravity(a, n=kw.get('n', 1.0)) for a in A]), None))
                need = T+np.maximum(-Gr, 0)+kw.get("fr", 0.2)
                m = (Mr+X.T_SRV)/need; row[f"ret_margin_{Vr}"] = [round(float(m.min()), 2), int(round(float(np.degrees(A[m.argmin()]))))]
            out[f"{'faired' if f else 'bare'}_{Ve}_{band}"] = row
json.dump(out, open("ext_minspring.json", "w"), indent=1)
for k, v in out.items(): print(k, v)
