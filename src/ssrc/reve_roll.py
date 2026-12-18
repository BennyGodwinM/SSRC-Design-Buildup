"""Roll-authority study (Rev E): the single tall fin gives a large dihedral effect Cl_beta = Cy_beta_v z_v / b because the wing span b is small (0.63 m) and the fin centroid is high. Compares fin arrangements at equal Cn_beta and the elevon deflection needed to hold sideslip.
python3 -m ssrc.reve_roll -> analysis/revE_roll.json.  Model: side-force slope per surface from the stability model (checked against the fin-thread sideslip CFD, fin Cy_beta -1.48/rad), rolling moment = side force x height above the roll axis (CG height ~ fuselage axis)."""
import json, os, numpy as np
from .reve import load_E, RevE
from .stability import _cla_surface
from .design import ROOT

def run():
    P = load_E(); R = RevE(P, 1.0); R.set_fuel(0.0, 0.6); d = R.d; st = R.st; S = d.wing["area"]; b = d.wing["span"]; xcg = R.ms["x_cg"]; vt = d.vtail
    roll = json.load(open(os.path.join(ROOT, "analysis", "revE_results.json")))["roll"]; roll = [r for r in roll if r["M"] in (0.3, 1.1)]
    out = dict(S=S, b=b, options=[]); xv = st.x_v; zv = st.z_v
    rfus = float(np.interp(xv, d.x, d.r))
    def surf(area, ar, z, x, sweep=None, taper=None):
        return dict(area=area, ar=ar, z=z, x=x, sweep=vt["sweep_le"] if sweep is None else sweep, taper=vt["taper"] if taper is None else taper)
    def opt(name, surfs, note, de_max_deg=1.5):
        row = dict(name=name, note=note, area=sum(s["area"] for s in surfs))
        for M in (0.3, 1.1):
            Cy = [-_cla_surface(M, s["ar"], s["sweep"], s["taper"])*(s["area"]/S)*0.9 for s in surfs]
            Cn = sum(-c*(s["x"]-xcg)/b for c, s in zip(Cy, surfs)); Cl = sum(c*s["z"]/b for c, s in zip(Cy, surfs))
            Clda = abs([r for r in roll if abs(r["M"]-M) < 0.01][0]["Cl_da"])   # elevon roll power from reve_analysis.roll_control (revE_results.json)
            beta_hold = np.degrees(Clda*np.radians(de_max_deg)/abs(Cl)) if abs(Cl) > 1e-6 else float("inf")
            row[f"M{M}"] = dict(Cn_b_fin=float(Cn), Cl_b_fin=float(Cl), Cl_da=float(Clda), beta_hold_deg=float(beta_hold), de_per_deg_beta=float(abs(Cl)*np.radians(1)/Clda*np.degrees(1)), Cl_over_Cn=float(Cl/Cn) if abs(Cn) > 1e-9 else 0.0)
        out["options"].append(row)
    A = vt["area"]; h = (A*vt["ar"])**0.5
    opt("A: baseline single dorsal fin", [surf(A, vt["ar"], zv, xv)], f"area {A:.3f} m2, centroid height {zv:.2f} m")
    zl = rfus+0.45*0.8*h
    opt("B: dorsal fin AR 1.4 (same area, lower)", [surf(A, 1.4, rfus+0.225*(A*1.4)**0.5*2*0.5, xv)], "lower height, lower lift slope")
    opt("C: dorsal 70 % + ventral 30 % (0.15 m ground clearance)", [surf(0.7*A, vt["ar"], zv, xv), surf(0.3*A, 0.6, -(rfus+0.07), xv)], "ventral fin limited by ground clearance: bellies skid/dolly only")
    ytip = d.wing["span"]/2; xt = st.x_v
    opt("D: twin wing-tip fins, up (each 0.5 A, AR 0.9), root on wing plane", [surf(0.5*A, 0.9, 0.5*(0.5*A*0.9)**0.5, xt), surf(0.5*A, 0.9, 0.5*(0.5*A*0.9)**0.5, xt)], "tip-fin flutter and loads not assessed; lift slope per area lower at low AR")
    opt("E: tip fins up/down pairs (4 x 0.25 A, AR 0.9)", [surf(0.25*A, 0.9, 0.5*(0.25*A*0.9)**0.5, xt)]*2 + [surf(0.25*A, 0.9, -0.5*(0.25*A*0.9)**0.5, xt)]*2, "net rolling arm about zero; ventral tip fins strike ground (needs dolly launch and belly landing)")
    opt("F: baseline fin, elevon limit 5 deg (servo torque and hinge moment permitting)", [surf(A, vt["ar"], zv, xv)], "needs about 3x elevon torque; check PR #21 servo", de_max_deg=5.0)
    opt("G: tip fins up (D) with elevon limit 5 deg", [surf(0.5*A, 0.9, 0.5*(0.5*A*0.9)**0.5, xt)]*2, "combined", de_max_deg=5.0)
    out["note"] = "CFD check: fin thread sideslip run revE_b3 (M1.1, beta 3 deg, 20 ms unconverged): fin side force -1153 N, Cy_beta_fin -1.48/rad; fin height gives about -0.58/rad rolling coefficient at z 0.25 m. Rolling moment itself was not extracted; only Fy and N. Roll inertia Ixx is 0.30 kg m2, so 1 deg of sideslip gives about 300 rad/s2 of roll acceleration at M1.1."
    json.dump(out, open(os.path.join(ROOT, "analysis", "revE_roll.json"), "w"), indent=1, default=float)
    for r in out["options"]:
        print("%-72s A %.3f | M1.1 Cn_b %.2f Cl_b %+.2f hold %.2f deg  Cl/Cn %.2f | M0.3 Cl_b %+.2f hold %.2f deg" % (r["name"][:60], r["area"], r["M1.1"]["Cn_b_fin"], r["M1.1"]["Cl_b_fin"], r["M1.1"]["beta_hold_deg"], r["M1.1"]["Cl_over_Cn"], r["M0.3"]["Cl_b_fin"], r["M0.3"]["beta_hold_deg"]))
if __name__ == "__main__": run()
