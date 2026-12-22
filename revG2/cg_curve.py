"""rc6 CG vs fuel burn table, gear down and up (hand model on the G2E bill; run: SSRC_REV=G2E python3 revG2/cg_curve.py).
Dry CG from the bill with fuel_frac 0; fuel row U01 (5.15 kg incl 3 % unusable) replaced by: reserve+unusable 0.45 kg in the nose cell (x 0.30 m) and the burnable remainder in the annulus x 0.08-1.354 m (area from cadasm/g2/oml_table_G2_long.csv, 2.0 mm outer wall, duct outer + 0.5 mm), burned AFT-FIRST (remaining fuel fills from the front). Gear up: 0.60 kg (wheels, brakes, legs, shocks) moves 1.67 -> 2.00 m. NOT a chain run."""
import os, sys, json, csv
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [os.path.join(R, "src")]
from ssrc.reve import load_E
from ssrc.massprops import model as mp
P = load_E(); full = mp.get(P, 1.0); dry = mp.get(P, 0.0)
rows = full["rows"]; fuel = [r for r in rows if r["id"] == "U01"][0]["kg"]
Md, xd = dry["mass"], dry["x_cg"]
T = list(csv.DictReader(open("/mnt/project-files/cadasm/g2/oml_table_G2_long.csv")))
x = np.array([float(t["x_m"]) for t in T]); ro = np.array([float(t["r_oml_mm"]) for t in T])/1e3 - 0.0020; rd = np.array([float(t["r_duct_outer_mm"]) for t in T])/1e3 + 0.0005
A = np.pi*np.clip(ro**2 - rd**2, 0, None); m = (x >= 0.08) & (x <= 1.354); xs, As = x[m], A[m]
dx = np.gradient(xs); dV = As*dx
# deductions (cadasm/g2 REPORT s2): boards 0.43 L, dorsal cells 0.39 L, nose-gear pocket 0.27 L = 1.09 L, taken out of x 0.20-0.80 m in proportion to local volume; 0.93 usable factor applied to the rest
sel = (xs >= 0.20) & (xs <= 0.80); dV = dV.copy(); dV[sel] *= 1 - 1.09e-3/dV[sel].sum(); dV *= 0.93; V = dV.sum()
RES = 0.45; burn = fuel - RES; GEAR_M, GEAR_DX = 0.60, 0.33
def tank_cg(mb):
    """burnable mass mb remaining, filling from the front"""
    if mb <= 0: return 0.0
    c = np.cumsum(dV)/V*burn; k = np.searchsorted(c, mb); k = min(k, len(c)-1)
    w = dV.copy(); w[k+1:] = 0; w[k] = dV[k]*(1 - (c[k]-mb)/(dV[k]/V*burn)) if dV[k] > 0 else 0
    return float((w*xs).sum()/w.sum())
out = []
for b in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
    mb = burn*(1-b); mf = mb + RES; M = Md + mf
    xc = (Md*xd + RES*0.30 + (mb*tank_cg(mb) if mb > 0 else 0))/M
    out.append(dict(burn_fraction=b, fuel_kg=round(mf, 3), mass_kg=round(M, 3), cg_gear_down_m=round(xc, 4), cg_gear_up_m=round(xc + GEAR_M*GEAR_DX/M, 4)))
json.dump(dict(basis="G2E bill, hand model (see docstring)", fuel_full_kg=fuel, reserve_kg=RES, dry_mass_kg=Md, dry_cg_m=xd, burnable_volume_L=V*1e3, rows=out), open(os.path.join(R, "revG2", "out", "rc6_cg_curve.json"), "w"), indent=1)
with open(os.path.join(R, "revG2", "out", "rc6_cg_curve.csv"), "w") as f:
    f.write("burn_fraction,fuel_kg,mass_kg,cg_gear_down_m,cg_gear_up_m\n")
    for o in out: f.write("%s,%s,%s,%s,%s\n" % tuple(o.values()))
print("annulus L", round(V*1e3, 2), "dry", round(Md, 3), round(xd, 4))
for o in out: print(o)
