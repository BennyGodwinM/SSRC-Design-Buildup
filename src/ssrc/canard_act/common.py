"""Shared geometry, flight cases and CFD-derived hinge-moment table for the canard/actuation workstream (SI inside; US units added in reports)."""
import os, json, numpy as np
from ..design import Design, ROOT
from ..reve import load_E, canard_surface
from ..atmos import isa, G0
OUT = os.path.join(ROOT, "analysis", "canard"); os.makedirs(OUT, exist_ok=True)
PARAMS = os.path.join(ROOT, "params", "canard_act.json")

def geom():
    P = load_E(); d = Design(P); c = canard_surface(P); y0 = float(np.interp(c["x_le"], d.x, d.r)); tn = np.tan(c["sweep_le"])
    ch = lambda y: c["cr"]+(c["ct"]-c["cr"])*y/c["semi"]
    cr_e, ct_e = ch(y0), c["ct"]; b_e = c["semi"]-y0; S_e = 0.5*(cr_e+ct_e)*b_e
    lam = ct_e/cr_e; mac = (2/3)*cr_e*(1+lam+lam*lam)/(1+lam); y_mac = y0+b_e*(1+2*lam)/(3*(1+lam)); xle_mac = c["x_le"]+tn*y_mac
    return dict(x_le=c["x_le"], tan_le=float(tn), y0=y0, semi=float(c["semi"]), cr_cl=float(c["cr"]), cr_e=float(cr_e), ct=float(ct_e), b_e=float(b_e), S_e=float(S_e), S_full=float(c["area"]), mac_e=float(mac), x_mac_le=float(xle_mac), y_mac=float(y_mac), tc=c["tc"], r_fus=y0)

def qM(M, h): T, p, rho, a, mu = isa(h); return float(0.5*rho*(M*a)**2)

# (name, Mach, altitude m, effective angle of attack deg, structural?) -- limit-load and servo-duty cases
CASES = [("Approach", 0.13, 0.0, 8.0), ("Takeoff rotation", 0.25, 0.0, 8.0), ("Climb", 0.6, 3000.0, 4.0), ("Transonic", 0.95, 4000.0, 4.0),
         ("Dash M1.1 4 km", 1.1, 4000.0, 3.0), ("Dash M1.1 5 km", 1.1, 5000.0, 3.0), ("Low dash M1.1 SL", 1.1, 0.0, 3.0), ("Stretch M1.2 SL", 1.2, 0.0, 3.0),
         ("Limit M1.2 SL", 1.2, 0.0, 6.0), ("Limit M1.3 10 kft", 1.3, 3048.0, 6.0), ("Flutter-thread case M1.3 10 kft", 1.3, 3048.0, 10.0)]

def cfd_rows():
    p = os.path.join(OUT, "cfd_body.json"); return json.load(open(p)) if os.path.exists(p) else []

def table():
    """Per Mach: A_N = N/(q*alpha_eff) per panel [m2] (normal-force slope on q), xcp, ycp [m from canard root LE / centreline]. Delta runs (alpha=0, delta=3)."""
    rows = [r for r in cfd_rows() if r["alpha_deg"] == 0 and r["delta_deg"] != 0]; rows.sort(key=lambda r: r["M"])
    return [dict(M=r["M"], AN=r["N_exposed"]/(r["q"]*np.radians(r["delta_deg"])), xcp=r["xcp_m"], ycp=r["ycp_m"], CNa=r["N_exposed"]/(r["q"]*np.radians(r["delta_deg"])*geom()["S_e"])) for r in rows]

def interp(tab, M, key):
    Ms = [t["M"] for t in tab]; return float(np.interp(M, Ms, [t[key] for t in tab]))     # held constant outside the CFD range

def torque(tab, M, h, alpha_deg, xp_rel):
    """Restoring hinge torque per panel [N m] (+ when CP is aft of the pivot) for effective angle alpha at pivot x_p measured from the canard centreline-root LE."""
    q = qM(M, h); return q*interp(tab, M, "AN")*np.radians(alpha_deg)*(interp(tab, M, "xcp")-xp_rel)
