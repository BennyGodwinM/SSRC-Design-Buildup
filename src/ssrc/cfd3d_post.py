"""Component split of the pressure force on the full aircraft (x-force, N): body (r <= body radius + 4 mm), fin, wing+htail (outboard of body)."""
import glob, os, numpy as np, pyvista as pv
from .cfd_run import sh, latest
from .design import Design
PINF = 70108.52557600716
def components(case, t=None, pinf=PINF):
    d = Design(); t = t or latest(case); tt = f"{t:g}"
    sh(f"rm -rf VTK; reconstructPar -time {tt} > log.rec 2>&1; foamToVTK -time {tt} -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    fx = (p-pinf)*n[:, 0]*A; r = np.hypot(c[:, 1], c[:, 2]); rb = np.interp(c[:, 0], d.x, d.r)
    ex = r > rb+0.004; fin = ex & (c[:, 2] > np.abs(c[:, 1])); hor = ex & ~fin
    aft = c[:, 0] > 2.2
    return dict(t=t, total_N=float(fx.sum()), body_N=float(fx[~ex].sum()), body_aft_N=float(fx[~ex & aft].sum()), fin_N=float(fx[fin].sum()), horiz_N=float(fx[hor].sum()), n_cells=int(b.n_cells))
if __name__ == "__main__":
    import sys; print(components(sys.argv[1]))
