"""Isolated all-moving canard 3-D Euler CFD (OpenFOAM rhoCentralFoam): panel loads, centre of pressure and hinge moments vs Mach.
python3 -m ssrc.canard_act.cfd <Mach> <alpha_deg> [t_end]  -> analysis/canard/cfd_canard.json
Both panels, flat plate incidence = alpha (the all-moving surface sees body upwash + deflection as one effective angle)."""
import os, sys, json, glob, time, numpy as np
from .. import export_openfoam as xo, cfd_run
from ..design import ROOT
from ..reve import load_E, canard_surface
from ..atmos import isa

def stl(path):
    import cadquery as cq
    from ..export_cad import surface_solid
    cq.exporters.export(surface_solid(canard_surface(load_E()), 0), path, tolerance=0.0004, angularTolerance=0.05); return path

def forces(case, t, pinf):
    import pyvista as pv
    tt = f"{t:g}"
    cfd_run.sh(f"rm -rf VTK; reconstructPar -time {tt} > log.rec 2>&1; foamToVTK -time {tt} -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    F = (p-pinf)[:, None]*n*A[:, None]
    return F, c

def run(M, alpha, t_end=0.006, level=(2, 4), dx0=0.04, tag=None):
    tag = tag or f"canard_M{int(round(M*100)):03d}_a{int(alpha)}"
    sp = os.path.join(ROOT, "cfd", "stl"); os.makedirs(sp, exist_ok=True); s = stl(os.path.join(sp, "canard_only.stl"))
    case, info = xo.make(M=M, name=tag, stl=s, bbox=(0.0, 1.6, 0.8, 0.8), level=level, dx0=dx0, loc=(0.3, 0.3, 0.3))
    ar = np.radians(alpha); U = info["U"]
    pth = os.path.join(case, "0", "U"); txt = open(pth).read().replace(f"({U} 0 0)", f"({U*np.cos(ar):.4f} 0 {U*np.sin(ar):.4f})"); open(pth, "w").write(txt)
    t0 = time.time(); cfd_run.sh("blockMesh > log.blockMesh 2>&1; snappyHexMesh -overwrite > log.snappy 2>&1; checkMesh > log.checkMesh 2>&1", case)
    return case, info

if __name__ == "__main__":
    M = float(sys.argv[1]); alpha = float(sys.argv[2]); t_end = float(sys.argv[3]) if len(sys.argv) > 3 else 0.006
    lv = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    case, info = run(M, alpha, t_end, level=(lv-1, lv+1) if lv == 2 else (lv-1, lv+2) if False else (1, 3) if lv == 1 else (lv, lv+2), tag=f"canard_M{int(round(M*100)):03d}_a{int(alpha)}_L{lv}"); print(case, info)
    print(cfd_run.sh("tail -n 12 log.checkMesh; grep -c . constant/polyMesh/owner | head -1", case).stdout)

def post(case, M, alpha, h=3000.0, t=None):
    """Panel (y>0) normal force, centre of pressure (x from root LE, y) and chordwise-mean quantities from the latest pressure field."""
    from ..reve import load_E, canard_surface
    T, p, rho, a, mu = isa(h); q = 0.5*float(rho)*(M*float(a))**2; can = canard_surface(load_E())
    t = t or cfd_run.latest(case); F, c = forces(case, t, float(p)); ar = np.radians(alpha)
    # force normal to the flat-plate chord (body z axis; panel at incidence alpha => lift ~ Fz cos a - Fx sin a); use z-force and x-force
    m = c[:, 1] > 0
    Fz = F[m, 2]; Fx = F[m, 0]; x = c[m, 0]-can["x_le"]; y = c[m, 1]
    Nz = Fz.sum(); xcp = (x*Fz).sum()/Nz; ycp = (y*Fz).sum()/Nz
    S2 = can["area"]/2; CNa = Nz/(q*S2*ar)
    return dict(M=M, alpha_deg=alpha, h=h, q=float(q), t=float(t), N_panel=float(Nz), CN_alpha_per_rad=float(CNa), xcp_m=float(xcp), xcp_over_cr=float(xcp/can["cr"]), xcp_over_mac=float(xcp/can["mac"]), ycp_m=float(ycp), ycp_over_semi=float(ycp/can["semi"]), M_hinge_LE=float((x*Fz).sum()), drag_x=float(Fx.sum()))
