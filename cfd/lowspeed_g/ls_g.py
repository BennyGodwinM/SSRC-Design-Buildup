"""Low-speed incompressible RANS (simpleFoam k-omega SST, wall functions) fairing delta test, 126 kt sea level.
python3 ls_g.py <base|fair> <coarse|medium|fine> <alpha_deg> [iters]   -> appends to results/runs_lowspeed_g.jsonl
Pipeline = cfd/converge/lowspeed_f.py (prep/run from cfd/revE_sweep/lowspeed.py) with new geometry (build_geom.py) and a distance-refinement
region around the fairing (same region in the baseline mesh, so each pair has the same cells away from the fairing)."""
import os, sys, json, glob, re, shutil, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SW = os.path.join(HERE, "..", "revE_sweep"); sys.path.insert(0, SW); sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
sys.modules.setdefault("geom", type(sys)("geom"))   # cadquery-free: prep() only needs geom for its own mesh path
import sweep as S                                            # noqa: E402
import lowspeed as L                                         # noqa: E402
DX0 = {"coarse": 0.14, "medium": 0.10, "fine": 0.0714}
L.U0 = 126.0 * 0.514444; L.Q = 0.5 * L.RHO * L.U0 ** 2
GEOM = os.environ.get("LSG_GEOM", "/home/user/ls_geom"); DB = os.path.join(HERE, "results", "runs_lowspeed_g.jsonl")
os.makedirs(os.path.dirname(DB), exist_ok=True)
def mesh_for(cfg, level, tag):
    nm = f"lsg_{tag}_{cfg}_{level}"; md = os.path.join(S.CASES, nm)
    if not os.path.exists(os.path.join(md, "constant", "polyMesh", "points")):
        case, info = S.xo.make(M=0.2, name=nm, stl=f"{GEOM}/{cfg}.stl", level=(2, 3), dx0=DX0[level],
                               ref_stls={"fair": f"{GEOM}/faironly.stl"}, ref_levels={"fair": ((0.02, 4), (0.06, 3))})
        t0 = time.time(); S.sh("blockMesh > log.blockMesh 2>&1; snappyHexMesh -overwrite > log.snappy 2>&1; checkMesh > log.checkMesh 2>&1", case)
        t = open(os.path.join(case, "log.checkMesh")).read(); print(nm, "cells", re.search(r"cells:\s+(\d+)", t).group(1), "OK" if "Mesh OK" in t else "CHECK FAIL", "%.0fs" % (time.time() - t0), flush=True)
    return nm
def run_one(cfg, level, alpha, iters=2500, tag="d3h6b"):
    nm = f"lsgr_{tag}_{cfg}_{level}_a{alpha:g}".replace("-", "m"); mesh = mesh_for(cfg, level, tag)
    case = L.prep(nm, alpha, 0.0, mesh_name=mesh)
    S.sh(f"sed -i 's/writeInterval [0-9]*;/writeInterval 100;/; s/purgeWrite [0-9]*;/purgeWrite 8;/' system/controlDict; "
         "sed -i 's/p 1e-5; U 1e-6; \"(k|omega)\" 1e-6;/p 1e-8; U 1e-8; \"(k|omega)\" 1e-8;/' system/fvSolution", case)
    w = L.run(case, iters)
    import pyvista as pv
    tl = sorted(float(os.path.basename(d)) for d in glob.glob(os.path.join(case, "processor0", "[1-9]*")))
    rows = []
    for t in tl[-5:]:
        S.sh(f"rm -rf VTK; reconstructPar -time {t:g} -fields '(p)' > log.rec 2>&1; foamToVTK -time {t:g} -fields '(p)' -patches '(aircraft)' > log.vtk 2>&1", case)
        f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
        b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
        p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
        Fp = L.RHO * (p * A)[:, None] * n; F = Fp.sum(0); M0 = np.cross(c, Fp).sum(0)
        co = S.coefficients(F, M0, dict(q=L.Q), alpha, 0.0); co["t"] = t; co["wet"] = float(A.sum()); rows.append(co)
    res = open(os.path.join(case, "log.run")).read(); last = re.findall(r"Solving for p, Initial residual = ([0-9.e-]+)", res)
    rec = dict(name=nm, cfg=cfg, level=level, alpha=alpha, V_kt=126.0, q=L.Q, iters=int(tl[-1]) if tl else 0, p_res_last=float(last[-1]) if last else None,
               wall_s=w, cells=S.cells(os.path.join(S.CASES, mesh)), x_cg=S.X_CG_REF, wet=rows[-1]["wet"])
    for k in ("CL", "CD", "Cm"):
        v = np.array([r[k] for r in rows]); rec[k] = float(v.mean()); rec[k + "_spread"] = float(np.ptp(v))
    open(DB, "a").write(json.dumps(rec, default=float) + "\n"); shutil.rmtree(case, ignore_errors=True)
    print(nm, "CL %.4f+-%.4f CD %.4f Cm %.4f+-%.4f wall %.0f cells %d res %s" % (rec["CL"], rec["CL_spread"], rec["CD"], rec["Cm"], rec["Cm_spread"], w, rec["cells"], rec["p_res_last"]), flush=True)
if __name__ == "__main__":
    run_one(sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 2500)
