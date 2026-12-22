"""Flameholder stability: (1) Longwell PSR model: wake residence tau_w = k d/U_lip against PSR lean-extinction time (Cantera, dodecane, vitiated gas), k calibrated on NASA TN D-7212
(38 mm V-gutters, lip 195 m/s, 1 atm, 920-1255 K: premixed prediction f/a 0.03 / 0.027 from its ref 3, measured lean blowout f/a 0.012 with 12.7 cm spray-bar spacing);
(2) Zukoski-Marble scaling d/U ~ alpha/S_L^2 with S_L from Cantera propane/GRI-3.0 (chemA.json), same calibration.  Out: out/stability.json"""
import json, sys
from chem_common import *
import numpy as np
def gas_state(f_pre, T, p, f_ab):
    g = sol(); g.TP = 450, p; g.set_equivalence_ratio(f_pre/0.0676, FUEL, "o2:1,n2:3.76"); g.equilibrate("HP"); X = g.X.copy()
    base = sol(); base.TPX = T, p, X; Y = base.Y*(1-f_ab); Y[base.species_index(FUEL)] += f_ab; base.TPY = T, p, Y; return base
def tau_ext(f_pre, T, p, f_ab, tcrit=1400.0):
    g = gas_state(f_pre, T, p, f_ab)
    def Tpsr(tau):
        inl = ct.Reservoir(g, clone=True); gb = sol(); gb.TPX = 2000, p, g.X; gb.equilibrate("HP"); r = ct.IdealGasConstPressureReactor(gb, clone=False)
        m = ct.MassFlowController(inl, r, mdot=r.mass/tau); ex = ct.Reservoir(gb, clone=True); ct.PressureController(r, ex, primary=m, K=1e-5); n = ct.ReactorNet([r]); n.advance(max(40*tau, 2e-3)); return r.phase.T
    lo, hi = 2e-6, 6e-3
    if Tpsr(hi) < tcrit: return None
    for _ in range(11):
        mid = (lo*hi)**0.5
        if Tpsr(mid) > tcrit: hi = mid
        else: lo = mid
    return hi
if __name__ == "__main__":
    out = {"nasa": {}, "ours": {}}
    # NASA conditions: A 920 K f_pre 0.012; C 1255 K f_pre 0.022; p 1 atm; d 38 mm; lip 195 m/s
    dU_nasa = 0.038/195.0
    for lab, fp, T in (("A_920K", 0.012, 920.0), ("C_1255K", 0.022, 1255.0)):
        row = {}
        for f_ab, nm in ((0.030 if T < 1000 else 0.027, "premixed_pred"), (0.012, "measured_close_spacing"), (0.018, "measured_far_spacing")):
            te = tau_ext(fp, T, 1.013e5, f_ab); row[nm] = dict(f_ab=f_ab, tau_ext_ms=None if te is None else te*1e3, k=None if te is None else te/dU_nasa)
        out["nasa"][lab] = row; print(lab, row, flush=True)
    json.dump(out, open(os.path.join(HERE, "out", "stability_nasa.json"), "w"), indent=1)
