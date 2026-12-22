"""Rev G wing: fin-case margin vs fin station and patch plies. SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.g_fin_trials -> out/g_fin_trials.json"""
import json, os, sys
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct import run_static
def trial(y_fin, plies, xi0=0.34, xi_lo=0.34, tag="t"):
    g = WingGeom(); ws = g.ws; tf = ws["structure"]["tipfin"]; ev = ws["structure"]["elevon"]
    tf["y_m"] = y_fin; ev["slot_m"] = [round(y_fin-0.007, 4), round(y_fin+0.007, 4)]; tf["patch"] = dict(y0=0.10, y1=round(y_fin+0.029, 3), xi0=xi0, xi1=0.62); tf["xi_lo"] = xi_lo
    ws["layup"]["patch_extra"] = [0]*plies
    g = WingGeom(ws=ws); run_static.WingGeom = lambda: g
    r = run_static.run(fem=WingFEM(g), tag=tag, verbose=False); ms = {k: v["MS_min"] for k, v in r["results"].items()}
    fin = min(v for k, v in ms.items() if k.startswith("FIN")); non = min(v for k, v in ms.items() if not k.startswith("FIN") and "LC6" not in k)
    return dict(y_fin=y_fin, plies=plies, xi0=xi0, MS_fin=fin, MS_non=non, patch_kg_half=r["mass"]["patch"], total_kg_half=sum(r["mass"].values()))
if __name__ == "__main__":
    out = []
    for kw in (dict(y_fin=0.2214, plies=8), dict(y_fin=0.198, plies=8), dict(y_fin=0.198, plies=16), dict(y_fin=0.2214, plies=16), dict(y_fin=0.2214, plies=24), dict(y_fin=0.17, plies=8), dict(y_fin=0.17, plies=16), dict(y_fin=0.198, plies=24)):
        r = trial(**kw); out.append(r); print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    os.makedirs("structlight/out", exist_ok=True); json.dump(out, open("structlight/out/g_fin_trials.json", "w"), indent=1)
