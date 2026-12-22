"""rc6 landing study: python3 -m ssrc.sixdof.rc6_land <tag> <n> ; 140 kt minimal-flare concept (V72, y_gain 0.012). env: DXCG, LANDFUEL, FTURB, WMAX, SSRC_RC6, RC6G=down"""
import sys, os, math, numpy as np
from .revg_scen import landing_group
if __name__ == "__main__":
    tag, n = sys.argv[1], int(sys.argv[2]); kw = dict(V_app=72.0, V_fin=68.0, a_lim_deg=12.0, flare_k=0.38, y_gain=0.012)
    d = landing_group(n=n, tag="_rc6_"+tag, kw=kw); L = [r for r in d if r["landed"]]
    print(tag, "n", len(d), "landed", len(L), "ok", sum(r["ok"] for r in d), "ga", sum(r["n_ga"] > 0 for r in d), "sink>2.13", sum(1 for r in L if r["sink"] > 2.13), "sink P50/P90", [round(float(np.percentile([r["sink"] for r in L], q)), 2) for q in (50, 90)] if L else None,
          "|y|>12", sum(1 for r in L if abs(r["y_td"]) > 12), "theta>16.7", sum(1 for r in L if r["theta_td"] > 16.7), "fail", sum(1 for r in d if r["fail"]), flush=True)
