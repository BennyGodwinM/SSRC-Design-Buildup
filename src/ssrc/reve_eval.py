"""Rev E full evaluation with the trade-study metric set (mass, flutter, performance incl. trim drag, stability, landing) on the Rev E parameter file.
python3 -m ssrc.reve_eval -> analysis/revE_eval.json"""
import json, os
from .reve import *
from .layout_trade import evaluate, CAP
from .design import ROOT

def run():
    P = load_E(); L = RevE(P, 1.0); s = spec_C(); s["canard"] = dict(P["layout"]["canard"])
    r = evaluate(P, s, L=L); r["name"] = ("Rev %s canard-delta" % __import__("os").environ.get("SSRC_REV","E")); r["mass_rows"] = [[x[0], float(x[1]), float(x[2])] for x in L.ms["rows"]]
    # landing trim at the landing CG (15 % fuel, forward tank), not the full-fuel CG that evaluate() sees
    from .atmos import isa, G0
    L2 = RevE(P, 1.0); L2.set_fuel(0.0, 0.15); S = L2.d.wing["area"]; m_land = L2.ms["mass"]+(r["mass"]-L.ms["mass"])
    al, de, CLm, Dd = L2.trim_limits(0.2, 0.0, 0.5); rho0 = float(isa(0.0)[2]); Vs = (2*m_land*G0/(rho0*S*CLm))**0.5
    r["landing"] = dict(CLmax_trim=float(CLm), Vs_kt=float(Vs*1.9438), Vapp_kt=float(1.3*Vs*1.9438), Vtd_kt=float(1.15*Vs*1.9438), de_at_approach=float(L2.trim_limits(0.2, 0.0, 2*m_land*G0/(rho0*(1.3*Vs)**2*S))[1]), d_max=r["landing"]["d_max"], note="landing CG (15 % fuel forward)")
    r["x_cg_dash"] = float(L.ms["x_cg"]); r["wing_x_le"] = float(L.d.wing["x_le"]); r["fin_area"] = float(L.d.vtail["area"])
    json.dump(r, open(os.path.join(ROOT, "analysis", "revE_eval.json"), "w"), indent=1, default=float)
    return r

if __name__ == "__main__":
    r = run(); print("mass %.2f margin %.2f" % (r["mass"], r["margin"]), {k: round(v, 3) for k, v in r["perf"].items() if k[0].isdigit()}, "flutter", {k: round(v["ratio"], 2) for k, v in r["flutter"].items() if isinstance(v, dict)})
    print("landing", r["landing"]); print("H3g", r["stab"]["H3g_Nm"], "auth3g", r["stab"]["auth3g"])
