"""Supersonic area-rule (von Karman / Ward, M=1 normal cuts) wave drag of the Rev G.2 geometry and variants.
D/q = -(1/2 pi) SS S''(x) S''(xi) ln|x - xi| dx dxi, S = net normal cross-section: fuselage outer area - inlet streamtube A0 (to the nozzle exit) + wing + canard + tip fins (thickness x span).
Validated on Sears-Haack (D/q = 9 pi/2 (Smax/L)^2).  Linear theory at M=1 is a RELATIVE tool (it ignores shock-expansion, lip pressure, Mach dependence); absolute values are compared with the chain (wave 202 N) and the first CFD (Euler pressure 288 N) at M1.05, 9 km.
Run (needs the Rev G.2 worktree at /tmp/gwt): SSRC_REV=G2 python3 invention/p550/areaRule.py"""
import sys, json, copy
sys.path[:0] = ["/tmp/gwt/src"]
import numpy as np
from ssrc.reve import load_E, RevE
_KC = {}
def vk(x, S, sm=None):
    from scipy.ndimage import gaussian_filter1d
    S = gaussian_filter1d(S, SM, mode='nearest') if SM else S
    dx = x[1]-x[0]; w = np.zeros_like(S); w[1:-1] = (S[2:]-2*S[1:-1]+S[:-2])/dx; w[0] = (S[1]-S[0])/dx; w[-1] = -(S[-1]-S[-2])/dx
    key = (len(x), round(float(dx), 9))
    if key not in _KC:
        X = x[:, None]-x[None, :]; np.fill_diagonal(X, 1.0); K = np.log(np.abs(X)); np.fill_diagonal(K, np.log(dx)-1.5); _KC[key] = K
    return -(w @ _KC[key] @ w)/(2*np.pi)
SM = 10     # gaussian smoothing of S in grid points (dx 2.1 mm): 10 -> 0.02 m, representing shock/boundary-layer thickness; absolute value is sensitive to it, deltas much less
def sears_check():
    L = 2.0; x = np.linspace(0, L, 801); xi = x/L; S = 0.02*(4*xi*(1-xi))**1.5; return vk(x, S), 9*np.pi/2*(0.02/L)**2
def wing_area(x, xle_r, cr, ct, semi, tc, te_const=True, nspan=60, shape="biconvex"):
    """normal-cut area of a delta/trapezoid wing pair (both sides): trailing edge straight at xle_r+cr."""
    y = np.linspace(0, semi, nspan); c = cr + (ct-cr)*y/semi; xle = xle_r + cr - c if te_const else xle_r + (cr-ct)/semi*y
    S = np.zeros_like(x)
    for yi, ci, xl in zip(y, c, xle):
        xi = (x-xl)/ci; inside = (xi > 0) & (xi < 1); t = np.where(inside, 4*tc*ci*xi*(1-xi), 0.0)    # biconvex-like thickness (2 x 0.5)
        S += t*(semi/(nspan-1))*2*(0.5 if yi in (0, semi) else 1.0)
    return S
def build(P, d, **kw):
    L = d.L; n = 1201; x = np.linspace(0, L, n); r = np.interp(x, d.x, d.r)
    swell = kw.get("swell", (0.0, 0.15, 1.15)); dr, xa, xb = swell
    if dr: r = r + np.where((x > xa) & (x < xb), dr*np.sin(np.pi*(x-xa)/(xb-xa))**2, 0.0)
    A0 = kw.get("A0", 38.7e-4); xe = kw.get("x_exit", L)
    Ae = kw.get("Ae", 78.0e-4); xf = kw.get("x_face", 1.6)
    Aflow = np.where(x < xf, A0, A0 + (Ae-A0)*np.clip((x-xf)/(L-xf), 0, 1))     # inlet streamtube A0, ramping to the jet exit area at the tail (reheat jet 78 cm2 fills the base 82 cm2)
    Sb = np.maximum(np.pi*r**2 - Aflow, 0.0)
    wg = P["wing"]; S = wg["area"]*kw.get("wing_scale", 1.0); b = np.sqrt(wg["aspect_ratio"]*S); semi = b/2; lam = wg["taper"]; cr = 2*S/(b*(1+lam)); ct = lam*cr
    xle_r = kw.get("x_wing", 1.6745)
    Sw = wing_area(x, xle_r, cr, ct, semi, kw.get("tc_wing", wg["tc"]))
    cn = P["layout"]["canard"]; Sc_ = cn["area"]*kw.get("canard_scale", 1.0); bc = np.sqrt(cn["ar"]*Sc_); crc = 2*Sc_/(bc*(1+cn["taper"])); ctc = cn["taper"]*crc
    Sc = wing_area(x, kw.get("x_canard", cn["x_le"]), crc, ctc, bc/2, cn["tc"])*(1.0)
    Sf = np.zeros_like(x)
    for f in P["tipfins"]["fins"]:
        if f["role"] == "down" and not kw.get("down_fins", True): continue
        h = f["height_m"]*(kw.get("fin_scale", 1.0)); c0 = f["root_chord_m"]; c1 = f["tip_chord_m"]; xl = f["x_le_root_m"]; tc = f["tc"]*kw.get("tc_fin_scale", 1.0)
        for hi in np.linspace(0, h, 20):
            ci = c0 + (c1-c0)*hi/f["height_m"]; xli = xl + (c0-ci)*0.0 + (f["sweep_le_deg"] and np.tan(np.radians(f["sweep_le_deg"]))*hi)
            xi = (x-xli)/ci; ins = (xi > 0) & (xi < 1); Sf += np.where(ins, 4*tc*ci*xi*(1-xi), 0.0)*(h/19)*0.5
    return x, Sb, Sw, Sc, Sf
if __name__ == "__main__":
    print("Sears-Haack check", sears_check())
    import os; SM = int(os.environ.get("SM", 10)); P = load_E(); R = RevE(P, 0.0); R.set_fuel(0.0, 0.4); d = R.d; q = 23700.0
    def D(**kw):
        x, Sb, Sw, Sc, Sf = build(P, d, **kw); return vk(x, Sb+Sw+Sc+Sf), vk(x, Sb), (x, Sb, Sw, Sc, Sf)
    Db, Dbody, geo = D(); print("baseline D/q total %.5f m2 -> %.0f N at q 23.7 kPa; body alone %.0f N" % (Db, Db*q, Dbody*q))
    res = {"baseline_N": Db*q, "body_N": Dbody*q}
    var = {"no swell (G.0 as is)": dict(), "down fins out": dict(down_fins=False), "wing t/c 0.04 -> 0.035": dict(tc_wing=0.035), "wing t/c 0.04 -> 0.03": dict(tc_wing=0.03),
           "wing 0.2 m forward": dict(x_wing=1.4745), "wing 0.2 m aft": dict(x_wing=1.8745), "canard 0.2 m aft": dict(x_canard=0.754), "canard 0.4 m forward": dict(x_canard=0.154),
           "canard area x0.7": dict(canard_scale=0.7), "tip fin t/c x0.8": dict(tc_fin_scale=0.8), "swell +15 mm radius 0.15-1.15 m": dict(swell=(0.015, 0.15, 1.15)), "swell +30 mm": dict(swell=(0.03, 0.15, 1.15)),
           "swell +15 mm centred at wing (0.9-1.9 m)": dict(swell=(0.015, 0.9, 1.9)), "inlet A0 x0.85 (more spill)": dict(A0=38.7e-4*0.85), "inlet A0 x1.1": dict(A0=38.7e-4*1.1), "wing area x0.9": dict(wing_scale=0.9)}
    for k, kw in var.items():
        v, _, _ = D(**kw); res[k] = (v-Db)*q; print(f"{k:42s} D {v*q:7.1f} N   delta {(v-Db)*q:+6.1f} N")
    x, Sb, Sw, Sc, Sf = geo; print("Smax body %.4f wing %.4f canard %.4f fins %.4f ; total max %.4f at x=%.2f" % (Sb.max(), Sw.max(), Sc.max(), Sf.max(), (Sb+Sw+Sc+Sf).max(), x[np.argmax(Sb+Sw+Sc+Sf)]))
    json.dump(res, open("/home/user/ssrc/invention/p550/out/areaRule_sm%d.json" % SM, "w"), indent=1, default=float)
