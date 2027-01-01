"""Extension air load with the TRUE leg geometry (tube 16 mm to s 0.275 m, rod 10 mm to 0.300, fork 20 mm to 0.322) and the tail-wedge fairing MG-112R (s 0.038-0.248 m, tip distance T(s) = 9.5 + 0.095 (s-38) mm).
Re-uses ext_load.py (wheel, brace, torque link, gravity). Cd of the fairing is ASSUMED (no fetched source): Cd on tube thickness 16 mm vs fineness f = (8+T)/16.
usage: python3 leg_model.py -> leg_model.json"""
import json, copy, numpy as np, ext_load as E, ext_cases as C
A = C.A; TH = E.Th
FT = [1.0, 1.5, 2.0, 2.5, 3.0]; FC = [1.0, 0.50, 0.32, 0.22, 0.16]       # ASSUMED Cd(fineness) of a round nose + tail section, best case (recalled Hoerner-type strut data, NOT fetched)
import os
def T_of(s_mm, T0=9.5, sl=0.09, s0=38.0, s1=float(os.environ.get('FAIR_S1', '248'))):
    T = T0+sl*(s_mm-s0)
    if s_mm < s0+10: T = min(T, 8+(T-8)*(s_mm-s0)/10)
    RAMP = float(os.environ.get('FAIR_RAMP', '12'))
    if s_mm > s1-RAMP: T = min(T, 8+(T-8)*(s1-s_mm)/RAMP)
    return max(8.0, T)
def cd_fair(s, mult=1.0, T0=9.5, sl=0.09):
    f = (8+T_of(s*1000, T0, sl))/16.0; return float(np.interp(f, FT, FC))*mult
def segs(faired, mult=1.0, T0=9.5, sl=0.09, s_a=0.038, s_b=None):
    s_b = float(os.environ.get('FAIR_S1', '248'))/1000 if s_b is None else s_b
    if not faired: return [(0.015, 0.275, 0.016, lambda s: 1.0), (0.275, 0.300, 0.010, lambda s: 1.0), (0.300, 0.322, 0.020, lambda s: 1.0)]
    return [(0.015, s_a, 0.016, lambda s: 1.0), (s_a, s_b, 0.016, lambda s: cd_fair(s, mult, T0, sl)), (s_b, 0.275, 0.016, lambda s: 1.0), (0.275, 0.300, 0.010, lambda s: 1.0), (0.300, 0.322, 0.020, lambda s: 1.0)]
def moment(V, alpha, a, faired, comp=None, kv=1.0, mult=1.0, cdscale=1.0, beta=0.0, **fk):
    comp = copy.deepcopy(E.BASE if comp is None else comp)
    for k in ("tube", "rod", "fork"): comp[k]["cdn"] = 0.0
    M, Fx = E.moment(V, alpha, a, comp=comp, kv=kv, faired=False, beta_deg=beta)
    q = 0.5*E.RHO*(V*E.KT*kv)**2; al = np.radians(alpha); be = np.radians(beta); u = np.array([np.cos(al)*np.cos(be), np.sin(be), np.sin(al)*np.cos(be)]); u /= np.linalg.norm(u)
    tt = E.rotk(E.t0, a); up = u-(u@tt)*tt; sg = np.linalg.norm(up)
    for s0, s1, dia, cdf in segs(faired, mult, **fk):
        ss = np.linspace(s0, s1, 25); sm = 0.5*(ss[1:]+ss[:-1]); ds = np.diff(ss)
        for s_, d_ in zip(sm, ds):
            F = q*cdf(s_)*cdscale*dia*sg*up*d_; M += np.cross(tt*s_, F)@E.kk; Fx += F[0]
    return M, Fx
def curve(V, alpha, faired, band="best", **k):
    kv, fr, n, cs, mult, comp = dict(best=(1.0, 0.2, 1.0, 1.0, 1.0, None), hi=(1.05, 0.3, 0.8, 1.2, 1.6, C.lo_hi("hi")), lo=(0.92, 0.1, 1.0, 0.8, 0.8, C.lo_hi("lo")))[band]
    M = np.array([moment(V, alpha, a, faired, comp=comp, kv=kv, mult=mult, cdscale=cs, **k)[0] for a in A]); G = np.array([E.gravity(a, n=n) for a in A]); return M, G, np.maximum(0, M+G)+fr
if __name__ == "__main__":
    out = {}
    TS = 1.029*0.9*0.8*91.0/113.16
    for f in (False, True):
        for V, al in ((118, 12.0), (126, 11.0), (140, 9.0)):
            for band in ("lo", "best", "hi"):
                M, G, dem = curve(V, al, f, band); W = C.work(dem); Tmax = float(dem.max())
                out[f"{'faired' if f else 'bare'}_{V}_{band}"] = dict(W_J=round(W, 2), need_1p25_J=round(1.25*W, 2), peak_Nm=round(Tmax, 2), E_spring_min_J=round(float(np.trapezoid(np.maximum(0, 1.25*dem-TS), A)), 2))
    json.dump(out, open("leg_model.json", "w"), indent=1)
    for k, v in out.items(): print(k, v)
