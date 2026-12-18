"""Roll-up of the bill of mass: mass, CG, full inertia tensor (body axes, x FORWARD for products), fuel-burn CG travel, margin, Monte-Carlo."""
import json, os, numpy as np
from ..design import ROOT
from ..reve import load_E
from . import bom
KG2LB = 2.2046226218; KGM2_SLUGFT2 = 0.7375621493; M2FT = 3.280839895
CAP = 24.9

def own_inertia(r):
    m = r["kg"]; s = r["shape"]; a, b, c = r["dims"]
    if s == "PT": return 0.0, 0.0, 0.0
    if s == "CYL": return m*b*b/2, m*(3*b*b+a*a)/12, m*(3*b*b+a*a)/12
    if s == "SHELL": return m*b*b, m*(b*b/2+a*a/12), m*(b*b/2+a*a/12)
    if s == "BOX": return m*(b*b+c*c)/12, m*(a*a+c*c)/12, m*(a*a+b*b)/12
    if s == "POLY_XY": ox, oy = r["own"]; return oy, ox, ox+oy          # own=(m<x2>, m<y2>)
    if s == "POLY_XZ": ox, oz = r["own"]; return oz, ox+oz, ox          # own=(m<x2>, m<z2>)
    raise ValueError(s)

def roll(rows):
    m = sum(r["kg"] for r in rows); xc = sum(r["kg"]*r["x"] for r in rows)/m; yc = sum(r["kg"]*r["y"] for r in rows)/m; zc = sum(r["kg"]*r["z"] for r in rows)/m
    Ixx = Iyy = Izz = Ixz = Ixy = Iyz = 0.0
    for r in rows:
        ox, oy, oz = own_inertia(r); dx = -(r["x"]-xc); dy = r["y"]-yc; dz = r["z"]-zc   # dx positive FORWARD (body-axis convention)
        k = r["kg"]; Ixx += ox+k*(dy*dy+dz*dz); Iyy += oy+k*(dx*dx+dz*dz); Izz += oz+k*(dx*dx+dy*dy)
        Ixz += k*dx*dz; Ixy += k*dx*dy; Iyz += k*dy*dz
    return dict(mass=m, x_cg=xc, y_cg=yc, z_cg=zc, Ixx=Ixx, Iyy=Iyy, Izz=Izz, Ixz=Ixz, Ixy=Ixy, Iyz=Iyz)   # Ixz here = +sum(m x z) (product of inertia); tensor entry is -Ixz

def principal_tilt(s):
    """Principal-axis tilt about y [deg] from Ixx, Izz, Ixz (tensor off-diagonal = -Ixz)."""
    return 0.5*np.degrees(np.arctan2(2*s["Ixz"], s["Izz"]-s["Ixx"]))

def get(P=None, fuel_frac=1.0):
    P = P or load_E(); rows = bom.build(P, fuel_frac=fuel_frac); s = roll(rows); s["rows"] = rows; s["tilt_deg"] = principal_tilt(s); return s

def fuel_table(P=None, fracs=(1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.15, 0.1, 0.05, 0.0)):
    P = P or load_E(); out = []
    for f in fracs:
        s = get(P, f); out.append({k: v for k, v in s.items() if k != "rows"} | dict(fuel_frac=f, fuel_kg=P["mass_kg"]["fuel"]*f))
    return out

SIGMA = dict(VENDOR=0.02, CALC=0.05, EST=0.10, ASSUMED=0.20)      # 1-sigma fractional mass uncertainty by status (ENGINEERING JUDGEMENT; replace with weigh data)
GROWTH = dict(VENDOR=0.02, CALC=0.05, EST=0.10, ASSUMED=0.15)    # risk-weighted growth allowance by maturity (cf. AIAA S-120 style practice; ASSUMED values)

def margin(rows, cap=CAP):
    dry = [r for r in rows if r["id"] != "C01"]
    tot = sum(r["kg"] for r in rows); by = {}
    for r in rows: by[r["status"]] = by.get(r["status"], 0.0)+r["kg"]
    growth = sum(r["kg"]*GROWTH[r["status"]] for r in dry if r["status"] in GROWTH)
    cont = sum(r["kg"] for r in rows if r["id"] == "C01")
    return dict(total=tot, cap=cap, margin=cap-tot, by_status=by, growth_allowance=growth, contingency_held=cont, margin_after_growth=cap-(tot-cont+growth), unused_note="growth replaces the flat 3 % contingency")

def monte_carlo(rows, n=20000, cap=CAP, seed=1):
    rng = np.random.default_rng(seed); m = np.array([r["kg"] for r in rows]); sg = np.array([SIGMA.get(r["status"], 0.1) for r in rows])
    keep = np.array([r["id"] != "C01" for r in rows]); z = rng.standard_normal((n, len(rows))); tot = (m*(1+sg*z)*keep).sum(1)
    return dict(n=n, mean=float(tot.mean()), p50=float(np.percentile(tot, 50)), p90=float(np.percentile(tot, 90)), p99=float(np.percentile(tot, 99)), P_below_cap=float((tot <= cap).mean()), sigma=float(tot.std()))

def group_table(rows):
    g = {}
    for r in rows: g.setdefault(r["group"], 0.0); g[r["group"]] += r["kg"]
    return g

def volume_check(P=None):
    """Fuel volume closure: annular free volume outside the inlet duct versus required fuel volume (finding)."""
    from ..design import Design
    P = P or load_E(); d = Design(P); out = {}
    need = P["mass_kg"]["fuel"]/bom.RHO_FUEL*1e3
    for w in (0.0, 0.003, 0.006):
        a = np.maximum(np.pi*((d.r-w)**2-(d.duct_radius()+0.002)**2), 0); out["annulus_L_wall_%gmm" % (w*1e3)] = float(np.trapezoid(a, d.x)*1e3)
    out["required_L"] = need; out["required_L_with_3pct_ullage"] = need*1.03
    return out

if __name__ == "__main__":
    P = load_E(); s = get(P); L = P["fuselage"]["length"]
    print("mass %.3f kg  xcg %.3f m (%.1f %%L)  zcg %.3f  Ixx %.3f Iyy %.3f Izz %.3f Ixz %.3f  tilt %.2f deg" % (s["mass"], s["x_cg"], 100*s["x_cg"]/L, s["z_cg"], s["Ixx"], s["Iyy"], s["Izz"], s["Ixz"], s["tilt_deg"]))
    print(group_table(s["rows"])); print(margin(s["rows"])); print(monte_carlo(s["rows"])); print(volume_check(P))
