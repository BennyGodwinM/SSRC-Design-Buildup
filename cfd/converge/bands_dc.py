"""Face-group split of the hot band (x 1.90-2.00 m, |y| 0.08-0.15 m) for a finished gear case:  python3 bands_dc.py <case> <alt> <M>
Groups on wing-labelled faces: fairing (z below the baseline wing lower surface by 1.5 mm), wing_LE (within 50 mm aft of the LE line, not fairing), wing_lower, wing_upper. Sums of (p-pinf) A n_x (drag, N)."""
import sys, os, glob, numpy as np, pyvista as pv
from common import S
def run(case_name, alt, M, x0=1.90, x1=2.00, y0=0.08, y1=0.15):
    case = os.path.join(S.CASES, case_name); fs = S.freestream(M, 0.0, 0.0, h=alt)
    t = sorted(float(os.path.basename(x)) for x in glob.glob(os.path.join(case, "processor0", "[0-9]*")) if float(os.path.basename(x)) > 0)[-1]
    S.sh(f"rm -rf VTK; reconstructPar -time {t:g} -fields '(p)' > log.rec 2>&1; foamToVTK -time {t:g} -fields '(p)' -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    Dx = (p - fs["p"]) * A * n[:, 0]; ay = np.abs(c[:, 1])
    le = 1.6745 + (2.2513 - 1.6745) / 0.2828 * ay; ch = 0.6428 - (0.6428 - 0.0660) * ay / 0.2828; xi = np.clip((c[:, 0] - le) / ch, 0, 1); h = 2 * 0.04 * ch * xi * (1 - xi)
    m = (c[:, 0] >= x0) & (c[:, 0] < x1) & (ay >= y0) & (ay < y1) & (np.hypot(c[:, 1], c[:, 2]) > 0.06)
    fair = m & (c[:, 2] < -h - 0.0015); rest = m & ~fair
    out = {"fairing": fair, "wing_LE": rest & (c[:, 0] < le + 0.05), "wing_lower": rest & (c[:, 0] >= le + 0.05) & (c[:, 2] < 0), "wing_upper": rest & (c[:, 0] >= le + 0.05) & (c[:, 2] >= 0)}
    res = {k: (round(float(Dx[v].sum()), 1), round(float(A[v].sum() * 1e4), 1)) for k, v in out.items()}
    S.shutil.rmtree(os.path.join(case, "VTK"), ignore_errors=True); return res
if __name__ == "__main__":
    print(sys.argv[1], run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3])))
