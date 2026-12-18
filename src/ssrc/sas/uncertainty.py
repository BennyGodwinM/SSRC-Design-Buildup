"""Monte-Carlo robustness of the scheduled pitch SAS: random plant/servo/latency errors at every envelope point, fixed (scheduled) gains.
Draws: dSM ~ U(-0.05,+0.05) around each point's model SM (plus the CFD-recalibration alternative SM+0.446 at M>=1.05 as a separate case), k_md ~ U(0.7,1.3) canard effectiveness,
k_mq ~ U(0.5,1.5), k_cla ~ U(0.8,1.2), latency ~ U(5,12) ms, servo bandwidth ~ U(100,200) rad/s.  Reports P(stable), P(GM>=6 dB & PM>=45 deg), 5th-percentile margins."""
import json, os, numpy as np
from .plant import envelope
from . import pitch as PI, loops as L
from .controller import SAS
from ..design import ROOT

def sample_margins(p, g, rng, n=120, extra_dsm=0.0):
    res = []
    for _ in range(n):
        q = p.perturbed(dSM=rng.uniform(-0.05, 0.05)+extra_dsm, k_md=rng.uniform(0.7, 1.3), k_mq=rng.uniform(0.5, 1.5), k_cla=rng.uniform(0.8, 1.2))
        wa = rng.uniform(100, 200); tau = rng.uniform(0.005, 0.012)
        A, B, K, idx = PI.closed(q, g, wa, tau)
        if not L.stable(A-B@K): res.append((0.0, 0.0, 0.0, False)); continue
        m = L.margins(A, B, K, 0, np.logspace(0, 2.7, 80)); res.append((m["GM_dn_dB"], m["GM_up_dB"], m["PM_deg"], True))
    R = np.array(res, float); st = R[:, 3] > 0; ok = st & (R[:, 0] >= 6) & (R[:, 1] >= 6) & (R[:, 2] >= 45); okr = st & (R[:, 0] >= 3.5) & (R[:, 1] >= 3.5) & (R[:, 2] >= 30)
    f = lambda c: float(np.percentile(R[st, c], 5)) if st.any() else 0.0
    return dict(P_stable=float(st.mean()), P_spec=float(ok.mean()), P_relaxed=float(okr.mean()), GMdn_p5=f(0), GMup_p5=f(1), PM_p5=f(2))
