"""Free-play and balanced-hinge sensitivity for elevons (wing) and rudder (fin).  python3 ae_freeplay.py -> analysis/aeroelastics/freeplay.json"""
import json, os
import numpy as np
from ae_cases import *
import ae_run as RR

def margins(pa, g, h):
    T, p, rho, a = isa(h); K, M = pa.matrices(); G, C = pa.aero_ops(); VD = RR.V_D(h)
    Vs = np.linspace(1.05*a, 4.0*a, 300); out = {}
    r = flutter_scan(K, M, G, C, rho, a, mode="corrected", f3d_fun=f3d_for(g), Vgrid=Vs); out["piston_M>=1.05"] = None if r["Vf"] is None else r["Vf"]*RR.DIP/VD; out["piston_edge"] = r["type"] == "unstable at lowest V"
    r = flutter_scan_line(pa, K, M, rho, a, cla_fun(g), np.linspace(0.4*a, 4.0*a, 360)); out["line"] = None if r["Vf"] is None else r["Vf"]*RR.DIP/VD
    out["line_type"] = r["type"]
    return out

def run():
    res = []
    for kind, cf, g in (("elevon", 0.25, S["wing"][0]), ("rudder", 0.30, S["fin"][0])):
        for arm in (0.5, 0.3):
            for bal in ("as_built", "zero"):
                for k in (200.0, 60.0, 20.0, 5.0, 0.0):
                    pa, info = flap_panel(kind, cf=cf, arm=arm, k=k, balance=bal)
                    row = dict(kind=kind, cf=cf, arm=arm, balance=bal, k=k, **info); kf = pa.matrices()[0]
                    row["f_Hz"] = [float(x) for x in modal(*pa.matrices())[0][:3]]
                    for h in (0.0, 3000.0): row[f"h{int(h)}"] = margins(pa, g, h)
                    res.append(row)
        print(kind, flush=True)
    # describing-function stiffness ratio for a free-play half-width d at vibration amplitude A (Woolston et al. 1957)
    df = [dict(A_over_d=x, k_ratio=float(1 - (2/np.pi)*(np.arcsin(1/x) + (1/x)*np.sqrt(1-1/x**2)))) for x in (1.0, 1.5, 2, 3, 5, 10, 20)]
    out = dict(rows=res, describing_function=df); json.dump(out, open(os.path.join(RR.OUT, "freeplay.json"), "w"), indent=1, default=float); return out

if __name__ == "__main__": run()
