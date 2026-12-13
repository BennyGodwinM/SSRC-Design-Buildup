"""Force integration for axisymmetric wedge cases: pressure force per wall patch via foamToVTK + pyvista.
F_x = sum (p - p_inf) n_x A * (360/wedge_deg); n = OpenFOAM patch normal (out of the fluid, into the body)."""
import os, glob, subprocess, numpy as np, pyvista as pv
from .cfd_run import sh
WEDGE = 5.0
def forces(case, p_inf, patches, reconstruct=True):
    if reconstruct:
        sh("rm -rf VTK; reconstructPar -latestTime > log.rec 2>&1; foamToVTK -latestTime -patches '(%s)' > log.vtk 2>&1" % " ".join(patches), case)
    res = {}
    for name in patches:
        f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", name+".vtp")))[-1]
        b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
        p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"])
        res[name] = dict(Fx=float(np.sum((p-p_inf)*n[:, 0]*A)*360/WEDGE), Fr=float(np.sum((p-p_inf)*n[:, 1]*A)), area=float(A.sum()*360/WEDGE), n=int(b.n_cells), p_mean=float(np.sum(p*A)/np.sum(A)))
    return res
