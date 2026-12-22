"""Rev E dynamic dash simulation and Monte-Carlo: the Rev A-D 3-DOF sim (sim.py) with the canard stability model swapped in.
Sign convention: the sim's autopilot assumes positive delta pitches the nose DOWN (aft tail); for the canard we use delta' = -delta_canard so the same gains apply.
Fuel policy: forward tank below M0.9, aft tank above (CG from RevE.set_fuel).  Drag: Aero(d) x CFD correction ratio (revE_perf: D_cfd/D_model at M1.1, 3 km).
python3 -m ssrc.reve_sim [N] -> analysis/revE_mc.json"""
import json, os, sys, numpy as np
from .reve import load_E, RevE
from .sim import Sim, boom_check
from .design import ROOT
from .atmos import isa, G0

class CanardStab:
    def __init__(self, P, frac=0.6):
        self.Rf = RevE(P, 0.0); self.Rf.set_fuel(0.0, frac); self.Ra = RevE(P, 1.0); self.Ra.set_fuel(1.0, frac); self.c = self.Ra.d.wing["mac"]; self.S = self.Ra.d.wing["area"]; self.m = self.Ra.ms["mass"]; self._c = {}
    def derivs(self, M, h=None):
        h = 3000.0 if h is None else h; k = (round(float(M), 3), round(float(h), -2))
        if k not in self._c:
            R = self.Rf if M < 0.9 else self.Ra; D = R.pitch(M, h)
            self._c[k] = dict(CLa=D["CLa"], CLd=-D["CLd"], Cm_a=D["Cm_a"], Cm_d=-D["Cm_d"], Cm_q=D["Cm_q"], SM=D["SM"])
        return dict(self._c[k])
    def trim(self, M, h=None):
        D = self.derivs(M, h); h_ = 3000.0 if h is None else h; T_, p, rho, a, mu = isa(h_); q = 0.5*float(rho)*(M*float(a))**2
        CL = self.m*G0/(q*self.S); al, de = np.linalg.solve(np.array([[D["CLa"], D["CLd"]], [D["Cm_a"], D["Cm_d"]]]), [CL, 0.0]); return np.degrees(al), np.degrees(de), D

class RevESim(Sim):
    def __init__(self, P, k_drag=1.0, **kw):
        R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); d = R.d
        super().__init__(d, k_drag=k_drag, **kw)
        self.S = CanardStab(P); self.m = R.ms["mass"]*kw.get("mass_scale", 1.0); self.Iyy = R.ms["Iyy"]; self.c = d.wing["mac"]; self.Sref = d.wing["area"]; self.alpha_aug = True; self.aug_sm = 0.10; self.kq = 0.10

def run(n=40, h=3000.0, seed=1, target=1.1, k_cfd=0.981):
    P = load_E(); rng = np.random.default_rng(seed); out = []
    for i in range(n):
        s = RevESim(P, k_drag=k_cfd*float(np.exp(rng.normal(0, 0.12))), k_thrust=float(rng.normal(1, 0.06)), dT_isa=float(rng.normal(5, 10)), mass_scale=float(rng.normal(1, 0.02)), cm_shift=float(rng.normal(0, 0.12)))
        lg = s.run(h_ref=h, M0=0.8, tend=70, dash_target=target); b = boom_check(lg, 1.02); b2 = boom_check(lg, target-0.02)
        out.append((s.k_drag, s.k_thrust, s.dT, b["Mmax"], b["t_super"], b["alt_drop_max"], b2["t_super"], float(np.abs(lg[:, 4]).max())))
    return np.array(out)

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30; res = {}
    alts = [float(a) for a in os.environ.get("ALTS", "3000,4000,5000").split(",")]
    for h in alts:
        r = run(n, h); ok = (r[:, 4] >= 5.0) & (r[:, 5] <= 10.0); ok11 = (r[:, 6] >= 5.0) & (r[:, 5] <= 10.0)
        res[int(h)] = dict(N=n, P_boom=float(ok.mean()), P_M108=float(ok11.mean()), Mmax_p10=float(np.percentile(r[:, 3], 10)), Mmax_p50=float(np.median(r[:, 3])), Mmax_p90=float(np.percentile(r[:, 3], 90)), defl_max_p90=float(np.percentile(r[:, 7], 90)))
        print(h, res[int(h)], flush=True)
    json.dump(res, open(os.path.join(ROOT, "analysis", os.environ.get("OUT", "revE_mc.json")), "w"), indent=1)
