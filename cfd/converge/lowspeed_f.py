"""Low-speed incompressible RANS convergence study for the F.1 airframe at the approach condition (126 kt = 64.8 m/s, sea level).
Differences from cfd/revE_sweep/lowspeed.py (PR #34): speed, tight residual control so a run cannot stop early, force averaging over the last 5
writes (iteration-noise band), three mesh levels (r = 1.4), pressure forces plus an analytic flat-plate friction drag term.
python3 lowspeed_f.py --params P --tag f1 --cfg all <level> <alpha> [canard_deg]    (appends to results/runs_lowspeed.jsonl)"""
import os, sys, json, glob, math, argparse, re, shutil, time
import numpy as np
from common import S, ROOT, HERE, DX0
sys.path.insert(0, S.HERE)
import lowspeed as L
V_KT = 126.0; U0 = V_KT * 0.514444
L.U0 = U0; L.Q = 0.5 * L.RHO * U0 ** 2
DB = os.path.join(HERE, "results", "runs_lowspeed.jsonl")


CAREA = None; COFF = False; ELEV = 0.0; STL = None


def _ct():
    return ("_ca%g" % CAREA if CAREA else "") + ("_coff" if COFF else "") + ("_e%g" % ELEV if ELEV else "")


def mesh_for(tag, cfg, level, canard, params):
    import ext_geom
    nm = f"cvls_{tag}_{cfg}_c{int(canard)}{_ct()}_{level}".replace("-", "m").replace(".", "p"); md = os.path.join(S.CASES, nm)
    if not os.path.exists(os.path.join(md, "constant", "polyMesh", "points")):
        stl = os.path.join(ROOT, "cad", "revE", f"cfd_{nm}.stl")
        items = {"clean": (), "all": ("pod", "fpv", "gear", "nose")}[cfg]
        kw = dict(canard=canard)
        if CAREA: kw["canard_area"] = CAREA
        if COFF: kw["canard_off"] = True
        if ELEV: kw["elevon"] = ELEV
        if STL: shutil.copy(STL, stl)
        else: ext_geom.build(params, stl, items, **kw)
        S.make_mesh(nm, stl, dx0=DX0[level])
    return nm


def run_one(tag, cfg, level, alpha, canard, params, iters=int(os.environ.get("LS_ITERS", 1200))):
    nm = f"cvls_{tag}_{cfg}{_ct()}_{level}_a{alpha:g}_c{canard:g}".replace("-", "m").replace(".", "p")
    mesh = mesh_for(tag, cfg, level, canard, params)
    case = L.prep(nm, alpha, canard, mesh_name=mesh)
    S.sh(f"sed -i 's/writeInterval [0-9]*;/writeInterval 100;/; s/purgeWrite [0-9]*;/purgeWrite 8;/' system/controlDict; "
         "sed -i 's/p 1e-5; U 1e-6; \"(k|omega)\" 1e-6;/p 1e-8; U 1e-8; \"(k|omega)\" 1e-8;/' system/fvSolution", case)
    t0 = time.time(); w = L.run(case, iters)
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
    # force breakdown by x-bin (0.1 m) and |y| class (body < 0.09 m, root 0.09-0.20 m, outer > 0.20 m) for the last write: lift (wind axes) and Cm contribution about S.X_CG_REF
    ar = math.radians(alpha); wv = np.array([math.cos(ar), 0, math.sin(ar)]); lv = np.array([0, 0, 1.0]) - wv[2] * wv; lv /= np.linalg.norm(lv)
    Lc = Fp @ lv; My = (np.cross(c - np.array([S.X_CG_REF, 0, 0]), Fp))[:, 1]; xb = np.clip((c[:, 0] / 0.1).astype(int), 0, 26); yc = np.digitize(np.abs(c[:, 1]), [0.09, 0.20])
    bins = {"lift_coeff": np.zeros((3, 27)).tolist(), "Cm": np.zeros((3, 27)).tolist()}
    LB = np.zeros((3, 27)); MB = np.zeros((3, 27))
    np.add.at(LB, (yc, xb), Lc / (L.Q * S.SREF)); np.add.at(MB, (yc, xb), My / (L.Q * S.SREF * S.CBAR)); bins = {"lift": LB.tolist(), "Cm": MB.tolist(), "x_edges_m": [i * 0.1 for i in range(28)], "y_classes": ["|y|<0.09", "0.09-0.20", ">0.20"]}
    res = open(os.path.join(case, "log.run")).read(); last = re.findall(r"Solving for p, Initial residual = ([0-9.e-]+)", res)
    rec = dict(bins=bins, name=nm, kind="lowspeed_RANS_cv", tag=tag, cfg=cfg, level=level, alpha=alpha, canard=canard, canard_area=CAREA, canard_off=COFF, elevon=ELEV, V_kt=V_KT, U=U0, q=L.Q, iters=int(tl[-1]) if tl else 0,
               p_res_last=float(last[-1]) if last else None, wall_s=w, cells=S.cells(os.path.join(S.CASES, mesh)), x_cg=S.X_CG_REF)
    for k in ("CL", "CD", "Cm"):
        v = np.array([r[k] for r in rows]); rec[k] = float(v.mean()); rec[k + "_spread"] = float(np.ptp(v))
    open(DB, "a").write(json.dumps(rec, default=float) + "\n"); shutil.rmtree(case, ignore_errors=True)
    print(nm, "CL %.4f+-%.4f Cm %.4f+-%.4f wall %.0f cells %d" % (rec["CL"], rec["CL_spread"], rec["Cm"], rec["Cm_spread"], w, rec["cells"]), flush=True)
    return rec


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--params", default="params/ssrc1_revF.json"); ap.add_argument("--tag", default="f1"); ap.add_argument("--cfg", default="all")
    ap.add_argument("--carea", type=float, default=None); ap.add_argument("--off", action="store_true"); ap.add_argument("--elev", type=float, default=0.0); ap.add_argument("--stl", default=None); ap.add_argument("--vkt", type=float, default=126.0)
    ap.add_argument("level"); ap.add_argument("alpha", type=float); ap.add_argument("canard", type=float, nargs="?", default=0.0); a = ap.parse_args(); CAREA = a.carea; COFF = a.off; ELEV = a.elev; STL = os.path.abspath(a.stl) if a.stl else None
    V_KT = a.vkt; U0 = V_KT * 0.514444; L.U0 = U0; L.Q = 0.5 * L.RHO * U0 ** 2
    run_one(a.tag, a.cfg, a.level, a.alpha, a.canard, a.params)
