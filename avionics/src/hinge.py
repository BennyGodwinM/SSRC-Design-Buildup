"""Control-surface hinge moments and actuator sizing for SSRC-1 Rev E (canard-delta). SI inside; US units in report.
Model: flat-plate/linear-theory surface load, dp = q*CNa*delta, torque = dp*S_ctrl*arm. All coefficients ASSUMED first-order (+/-30 %)."""
import sys, json, numpy as np
sys.path.insert(0, "/home/user/repo/src")
from ssrc.atmos import isa
from ssrc.stability import _cla_surface
from ssrc.design import _surface

P = json.load(open("/home/user/repo/params/ssrc1_revE.json"))
can = P["layout"]["canard"]
CAN = _surface(can["area"], can["ar"], can["taper"], can["tc"], can["x_le"])
FIN = _surface(P["vtail"]["area"], P["vtail"]["aspect_ratio"], P["vtail"]["taper"], P["vtail"]["tc"], 0.0, vertical=True)
WING = _surface(P["wing"]["area"], P["wing"]["aspect_ratio"], P["wing"]["taper"], P["wing"]["tc"], 0.0)

def q_of(M, h):
    T, p, rho, a, mu = isa(h); return 0.5*float(rho)*(M*float(a))**2

# flight envelope cases (name, M, h[m], deflection range needed [deg])
CASES = [("Approach", 0.13, 0.0), ("Takeoff rotation", 0.25, 0.0), ("Climb", 0.6, 3000.0), ("Transonic", 0.95, 4000.0),
         ("Dash M1.1 4 km", 1.10, 4000.0), ("Dash M1.1 5 km", 1.10, 5000.0), ("Low dash M1.1 SL", 1.10, 0.0), ("Stretch M1.2 SL (q limit)", 1.20, 0.0)]

def cp_frac(M):          # canard/flap centre of pressure fraction (same law as stability.hinge_moment), +/- uncertainty added later
    return 0.25 if M < 0.85 else (0.45 if M > 1.2 else 0.25+0.20*((M-0.85)/0.35))

def canard_torque(M, h, delta_deg, pivot, dcp=0.07):
    q = q_of(M, h); cna = _cla_surface(M, CAN["ar"], CAN["sweep_le"], CAN["taper"])
    N = q*CAN["area"]*cna*np.radians(delta_deg)
    return dict(q=q, cna=cna, N=N, T_nom=N*abs(cp_frac(M)-pivot)*CAN["mac"], T_hi=N*(abs(cp_frac(M)-pivot)+dcp)*CAN["mac"])

# deflection need per case (deg): trim+SAS+gust: supersonic from revE_results (<=1.6 deg trim, SAS 2-deg gust ~1 deg) -> 3 deg design; low speed up to 8 deg (approach trim -5.1 deg + 3 deg)
DEFL_CAN = {"Approach": 8.0, "Takeoff rotation": 8.0, "Climb": 4.0, "Transonic": 4.0, "Dash M1.1 4 km": 3.0, "Dash M1.1 5 km": 3.0, "Low dash M1.1 SL": 3.0, "Stretch M1.2 SL (q limit)": 3.0}

def flap_geom(kind):
    if kind == "elevon":     # wing elevon: 25 % chord, outboard 60 % of semispan (matches reve_analysis roll model)
        semi = WING["semi"]; y0, y1 = 0.4*semi, semi; ym = 0.5*(y0+y1)
        c_loc = WING["cr"]*(1-(1-WING["taper"])*ym/semi); ce = 0.25*c_loc; Se = (y1-y0)*ce
        return dict(S=Se, c=ce, name="Elevon (each)")
    if kind == "rudder":     # rudder: 30 % chord, full span of the 0.11 m2 fin
        c_mid = FIN["area"]/FIN["span"]; ce = 0.30*c_mid; Se = FIN["span"]*ce
        return dict(S=Se, c=ce, name="Rudder")

def flap_torque(kind, M, h, delta_deg, arm_frac):
    g = flap_geom(kind); q = q_of(M, h)
    cna = min(_cla_surface(M, 1.5, np.radians(35), 0.5), 4.5)          # low-AR surface slope (Rev E first pass)
    if M > 1.05: cna = max(cna, min(0.5*4/np.sqrt(M*M-1), 6.0))        # Ackeret 4/beta x 0.5 effectiveness (wing-structure thread model); adopted as the conservative bound
    F = q*g["S"]*cna*np.radians(delta_deg)
    return dict(F=F, T=F*arm_frac*g["c"], cna=cna, **g)

if __name__ == "__main__":
    print("canard MAC %.3f m span %.3f cr %.3f" % (CAN["mac"], CAN["span"], CAN["cr"]))
    for kind in ("elevon", "rudder"): print(kind, flap_geom(kind))
    for pv in (0.30, 0.35, 0.40, 0.45):
        mx = max(canard_torque(M, h, DEFL_CAN[n], pv)["T_hi"] for n, M, h in CASES)
        print("pivot %.2f max T_hi %.2f N m" % (pv, mx), [round(canard_torque(M, h, DEFL_CAN[n], pv)["T_hi"], 2) for n, M, h in CASES])
    for n, M, h in CASES:
        print(n, round(q_of(M, h)/1000, 1), "kPa", "elev T/deg(arm .5)", round(flap_torque("elevon", M, h, 1, 0.5)["T"], 2), "rud T/deg", round(flap_torque("rudder", M, h, 1, 0.5)["T"], 2))
