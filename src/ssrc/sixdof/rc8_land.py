"""rc8 landing study with overrides: python3 -m ssrc.sixdof.rc8_land <tag> <n> ; env RC8_LKW json autopilot kw overrides on the 140 kt concept (V_app 72, V_fin 68, a_lim 12, flare_k 0.38, y_gain 0.012); env as rc6_land (LANDFUEL, FTURB, WMAX, RC6G=down)."""
import sys, os, json, numpy as np
from .revg_scen import landing_group
if __name__ == "__main__":
    tag, n = sys.argv[1], int(sys.argv[2]); kw = dict(V_app=72.0, V_fin=68.0, a_lim_deg=12.0, flare_k=0.38, y_gain=0.012); kw.update(json.loads(os.environ.get("RC8_LKW", "{}")))
    d = landing_group(n=n, tag="_rc8_"+tag, kw=kw); L = [r for r in d if r["landed"]]
    print(tag, kw, "n", len(d), "landed", len(L), "ok", sum(r["ok"] for r in d), "ga", sum(r["n_ga"] > 0 for r in d), "sink>2.13", sum(1 for r in L if r["sink"] > 2.13), "sink P50/P90", [round(float(np.percentile([r["sink"] for r in L], q)), 2) for q in (50, 90)] if L else None,
          "|y|>12", sum(1 for r in L if abs(r["y_td"]) > 12), "V_td kt P50/P99", [round(float(np.percentile([r["V_td"] for r in L], q))*1.944) for q in (50, 99)] if L else None, "roll_ft P50/P90", [round(float(np.percentile([r["roll_out_m"] for r in L], q))*3.2808) for q in (50, 90)] if L else None, flush=True)
