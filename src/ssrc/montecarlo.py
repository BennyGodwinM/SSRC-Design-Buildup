"""Monte-Carlo propagation of aero/propulsion/atmosphere/mass uncertainty through the dash simulation (the parametric error model).
Uncertainty terms (all documented in report Sec. 10): drag factor lognormal sigma 12 %; installed thrust N(1, 0.06); ISA offset N(+5,10) K;
mass N(1,0.02); Cm_alpha error N(0,0.12)/rad. Success = Boom criteria (>= M1.02 true for >= 5 s, altitude within 10 m)."""
import numpy as np, json, sys
from .design import Design, load
from .sim import Sim, boom_check

def run(n=60, h=3000.0, seed=1, target=1.2, p=None):
    rng = np.random.default_rng(seed); d = Design(p); out = []
    for i in range(n):
        s = Sim(d, k_drag=float(np.exp(rng.normal(0, 0.12))), k_thrust=float(rng.normal(1, 0.06)), dT_isa=float(rng.normal(5, 10)),
                mass_scale=float(rng.normal(1, 0.02)), cm_shift=float(rng.normal(0, 0.12)))
        lg = s.run(h_ref=h, M0=0.8, tend=70, dash_target=target)
        b = boom_check(lg, 1.02); b2 = boom_check(lg, target-0.02)
        out.append((s.k_drag, s.k_thrust, s.dT, b["Mmax"], b["t_super"], b["alt_drop_max"], b2["t_super"]))
    return np.array(out)

if __name__ == "__main__":
    import os, ast
    alts = [float(a) for a in os.environ.get('ALTS','1000,2000,3000,4000').split(',')]
    out_path = os.environ.get('OUT','analysis/montecarlo.json')
    res = {}
    for h in alts:
        r = run(n=int(sys.argv[1]) if len(sys.argv) > 1 else 40, h=h)
        ok = (r[:, 4] >= 5.0) & (r[:, 5] <= 10.0)
        ok12 = (r[:, 6] >= 5.0) & (r[:, 5] <= 10.0)
        res[int(h)] = dict(P_boom=float(ok.mean()), P_M120=float(ok12.mean()), Mmax_p10=float(np.percentile(r[:, 3], 10)), Mmax_p50=float(np.median(r[:, 3])), Mmax_p90=float(np.percentile(r[:, 3], 90)))
        print(h, res[int(h)])
    json.dump(res, open(out_path, "w"), indent=1)
