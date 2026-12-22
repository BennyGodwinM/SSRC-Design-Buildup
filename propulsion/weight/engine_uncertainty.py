"""Engine uncertainty distributions for the SSRC-1 performance Monte-Carlo (thrust, SFC, EGT limit, idle flow, installation).
Usage: from engine_uncertainty import draw; S = draw(n, seed) -> dict of arrays; each sample is a full engine deck:
    S['eng'][i](M, h) -> dict(F_net_uninst [N], mf [kg/s], egt_C)   (calls p1000_deck.P1000 with the sampled parameters)
    S['inst'][i] installation factor, S['idle_mult'][i] idle fuel-flow multiplier, S['oil_frac'][i] oil premix fraction.
Distributions (ALL ASSUMED shapes, bounds from vendor/project sources; refit after rig Phase A/B):
  flow_exp  U(1.15, 1.6)      compressor corrected-flow exponent (propulsion/p1000_deck.py ensemble, rig Q3)
  eta_c     U(0.70, 0.78)     compressor efficiency (deck ensemble)
  sfc       U(0.131, 0.140)   kg/N/h static: datasheet V1.2 0.136 (3200 mL/min); the 2024 table value 0.127 (2900 mL/min) is NOT reachable by the deck (eta_t hits its bound below 0.131), so 0.131 is the low end
  egt_cap_C {720: 0.4, 750: 0.6}   probe EGT limit: 2024 table 480-720 C, datasheet 480-750 C
  d_egt     calibrated value (82 K at sfc 0.131 to 136 K at 0.140) + N(0, 20) K, clipped +-45 K   probe-to-total offset (unmeasured, rig Q2)
  inst      N(0.935, 0.025) trunc   installation factor (duct loss 2.0-4.6 %, tail cone, bleed)
  thrust_unit N(0.975, 0.015)       unit-to-unit thrust vs rated (AIAA P140-RX test: 136-139 N vs 142 N rated = 0.96-0.98)
  idle_mult U(0.85, 1.10)           idle fuel flow vs 550 mL/min (altitude scaling is applied separately in the fuel study)
  oil_frac  U(0.03, 0.05)           turbine-oil premix (JetCat 2024 table)
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src")); sys.path.insert(0, os.path.join(ROOT, "propulsion"))
from p1000_deck import P1000, duct_revE
def draw(n=400, seed=11):
    rng = np.random.default_rng(seed); S = dict(n=n)
    S["flow_exp"] = rng.uniform(1.15, 1.6, n); S["eta_c"] = rng.uniform(0.70, 0.78, n); S["sfc"] = rng.uniform(0.131, 0.140, n)/3600
    S["egt_cap_C"] = np.where(rng.random(n) < 0.4, 720.0, 750.0); S["d_egt_dev"] = np.clip(rng.normal(0, 20, n), -45, 45)
    S["inst"] = np.clip(rng.normal(0.935, 0.025, n), 0.86, 0.98); S["thrust_unit"] = np.clip(rng.normal(0.975, 0.015, n), 0.93, 1.02)
    S["idle_mult"] = rng.uniform(0.85, 1.10, n); S["oil_frac"] = rng.uniform(0.03, 0.05, n); S["eng"] = []
    for i in range(n):
        e = P1000(flow_exp=S["flow_exp"][i], egt_cap_C=S["egt_cap_C"][i], sfc=S["sfc"][i], eta_c=S["eta_c"][i], duct=duct_revE)
        e.d_egt = e.d_egt + float(S["d_egt_dev"][i]); k = S["thrust_unit"][i]
        def f(M, h, e=e, k=k):
            p = e.point(M, h); return dict(F=float(p["F"])*k, mf=float(p["mf"]), egt_C=float(p["egt_C"]))
        S["eng"].append(f)
    return S
