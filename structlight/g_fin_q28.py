"""G.0 fin case at the 28 kPa envelope: fin loads scaled by 28/59 (F-geometry loads were derived at q~59 kPa, M1.1 3 km; ASSUMED linear in q), optional down-fin deletion.
SSRC_REV=G PYTHONPATH=src:. python3 -m structlight.g_fin_q28 -> out/g_fin_q28.json"""
import json, os
from wingstruct.geometry import WingGeom
from wingstruct.fem import WingFEM
from wingstruct import run_static
def trial(k, down=True, plies=8, xi0=0.34, tag="q"):
    g = WingGeom(); ws = g.ws; tf = ws["structure"]["tipfin"]
    for s in ("up", "down"):
        f = 0.0 if (s == "down" and not down) else k
        tf[s]["F"] = [x*f for x in tf[s]["F"]]; tf[s]["M"] = [x*f for x in tf[s]["M"]]
        if s == "down" and not down: tf[s]["mass_kg"] = 0.0
    tf["patch"]["xi0"] = xi0; ws["layup"]["patch_extra"] = [0]*plies
    g = WingGeom(ws=ws); run_static.WingGeom = lambda: g
    r = run_static.run(fem=WingFEM(g), tag=tag, verbose=False); ms = {kk: v["MS_min"] for kk, v in r["results"].items()}
    return dict(k=k, down=down, plies=plies, MS_fin=min(v for kk, v in ms.items() if kk.startswith("FIN")), MS_non=min(v for kk, v in ms.items() if not kk.startswith("FIN") and "LC6" not in kk), patch_kg_half=r["mass"]["patch"], total_kg_half=sum(r["mass"].values()), ms=ms)
if __name__ == "__main__":
    out = []
    for kw in (dict(k=28/59, down=True, plies=8), dict(k=28/59, down=False, plies=8), dict(k=28/59, down=False, plies=4), dict(k=28/59, down=False, plies=6), dict(k=28/59, down=False, plies=0), dict(k=28/59*1.0, down=True, plies=12)):
        r = trial(**kw); out.append(r); print({a: (round(b, 3) if isinstance(b, float) else b) for a, b in r.items() if a != "ms"}, flush=True)
    json.dump(out, open("structlight/out/g_fin_q28.json", "w"), indent=1)
