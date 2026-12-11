"""Driver + post for the axisymmetric open-inlet study. Usage: python3 -m ssrc.cfd_axi_study <case> <t_end> [wall]"""
import sys, json, numpy as np, glob, os, pyvista as pv
from . import cfd_run as R, cfd_post as P
PINF = 70108.52557600716
def mdot_face(case, patch="engineface"):
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", patch+".vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False)
    A = np.asarray(b.cell_data["Area"])*72; rho = np.asarray(b.cell_data["rho"]); U = np.asarray(b.cell_data["U"])[:, 0]
    return float(np.sum(rho*U*A)), float(np.sum(np.asarray(b.cell_data["p"])*A)/A.sum())
def report(case, jet=True):
    pat = ["lip", "body", "duct", "base", "engineface"] + (["jet"] if jet else [])
    r = P.forces(case, PINF, pat)
    m, pf = mdot_face(case)
    return r, m, pf
if __name__ == "__main__":
    case = sys.argv[1]; t_end = float(sys.argv[2]); wall = float(sys.argv[3]) if len(sys.argv) > 3 else 500
    tl = R.latest(case)
    if tl < 0.004: R.advance(case, 0.004, "first", 120)
    tl = R.advance(case, t_end, "second", wall)
    if tl >= t_end-1e-9:
        r, m, pf = report(case); print(json.dumps(dict(t=tl, forces={k: round(v["Fx"], 1) for k, v in r.items()}, mdot_face=round(m, 3), p_face=round(pf, 0)), indent=0))
