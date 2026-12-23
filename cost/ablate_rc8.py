"""rc7 -> rc8 delta decomposition for G-F (full test, 2 airframes). Run from repo root: python3 cost/ablate_rc8.py [n]  -> cost/out/rc8_delta.json
Steps remove rc8 changes one at a time from the rc8 model (same seed): flare-retune event, rc8 labour hours (T26, T35, T36, T38, T39), new BOM lines (G10, G11, X13)."""
import os, sys, json, copy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import data as D, model as M
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
cfg = ("F", True, 2)
def run():
    mc = M.run_mc(cfg, N, seed=11)
    return dict(cost_p50=float(np.percentile(mc["cost"], 50)), cost_p80=float(np.percentile(mc["cost"], 80)), end_p50=float(np.percentile(mc["end"], 50)), end_p80=float(np.percentile(mc["end"], 80)), p_ok=float(mc["ok"].mean()))
OLDH = {"T26": (220, 260), "T35": (300, 400), "T36": (360, 420), "T38": (70, 90)}
out = {}
out["rc8"] = run()
D.EVENTS["g_flare"] = 0.0; out["minus_flare"] = run()
for t in D.TASKS:
    if t["id"] in OLDH: t["hL"], t["hF"] = OLDH[t["id"]]
    if t["id"] == "T39": t["hL"] = t["hF"] = 0.01; t["rework"] = None
out["minus_flare_hours"] = run()
for r in D.BOM:
    if r["id"] in ("G10", "G11", "X13"): r["qL"] = r["qF"] = 0
out["minus_flare_hours_bom"] = run()
json.dump(out, open(os.path.join(HERE, "out", "rc8_delta.json"), "w"), indent=1)
for k, v in out.items(): print(k, {a: round(b, 3) for a, b in v.items()})
