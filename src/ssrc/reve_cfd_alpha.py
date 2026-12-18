"""Supersonic stability check by CFD: Rev E (and Rev E without the canard) at M1.1, 3 km, alpha = 3 deg, 3-D Euler (same mesh settings as revE_L3).
Returns CL_alpha, neutral point, static margin at the dash CG and the wing lift in the canard's wake (eta_w) -- the supersonic counterpart of the subsonic VLM.
python3 -m ssrc.reve_cfd_alpha <tag> <stl> [alpha_deg]  -> analysis/revE_cfd_alpha.json"""
import os, sys, json, time, glob, numpy as np, pyvista as pv
from . import export_openfoam as xo, cfd_run
from .design import ROOT, Design
from .reve import load_E, RevE
from .atmos import isa
PINF = 70108.52557600716

def forces(case, alpha, t=None):
    t = t or cfd_run.latest(case); tt = f"{t:g}"
    cfd_run.sh(f"rm -rf VTK; reconstructPar -time {tt} > log.rec 2>&1; foamToVTK -time {tt} -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    F = (p-PINF)[:, None]*n*A[:, None]; return dict(t=t, Fx=F[:, 0], Fz=F[:, 2], x=c[:, 0], y=c[:, 1], z=c[:, 2], r=np.hypot(c[:, 1], c[:, 2]))

def run(tag, stl, alpha=3.0, M=1.1, t_end=0.020):
    case, info = xo.make(M=M, name=tag, stl=stl)
    ar = np.radians(alpha); U = info["U"]
    for fld in ("U",):
        pth = os.path.join(case, "0", fld); txt = open(pth).read(); txt = txt.replace(f"({U} 0 0)", f"({U*np.cos(ar):.4f} 0 {U*np.sin(ar):.4f})"); open(pth, "w").write(txt)
    t0 = time.time(); sh = cfd_run.sh
    sh("blockMesh > log.blockMesh 2>&1; snappyHexMesh -overwrite > log.snappy 2>&1; checkMesh > log.checkMesh 2>&1", case)
    cfd_run.advance(case, 0.006, "first", 7000); cfd_run.advance(case, t_end, "second", 20000)
    return case, info, time.time()-t0

def analyse(tag, case, alpha, P=None):
    P = P or load_E(); R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); d = R.d; xcg = R.ms["x_cg"]; mac = d.wing["mac"]; S = d.wing["area"]
    T, p, rho, a, mu = isa(3000.0); q = 0.5*float(rho)*(1.1*float(a))**2
    f = forces(case, alpha); L = f["Fz"].sum(); Mnu = ((xcg-f["x"])*f["Fz"]).sum()
    ex = f["r"] > np.interp(f["x"], d.x, d.r)+0.004; wing = ex & (np.abs(f["y"]) > np.abs(f["z"])) & (f["x"] > 1.5); can = ex & (f["x"] < 1.5)
    ar = np.radians(alpha); out = dict(tag=tag, alpha=alpha, L_N=float(L), CLa=float(L/(q*S*ar)), dM_dalpha=float(Mnu/ar), x_np=float(xcg-Mnu/L) if abs(L) > 1e-6 else None,
                                       SM_pct=float(100*((xcg-Mnu/L)-xcg)/mac) if abs(L) > 1e-6 else None, L_wing_N=float(f["Fz"][wing].sum()), L_canard_N=float(f["Fz"][can].sum()), L_body_N=float(f["Fz"][~ex].sum()), x_cg=float(xcg), mac=float(mac), q=float(q), t=f["t"])
    return out

if __name__ == "__main__":
    tag, stl = sys.argv[1], os.path.abspath(sys.argv[2]); alpha = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
    case, info, wall = run(tag, stl, alpha); res = analyse(tag, case, alpha); res["wall_s"] = wall
    db = os.path.join(ROOT, "analysis", "revE_cfd_alpha.json"); rows = json.load(open(db)) if os.path.exists(db) else []
    rows = [r for r in rows if r["tag"] != tag]+[res]; json.dump(rows, open(db, "w"), indent=1, default=float); print(res, flush=True)
