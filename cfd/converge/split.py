"""Pressure-drag split by component and by x for a finished CFD case.  python3 split.py <case_dir_name> <params.json> <alt_m> [time]
Writes results/split_<case>.json: drag N by component (nose body x<0.4 / mid body / aft body / canard / wing / tip fins), cumulative body drag vs x (0.05 m bins), drag over the nose-ramp window 0.12-0.25 m."""
import sys, os, json, glob, numpy as np
from common import S, ROOT, HERE
import pyvista as pv
from ssrc.design import Design
from ssrc.aero import Aero

def split(case_name, params, alt, t=None, xbin=0.05):
    case = os.path.join(S.CASES, case_name); P = json.load(open(params)); d = Design(P); A = Aero(d, h=alt)
    S.H = alt; S.freestream.__defaults__ = (alt,); fs = S.freestream(float(case_name.split("_M")[1][:3]) / 100 if False else 1.0, 0, 0)
    return case, d, A

def run(case_name, params, alt, M, t=None, xbin=0.05):
    case = os.path.join(S.CASES, case_name); P = json.load(open(params)); d = Design(P); A = Aero(d, h=alt)
    fs = S.freestream(M, 0.0, 0.0, h=alt)
    ts = sorted(float(os.path.basename(x)) for x in glob.glob(os.path.join(case, "processor0", "[0-9]*")) if float(os.path.basename(x)) > 0)
    t = t or ts[-1]
    S.sh(f"rm -rf VTK; reconstructPar -time {t:g} -fields '(p)' > log.rec 2>&1; foamToVTK -time {t:g} -fields '(p)' -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); Ar = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    dF = ((p - fs["p"]) * Ar)[:, None] * n; Dx = dF[:, 0]                 # alpha 0: drag = force along +x (flow runs towards +x)
    S_net = np.asarray(A.S_net_closed); req = np.sqrt(np.maximum(np.interp(c[:, 0], d.x, S_net) / np.pi, 1e-9)); r = np.hypot(c[:, 1], c[:, 2])
    ex = r > req + 0.004
    lab = np.full(len(c), "body", dtype=object)
    lab[ex & (np.abs(c[:, 1]) < 0.19) & (c[:, 0] < d.wing["x_le"] - 0.02)] = "canard"
    lab[ex & (c[:, 0] >= d.wing["x_le"] - 0.02)] = "wing"
    lab[ex & (c[:, 0] >= d.wing["x_le"] - 0.02) & (np.abs(c[:, 2]) > 0.035)] = "tipfin"
    out = {"case": case_name, "t": t, "q": fs["q"], "D_total_N": float(Dx.sum()), "by_component_N": {}, "body_by_x_N": {}}
    for nm in ("body", "canard", "wing", "tipfin"): out["by_component_N"][nm] = float(Dx[lab == nm].sum())
    bd = lab == "body"
    for lo, hi, nm in ((0, 0.12, "nose x<0.12"), (0.12, 0.25, "ramp 0.12-0.25"), (0.25, 0.60, "0.25-0.60"), (0.60, 1.10, "0.60-1.10"), (1.10, 1.80, "1.10-1.80"), (1.80, d.L + 0.01, "aft 1.80-L")):
        m = bd & (c[:, 0] >= lo) & (c[:, 0] < hi); out["body_by_x_N"][nm] = float(Dx[m].sum())
    nx = n[:, 0]; flat = np.abs(nx) > 0.9
    fn = bd & flat & (c[:, 0] < 0.03); fa = bd & flat & (c[:, 0] > d.L - 0.06); sa = bd & (c[:, 0] >= 1.80) & ~fa; sn = bd & (c[:, 0] < 0.12) & ~fn
    out["faces"] = {"nose_flat_face_N": float(Dx[fn].sum()), "nose_flat_face_area_cm2": float(Ar[fn].sum() * 1e4), "nose_rest_x<0.12_N": float(Dx[sn].sum()),
                    "aft_flat_disc_N": float(Dx[fa].sum()), "aft_flat_disc_area_cm2": float(Ar[fa].sum() * 1e4), "aft_sidewall_x>=1.80_N": float(Dx[sa].sum()),
                    "aft_disc_at_ambient_N": 0.0, "mean_p_on_nose_face_over_pinf": float(np.sum(p[fn] * Ar[fn]) / max(Ar[fn].sum(), 1e-12) / fs["p"]) if fn.any() else None,
                    "mean_p_on_aft_disc_over_pinf": float(np.sum(p[fa] * Ar[fa]) / max(Ar[fa].sum(), 1e-12) / fs["p"]) if fa.any() else None}
    out["D_total_excl_flat_faces_N"] = float(Dx.sum() - Dx[fn].sum() - Dx[fa].sum())
    xs = np.arange(0, d.L + xbin, xbin); out["cum_body_x"] = xs.tolist(); out["cum_body_N"] = [float(Dx[bd & (c[:, 0] < x)].sum()) for x in xs]
    json.dump(out, open(os.path.join(HERE, "results", f"split_{case_name}.json"), "w"), indent=1)
    S.shutil.rmtree(os.path.join(case, "VTK"), ignore_errors=True)
    return out

if __name__ == "__main__":
    o = run(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]) if len(sys.argv) > 5 else None)
    print(o["case"], "total %.1f N" % o["D_total_N"], {k: round(v, 1) for k, v in o["by_component_N"].items()}, {k: round(v, 1) for k, v in o["body_by_x_N"].items()}, {k: (round(v, 2) if v is not None else None) for k, v in o["faces"].items()}, "excl flat faces %.1f" % o["D_total_excl_flat_faces_N"])
