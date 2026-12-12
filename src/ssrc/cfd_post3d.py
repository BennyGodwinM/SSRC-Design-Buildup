import glob, os, sys, numpy as np, pyvista as pv
from .cfd_run import sh
PINF = 70108.52557600716
def f3d(case, t, patch="aircraft"):
    sh(f"rm -rf VTK; reconstructPar -time {t} > log.rec 2>&1; foamToVTK -time {t} -patches '({patch})' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", patch+".vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    F = [float(np.sum((p-PINF)*n[:, i]*A)) for i in range(3)]
    # split: fuselage (r<0.14 about x axis, within body radius) vs lifting surfaces
    r = np.hypot(c[:, 1], c[:, 2]); rb = np.interp(c[:, 0], [0, 2.8], [0.2, 0.2])
    return F, int(b.n_cells)
if __name__ == "__main__":
    case = sys.argv[1]
    for t in sys.argv[2:]: print(t, f3d(case, t))
