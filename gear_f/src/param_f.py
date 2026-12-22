"""Parametric gear sizing (mass, CG, speeds) and landing-roll reconciliation. PYTHONPATH=src python3 gear_f/src/param_f.py
All inputs are arguments so the Rev F mass thread can call gear_mass(m_to, x_cg, V_td, ...) with its own params."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from ssrc.gear import loads
from ssrc.atmos import G0
OUT = os.path.join(os.path.dirname(__file__), "..", "out"); KT = 0.514444; FT = 3.28084; RHO = 1.225

def land_roll(V_td_kt, m, S=0.25, CL0=0.05, CD0=0.026, mu=0.35, t_delay=0.0, idle_N=30.0, chute_CdA=0.0, dt=0.005):
    """1-D braked roll. Returns roll (m), brake energy (J), t (s). Lift at ground attitude CL0 unloads the wheels."""
    V = V_td_kt*KT; x = t = E = 0.0; W = m*G0
    while V > 0.5:
        q = 0.5*RHO*V*V; N = max(W-q*S*CL0, 0.0); Fb = mu*N if t >= t_delay else 0.015*N
        dec = (q*S*CD0+idle_N+Fb+q*chute_CdA)/m; E += Fb*V*dt; V -= dec*dt; x += V*dt; t += dt
    return dict(roll_m=x, roll_ft=x*FT, E_brake_J=E, t_s=t)

def gear_mass(m_to=25.0, x_cg=1.75, x_main=2.08, x_nose=0.30, V_td_kt=110.0, m_land_frac=0.90, mu=0.35, rotor_dT=500.0, H=0.28):
    """Concept B scaling: leg/ring by ultimate load (loads.size_main), rotor by brake energy, wheels by load. Returns kg (nominal) and drivers."""
    geom = dict(xm=x_main, xn=x_nose, cases={"1.00": dict(x_cg=x_cg)})
    orig = loads.cases; loads.cases = lambda m_land=m_to, m_to=m_to, s_cg_frac_main=None, geom_=None, _g=geom, _o=orig: _o(m_land=m_land, m_to=m_to, geom=_g)
    try: S = loads.size_main(m_to=m_to, leg_len=H-0.05)
    finally: loads.cases = orig
    ml = m_to*m_land_frac; r = land_roll(V_td_kt, ml, mu=mu, t_delay=0.5)
    legs = S["tube"]["kg_per_m"]*S["leg_len"]*2*1.15
    rotor = r["E_brake_J"]/(500.0*rotor_dT)*1.2
    k = (m_to/25.0)
    wheels = (0.14*(m_to/25.0)+0.02)           # 90 mm wheel pair, load-scaled
    fixed = 0.09*k + 0.03+0.17+0.28*k**0.5+0.16+0.14*k+0.05+0.10   # damping, brake servo, nose, retracts, doors, mount, wiring, pads/caliper
    tot = legs+rotor+wheels+fixed
    return dict(total_kg=float(tot), legs=float(legs), rotor=float(rotor), wheels=float(wheels), fixed=float(fixed), roll_ft=r["roll_ft"], E_brake_kJ=r["E_brake_J"]/1e3, nose_load_frac=float((x_main-x_cg)/(x_main-x_nose)))

if __name__ == "__main__":
    res = {}
    # reconciliation: E.6 floor numbers vs physics
    m = 22.9
    steps = [("E.6 assumptions: 110 kt, mu 0.35, brakes on at touchdown, CD0 0.026", dict(V_td_kt=110.0)),
             ("+ 0.5 s brake delay (derotation)", dict(V_td_kt=110.0, t_delay=0.5)),
             ("+ 1.5 s brake delay (gear sim)", dict(V_td_kt=110.0, t_delay=1.5)),
             ("1.5 s delay, mu 0.40 (gear sim)", dict(V_td_kt=110.0, t_delay=1.5, mu=0.40)),
             ("1.5 s delay, mu 0.40, 122 kt (gear sim)", dict(V_td_kt=122.0, t_delay=1.5, mu=0.40)),
             ("Rev F compact: 137 kt, mu 0.35, 0.5 s delay", dict(V_td_kt=137.0, t_delay=0.5)),
             ("Rev F compact: 125 kt touchdown, mu 0.35, 0.5 s delay", dict(V_td_kt=125.0, t_delay=0.5))]
    res["landing"] = [dict(name=n, **land_roll(m=m, **kw)) for n, kw in steps]
    res["required_decel_g_for_1035ft"] = float((110*KT)**2/(2*315.57)/G0)
    res["mass_sweep"] = [dict(m_to=mt, V=v, **gear_mass(m_to=mt, V_td_kt=v)) for mt in (23.0, 25.0, 27.0) for v in (110.0, 125.0, 137.0)]
    json.dump(res, open(os.path.join(OUT, "param_f.json"), "w"), indent=1, default=float)
    for r in res["landing"]: print(round(r["roll_ft"]), round(r["E_brake_J"]/1e3, 1), r["name"])
    print("required decel g", res["required_decel_g_for_1035ft"])
    for r in res["mass_sweep"]: print(r["m_to"], r["V"], round(r["total_kg"], 3), round(r["rotor"], 3), round(r["roll_ft"]), round(r["nose_load_frac"], 3))
