"""Cantera part C: PSR extinction time and ignition delay on a grid of burner inlet temperature (dry 1131 K .. rated ~1216 K) and added-fuel loading.  out/chemC.json"""
import json
from chem_common import *
def Tpsr(g, p, tau):
    inl = ct.Reservoir(g, clone=True); gb = sol(); gb.TPX = 2000, p, g.X; gb.equilibrate("HP"); r = ct.IdealGasConstPressureReactor(gb, clone=False)
    m = ct.MassFlowController(inl, r, mdot=r.mass/tau); ex = ct.Reservoir(gb, clone=True); ct.PressureController(r, ex, primary=m, K=1e-5); n = ct.ReactorNet([r]); n.advance(max(40*tau, 2e-3)); return r.phase.T
def text(g, p):
    lo, hi = 2e-6, 6e-3
    if Tpsr(g, p, hi) < 1400: return None
    for _ in range(11):
        mid = (lo*hi)**0.5
        if Tpsr(g, p, mid) > 1400: hi = mid
        else: lo = mid
    return hi*1e3
def tign(g):
    r = ct.IdealGasConstPressureReactor(g, clone=False); n = ct.ReactorNet([r]); T0 = g.T; t = 0.0
    while t < 0.1:
        t = n.step()
        if r.phase.T > T0+400: return t*1e3
    return None
out = {"tau_ext_ms": {}, "tau_ign_ms": {}}
for T in (1050, 1131, 1216, 1300):
    out["tau_ext_ms"][T] = {}; out["tau_ign_ms"][T] = tign(mix(0.0283, T=T))
    for f in (0.0094, 0.0141, 0.0188, 0.0283, 0.0377):
        g = mix(f, T=T); out["tau_ext_ms"][T][f"{g.equivalence_ratio():.3f}"] = text(g, PB)
    print(T, out["tau_ign_ms"][T], out["tau_ext_ms"][T], flush=True)
json.dump(out, open(os.path.join(HERE, "out", "chemC.json"), "w"), indent=1)
