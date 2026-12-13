"""Force on the fin of a fin-on-cylinder case: pressure x-force over surface cells outside the cylinder. python3 -m ssrc.fin_post <case> t1 t2 ..."""
import glob, os, sys, numpy as np, pyvista as pv
from .cfd_run import sh
PINF = 70108.52557600716
def fin_force(case, t, rcyl=0.12, pinf=PINF):
    sh(f"rm -rf VTK; reconstructPar -time {t} > log.rec 2>&1; foamToVTK -time {t} -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    fx = (p-pinf)*n[:, 0]*A; r = np.hypot(c[:, 1], c[:, 2]); ex = r > rcyl+0.003
    return dict(t=t, fin_N=float(fx[ex].sum()), cyl_N=float(fx[~ex].sum()), n_cells=int(b.n_cells), n_fin=int(ex.sum()))
if __name__ == "__main__":
    for t in sys.argv[2:]: print(fin_force(sys.argv[1], t))
