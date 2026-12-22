"""Dorsal-fin variant (revg_dorsal.py = this file with DORSAL=1): single 0.07 m2 centreline fin with rudder, arm 0.90 m.
Yaw-damper authority study for Rev G with the down tip fins deleted: ELEVON-differential yaw (Cn_da 0.009*Cl_da, SAS yaw_on) vs a rudder on the up tip fins.
Rudder model (ASSUMED): chord ratio 0.30 on both up fins, S 0.0653 m2, effectiveness 0.45, CL_alpha_fin 2.5/rad (transonic) / 3.5 (low speed), arm 1.07 m -> Cn_dr about 0.70/rad (0.012/deg).
Closed loop: dr = -K r (washout ignored), linear 4-state lateral model from the sim linearisation with the fin-deleted database."""
import json, math, sys, numpy as np
from . import vehicle as V
from .revg_fins import patched, _orig
import os
DOR = os.environ.get('DORSAL')=='1'
def run():
    V.load = patched(*((0.86, 1.45) if DOR else (0.80, 1.05)))
    from .sim import Sim; from .analysis import linearize; from .scenarios import save
    out = []
    for pn, M, h, f in (("dash M1.05 8 km", 1.05, 8000.0, 0.35), ("accel M0.95 8 km", 0.95, 8000.0, 0.40), ("climb M0.65 5 km", 0.65, 5000.0, 0.75), ("approach 140 kt", 0.21, 300.0, 0.10), ("approach 122 kt (V62)", 0.185, 300.0, 0.10)):
        s = Sim(noise=False); A, B, x0, tr = linearize(s, M, h, f); T = A[np.ix_([1, 3, 5, 6], [1, 3, 5, 6])]; mp = s.veh.mass_props(s.fuel); rho, a = s.env.atm(h); q = 0.5*rho*(M*a)**2; Sw, b = s.veh.S, s.veh.b; Izz = mp["Izz"]
        cla = 2.5 if M > 0.6 else 3.5; Cn_dr = 0.45*cla*(0.07*0.90 if DOR else 0.0653*1.07)/(Sw*b); Nd = q*Sw*b*Cn_dr/Izz; Bd = np.array([[0.0], [0.0], [Nd], [0.0]]); C = np.array([[0.0, 0.0, 1.0, 0.0]])
        def zeta(Am):
            ev = np.linalg.eigvals(Am); pr = [e for e in ev if e.imag > 1e-6]; e = max(pr, key=abs) if pr else None; return (None if e is None else (float(-e.real/abs(e)), float(abs(e))))
        row = dict(point=pn, q_kPa=q/1e3, Cn_dr_per_rad=Cn_dr, Nr_per_rad_s=Nd, open=zeta(T), K=[])
        for Kg in (0.0, 0.1, 0.2, 0.3, 0.5, 0.8, 1.2):
            z = zeta(T-Kg*(Bd@C)); row["K"].append(dict(K_rad_per_rad_s=Kg, zeta=z[0] if z else None, wn=z[1] if z else None, dr_deg_at_10dps=math.degrees(Kg*math.radians(10.0))))
        out.append(row)
        print(pn, "q %.1f kPa Cn_dr %.2f/rad" % (q/1e3, Cn_dr), "open", row["open"], [(r["K_rad_per_rad_s"], round(r["zeta"], 2) if r["zeta"] else None) for r in row["K"]], flush=True)
    save("revg_dorsal" if DOR else "revg_yaw", out)
if __name__ == "__main__": run()
