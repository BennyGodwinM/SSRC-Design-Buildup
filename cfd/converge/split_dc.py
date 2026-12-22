"""Component/station pressure-drag split for the CAD G.2 long cases (body radius from the CAD S_body_net csv, plume stand-in and base labelled).
python3 split_dc.py <case_dir_name> <alt_m> <M> [csv]   -> results/splitdc_<case>.json"""
import sys, os, json, glob, numpy as np
from common import S, HERE
import pyvista as pv
def run(case_name, alt, M, csv="/mnt/project-files/cadasm/g2/area_curve_G2_long.csv", L=2.57):
    case = os.path.join(S.CASES, case_name); fs = S.freestream(M, 0.0, 0.0, h=alt)
    ts = sorted(float(os.path.basename(x)) for x in glob.glob(os.path.join(case, "processor0", "[0-9]*")) if float(os.path.basename(x)) > 0); t = ts[-1]
    S.sh(f"rm -rf VTK; reconstructPar -time {t:g} -fields '(p)' > log.rec 2>&1; foamToVTK -time {t:g} -fields '(p)' -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); Ar = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    Dx = ((p - fs["p"]) * Ar) * n[:, 0]
    a_ = np.genfromtxt(csv, delimiter=",", names=True); req = np.sqrt(np.maximum(np.interp(c[:, 0], a_["x_m"], a_["S_body_net_m2"]) / np.pi, 1e-9)); r = np.hypot(c[:, 1], c[:, 2])
    lab = np.full(len(c), "body", dtype=object)
    ex = r > req + 0.004
    lab[ex & (c[:, 0] < 1.2)] = "canard"
    lab[ex & (c[:, 0] >= 1.2)] = "wing"
    lab[ex & (c[:, 0] >= 2.1) & (c[:, 2] > 0.035) & (np.abs(c[:, 1]) > 0.17)] = "fin"
    lab[(c[:, 0] >= L - 0.012)] = "plume"
    lab[(np.abs(c[:, 0] - L) < 0.0015) & (r > 0.036)] = "base"        # annulus between body end and plume exit (airframe)
    out = {"case": case_name, "t": t, "q": fs["q"], "D_total_N": float(Dx.sum()), "by_component_N": {k: float(Dx[lab == k].sum()) for k in ("body", "canard", "wing", "fin", "base", "plume")}, "body_by_x_N": {}}
    bd = lab == "body"
    for lo, hi in ((0, .12), (.12, .25), (.25, 1.10), (1.10, 1.80), (1.80, 2.30), (2.30, 2.56), (2.56, 9)):
        m = bd & (c[:, 0] >= lo) & (c[:, 0] < hi); out["body_by_x_N"][f"{lo}-{hi}"] = float(Dx[m].sum())
    wg = lab == "wing"; out["wing_label_by_x_N"] = {f"{lo:.2f}-{lo+0.1:.2f}": float(Dx[wg & (c[:, 0] >= lo) & (c[:, 0] < lo + 0.1)].sum()) for lo in np.arange(1.5, 2.4, 0.1)}
    out["wing_label_by_y_N"] = {f"|y|{lo:.2f}-{hi:.2f}": float(Dx[wg & (np.abs(c[:, 1]) >= lo) & (np.abs(c[:, 1]) < hi)].sum()) for lo, hi in ((0, 0.081), (0.081, 0.15), (0.15, 0.3))}
    pl = lab == "plume"; out["plume_detail"] = {"side_N": float(Dx[pl & (c[:, 0] < L + 0.59)].sum()), "end_cap_N": float(Dx[pl & (c[:, 0] >= L + 0.59)].sum()), "end_cap_area_cm2": float(Ar[pl & (c[:, 0] >= L + 0.59)].sum() * 1e4 * 1.0)}
    out["cum_body_x"] = np.arange(0, L + 0.05, 0.05).tolist(); out["cum_body_N"] = [float(Dx[bd & (c[:, 0] < x)].sum()) for x in out["cum_body_x"]]
    json.dump(out, open(os.path.join(HERE, "results", f"splitdc_{case_name}.json"), "w"), indent=1); S.shutil.rmtree(os.path.join(case, "VTK"), ignore_errors=True); return out
if __name__ == "__main__":
    o = run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), *(sys.argv[4:5])); print(o["case"], "%.1f" % o["D_total_N"], {k: round(v, 1) for k, v in o["by_component_N"].items()}, {k: round(v, 1) for k, v in o["body_by_x_N"].items()}, o["plume_detail"])
