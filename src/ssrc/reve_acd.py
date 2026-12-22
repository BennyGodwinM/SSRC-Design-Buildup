"""Run Benny's Constraint-Optimization (ACD) on Rev E with the same wiring as the trade study (acd_trade.toml). Needs ACD_BIN.
python3 -m ssrc.reve_acd -> trade/acd/E.toml, analysis/revE_acd.json"""
import json, os, subprocess, numpy as np
from .acd_trade import toml, ACD
from .reve import load_E, RevE
from .design import ROOT
from .atmos import G0

def run():
    P = load_E(); L = RevE(P, 1.0); r = json.load(open(os.path.join(ROOT, "analysis", "revE_eval.json")))
    txt, par = toml("E", r, L); dd = os.path.join(ROOT, "trade", "acd", "E"); os.makedirs(dd, exist_ok=True); tp = os.path.join(ROOT, "trade", "acd", "E.toml"); open(tp, "w").write(txt)
    p = subprocess.run([ACD, "run", tp, "--out", dd, "--format", "json,csv", "--units", "si"], capture_output=True, text=True); sol = json.load(open(os.path.join(dd, "solution.json")))
    des = sol["design"]; W = r["mass"]*G0; ws_act = W/par["S"]; cur = sol["curve"]; wsv = np.array([c["ws"] for c in cur]); req = {}
    for i, nm in enumerate(sol["constraint_names"]): req[nm] = float(np.interp(ws_act, wsv, [c["per_constraint"][i] for c in cur]))
    tw_sl = L.d.engine.thrust_sl/W; lim = {n: v for n, v in sol["wing_loading_limits"]}
    out = dict(par=par, w0_opt=des["sized"]["w0"], ws_opt=des["ws"], tw_opt=des["loading"], ws_act=ws_act, tw_act_sl=tw_sl, req_tw=req, lim_ws=lim, marg_tw={n: tw_sl/v-1 for n, v in req.items()}, marg_ws={n: v/ws_act-1 for n, v in lim.items()})
    out["min_tw_margin"] = min(out["marg_tw"].values()); out["min_ws_margin"] = min(out["marg_ws"].values())
    json.dump(out, open(os.path.join(ROOT, "analysis", "revE_acd.json"), "w"), indent=1, default=float); print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in out.items() if k not in ("par",)}); return out
if __name__ == "__main__": run()
