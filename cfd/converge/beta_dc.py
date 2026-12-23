"""Sideslip analysis of a finished case (pressure forces only).  python3 beta_dc.py <case> <alt_m> <M> <beta_deg> <fin: tip|dorsal>
Body axes x aft, y right, z up; beta > 0 = wind from the right (flow -y).  Cn_beta positive = stable (nose turns into the wind), moments about x_cg 2.0066 m, Sref 0.25 m2, b 0.6325 m.
Fin root bending = |sum Fy (z - z_root)| over the fin faces (root z = 0 tip fin, 0.055 m dorsal, the buried root station)."""
import sys, os, json, glob, numpy as np
from common import S, HERE
import pyvista as pv
XCG, SREF, BREF = 2.0066, 0.25, 0.6325
def run(case_name, alt, M, beta, fin):
    case = os.path.join(S.CASES, case_name); fs = S.freestream(M, 0.0, beta, h=alt)
    t = sorted(float(os.path.basename(x)) for x in glob.glob(os.path.join(case, "processor0", "[0-9]*")) if float(os.path.basename(x)) > 0)[-1]
    S.sh(f"rm -rf VTK; reconstructPar -time {t:g} -fields '(p)' > log.rec 2>&1; foamToVTK -time {t:g} -fields '(p)' -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    F = ((p - fs["p"]) * A)[:, None] * n            # force on the aircraft (same sign convention as split.py: x = drag)
    pl = c[:, 0] >= 2.57 - 0.012                    # plume stand-in surfaces excluded (jet, not airframe)
    if fin == "tip": fm = [(c[:, 1] > 0.17) & (c[:, 2] > 0.035) & (c[:, 0] > 2.0), (c[:, 1] < -0.17) & (c[:, 2] > 0.035) & (c[:, 0] > 2.0)]; zr = 0.0
    else: fm = [(np.abs(c[:, 1]) < 0.03) & (c[:, 2] > 0.08) & (c[:, 0] > 1.8) & (c[:, 0] < 2.45)]; zr = 0.055
    air = ~pl; qS = fs["q"] * SREF; br = np.radians(beta)
    Mz = lambda m: float(np.sum((c[m, 0] - XCG) * F[m, 1] - c[m, 1] * F[m, 0]))
    out = {"case": case_name, "beta": beta, "q": fs["q"], "Fy_airframe_N": float(F[air, 1].sum()), "Mz_airframe_Nm": Mz(air), "CY_beta_per_rad": float(F[air, 1].sum() / qS / br),
           "Cn_beta_per_rad_stable_positive": float(-Mz(air) / (qS * BREF) / br), "Mx_roll_airframe_Nm": float(np.sum(c[air, 1] * F[air, 2] - c[air, 2] * F[air, 1])), "fins": []}
    for m in fm:
        out["fins"].append({"Fy_N": float(F[m, 1].sum()), "Mz_Nm": Mz(m), "Cn_beta_contrib_per_rad": float(-Mz(m) / (qS * BREF) / br), "root_bending_Nm": float(abs(np.sum(F[m, 1] * (c[m, 2] - zr)))), "area_cm2": float(A[m].sum() * 1e4)})
    json.dump(out, open(os.path.join(HERE, "results", f"beta_{case_name}.json"), "w"), indent=1); S.shutil.rmtree(os.path.join(case, "VTK"), ignore_errors=True); return out
if __name__ == "__main__":
    o = run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]); print(json.dumps(o, indent=1))
