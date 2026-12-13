"""Rev E full evaluation with the trade-study metric set (mass, flutter, performance incl. trim drag, stability, landing) on the Rev E parameter file.
python3 -m ssrc.reve_eval -> analysis/revE_eval.json"""
import json, os
from .reve import *
from .layout_trade import evaluate, CAP
from .design import ROOT

def run():
    P = load_E(); L = RevE(P, 1.0); s = spec_C(); s["canard"] = dict(P["layout"]["canard"])
    r = evaluate(P, s, L=L); r["name"] = "Rev E canard-delta"; r["mass_rows"] = [[x[0], float(x[1]), float(x[2])] for x in L.ms["rows"]]
    r["x_cg_dash"] = float(L.ms["x_cg"]); r["wing_x_le"] = float(L.d.wing["x_le"]); r["fin_area"] = float(L.d.vtail["area"])
    json.dump(r, open(os.path.join(ROOT, "analysis", "revE_eval.json"), "w"), indent=1, default=float)
    return r

if __name__ == "__main__":
    r = run(); print("mass %.2f margin %.2f" % (r["mass"], r["margin"]), {k: round(v, 3) for k, v in r["perf"].items() if k[0].isdigit()}, "flutter", {k: round(v["ratio"], 2) for k, v in r["flutter"].items() if isinstance(v, dict)})
    print("landing", r["landing"]); print("H3g", r["stab"]["H3g_Nm"], "auth3g", r["stab"]["auth3g"])
