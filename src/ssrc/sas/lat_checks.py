"""Roll/yaw checks: (1) control-surface demand vs q-scheduled authority limits (linear time response to a 2 deg sideslip disturbance and a 180 deg/s roll-rate command),
(2) free-play limit-cycle check with 0.5 deg gap on elevons and rudder.  python3 -m ssrc.sas.lat_checks -> analysis/sas/lat_checks.json"""
import json, os, numpy as np
from scipy.signal import StateSpace, lsim
from .plant import envelope
from . import lat as LT, actuators as ACT, backlash as BL
from ..design import ROOT

def demand(p, g, wa=150.0, beta0_deg=2.0, p_cmd_dps=180.0):
    A, B, idx = LT.build_ss(p, wa); K = LT.K_mat(idx, A.shape[0], *g); Acl = A-B@K; N = A.shape[0]
    nc = 6; ia, ir = 4+4, 4+nc+4
    C = np.zeros((4, N)); C[0, ia] = 1; C[1, ir] = 1; C[2, 0] = 1; C[3, 1] = 1
    t = np.linspace(0, 3, 3000)
    # (a) sideslip disturbance: initial beta
    x0 = np.zeros(N); x0[0] = np.radians(beta0_deg); _, y, _ = lsim(StateSpace(Acl, np.zeros((N, 1)), C, np.zeros((4, 1))), np.zeros_like(t), t, X0=x0)
    d1 = dict(rudder_peak_deg=float(np.degrees(abs(y[:, 1]).max())), elevon_peak_deg=float(np.degrees(abs(y[:, 0]).max())))
    # (b) roll command step
    Bc = np.zeros((N, 1)); Bc[idx["xi"], 0] = -1.0; Bc[:, 0] += B[:, 0]*K[0, idx["p_f"]]
    _, y, _ = lsim(StateSpace(Acl, Bc, C, np.zeros((4, 1))), np.radians(p_cmd_dps)*np.ones_like(t), t)
    d2 = dict(rudder_peak_deg=float(np.degrees(abs(y[:, 1]).max())), elevon_peak_deg=float(np.degrees(abs(y[:, 0]).max())), beta_peak_deg=float(np.degrees(abs(y[:, 2]).max())), p_final_dps=float(np.degrees(y[-1, 3])))
    return dict(beta_dist=d1, roll_cmd=d2, dmax_rudder=ACT.dmax_deg("rudder", p.q), dmax_elevon=ACT.dmax_deg("elevon", p.q))

if __name__ == "__main__":
    env = envelope(); D = json.load(open(os.path.join(ROOT, "analysis", "sas", "lat_design.json"))); out = {}
    for n, v in D.items():
        o = v.get("150.0")
        if not o or "g" not in o: continue
        p = env[n]; r = demand(p, o["g"]); r["q"] = p.q; r["M"] = p.M
        r["freeplay"] = {str(fp): BL.lat_cycle(p, o["g"], 150.0, fp, T=5.0, dt=2e-4) for fp in (0.5,)}
        out[n] = r; print(n, round(p.q), {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r["beta_dist"].items()}, {k: round(v, 2) for k, v in r["roll_cmd"].items()}, round(r["dmax_rudder"], 2), round(r["dmax_elevon"], 2), r["freeplay"]["0.5"], flush=True)
    json.dump(out, open(os.path.join(ROOT, "analysis", "sas", "lat_checks.json"), "w"), indent=1)
