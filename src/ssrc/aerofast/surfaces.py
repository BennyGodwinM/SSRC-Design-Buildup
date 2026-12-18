"""Lift-curve slope of a single lifting surface on its own area, subsonic through supersonic.
Subsonic M<=0.8: planar vortex-lattice (repo vlm.py) with the Prandtl-Glauert factor 1/beta that vlm.solve() omits -- vlm.solve returns lift that is low by beta
(checked against Helmbold for a rectangular AR 4 wing: unscaled 0.58 of Helmbold at M0.8, corrected 0.97).  Ratios computed with vlm.py (eta_w, eta_c) are unaffected.
Supersonic M>=1.2: linear theory as in stability._cla_surface (supersonic edges 4/beta (1-1/2AR beta); subsonic edges Jones/Lomax elliptic-integral result).
1.2>M>0.8: cubic smoothstep (conical-flow theory is continuous through M=1 for slender wings).  Values at the VLM grid are cached per planform."""
import numpy as np
from .. import vlm
from ..stability import _cla_surface

_MG = (0.0, 0.3, 0.6, 0.8); _C = {}

def _key(s): return tuple(round(float(s[k]), 5) for k in ("cr", "ct", "semi", "sweep_le"))

def vlm_cla(s, M, nc=8, ny=24):
    sd = dict(x_le=0.0, cr=s["cr"], ct=s["ct"], semi=s["semi"], sweep_le=s["sweep_le"])
    r = vlm.solve([sd], M, 1.0, nc, ny); return float(2*r["L_surf"][0]/(s["area"]*np.sqrt(1-M*M)))

def cla_surface(M, s):
    k = _key(s)
    if k not in _C: _C[k] = [vlm_cla(s, m) for m in _MG]
    sub = lambda m: float(np.interp(m, _MG, _C[k]))
    if M <= 0.8: return sub(M)
    hi = _cla_surface(1.2, s["ar"], s["sweep_le"], s["taper"]); lo = sub(0.8)
    if M >= 1.2: return _cla_surface(M, s["ar"], s["sweep_le"], s["taper"])
    t = (M-0.8)/0.4; return lo+(hi-lo)*(3*t*t-2*t**3)

_CP = {}
def vlm_cp_frac(s, M, nc=8, ny=24):
    """Centre of pressure of the surface alone as a fraction of root chord from the apex (VLM)."""
    sd = dict(x_le=0.0, cr=s["cr"], ct=s["ct"], semi=s["semi"], sweep_le=s["sweep_le"])
    return float(vlm.solve([sd], M, 1.0, nc, ny)["x_cp"][0])/s["cr"]

def cp_x(M, s):
    """Absolute x of the surface-alone centre of pressure. M<=0.8 VLM; M>=1.2 conical-flow/linear supersonic: 2/3 root chord for delta-like planforms (taper<0.2), else 0.5 MAC from MAC leading edge."""
    k = _key(s)
    if k not in _CP: _CP[k] = [vlm_cp_frac(s, m) for m in _MG]
    ymac = s["semi"]*(1+2*s["taper"])/(3*(1+s["taper"])); x_mac_le = s["x_le"]+np.tan(s["sweep_le"])*ymac
    hi = s["x_le"]+(2/3)*s["cr"] if s["taper"] < 0.2 else x_mac_le+0.5*s["mac"]
    lo = s["x_le"]+float(np.interp(min(M, 0.8), _MG, _CP[k]))*s["cr"]
    if M <= 0.8: return lo
    if M >= 1.2: return hi
    t = (M-0.8)/0.4; return lo+(hi-lo)*(3*t*t-2*t**3)
