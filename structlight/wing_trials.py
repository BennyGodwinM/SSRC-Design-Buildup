"""Wing tip-fin patch trials (lever W1): vary patch chord extent, span extent and ply count, rerun the static ultimate cases, report min MS (FIN cases govern) and wing mass.
python3 -m structlight.wing_trials   (about 12 s per trial)"""
import json, sys, os, copy
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct import run_static

def trial(tag, patch_extra=8, xi0=0.10, xi1=0.62, y0=0.10, y1=0.25, skin=None, verbose=False):
    g = WingGeom(); ws = g.ws
    ws["layup"]["patch_extra"] = [0]*patch_extra
    ws["structure"]["tipfin"]["patch"] = dict(y0=y0, y1=y1, xi0=xi0, xi1=xi1)
    if skin: ws["layup"]["skin"] = skin
    fem = WingFEM(g); r = run_static.run(fem=fem, tag=tag, verbose=verbose)
    ms = {k: v["MS_min"] for k, v in r["results"].items()}; mb = r["mass"]
    fin_ms = min(v for k, v in ms.items() if k.startswith("FIN")); non_ms = min(v for k, v in ms.items() if not k.startswith("FIN") and "LC6" not in k)
    gov = {k: max(v["fi_by_kind"], key=v["fi_by_kind"].get) for k, v in r["results"].items() if k.startswith("FIN")}
    return dict(tag=tag, patch_extra=patch_extra, xi0=xi0, xi1=xi1, y0=y0, y1=y1, MS_fin_min=fin_ms, MS_nonfin_min=non_ms, patch_kg_half=mb["patch"], skin_kg_half=mb["skin"], governing=gov, ms=ms)

if __name__ == "__main__":
    out = []
    for kw in (dict(tag="w0"), dict(tag="w1", xi0=0.30), dict(tag="w2", xi0=0.30, y0=0.15), dict(tag="w3", xi0=0.34, y0=0.15), dict(tag="w4", xi0=0.30, patch_extra=6), dict(tag="w5", xi0=0.34, y0=0.15, patch_extra=6)):
        r = trial(**kw); out.append(r); print(r["tag"], {k: r[k] for k in ("patch_extra", "xi0", "y0", "MS_fin_min", "MS_nonfin_min", "patch_kg_half")}, r["governing"], flush=True)
    os.makedirs("structlight/out", exist_ok=True); json.dump(out, open("structlight/out/wing_trials.json", "w"), indent=1)
