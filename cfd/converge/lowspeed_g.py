"""Ground-effect low-speed RANS: slip ground plane, body rotated nose-up by alpha about the main-gear contact point, horizontal freestream.
python3 lowspeed_g.py --params P --tag g0 [--carea A] [--elev E] <coarse|medium|fine> <alpha> [canard_deg]
Geometry: pivot (X_MAIN, -H) with H = height of the CG-line axis above the ground at rest (0.28 m, gear PR #81); ground at z = -H, or 20 mm below the lowest body point if that is lower (tail-low attitudes). Gear legs/wheels are not modelled, only the F.1 blisters.
Ground = inviscid slip plane (moving-ground equivalent), so no ground boundary layer. Appends to results/runs_ground.jsonl.
Forces are rotated back into body axes so the coefficients match the free-air database (wind-axes CL, CD; body Cm about x 2.0066 m, S 0.25, cbar 0.4835)."""
import os, sys, json, glob, math, argparse, re, shutil, time
import numpy as np
from common import S, ROOT, HERE, DX0
sys.path.insert(0, S.HERE)
import lowspeed as L
import lowspeed_f as F
import pyvista as pv
X_MAIN, H = 1.72, 0.28
DB = os.path.join(HERE, "results", "runs_ground.jsonl")


def rot_stl(src, dst, alpha):
    m = pv.read(src); P = np.asarray(m.points).copy(); a = math.radians(alpha)
    dx, dz = P[:, 0] - X_MAIN, P[:, 2] + H
    P[:, 0] = X_MAIN + dx * math.cos(a) + dz * math.sin(a); P[:, 2] = -H - dx * math.sin(a) + dz * math.cos(a)
    m.points = P; m.save(dst, binary=False)


def make_mesh(nm, stl, dx0, zg=-H):
    xo = S.xo
    xmin, xmax, ymax, zmax = -1.2, 2.5 + 3.6, 2.2, 2.2
    case, info = xo.make(M=1.1, name=nm, stl=stl, level=(2, 3), dx0=dx0, bbox=(xmin, xmax, ymax, zmax), loc=(xmin + 0.5, 1.0, 1.0))
    nx, ny, nz = int(round((xmax - xmin) / dx0)), int(round(2 * ymax / dx0)), int(round((zmax - zg) / dx0))
    S.xo.w(f"{case}/system/blockMeshDict", "dictionary", "blockMeshDict", f"""convertToMeters 1;
vertices ( ({xmin} {-ymax} {zg}) ({xmax} {-ymax} {zg}) ({xmax} {ymax} {zg}) ({xmin} {ymax} {zg}) ({xmin} {-ymax} {zmax}) ({xmax} {-ymax} {zmax}) ({xmax} {ymax} {zmax}) ({xmin} {ymax} {zmax}) );
blocks ( hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1) ); edges ();
boundary ( inlet {{ type patch; faces ((0 4 7 3)); }} outlet {{ type patch; faces ((1 2 6 5)); }}
 sides {{ type patch; faces ((0 1 5 4) (3 7 6 2) (4 5 6 7)); }} ground {{ type wall; faces ((0 3 2 1)); }} );
mergePatchPairs ();""")
    S.sh("blockMesh > log.blockMesh 2>&1; snappyHexMesh -overwrite > log.snappy 2>&1; checkMesh > log.checkMesh 2>&1", case)
    return case


def run_one(tag, level, alpha, canard, params, iters):
    import ext_geom
    nm = f"cvg_{tag}_{level}_a{alpha:g}_c{canard:g}{F._ct()}".replace("-", "m").replace(".", "p"); mname = nm + "_mesh"
    kw = dict(canard=canard)
    if F.CAREA: kw["canard_area"] = F.CAREA
    if F.ELEV: kw["elevon"] = F.ELEV
    stl0 = os.path.join(ROOT, "cad", "revE", f"cfd_{nm}_b.stl"); stl = os.path.join(ROOT, "cad", "revE", f"cfd_{nm}.stl")
    if F.STL: shutil.copy(F.STL, stl0)
    else: ext_geom.build(params, stl0, ("pod", "fpv", "gear", "nose"), **kw)
    rot_stl(stl0, stl, alpha)
    zmin = float(pv.read(stl).bounds[4]); zg = min(-H, zmin - 0.02)   # wheels on ground unless the tail/body gets lower (then 20 mm clearance)
    mc = make_mesh(mname, stl, DX0[level], zg)
    case = L.prep(nm, 0.0, canard, mesh_name=mname)
    for f in ("U", "p", "k", "omega", "nut"):
        pth = os.path.join(case, "0", f); t = open(pth).read()
        bc = "type slip;" if f == "U" else "type zeroGradient;"
        t = t.replace("aircraft {", "ground { %s } aircraft {" % bc, 1); open(pth, "w").write(t)
    S.sh(f"sed -i 's/writeInterval [0-9]*;/writeInterval 100;/; s/purgeWrite [0-9]*;/purgeWrite 8;/' system/controlDict; "
         "sed -i 's/p 1e-5; U 1e-6; \"(k|omega)\" 1e-6;/p 1e-8; U 1e-8; \"(k|omega)\" 1e-8;/' system/fvSolution", case)
    t0 = time.time(); w = L.run(case, iters)
    tl = sorted(float(os.path.basename(d)) for d in glob.glob(os.path.join(case, "processor0", "[1-9]*"))); rows = []
    a = math.radians(alpha); ca, sa = math.cos(a), math.sin(a); piv = np.array([X_MAIN, 0, -H])
    def to_body(v, pos=False):
        v = np.asarray(v, float).copy()
        if pos: v = v - piv
        x, z = v[..., 0].copy(), v[..., 2].copy(); v[..., 0] = x * ca - z * sa; v[..., 2] = x * sa + z * ca
        return v + piv if pos else v
    for t in tl[-5:]:
        S.sh(f"rm -rf VTK; reconstructPar -time {t:g} -fields '(p)' > log.rec 2>&1; foamToVTK -time {t:g} -fields '(p)' -patches '(aircraft)' > log.vtk 2>&1", case)
        f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
        b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
        p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = to_body(np.asarray(b.cell_data["Normals"])); c = to_body(b.cell_centers().points, True)
        Fp = L.RHO * (p * A)[:, None] * n; Ft = Fp.sum(0); M0 = np.cross(c, Fp).sum(0)
        co = S.coefficients(Ft, M0, dict(q=L.Q), alpha, 0.0); co["t"] = t; rows.append(co)
    rec = dict(name=nm, kind="ground_RANS", tag=tag, level=level, alpha=alpha, canard=canard, canard_area=F.CAREA, elevon=F.ELEV, V_kt=F.V_KT, q=L.Q, iters=int(tl[-1]) if tl else 0, wall_s=w,
               cells=S.cells(mc), x_main=X_MAIN, H=H, z_ground=zg, x_cg=S.X_CG_REF)
    for k in ("CL", "CD", "Cm", "CX_b", "CZ_b"):
        v = np.array([r[k] for r in rows]); rec[k] = float(v.mean()); rec[k + "_spread"] = float(np.ptp(v))
    open(DB, "a").write(json.dumps(rec, default=float) + "\n"); shutil.rmtree(case, ignore_errors=True)
    print(nm, "CL %.4f Cm %.4f CD %.4f wall %.0f cells %d" % (rec["CL"], rec["Cm"], rec["CD"], w, rec["cells"]), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--params", default="../../params/ssrc1_revG.json"); ap.add_argument("--tag", default="g0")
    ap.add_argument("--carea", type=float, default=None); ap.add_argument("--elev", type=float, default=0.0); ap.add_argument("--vkt", type=float, default=126.0); ap.add_argument("--stl", default=None); ap.add_argument("--xmain", type=float, default=None)
    ap.add_argument("level"); ap.add_argument("alpha", type=float); ap.add_argument("canard", type=float, nargs="?", default=0.0); a = ap.parse_args()
    F.STL = os.path.abspath(a.stl) if a.stl else None
    if a.xmain: X_MAIN = a.xmain
    F.CAREA = a.carea; F.ELEV = a.elev; F.V_KT = a.vkt; F.U0 = a.vkt * 0.514444; L.U0 = F.U0; L.Q = 0.5 * L.RHO * F.U0 ** 2
    run_one(a.tag, a.level, a.alpha, a.canard, a.params, int(os.environ.get("LS_ITERS", 1200)))
