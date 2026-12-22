"""Rev G.2 chain performance rows at 6-10 km (revG2_perf.json has 3-6 km). SSRC_REV=G2 PYTHONPATH=src python3 revG2/perf_high.py -> analysis/revG2_perf_high.json
Chain drag uses the stale Rev D fuselage CFD table (see LEVER_TRACKER.md): treat T/D as optimistic by the body gap (CFD G.0 440 N vs chain 357 N at M1.05, 9 km). Column D_cfd_scaled = chain D x 440/357 (same CD ratio assumed, ASSUMED)."""
import os, sys, json
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(R, "src"))
from ssrc.design import Design
from ssrc.reve import load_E
from ssrc.performance import Perf
P = load_E(); d = Design(P); pf = Perf(d); m = P["mass_kg"]["total"] if "total" in P["mass_kg"] else 22.0
m = pf.m0-0.5*pf.fuel0; rows = []
for h in (6000.0, 7000.0, 8000.0, 9000.0, 10000.0):
    for M in (1.02, 1.05, 1.10):
        T = float(pf.thrust(M, h)[0]); D = float(pf.drag(M, h, m)); rows.append(dict(h=h, M=M, T=T, D_chain=D, TD_chain=T/D, D_cfd_scaled=D*440/357, TD_cfd_scaled=T/(D*440/357)))
json.dump(dict(mass_kg=m, rows=rows, note=__doc__), open(os.path.join(R, "analysis", "revG2_perf_high.json"), "w"), indent=1)
for r in rows: print({k: round(v, 3) for k, v in r.items()})
