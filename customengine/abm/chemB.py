"""Cantera part B: PSR lean-extinction residence time (Longwell flameholder model) vs inlet temperature and fuel loading.  out/chemB.json (incremental)"""
import sys, time
from chem_common import *
T0 = float(sys.argv[1]); p = PB*float(sys.argv[2]) if len(sys.argv) > 2 else PB
def psr_T(tau, f, T):
    g = mix(f, T=T, p=p); inl = ct.Reservoir(g, clone=True); gb = sol(); gb.TPX = 2000, p, g.X; gb.equilibrate("HP")
    r = ct.IdealGasConstPressureReactor(gb, clone=False); m = ct.MassFlowController(inl, r, mdot=r.mass/tau); ex = ct.Reservoir(gb, clone=True); ct.PressureController(ex if False else r, ex, primary=m, K=1e-5)
    n = ct.ReactorNet([r]); n.advance(max(40*tau, 2e-3)); return r.phase.T
out = {}
for f in (0.0188, 0.0283, 0.0377, 0.0471):
    lo, hi = 2e-6, 4e-3
    try:
        if psr_T(hi, f, T0) < 1400: out[f"{phi(f):.2f}"] = None; continue
        for _ in range(11):
            mid = (lo*hi)**0.5
            if psr_T(mid, f, T0) > 1400: hi = mid
            else: lo = mid
        out[f"{phi(f):.2f}"] = hi*1e3
    except Exception as e: out[f"{phi(f):.2f}"] = "err "+str(e)[:60]
    print(T0, f, out, flush=True)
json.dump(out, open(os.path.join(HERE, "out", f"chemB_{int(T0)}_{p/PB:.2f}.json"), "w"))
