"""Rev E fin workstream: 3-D Euler CFD at sideslip beta = 3 deg, M1.1, 3 km (same mesh settings as revE_a3).
Gives the supersonic Cn_beta / Cy_beta of the whole aircraft, the fin's share, and the body's (destabilising) share, to replace the
Munk/strip-theory model value (which for pitch overstated stability, see analysis/revE_cfd_alpha.json).
Run from repo root:  PYTHONPATH=src python3 fin/cfd_beta.py <tag> [beta_deg] [t_end]   -> fin/results/cfd_beta.json"""
import os, sys, json, time, glob, numpy as np, pyvista as pv
from ssrc import export_openfoam as xo, cfd_run
from ssrc.reve import load_E, RevE
from ssrc.atmos import isa
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PINF = 70108.52557600716
STL = os.path.join(ROOT, "cad", "revE", "revE_cfd_equivalent.stl")

def run(tag, beta, t_end=0.020, M=1.1):
    case, info = xo.make(M=M, name=tag, stl=STL); U = info["U"]; b = np.radians(beta)
    pth = os.path.join(case, "0", "U"); txt = open(pth).read()
    txt = txt.replace(f"({U} 0 0)", f"({U*np.cos(b):.4f} {-U*np.sin(b):.4f} 0)"); open(pth, "w").write(txt)
    t0 = time.time(); sh = cfd_run.sh
    sh("blockMesh > log.blockMesh 2>&1; snappyHexMesh -overwrite > log.snappy 2>&1; checkMesh > log.checkMesh 2>&1", case)
    for tt, sch in ((0.006, "first"), (t_end, "second")):
        while cfd_run.latest(case) < tt-1e-9:
            before = cfd_run.latest(case); cfd_run.advance(case, tt, sch, 3000, co=None)
            if cfd_run.latest(case) <= before: break
    return case, info, time.time()-t0

def analyse(tag, case, beta, M=1.1):
    P = load_E(); R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); d = R.d; xcg = R.ms["x_cg"]; S, bw = d.wing["area"], d.wing["span"]
    T, p, rho, a, mu = isa(3000.0); q = 0.5*float(rho)*(M*float(a))**2
    t = cfd_run.latest(case); tt = f"{t:g}"
    cfd_run.sh(f"rm -rf VTK; reconstructPar -time {tt} > log.rec 2>&1; foamToVTK -time {tt} -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    m = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    pr = np.asarray(m.cell_data["p"]); A = np.asarray(m.cell_data["Area"]); n = np.asarray(m.cell_data["Normals"]); c = m.cell_centers().points
    F = -(pr-PINF)[:, None]*n*A[:, None] if False else (pr-PINF)[:, None]*n*A[:, None]   # same sign convention as reve_cfd_alpha.forces
    rb = np.interp(c[:, 0], d.x, d.r); fin = (c[:, 2] > rb+0.004) & (np.abs(c[:, 1]) < 0.05) & (c[:, 0] > 1.9)
    br = np.radians(beta)
    def coef(mask):
        Fy = F[mask, 1].sum(); Nz = ((c[mask, 0]-xcg)*F[mask, 1]-c[mask, 1]*F[mask, 0]).sum()
        return dict(Fy_N=float(Fy), N_Nm=float(-Nz), Cy_b=float(Fy/(q*S*br)), Cn_b=float(-Nz/(q*S*bw*br)))
    allm = np.ones(len(c), bool)
    return dict(tag=tag, beta=beta, M=M, t=t, x_cg=float(xcg), total=coef(allm), fin=coef(fin), rest=coef(~fin), q=float(q), S=S, b=bw,
                note="Euler, pressure forces only. Sign: Cn_b > 0 stable; fin = surface cells above body envelope, |y|<0.05, x>1.9 m")

if __name__ == "__main__":
    tag = sys.argv[1]; beta = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0; te = float(sys.argv[3]) if len(sys.argv) > 3 else 0.020
    case, info, wall = run(tag, beta, te); res = analyse(tag, case, beta); res["wall_s"] = wall
    os.makedirs(os.path.join(ROOT, "fin", "results"), exist_ok=True); db = os.path.join(ROOT, "fin", "results", "cfd_beta.json")
    rows = json.load(open(db)) if os.path.exists(db) else []; rows = [r for r in rows if r["tag"] != tag]+[res]
    json.dump(rows, open(db, "w"), indent=1); print(res, flush=True)
