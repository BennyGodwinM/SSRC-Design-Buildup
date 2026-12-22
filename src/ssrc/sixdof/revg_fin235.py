"""Shorter up fins (height 292.5 -> 235 mm at the same area, optional 45 deg LE sweep): dutch roll, roll mode, spiral and a rudder yaw-damper option.
ASSUMED aero: Helmbold finite-wing CL_alpha with wing-tip end-plate factor 1.6 on AR; low-speed fin CLa ratio 0.82 (straight) and x0.75 more with 45 deg sweep; supersonic (M1.05) ratio 0.93 (straight) / 0.95 of that (swept, LE still subsonic-normal);
fin centroid height 0.85 of the 292.5 case -> Cl_b fin part x0.78 (x0.85 more with sweep).  Baseline = 'down fins deleted' (fin terms x0.80, Cl_b x1.05) of revg_fins."""
import copy, math, numpy as np
from . import vehicle as V
from .revg_fins import _orig
M_G = [0.25, 0.6, 1.05]
CASES = {"up fins 292.5 mm (ref)": ([1, 1, 1], 1.0, 1.0),
         "235 mm straight": ([0.82, 0.87, 0.93], 0.78, 1.0),
         "235 mm swept 45 deg": ([0.82*0.75, 0.87*0.78, 0.93*0.95], 0.78*0.85, 1.0)}
def patched(fm, fcl):
    def load(*a, **k):
        db = copy.deepcopy(_orig(*a, **k)); Ms = db["M"]
        for key in ("Cy_b", "Cn_b", "Cn_r"): db["tab"][key] = [v*0.80*float(np.interp(m, M_G, fm)) for v, m in zip(db["tab"][key], Ms)]
        db["tab"]["Cl_b"] = [v*1.05*fcl for v in db["tab"]["Cl_b"]]
        return db
    return load
POINTS = [("takeoff/approach 125 kt", 0.19, 300.0, 0.50), ("approach 140 kt", 0.21, 300.0, 0.10), ("climb M0.65 5 km", 0.65, 5000.0, 0.75), ("accel M0.95 8 km", 0.95, 8000.0, 0.40), ("dash M1.05 8 km", 1.05, 8000.0, 0.35)]
def run():
    from .sim import Sim; from .analysis import linearize, modes
    from .scenarios import save
    out = []
    for name, (fm, fcl, _) in CASES.items():
        V.load = patched(fm, fcl)
        for pn, M, h, f in POINTS:
            s = Sim(noise=False); A, B, x0, tr = linearize(s, M, h, f); m = modes(A); T = A[np.ix_([1, 3, 5, 6], [1, 3, 5, 6])]
            rho, a = s.env.atm(h); q = 0.5*rho*(M*a)**2; mp = s.veh.mass_props(s.fuel); Sw, b = s.veh.S, s.veh.b
            cla = 2.5 if M > 0.6 else 3.5; Nd = q*Sw*b*(0.45*cla*(0.0586*1.07)/(Sw*b))/mp["Izz"]; Bd = np.array([[0], [0], [Nd], [0]])
            def zmin(Am):
                ev = np.linalg.eigvals(Am); pr = [e for e in ev if e.imag > 1e-6]; return float(min(-e.real/abs(e) for e in pr)) if pr else None
            dr = m.get("dr") or {}
            row = dict(case=name, point=pn, q_kPa=q/1e3, dr_zeta=dr.get("zeta"), dr_wn=dr.get("wn"), roll_tau=m.get("roll_tau"), spiral=m.get("spiral"),
                       zeta_rudder_r01=zmin(T-Bd@np.array([[0, 0, 0.1, 0]])), zeta_rudder_r02=zmin(T-Bd@np.array([[0, 0, 0.2, 0]])), zeta_rudder_r01_p04=zmin(T-Bd@np.array([[0, -0.4, 0.1, 0]])))
            out.append(row); print(name, pn, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items() if k not in ("case", "point")}, flush=True)
    save("revg_fin235", out)
if __name__ == "__main__": run()
