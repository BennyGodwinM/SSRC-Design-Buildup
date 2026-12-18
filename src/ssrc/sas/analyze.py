"""Linear analyses of the scheduled SAS on the merged Rev E.3 baseline.  python3 -m ssrc.sas.analyze -> analysis/sas/linear_checks.json
 1 per-point margins (tables A/B, PD-supersonic variant) at nominal and family-end plants; 2 cross-check A<->B; 3 dense Mach sweep; 4 Monte-Carlo; 5 free-play PI vs PD; 6 roll authority and inertia coupling."""
import json, os, numpy as np
from multiprocessing import Pool
from .plant import envelope, build
from . import pitch as PI, lat as LT, loops as L, backlash as BL, actuators as ACT
from .controller import SAS
from .robust import smooth, D_SM_CAL
from .uncertainty import sample_margins
from ..design import ROOT
D = os.path.join(ROOT, "analysis", "sas")
TA = json.load(open(os.path.join(D, "gain_schedule.json"))); TB = TA          # Rev E.4: the converged-CFD pitch calibration is in the model, so table B (shifted SM) no longer exists

def pm(p, g, wa=150.0):
    A, B, K, idx = PI.closed(p, g, wa)
    if not L.stable(A-B@K): return dict(stable=False, GM_dn_dB=0.0, GM_up_dB=0.0, PM_deg=0.0)
    m = L.margins(A, B, K, 0, np.logspace(0, 2.7, 110)); m = {k: (float(min(v, 99.0)) if isinstance(v, float) else v) for k, v in m.items()}; return m

def sched_gain(table, p, pd=False):
    g = SAS(table).gains(p.M, p.q)[0].copy()
    if pd and p.M >= 0.9: g[2] = 0.0
    return g

def point_job(a):
    n, wa = a; env = envelope(); p = env[n]; out = dict(name=n, M=p.M, h=p.h, q=float(p.q), SM=float(p.SM), wa=wa)
    for tb, T in (("A", TA), ("B", TB)):
        for pdv in (False, True):
            g = sched_gain(T, p, pdv); key = f"{tb}{'_PD' if pdv else ''}"; sh = D_SM_CAL*smooth(p.M)
            out[key] = dict(g=g.tolist(), plants={lab: pm(p.perturbed(dSM=d), g, wa) for lab, d in (("lo", sh-0.10), ("nom", sh), ("hi", sh+0.15))})
    # cross-check: table A gains on the B-shifted plant and vice versa
    out["A_on_B"] = pm(p.perturbed(dSM=D_SM_CAL*smooth(p.M)), sched_gain(TA, p), wa); out["B_on_A"] = pm(p, sched_gain(TB, p), wa)
    return out

def dense_mach(table, wa=150.0, shifted=False):
    rows = []
    for M in np.arange(0.25, 1.31, 0.05):
        h = 0.0 if M < 0.35 else (1500.0 if M < 0.5 else (3000.0 if M < 1.25 else 4000.0)); fr = 0.15 if M < 0.85 else 0.30
        p = build("m", float(M), h, 0.0, fr); g = sched_gain(table, p)
        sh = D_SM_CAL*smooth(M) if shifted else 0.0
        rows.append(dict(M=float(M), SM=float(p.SM)+sh, pole=p.p_unstable(), lo=pm(p.perturbed(dSM=sh-0.10), g, wa), nom=pm(p.perturbed(dSM=sh), g, wa), hi=pm(p.perturbed(dSM=sh+0.15), g, wa)))
    return rows

def mc_job(a):
    n, tb = a; p = envelope()[n]; T = TA if tb == "A" else TB; g = sched_gain(T, p); rng = np.random.default_rng(abs(hash((n, tb))) % 2**31)
    return n, tb, sample_margins(p, g, rng, n=100, extra_dsm=(D_SM_CAL*smooth(p.M) if tb == "B" else 0.0))

def freeplay():
    p = envelope()["dash_1.1_60"]; out = {}
    for tb, T in (("A", TA), ("B", TB)):
        sh = D_SM_CAL*smooth(p.M) if tb == "B" else 0.0; pp = p.perturbed(dSM=sh)
        for pdv in (False, True):
            g = sched_gain(T, p, pdv)
            for fp in (0.05, 0.1, 0.2, 0.5):
                out[f"{tb}|{'PD' if pdv else 'PI'}|{fp}"] = BL.pitch_cycle(pp, g, 150.0, fp, a0_deg=0.5, T=6.0, dt=2e-4)
    return out

def roll_limits():
    rows = []
    for n, p in envelope().items():
        dm = ACT.dmax_deg("elevon", p.q); Lda = abs(p.Lda()); Lp = abs(p.Lp()); p_ss = np.degrees(Lda*np.radians(dm)/Lp)
        # inertia-coupling critical roll rate (Phillips): p_cr = sqrt(omega_theta^2 or omega_psi^2 -> take min of stiffness terms); omega^2 = -Ma (pitch), Nb (yaw)
        wth2 = max(-p.Ma, 0.0); wps2 = abs(p.q*p.S*p.b*p.Cn_b/p.Izz); pcr = float(np.degrees(np.sqrt(max(min(wth2, wps2), 0.0)))) if wth2 > 0 else 0.0
        rows.append(dict(name=n, M=p.M, q=float(p.q), elevon_limit_deg=dm, p_max_dps=float(p_ss), omega_theta=float(np.sqrt(wth2)), omega_psi=float(np.sqrt(wps2)), p_crit_dps=pcr, Ixx=p.Ixx, Iyy=p.Iyy))
    return rows

if __name__ == "__main__":
    env = envelope(); out = {}
    with Pool(4) as pool:
        out["points_150"] = pool.map(point_job, [(n, 150.0) for n in env]); out["points_250"] = pool.map(point_job, [(n, 250.0) for n in env])
        out["dense_A"] = dense_mach(TA); out["dense_A_250"] = dense_mach(TA, 250.0)
        out["mc"] = [dict(name=n, table=tb, **r) for n, tb, r in pool.map(mc_job, [(n, tb) for n in ("takeoff", "landing_app", "climb_0.6", "trans_0.95", "dash_1.1_60", "dash_1.1_30", "dash_1.2_60", "placard_SL_1.09_30") for tb in ("A",)])]
    out["freeplay"] = freeplay(); out["roll"] = roll_limits()
    json.dump(out, open(os.path.join(D, "linear_checks.json"), "w"), indent=1, default=float)
    for r in out["points_150"]: print(r["name"], "A nom", {k: round(v, 1) for k, v in r["A"]["plants"]["nom"].items() if isinstance(v, float)}, "A lo", round(r["A"]["plants"]["lo"]["GM_dn_dB"], 1), round(r["A"]["plants"]["lo"]["PM_deg"]), "B nom", round(r["B"]["plants"]["nom"]["GM_up_dB"], 1), round(r["B"]["plants"]["nom"]["PM_deg"]))
