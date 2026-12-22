import os
"""Servo / hinge-moment limits from the avionics workstream (PR #21, analysis/sas/inputs/avionics_actuators_PR21.json).
Deflection authority is torque-limited: dmax(q) = (T_peak/SF) / (k_hinge q) with k_hinge fitted to the PR #21 table (hinge moment per degree is proportional to q).
Rate limits = servo rated no-load-to-rated speed (conservative: rated); bandwidth wa = 2 pi 24 Hz (150 rad/s) per avionics' 24 Hz requirement (linear small-signal, ASSUMED, to be confirmed by bench frequency response)."""
import json, os, numpy as np
_J = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "..", "analysis", "sas", "inputs", "avionics_actuators_PR21.json")))
SF = _J["SF"]
def _fit(idx):
    a = _J["actuators"][idx]; k = np.mean([r["per_deg"]/r["q"] for r in a["auth"]]); Tpk = np.mean([r["dmax"]*r["per_deg"] for r in a["auth"]])*SF
    return k, Tpk
KC, TC = _fit(0); KE, TE = _fit(1); KR, TR = _fit(3)
SERVO = dict(canard=dict(name="Volz DA 26-30-5024", k=KC, Tpeak=TC, rate_dps=200.0, wa=150.0, mech_deg=20.0),
             elevon=dict(name="ControMax ServoMax20HD", k=KE, Tpeak=TE, rate_dps=242.0, wa=150.0, mech_deg=20.0),
             rudder=dict(name="ControMax ServoMax25AD", k=KR, Tpeak=TR, rate_dps=170.0, wa=150.0, mech_deg=20.0))
CANARD_TORQUE_DEG = 10.0
ELEV_REF_DEG, ELEV_REF_Q, ELEV_OPTION = 1.9, 85.8, "baseline"
_IDX = dict(canard=0, elevon=1, rudder=3)
def dmax_deg(surface, q):
    """interpolate the PR #21 authority table (deflection a servo can hold at its peak torque / SF) in log q; beyond the table extrapolate with dmax ~ 1/q"""
    a = _J["actuators"][_IDX[surface]]["auth"]; qs = np.array([r["q"] for r in a]); dm = np.array([r["dmax"] for r in a]); o = np.argsort(qs); qs, dm = qs[o], dm[o]
    q = max(q, 1.0)
    if q <= qs[0]: v = dm[0]
    elif q >= qs[-1]: v = dm[-1]*qs[-1]/q
    else: v = float(np.exp(np.interp(np.log(q), np.log(qs), np.log(dm))))
    v = float(min(SERVO[surface]["mech_deg"], v))
    if surface == "canard" and CANARD_TORQUE_DEG is not None: v = (min(20.0, 3.7*59.4e3/max(q, 1.0)) if os.environ.get('SSRC_REV') == 'F2' else min(12.0, CANARD_TORQUE_DEG*59.4e3/max(q, 1.0)))     # Rev E thread 2026-12-18: DA 26 practical limit about 10 deg at 3 km dash (59 kPa), 12 deg at 5 km
    if surface == "rudder": v = 5.0 if q < 35000.0 else 3.0                      # avionics/fin thread (PR #28): structural limit
    if surface == "elevon": v = min(20.0, ELEV_REF_DEG*ELEV_REF_Q/max(q/1000.0, 1e-3)) if ELEV_OPTION == "baseline" else min(20.0, 5.0 if q <= 74000.0 else 5.0*74000.0/q)   # Rev E.4: hinge-moment limit of the split elevon, DA 26 on the 38 % panel (avionics PR #39): 1.9 deg at 85.8 kPa, scales 1/q; option = balanced hinge (arm 0.10 c) +-5 deg to 74 kPa, not yet adopted
    return v
if __name__ == "__main__":
    for s in SERVO: print(s, {k: (round(v, 6) if isinstance(v, float) else v) for k, v in SERVO[s].items()}, [round(dmax_deg(s, q), 2) for q in (1200, 17667, 52209, 85822, 102136)])
