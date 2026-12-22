"""Thrust/T-D consequence of the inlet duct loss relative to the 1.5 % assumed in the cycle model (eta_d = 0.985)."""
from gd import *
import duct_design as DD
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
rows = []
for h in (3000.0, 5000.0):
    for M in (1.1, 1.2):
        F0 = engine().perf(M, h)[0]
        for nm, L0, th in (("Rev E (0.20 m throat, 2.4 deg)", 0.20, 2.4), ("Rev E + 2.8 deg (fuel/thermal proposal)", 0.20, 2.8), ("short throat 0.03 m, 2.8 deg", 0.03, 2.8), ("short throat 0.03 m, 3.0 deg", 0.03, 3.0)):
            e = DD.evaluate(L0, th, 0.117, M, h); loss = e["loss_pct"]/100
            F = engine(eta_d=lambda m, l=loss: 1-l).perf(M, h)[0]
            rows.append(dict(h=h, M=M, design=nm, loss_pct=e["loss_pct"], F_N=float(F), dF_vs_model_pct=float(100*(F/F0-1)), dF_N=float(F-F0), TD_delta=float(1.06*(F-F0)/F0)))
# viscous RANS (incompressible, thin BL) duct losses: loss = (dpt/q_in) * q_in/pt at the throat state
import glob
for f in sorted(glob.glob(os.path.join(OUT, "duct_simple_*.json"))):
    r = json.load(open(f)); 
    for h, M in ((3000.0, 1.1), (5000.0, 1.1)):
        eng = engine(); T0, p0, rho0, a0, mu0 = [float(v) for v in isa(h)]; F0, mf, md = eng.perf(M, h); Tt = T0*(1+0.2*M*M); pt = p0*(1+0.2*M*M)**3.5*float(pt_ratio_ns(np.array([M]))[0]); rc = np.sqrt(DD.Ac0/np.pi)
        Mi = brentq(lambda m: np.sqrt(G/R)*m*(1+0.2*m*m)**-3 - md*np.sqrt(Tt)/(np.pi*rc**2*pt), 1e-5, 1.0); q = 0.5*G*Mi**2*pt*(1+0.2*Mi**2)**-3.5
        loss = r["pt_loss_over_q_in"]*q/pt; F = engine(eta_d=lambda m, l=loss: 1-l).perf(M, h)[0]
        rows.append(dict(h=h, M=M, design="RANS %s (%.1f deg, throat %.0f mm)" % (r["tag"], r["half_angle"], 1000*r["L0"]), loss_pct=100*loss, F_N=float(F), dF_vs_model_pct=float(100*(F/F0-1)), dF_N=float(F-F0), TD_delta=float(1.06*(F-F0)/F0)))
json.dump(rows, open(os.path.join(OUT, "thrust_effects.json"), "w"), indent=1)
for r in rows: print(r["h"], r["M"], r["design"], "loss %.2f%%  F %.0f N  dF %.1f N (%.1f%%) dT/D ~%.3f" % (r["loss_pct"], r["F_N"], r["dF_N"], r["dF_vs_model_pct"], r["TD_delta"]))
