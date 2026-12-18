"""Auxiliary (blow-in) door area needed so the throat+doors keep M_throat <= target at low speed. Engine demand from the cycle model; doors assumed to open on a spring when internal static pressure < ambient."""
from gd import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
P = load_params(); d = Design(P); Ac = d.inlet_capture_area(3000.0); eng = engine(); rows = []
for (M, h, nm) in [(0.0, 0, "SL static"), (0.1, 0, "SL M0.1 (rotation)"), (0.3, 0, "SL M0.3 (climb-out)"), (0.5, 3000, "3 km M0.5"), (0.6, 5000, "5 km M0.6")]:
    T0, p0, rho0, a0, mu = [float(v) for v in isa(h)]; F, mf, md = eng.perf(M, h); Tt = T0*(1+0.2*M*M); pt = p0*(1+0.2*M*M)**3.5*float(mil5008(M))
    for Mt in (0.5, 0.6, 0.7):
        mfp = np.sqrt(G/R)*Mt*(1+0.2*Mt*Mt)**-3; Areq = md*np.sqrt(Tt)/(pt*mfp)
        rows.append(dict(point=nm, Mt_target=Mt, A_required_m2=Areq, A_capture_m2=Ac, A_door_m2=max(Areq-Ac, 0.0), door_over_capture=max(Areq-Ac, 0.0)/Ac))
json.dump(rows, open(os.path.join(OUT, "doors.json"), "w"), indent=1, default=float)
for r in rows: print(r["point"], r["Mt_target"], "need %.4f m2, doors %.4f m2 (%.0f%% of capture)" % (r["A_required_m2"], r["A_door_m2"], 100*r["door_over_capture"]))
