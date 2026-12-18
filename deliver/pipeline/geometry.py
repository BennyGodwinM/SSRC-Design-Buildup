"""Dump planform geometry from params/ssrc1_revE.json into deliver/data/geometry.json (needs scipy; run when the design changes)."""
import json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def main():
    sys.path.insert(0, os.path.join(ROOT, "src"))
    from ssrc.reve import load_E, RevE, canard_surface
    import numpy as np
    P = load_E(); R = RevE(P, 1.0); d = R.d; c = canard_surface(P)
    x = np.array(d.x); r = np.array(d.r); idx = np.linspace(0, len(x)-1, 40).astype(int)
    f = lambda s: {k: float(s[k]) for k in ("area", "span", "cr", "ct", "sweep_le", "x_le", "tc") if k in s}
    g = {"L": float(d.L), "fus": [[round(float(x[i]), 3), round(float(r[i]), 4)] for i in idx], "wing": f(d.wing), "canard": f(c), "fin": f(d.vtail), "x_cg": float(R.ms["x_cg"]), "x_eng_face": float(d.x_eng_face)}
    os.makedirs(os.path.join(ROOT, "deliver", "data"), exist_ok=True); json.dump(g, open(os.path.join(ROOT, "deliver", "data", "geometry.json"), "w"), indent=1)
if __name__ == "__main__": main()
