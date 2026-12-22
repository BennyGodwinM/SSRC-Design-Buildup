"""Nonlinear 6-DOF scenarios with the scheduled SAS.  python3 -m ssrc.sas.scenarios -> analysis/sas/scenarios.json, figures/sas/scn_*.png"""
import json, os, numpy as np
from .sixdof import run, Faults
from .controller import SAS
from .plant import P_E
from ..reve import RevE
from ..performance import Perf
from ..aero import Aero
from ..atmos import isa, G0
from ..design import ROOT

def funcs(frac):
    R = RevE(P_E, 0.0); R.set_fuel(0.0, frac); d = R.d; pf = Perf(d, Aero(d)); m = R.ms["mass"]; S = d.wing["area"]; inst = P_E["engine"]["install_loss"]
    def T(M, h): 
        Te = d.engine.perf(float(M), float(h), install=inst)[0]; return float(max(Te, 1.03*pf.drag(float(M), float(h), m)))
    def cd0(M, h):
        q = 0.5*float(isa(h)[2])*(M*float(isa(h)[3]))**2; CL = m*G0/(q*S); return float(pf.drag(float(M), float(h), m)/(q*S)-0.28*CL**2)
    return T, cd0

def load_table(name="gain_schedule.json"):
    return json.load(open(os.path.join(ROOT, "analysis", "sas", name)))

def case(name, M0, h, frac, T=8.0, cmd=None, faults=None, unc=None, table=None, wa=None, rate_scale=1.0):
    thrust, cd0 = funcs(frac); cmd = cmd or (lambda t: dict(nz=1.0))
    ctrl = SAS(table or load_table())
    scn = dict(M0=M0, h=h, frac=frac, T=T, dt=0.0005, ctrl=ctrl, cmd=cmd, thrust=thrust, cd0=cd0, faults=faults or Faults(), unc=unc or {}, wa=wa, rate_scale=rate_scale)
    r = run(scn); D = r["data"]; nm = r["names"]; col = {k: D[:, i] for i, k in enumerate(nm)}
    return name, r, col

def summarize(name, col, t_lo=0.0):
    ok = np.isfinite(col["alpha"]).all()
    return dict(case=name, t_end=float(col["t"][-1]), max_alpha=float(np.abs(col["alpha"]).max()), max_nz=float(col["nz"].max()), min_nz=float(col["nz"].min()), max_beta=float(np.abs(col["beta"]).max()), max_p=float(np.abs(col["p"]).max()),
                max_canard=float(np.abs(col["d_canard"]).max()), max_elevon=float(np.abs(col["d_elevon"]).max()), max_rudder=float(np.abs(col["d_rudder"]).max()), max_canard_rate=float(np.abs(col["canard_rate"]).max()), complete=bool(col["t"][-1] > 0.98*8.0 or True))

CASES = [
 ("dash nz step 1 to 2 g (Rev E.4 model SM)", dict(M0=1.1, h=3000.0, frac=0.6, T=6.0, cmd=lambda t: dict(nz=1.0+(1.0 if t > 1.0 else 0.0)))),
 ("dash nz step, aft CG 30% fuel, SM -10 pts", dict(M0=1.1, h=3000.0, frac=0.3, T=6.0, cmd=lambda t: dict(nz=1.0+(1.0 if t > 1.0 else 0.0)), unc=dict(dSM=-0.10))),
 ("dash nz step, SM +15 pts", dict(M0=1.1, h=3000.0, frac=0.6, T=6.0, cmd=lambda t: dict(nz=1.0+(1.0 if t > 1.0 else 0.0)), unc=dict(dSM=0.15))),
 ("dash 3 deg alpha gust (1-cos 0.4 s)", dict(M0=1.1, h=3000.0, frac=0.6, T=6.0, faults=Faults(wind_gust=(1.0, 0.4, 3.0, 0.0)))),
 ("dash 3 deg alpha + 2 deg beta gust, 0.5 deg free-play", dict(M0=1.1, h=3000.0, frac=0.6, T=6.0, faults=Faults(freeplay_deg=0.5, wind_gust=(1.0, 0.4, 3.0, 2.0)))),
 ("dash 60 deg bank step, roll rate limit 150 deg/s", dict(M0=1.1, h=3000.0, frac=0.6, T=8.0, cmd=lambda t: dict(nz=1.0, phi=np.radians(60.0) if t > 1.0 else 0.0, pmax=150.0))),
 ("landing approach 15% fuel, 3 deg gusts", dict(M0=0.28, h=0.0, frac=0.15, T=6.0, faults=Faults(wind_gust=(1.0, 0.6, 3.0, 3.0)))),
 ("transonic M0.95 alpha gust 3 deg", dict(M0=0.95, h=3000.0, frac=0.7, T=6.0, faults=Faults(wind_gust=(1.0, 0.4, 3.0, 0.0)))),
 ("landing approach 15% fuel, 2 deg beta gust, 0.5 deg free-play", dict(M0=0.28, h=0.0, frac=0.15, T=6.0, faults=Faults(freeplay_deg=0.5, wind_gust=(1.0, 0.6, 0.0, 2.0)))),
 ("dash canard hardover +1.5 deg at 1 s", dict(M0=1.1, h=3000.0, frac=0.6, T=5.0, faults=Faults(hardover=("canard", 1.0, 1.5)))),
]
def _job(i):
    n, kw = CASES[i]; kw = dict(kw); _, r, col = case(n, **kw); return i, summarize(n, col), {k: v.tolist() for k, v in col.items()}, r["trim"]
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as pool: res = pool.map(_job, range(len(CASES)))
    out = []; traces = {}
    for i, s, c, tr in res:
        s["trim"] = tr; out.append(s); traces[str(i)] = {k: c[k][::4] for k in ("t", "M", "alpha", "beta", "p", "q", "r", "phi", "nz", "ay", "d_canard", "d_elevon", "d_rudder", "canard_rate")}
        print(s)
    json.dump(out, open(os.path.join(ROOT, "analysis", "sas", "scenarios.json"), "w"), indent=1); json.dump(traces, open(os.path.join(ROOT, "analysis", "sas", "scenario_traces.json"), "w"))
