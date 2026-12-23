"""Rev F gear geometry scan on the live Rev E.6 aircraft (reuses ssrc.gear). Run from repo root: PYTHONPATH=src python3 gear_f/src/geom_f.py"""
import json, os, sys, itertools
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from ssrc.gear import common as C, geometry as G

P = json.load(open(os.path.join(C.ROOT, "params", {"F": "ssrc1_revF.json", "G": "ssrc1_revG.json"}.get(os.environ.get("SSRC_REV", "E"), "ssrc1_revE.json"))))
FIN = [f for f in P["tipfins"]["fins"] if f["role"] == "down"][0]
# lowest point of the down tip fin (tip trailing edge), frame: x aft from nose, z up from centerline
dxt = np.tan(np.radians(FIN["sweep_le_deg"]))*FIN["height_m"]
FIN_TIP = (FIN["x_le_root_m"]+dxt+FIN["tip_chord_m"], -FIN["height_m"])
POD = (0.40, 0.92)       # avionics_f ventral pod (PR #78), 70 mm wide, 24 mm proud
NOSE_LEG_BAY = 0.26      # forward-retract: wheel+leg fold forward of the pivot

def scrape_fin(xm, H):
    """Pitch angle about main contact at which the down-fin tip touches ground."""
    dx = FIN_TIP[0]-xm; h = H+FIN_TIP[1]
    return float(np.degrees(np.arctan(h/dx)))

def evaluate(xm, xn, H, ym=0.24, m_main=0.40, m_nose=0.18):
    g = G.eval_geom(xm, xn, H, ym, m_main=m_main, m_nose=m_nose)
    w = g["worst"]
    return dict(xm=xm, xn=xn, H=H, ym=ym, tipback=w["tipback"], turn=w["turn"], nose_min=w["nose_min"], nose_max=w["nose_max"],
                ts_body=g["theta_tailstrike_deg"], ts_fin=scrape_fin(xm, H), bay_lo=xn-NOSE_LEG_BAY, bay_hi=xn+0.04,
                pod_clear=(xn+0.04 <= POD[0]) or (xn-NOSE_LEG_BAY >= POD[1]))

def ok(r, alpha_lim=12.0):
    need = alpha_lim+2.0
    return dict(nose=0.06 <= r["nose_min"] and r["nose_max"] <= 0.20, tipback=r["tipback"] >= 15.0, turn=r["turn"] <= 63.0,
                scrape=min(r["ts_body"], r["ts_fin"]) >= need, pod=r["pod_clear"])

if __name__ == "__main__":
    rows = []
    base = evaluate(2.12, 0.80, 0.30); rows.append(dict(name="E.3 baseline", **base, ok=ok(base)))
    best = None
    for xm, xn, H in itertools.product(np.arange(2.00, 2.26, 0.02), (0.30, 0.34, 0.36, 0.40, 0.44, 0.96, 1.0), np.arange(0.24, 0.321, 0.01)):
        r = evaluate(float(xm), float(xn), float(H)); o = ok(r)
        if all(o.values()):
            c = (H, abs(r["nose_max"]-0.17))
            if best is None or c < best[0]: best = (c, r)
    out = dict(baseline=dict(base, ok=ok(base)), chosen=best[1] if best else None, fin_tip=FIN_TIP, pod=POD)
    # feasible H map at the candidate stations
    if best:
        r0 = best[1]; out["H_scan"] = [dict(evaluate(r0["xm"], r0["xn"], float(H)), ok=ok(evaluate(r0["xm"], r0["xn"], float(H)))) for H in np.arange(0.22, 0.34, 0.01)]
        out["alpha_limits"] = {str(a): all(ok(r0, a).values()) for a in (10, 12, 14, 16)}
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "out", "geom_f.json"), "w"), indent=1, default=float)
    print(json.dumps({k: out[k] for k in ("baseline", "chosen", "fin_tip")}, indent=1, default=float))
    if best:
        for s in out["H_scan"]: print(round(s["H"], 2), round(s["ts_body"], 1), round(s["ts_fin"], 1), all(s["ok"].values()))
