"""Nozzle trade: fixed convergent (baseline) vs fixed convergent-divergent, using the cycle model's nozzle-entry state.
Ideal 1-D isentropic expansion, gamma_h=1.333; C-D velocity coefficient 0.985 (ASSUMED, divergence+friction); Summerfield-type separation check pe/p0 < 0.4 -> thrust penalty (ASSUMED model)."""
from gd import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
P = load_params(); d = Design(P); inst = P["engine"]["install_loss"]; GH = E.GAM_H; Rg = R
eng = engine(); r_jet = d.r_jet; A_jet = d.A_jet
def state(M, h):
    F, mf, md = eng.perf(M, h, install=1.0)      # bare gross state
    return eng._st, F
def area_ratio_for_M(Me, g=GH): return (1/Me)*((2/(g+1))*(1+(g-1)/2*Me*Me))**((g+1)/(2*(g-1)))
def Me_for_AR(AR, g=GH): return brentq(lambda M: area_ratio_for_M(M)-AR, 1.0001, 6)
def cd_thrust(M, h, AR, cv=0.985, sep=True):
    s, F0 = state(M, h); T0, p0, rho0, a0, _ = [float(v) for v in isa(h)]
    mt = s["mdot"]*(1+s["f"]); Tt, pt = s["Tt7"], s["pt7"]
    if pt/p0 <= 1.893: return F0, dict(pe_over_p0=None)
    Me = Me_for_AR(AR); Te = Tt/(1+(GH-1)/2*Me*Me); pe = pt*(1+(GH-1)/2*Me*Me)**(-GH/(GH-1))
    Ve = cv*Me*np.sqrt(GH*Rg*Te)
    # exit area from continuity at exit plane: A_e = AR * A*, A* = mt / (rho* V*)
    Vs = np.sqrt(2*GH*Rg/(GH+1)*Tt); rhos = (pt/1.893)/(Rg*Tt*2/(GH+1)); Astar = mt/(rhos*Vs); Ae = AR*Astar
    F = mt*Ve + (pe-p0)*Ae - s["mdot"]*s["V0"]
    pen = None
    if sep and pe/p0 < 0.4:            # separated: effective exit pressure ~0.4 p0 at an earlier area station; approximate by evaluating at separation point
        pen = pe/p0; Mes = brentq(lambda M: pt*(1+(GH-1)/2*M*M)**(-GH/(GH-1))-0.4*p0, 1.0001, 6); Ae_s = Astar*area_ratio_for_M(Mes)
        Tes = Tt/(1+(GH-1)/2*Mes**2); Ves = cv*Mes*np.sqrt(GH*Rg*Tes)
        F = mt*Ves + (0.4*p0-p0)*Ae_s - s["mdot"]*s["V0"]       # truncated at the separation point, ambient pressure outside
    return F, dict(pe_over_p0=float(pe/p0), Ae_m2=float(Ae), re_m=float(np.sqrt(Ae/np.pi)), Me=float(Me), NPR=float(pt/p0), separated=pen is not None)
rows = []
pts = [("SL static", 0.0, 0), ("SL M0.3", 0.3, 0), ("3 km M0.9", 0.9, 3000), ("3 km M1.1", 1.1, 3000), ("5 km M1.1", 1.1, 5000), ("5 km M1.2", 1.2, 5000), ("6 km M1.1", 1.1, 6000)]
for nm, M, h in pts:
    s, F0 = state(M, h); row = dict(point=nm, M=M, h=h, F_conv=F0*inst, NPR=float(s["pt7"]/isa(h)[1]), mdot=float(s["mdot"]))
    for AR in (1.05, 1.10, 1.20, 1.30, 1.45):
        F, inf = cd_thrust(M, h, AR); row[f"F_cd_{AR}"] = F*inst; row[f"info_{AR}"] = inf
    rows.append(row)
json.dump(rows, open(os.path.join(OUT, "nozzle_analysis.json"), "w"), indent=1, default=float)
print("r_jet=%.4f m (D %.1f mm), baseline convergent A_jet=%.5f" % (r_jet, 2000*r_jet, A_jet))
for r in rows:
    print(r["point"], "NPR %.2f" % r["NPR"], "Fconv %.0f" % r["F_conv"], " ".join("AR%.2f:%.0f(%+.1f%%,pe/p0=%s)" % (AR, r[f"F_cd_{AR}"], 100*(r[f"F_cd_{AR}"]/r["F_conv"]-1), None if r[f"info_{AR}"]["pe_over_p0"] is None else round(r[f"info_{AR}"]["pe_over_p0"], 2)) for AR in (1.05, 1.1, 1.2, 1.3, 1.45)))
