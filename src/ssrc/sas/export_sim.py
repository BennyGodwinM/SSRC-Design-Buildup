"""Export the SAS models for external tools: per-envelope-point linear state-space models (short period incl. servo/delay/notch/sensors, lateral), scheduled gains, actuator limits.
python3 -m ssrc.sas.export_sim -> sim/sas/{models.json, sas_models.mat, README.md}"""
import json, os, numpy as np
from scipy.io import savemat
from .plant import envelope
from . import pitch as PI, lat as LT, actuators as ACT
from .controller import SAS
from .analyze import TA, TB
from ..design import ROOT
O = os.path.join(ROOT, "sim", "sas"); os.makedirs(O, exist_ok=True)
def run():
    env = envelope(); J = {}; M = {}
    for n, p in env.items():
        g = SAS(TA).gains(p.M, p.q); A, B, idx = PI.build_ss(p, 150.0); K = PI.K_row(idx, A.shape[0], *g[0]); Al, Bl, il = LT.build_ss(p, 150.0); Kl = LT.K_mat(il, Al.shape[0], *g[1])
        J[n] = dict(M=p.M, h_m=p.h, q_Pa=float(p.q), V_mps=float(p.V), mass_kg=p.m, Ixx=p.Ixx, Iyy=p.Iyy, Izz=p.Izz, SM=float(p.SM), S_m2=p.S, b_m=p.b, c_m=p.c,
                    coeffs={k: float(getattr(p, k)) for k in ("CLa", "CLd", "Cm_a", "Cm_d", "Cm_q", "Cy_b", "Cl_b", "Cn_b", "Cl_p", "Cn_r", "Cl_r", "Cn_p", "Cl_da", "Cn_dr", "Cy_dr")},
                    pitch=dict(A=A.tolist(), B=B.tolist(), K=K.tolist(), states="alpha,q,notch(2),delay(2),servo delta,ddelta,q_f,nz_f(2),xi", idx=idx), lat=dict(A=Al.tolist(), B=Bl.tolist(), K=Kl.tolist(), idx=il),
                    gains=dict(pitch_Kq_Kn_Ki=g[0].tolist(), lat_Kp_Kip_Kr_Kay=g[1].tolist()))
        M[n.replace(".", "p")] = dict(A_pitch=A, B_pitch=B, K_pitch=K, A_lat=Al, B_lat=Bl, K_lat=Kl, M=p.M, q=p.q)
    J["_actuators"] = {k: dict(name=v["name"], rate_dps=v["rate_dps"], wa_rad_s=v["wa"], dmax_deg_at_q={str(q): ACT.dmax_deg(k, q) for q in (5000, 20000, 35000, 52000, 60000, 85000)}) for k, v in ACT.SERVO.items()}
    json.dump(J, open(os.path.join(O, "models.json"), "w"), indent=1); savemat(os.path.join(O, "sas_models.mat"), M)
    open(os.path.join(O, "README.md"), "w").write("""# SSRC-1 Rev E SAS simulation files
- `gain_schedule.csv`: scheduled gains, table A (safe on both CFD static-margin interpretations); `analysis/sas/gain_schedule_B.json` is table B (stiff-airframe retune, do not fly until SM is calibrated).
- `models.json` / `sas_models.mat`: closed-loop-ready linear models (SI) at 17 flight conditions: pitch (alpha,q + notch, 7.7 ms Pade delay, servo, gyro, accelerometer, nz integrator), lateral (beta,p,r,phi + chains, washout, ay filter, p integrator), gains K (u = -K x).
- Nonlinear 6-DOF: `python3 -m ssrc.sas.scenarios` (run from `src/` with PYTHONPATH=.) re-runs the nine cases; edit `CASES` in `src/ssrc/sas/scenarios.py`. Aero tables come from `ssrc.reve` through `ssrc.sas.plant`, so a new `params/ssrc1_revE.json` flows through.
- Re-design: `python3 -m ssrc.sas.robust`, `python3 -m ssrc.sas.run_design`, `python3 -m ssrc.sas.gain_table`, `python3 -m ssrc.sas.analyze`, `python3 -m ssrc.sas.figs` (about 40 min on 4 shared cores).
- Units inside files are SI; angles rad unless a key says deg.
""")
if __name__ == "__main__": run(); print(os.listdir(O))
