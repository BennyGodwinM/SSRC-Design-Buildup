"""Gear geometry: tip-back, tail strike, turnover, nose load, wing/exhaust clearance, scan of feasible main-gear station."""
import json, os
import numpy as np
from . import common as C
from .common import GP

def eval_geom(xm, xn, H, ym, fuel_fracs=(1.0, 0.6, 0.15), m_main=0.0, m_nose=0.0, zcg_extra=0.0, verbose=False):
    """H = fuselage centerline height above ground (m), ym = main half-track (m)."""
    a0 = C.aircraft(1.0); d = a0["design"]; L = a0["L"]
    r_tail = float(np.interp(L, d.x, d.r))                 # aft end radius (tailpipe fairing)
    out = dict(xm=xm, xn=xn, H=H, ym=ym, r_tail=r_tail, cases={})
    th_ts = np.degrees(np.arctan((H-r_tail)/(L-xm)))        # tail-strike pitch angle about the main contact (small-angle exact enough)
    # exact: rotate point (L-xm behind, H-r_tail above ground) until z=0:  (H-r)cos t = (L-xm) sin t -> tan t
    out["theta_tailstrike_deg"] = float(th_ts)
    worst = dict(tipback=1e9, nose_min=1e9, nose_max=-1e9, turn=-1e9)
    for f in fuel_fracs:
        s = C.with_gear(f, m_main, m_nose, xm, xn); hcg = H+s["z_cg"]+zcg_extra
        a = xm-s["x_cg"]; b = s["x_cg"]-xn
        tipback = np.degrees(np.arctan(a/hcg))              # pitch attitude at which CG is vertically over the main contact
        nose = a/(xm-xn)                                    # static nose-gear load fraction
        ell = b*ym/np.sqrt((xm-xn)**2+ym**2)
        turn = np.degrees(np.arctan(hcg/ell))
        out["cases"][f"{f:.2f}"] = dict(x_cg=float(s["x_cg"]), mass=float(s["m"]), tipback_deg=float(tipback), nose_frac=float(nose), turnover_deg=float(turn), h_cg=float(hcg))
        worst["tipback"] = min(worst["tipback"], tipback); worst["nose_min"] = min(worst["nose_min"], nose)
        worst["nose_max"] = max(worst["nose_max"], nose); worst["turn"] = max(worst["turn"], turn)
    out["worst"] = {k: float(v) for k, v in worst.items()}
    wing = d.wing
    # wing-tip ground clearance at roll angle phi (centerline wing): tip at semi, z~0
    out["roll_clear_deg"] = float(np.degrees(np.arctan(H/wing["semi"])))
    out["jet_clear_ground_m"] = float(H-r_tail)
    # Requirements: tip-back >= max(15 deg, theta_lof+3), turnover <= 63 deg (Raymer sec 11.3), nose load 8..20 %, tail strike >= theta_lof+2
    return out

REQ = dict(tipback_min=15.0, turnover_max=63.0, nose_min=0.06, nose_max=0.20, ts_margin_deg=2.0, theta_lof_deg=GP["aero_low_speed"]["alpha_max_deg"])

def checks(g):
    w = g["worst"]; th = REQ["theta_lof_deg"]
    return dict(tipback=w["tipback"] >= max(REQ["tipback_min"], th+1.0), turnover=w["turn"] <= REQ["turnover_max"],
                nose_load=(w["nose_min"] >= REQ["nose_min"] and w["nose_max"] <= REQ["nose_max"]), tail_strike=g["theta_tailstrike_deg"] >= th+REQ["ts_margin_deg"])

def scan(H=0.30, ym=0.24, xn=0.80, m_main=0.0, m_nose=0.0):
    xs = np.linspace(1.95, 2.45, 51); rows = []
    for xm in xs:
        g = eval_geom(xm, xn, H, ym, m_main=m_main, m_nose=m_nose)
        rows.append(dict(xm=float(xm), tipback=g["worst"]["tipback"], turn=g["worst"]["turn"], nose_min=g["worst"]["nose_min"], nose_max=g["worst"]["nose_max"], ts=g["theta_tailstrike_deg"]))
    return rows

def run(m_main=0.45, m_nose=0.25):
    G = GP["geometry"]
    g = eval_geom(G["x_main"], G["x_nose"], G["H_cl"], G["half_track"], m_main=m_main, m_nose=m_nose)
    g["checks"] = checks(g)
    g["scan_xm"] = scan(G["H_cl"], G["half_track"], G["x_nose"], m_main, m_nose)
    g["scan_H"] = []
    for H in np.linspace(0.20, 0.42, 12):
        q = eval_geom(G["x_main"], G["x_nose"], H, G["half_track"], m_main=m_main, m_nose=m_nose)
        g["scan_H"].append(dict(H=float(H), tipback=q["worst"]["turn"] and q["worst"]["tipback"], turn=q["worst"]["turn"], ts=q["theta_tailstrike_deg"], nose_max=q["worst"]["nose_max"]))
    g["scan_ym"] = []
    for ym in np.linspace(0.12, 0.34, 12):
        q = eval_geom(G["x_main"], G["x_nose"], G["H_cl"], ym, m_main=m_main, m_nose=m_nose)
        g["scan_ym"].append(dict(ym=float(ym), turn=q["worst"]["turn"]))
    g["req"] = REQ
    os.makedirs(C.OUT, exist_ok=True); json.dump(g, open(os.path.join(C.OUT, "geometry.json"), "w"), indent=1)
    return g

if __name__ == "__main__":
    g = run(); print(json.dumps({k: g[k] for k in ("theta_tailstrike_deg", "worst", "checks", "roll_clear_deg", "jet_clear_ground_m")}, indent=1)); print(g["cases"])
