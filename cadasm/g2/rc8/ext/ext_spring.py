"""Spring-assist energy window. Extension at V_e needs servo + E_s >= 1.25 W_ext(V_e). Retraction at V_r: aero work + servo >= E_s + gravity + friction work.
usage: python3 ext_spring.py -> ext_spring.json"""
import json, numpy as np
import ext_cases as C, ext_load as E
tz = np.trapezoid
def wret(V, alpha, faired, lab="best"):
    kw = dict(best={}, lo=dict(comp=C.lo_hi("lo"), kv=0.92, fr=0.1), hi=dict(comp=C.lo_hi("hi"), kv=1.05, fr=0.3, n=0.8))[lab]
    M, G, dem = C.curve(V, alpha=alpha, faired=faired, **kw)
    fr = kw.get("fr", 0.2)
    aero = float(tz(np.maximum(M, 0), C.A)); grav_oppose = float(tz(np.maximum(-G, 0), C.A)); fricw = fr*float(C.E.Th)
    return aero, grav_oppose, fricw
out = {}
SERVO = 1.18
for f in (False, True):
    for lab in ("lo", "best", "hi"):
        for Ve in (126, 140):
            al = C.ALPHA[Ve]; kw = dict(best={}, lo=dict(comp=C.lo_hi("lo"), kv=0.92, fr=0.1), hi=dict(comp=C.lo_hi("hi"), kv=1.05, fr=0.3, n=0.8))[lab]
            W = C.work(C.curve(Ve, alpha=al, faired=f, **kw)[2]); need = max(0.0, 1.25*W-SERVO)
            row = dict(faired=f, band=lab, V_ext=Ve, W_ext_J=round(W, 2), E_s_needed_J=round(need, 2))
            for Vr in (130, 150, 180):
                a, g, fw = wret(Vr, 6.0 if Vr <= 150 else 3.0, f, lab)
                row[f"E_s_max_ret{Vr}"] = round(a+SERVO-g-fw, 2)
            out[f"{'faired' if f else 'unfaired'}_{lab}_{Ve}"] = row
json.dump(out, open("ext_spring.json", "w"), indent=1)
for k, v in out.items(): print(k, v)
