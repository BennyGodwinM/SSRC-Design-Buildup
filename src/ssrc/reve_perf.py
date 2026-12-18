"""Rev E performance table + level-flight Monte-Carlo. T/D by altitude and Mach with the 3-D CFD drag correction (analysis/cfd3d_runs.json: revE_L3 vs revD_L3, same pipeline),
and P(T/D >= 1) under the error model (drag lognormal 12 %, thrust N(1,0.06), ISA offset N(+5,10) K, mass N(1,0.02)).  python3 -m ssrc.reve_perf -> analysis/revE_perf.json
NOTE: static level-flight capability, NOT the dynamic dash simulation used for Rev A-D (that sim uses the tail-aft stability model)."""
import json, os, numpy as np
from .reve import *
from .performance import Perf
from .aero import Aero
from .atmos import isa
from .design import Design, ROOT

def cfd_delta():
    db = json.load(open(os.path.join(ROOT, "analysis", "cfd3d_runs.json"))); g = {r["name"]: r for r in db}
    if "revE_L3" in g and "revD_L3" in g:
        k = None
        tipN = float(load_E().get("tipfins", {}).get("drag", {}).get("extra_N_M1p1_3km", 0.0))   # outboard fin pairs vs centre fin (fin thread PR #40)
        return dict(dN=float(g["revE_L3"]["total_N"]-g["revD_L3"]["total_N"])+tipN, tip_fin_drag_N=tipN, src="revE_L3 - revD_L3 + tip-fin pairs", keys=list(g["revE_L3"].keys()))
    return None

def run(N=20000, seed=3):
    P = load_E(); R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); d = R.d; A = Aero(d); pf = Perf(d, A); m_mid = R.ms["mass"]
    cd = cfd_delta(); out = dict(cfd=cd, rows=[], mass_dash=m_mid)
    # model drag of Rev D reference at M1.1, 3 km for the CFD-difference method
    PD = json.load(open(os.path.join(ROOT, "params", "ssrc1.json"))); dD = Design(PD); pfD = Perf(dD, Aero(dD))
    from .summaryD import mid_mass_D
    mD = mid_mass_D(dD)
    rng = np.random.default_rng(seed)
    for h in (3000.0, 4000.0, 5000.0, 6000.0):
        for M in (1.02, 1.1, 1.2):
            T = pf.thrust(M, h)[0]*P["engine"]["install_loss"]/1.0 if False else d.engine.perf(M, h, install=P["engine"]["install_loss"])[0]
            Dm = pf.drag(M, h, m_mid)
            if cd and cd["dN"] is not None:       # replace model difference by CFD difference (R model drag + CFD_E - CFD_D) at M1.1 3 km, scaled with q
                q = 0.5*float(isa(h)[2])*(M*float(isa(h)[3]))**2; q0 = 0.5*float(isa(3000.0)[2])*(1.1*float(isa(3000.0)[3]))**2
                Dc = pfD.drag(M, h, mD)+cd["dN"]*q/q0
            else: Dc = Dm
            kd = np.exp(rng.normal(0, 0.12, N)); kt = rng.normal(1, 0.06, N); dT = rng.normal(5, 10, N); km = rng.normal(1, 0.02, N)
            # ISA offset: thrust ~ density, drag ~ density at fixed M -> both scale ~ 1/(T/T0) at fixed pressure; net T/D changes via thrust Mach corrected; approximate thrust sensitivity -0.2 %/K
            ratio = (T*kt*(1-0.002*dT))/(Dc*kd*km)
            out["rows"].append(dict(h=h, M=M, T=float(T), D_model=float(Dm), D_cfd=float(Dc), TD_model=float(T/Dm), TD_cfd=float(T/Dc), P_TD_ge_1=float((ratio >= 1).mean()), P_TD_ge_1_05=float((ratio >= 1.05).mean())))
    json.dump(out, open(os.path.join(ROOT, "analysis", "revE_perf.json"), "w"), indent=1, default=float); return out

if __name__ == "__main__":
    o = run(); print(o["cfd"])
    for r in o["rows"]: print({k: round(v, 3) for k, v in r.items()})
