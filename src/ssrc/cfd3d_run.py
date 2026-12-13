"""Full-aircraft 3-D Euler run (M1.1, 3 km) for a given closed STL: python3 -m ssrc.cfd3d_run <name> <stl> <L3|Lref> [lift_stl_prefix]
L3 = 12.5 mm surface cells (as Rev B). Lref adds distance-refinement of the wing/tail/fin (level 4 = 6.25 mm within 25 mm, level 3 within 80 mm)."""
import os, sys, json, time
from . import export_openfoam as xo, cfd_run, cfd3d_post
from .design import ROOT

def run(name, stl, mode="L3", prefix=None, M=1.1, t_end=0.020):
    kw = {}
    if mode == "Lref":
        pre = prefix or stl.replace(".stl", "")
        kw = dict(ref_stls={n: f"{pre}_{n}.stl" for n in ("wing", "htail", "vtail")},
                  ref_levels={n: ((0.025, 4), (0.08, 3)) for n in ("wing", "htail", "vtail")})
    case, info = xo.make(M=M, name=name, stl=stl, **kw)
    sh = cfd_run.sh; t0 = time.time()
    sh("blockMesh > log.blockMesh 2>&1; snappyHexMesh -overwrite > log.snappy 2>&1; checkMesh > log.checkMesh 2>&1", case)
    cfd_run.advance(case, 0.006, "first", 7000); cfd_run.advance(case, t_end, "second", 20000)
    res = cfd3d_post.components(case); res.update(name=name, mode=mode, M=M, wall_s=time.time()-t0)
    db = os.path.join(ROOT, "analysis", "cfd3d_runs.json")
    rows = json.load(open(db)) if os.path.exists(db) else []
    rows = [r for r in rows if r["name"] != name]+[res]; json.dump(rows, open(db, "w"), indent=1, default=float); print(res, flush=True)
if __name__ == "__main__":
    run(sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "L3")
