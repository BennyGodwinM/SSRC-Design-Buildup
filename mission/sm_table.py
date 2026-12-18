"""Static margin (fraction of MAC) vs Mach and fuel on board for the Rev E model (reve.RevE.pitch, bottom-up CG, forward-only tank). Cached to mission/out/sm_table.npz.
Uses the committed cfd_pitch_cal (single-point alpha=3 calibration, pessimistic: see docs/HANDOFF.md Rev E.3)."""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [os.path.join(ROOT, "src")]
from scipy.interpolate import RegularGridInterpolator as RGI
CACHE = os.path.join(HERE, "out", "sm_table.npz")
def build(h=4000.0):
    from ssrc.reve import load_E, RevE
    P = load_E(); fuel_full = P["mass_kg"]["fuel"]
    fu = np.array([0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 2.8, 3.2, 3.7, 4.2, 4.8]); Ms = np.array([0.3, 0.6, 0.8, 0.9, 0.95, 1.0, 1.025, 1.05, 1.075, 1.1, 1.15, 1.2, 1.3])
    SM = np.zeros((len(fu), len(Ms))); X = np.zeros(len(fu)); MS = np.zeros(len(fu))
    for i, f in enumerate(fu):
        R = RevE(P, 0.0); R.set_fuel(0.0, f/fuel_full); X[i] = R.ms["x_cg"]; MS[i] = R.ms["mass"]
        for j, M in enumerate(Ms): SM[i, j] = 100*R.pitch(M, h if M > 0.5 else 0.0)["SM"]
    np.savez(CACHE, fu=fu, Ms=Ms, SM=SM, xcg=X, mass=MS); return dict(fu=fu, Ms=Ms, SM=SM, xcg=X, mass=MS)
def load():
    if os.path.exists(CACHE): return dict(np.load(CACHE))
    return build()
class SMTable:
    def __init__(s): d = load(); s.d = d; s.f = RGI((d["fu"], d["Ms"]), d["SM"], bounds_error=False, fill_value=None)
    def sm(s, fuel_kg, M): return float(s.f([(min(max(fuel_kg, 0.4), 4.8), min(max(M, 0.3), 1.3))])[0])
    def fuel_needed(s, M, floor):
        """smallest fuel on board [kg] with SM(M) >= floor (percent)."""
        fs = np.linspace(0.4, 4.8, 441); v = np.array([s.sm(f, M) for f in fs]); ok = np.where(v >= floor)[0]
        if len(ok) == 0: return np.nan
        # all fuel above threshold must satisfy (SM monotone increasing in fuel in this model)
        return float(fs[ok[0]])
if __name__ == "__main__":
    d = build(); print(d["Ms"]); 
    for i, f in enumerate(d["fu"]): print(f, round(d["mass"][i], 2), round(d["xcg"][i], 3), np.round(d["SM"][i], 1))
