"""CI-style regeneration check: perturb design parameters, regenerate the master file and every downstream geometry, and assert that
(1) each model changed, (2) each model equals the new master values (OpenVSP read-back, FreeCAD and CadQuery volumes).
    python3 -m ssrc.master.check_regen [--no-vsp] [--no-freecad]     exit code 0 = pass.   Writes models/regen_check.json"""
import copy, json, os, sys, tempfile
import numpy as np
from .interface import resolve
from ..reve import load_E
from ..design import ROOT

def perturb(P):
    P = copy.deepcopy(P); P["wing"]["area"] *= 0.96; P["layout"]["canard"]["area"] *= 1.30; P["vtail"]["area"] *= 0.90; P["layout"]["canard"]["x_le"] += 0.05
    return P

def generate(P, tmp, vsp_on, fc_on, overrides=None):
    from . import gen_cfd
    m = resolve(P, overrides); mp = os.path.join(tmp, "master.json"); json.dump(m, open(mp, "w"))
    r = dict(master={s["name"]: dict(area=s["area_m2"], x_le=s["x_le_root_m"]) for s in m["surfaces"]}, duct_half_angle_deg=m["inlet"]["duct"]["half_angle_deg"],
             duct_void_m3=float(np.trapezoid(*(lambda q: (np.pi*q[q[:, 0] <= m["engine"]["x_face_m"], 1]**2, q[q[:, 0] <= m["engine"]["x_face_m"], 0]))(np.array(m["inlet"]["duct"]["stations"])))))
    r["cfd"] = gen_cfd.build(os.path.join(tmp, "cfd"), m)["component_volume_m3"]
    if fc_on:
        from . import gen_freecad
        f = gen_freecad.build(os.path.join(tmp, "fc"), mp); r["freecad"] = {k.lower(): v for k, v in f["volumes_m3"].items()}; r["freecad_check"] = gen_freecad.check_expressions(os.path.join(tmp, "fc", "ssrc1_revE.FCStd"))
    if vsp_on:
        from . import gen_vsp, analyze_vsp
        from .vspenv import setup
        p, ids = gen_vsp.build(m, os.path.join(tmp, "vsp")); vsp = setup(); vsp.ClearVSPModel(); vsp.ReadVSPFile(p)
        r["vsp"] = {n: {k: v["vsp"] for k, v in d.items()} for n, d in analyze_vsp.readback(vsp, m).items()}
    return r

def run(vsp_on=True, fc_on=True):
    P0 = load_E(); fails = []; res = {}
    with tempfile.TemporaryDirectory() as t0, tempfile.TemporaryDirectory() as t1:
        a = generate(P0, t0, vsp_on, fc_on); b = generate(perturb(P0), t1, vsp_on, fc_on)
    with tempfile.TemporaryDirectory() as t2:
        c = generate(P0, t2, vsp_on, fc_on, overrides={"inlet.diffuser_half_angle_deg": 3.0})       # diffuser option: only the duct and what depends on it may change
    res["baseline"], res["perturbed"], res["diffuser_3deg"] = a, b, c
    if abs(c["duct_half_angle_deg"]-3.0) > 0.01: fails.append("master diffuser half angle %.3f != 3.0" % c["duct_half_angle_deg"])
    if abs(c["duct_void_m3"]/a["duct_void_m3"]-1) < 1e-3: fails.append("duct volume did not change with diffuser angle")
    if fc_on and abs(c["freecad"]["inlet_duct_void"]/a["freecad"]["inlet_duct_void"]-c["duct_void_m3"]/a["duct_void_m3"]) > 0.03: fails.append("FreeCAD duct void did not follow the diffuser change")
    if fc_on and abs(c["freecad"]["wing"]/a["freecad"]["wing"]-1) > 1e-9: fails.append("diffuser change moved the wing")
    if vsp_on and c["vsp"]["InletDuct"]["max_radius_err_m"] > 1e-4: fails.append("OpenVSP duct radius mismatch %.2e m" % c["vsp"]["InletDuct"]["max_radius_err_m"])
    if fc_on:
        for k in ("baseline", "perturbed", "diffuser_3deg"):
            if not res[k]["freecad_check"]["passed"]: fails.append("FreeCAD expression check failed (%s)" % k)
    for n in ("wing", "canard", "fin"):
        ratio = b["master"][n]["area"]/a["master"][n]["area"]
        # CFD / FreeCAD volumes scale with area^1.5 (fixed t/c and AR)  ->  area ratio ** 1.5
        for key in ([("cfd", n)] + ([("freecad", n)] if fc_on else [])):
            got = b[key[0]][key[1]]/a[key[0]][key[1]]; exp = ratio**1.5
            if abs(got/exp-1) > 0.01: fails.append(f"{key[0]} {n}: volume ratio {got:.4f} != expected {exp:.4f}")
        if vsp_on:
            got = b["vsp"][n]["area_m2"]/a["vsp"][n]["area_m2"]
            if abs(got/ratio-1) > 1e-6: fails.append(f"vsp {n}: area ratio {got:.5f} != {ratio:.5f}")
    if vsp_on and abs(b["vsp"]["canard"]["x_le_root_m"]-a["vsp"]["canard"]["x_le_root_m"]-0.05) > 1e-9: fails.append("vsp canard x_le did not move by 0.05 m")
    for n in ("wing", "canard", "fin"):
        if abs(b["master"][n]["area"]-a["master"][n]["area"]) < 1e-12: fails.append(f"master {n} did not change")
    res["failures"] = fails; res["passed"] = not fails
    json.dump(res, open(os.path.join(ROOT, "models", "regen_check.json"), "w"), indent=1)
    return res

if __name__ == "__main__":
    r = run("--no-vsp" not in sys.argv, "--no-freecad" not in sys.argv); print("PASS" if r["passed"] else "FAIL", r["failures"]); sys.exit(0 if r["passed"] else 1)
