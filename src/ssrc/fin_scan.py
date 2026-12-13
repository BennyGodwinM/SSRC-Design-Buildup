"""Run fin-on-cylinder Euler CFD (M1.1 or other) for a list of fin planforms; results appended to analysis/fin_scan.json.
python3 -m ssrc.fin_scan [M] ; cases listed below. Each case ~7-10 min on 4 cores at 12.5 mm cells (L3)."""
import json, os, sys, shutil, time
from .design import load, ROOT
from .fin_trade import variant, size_area
from . import fin_study, fin_post, cfd_run
OUT = os.path.join(ROOT, "analysis", "fin_scan.json")
CASES = {  # name: (AR, taper, mid-chord sweep deg, t/c, area or None to size for Cn_beta(M0.3)=0.10)
    "base":      (2.18, 0.3, 13.9, 0.055, 0.124),
    "base_t45":  (2.18, 0.3, 13.9, 0.045, 0.124),
    "m26":       (2.0, 0.3, 26.0, 0.055, None),
    "m26_t45":   (2.0, 0.3, 26.0, 0.045, None),
    "m30":       (1.8, 0.3, 30.0, 0.055, None),
    "m38":       (1.6, 0.3, 38.0, 0.055, None),
}
def run_case(name, M=1.1, level_variant="L3"):
    P = load()
    if name.startswith("rev"):      # current params/ssrc1.json fin (Rev C)
        q = P; v = P["vtail"]; ar, tp, tc, area, mid = v["aspect_ratio"], v["taper"], v["tc"], v["area"], None
    else:
        ar, tp, mid, tc, area = CASES[name]
        if area is None:
            q = variant(P, ar, tp, mid, 0.2, tc); area = size_area(P, ar, tp, mid)
        q = variant(P, ar, tp, mid, area, tc)
    tag = f"_{name}_M{int(round(M*100))}"
    case, info = fin_study.make(level_variant, q, tag=tag, M=M)
    sh = cfd_run.sh
    sh("blockMesh > log.blockMesh 2>&1; snappyHexMesh -overwrite > log.snappy 2>&1; checkMesh > log.checkMesh 2>&1", case)
    t0 = time.time()
    cfd_run.advance(case, 0.006, "first", 3000); cfd_run.advance(case, 0.020, "second", 3000)
    res = fin_post.fin_force(case, str(cfd_run.latest(case)).rstrip("0") if False else "0.02", pinf=info["p"])
    from .design import Design
    v = Design(q).vtail
    res.update(name=name, M=M, level=level_variant, area=area, ar=ar, taper=tp, mid=mid, tc=tc, sweep_le=float(__import__("numpy").degrees(v["sweep_le"])), M_=M, wall_s=time.time()-t0)
    db = json.load(open(OUT)) if os.path.exists(OUT) else []
    db = [r for r in db if not (r["name"] == name and r["M"] == M and r["level"] == level_variant)]+[res]
    json.dump(db, open(OUT, "w"), indent=1, default=float); print(res, flush=True)
    return res
if __name__ == "__main__":
    M = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else 1.1
    names = [a for a in sys.argv[1:] if a in CASES or a.startswith("rev")] or list(CASES)
    lv = os.environ.get('LEVEL', 'L3')
    for n in names: run_case(n, M, lv)
