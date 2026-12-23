"""Convergence-study driver.  python3 run.py [--params P] [--tag T] <stage> [args]
stages:  geom | mesh <coarse|medium|fine> | base <M> <level> [t_end] | all (transonic study) """
import sys, os, json, argparse
from common import *
ap = argparse.ArgumentParser(); ap.add_argument("--params", default=os.path.join(ROOT, "params", "ssrc1_revE.json")); ap.add_argument("--tag", default="e6")
ap.add_argument("stage"); ap.add_argument("--base-cfg", default="clean"); ap.add_argument("--alt", type=float, default=3000.0); ap.add_argument("--src-alt", type=float, default=None); ap.add_argument("--level", default="medium"); ap.add_argument("--body-csv", default=None); ap.add_argument("--base-tag", default=None); ap.add_argument("rest", nargs="*"); a = ap.parse_args()
tag = a.tag
S.DB = os.path.join(HERE, "results", "runs_dragcut.jsonl")      # drag-cut thread keeps its own database (PR #86's runs.jsonl untouched)
S.H = a.alt; S.freestream.__defaults__ = (a.alt,)      # altitude of the freestream (default 3 km)
def done(nm): return os.path.exists(S.DB) and any(json.loads(l)["name"] == nm for l in open(S.DB))
def mesh_dir(lv): return os.path.join(S.CASES, f"cv_{tag}_{lv}")
def mesh(lv):
    stl = os.path.join(ROOT, "cad", "revE", f"cfd_cv_{tag}.stl")
    if not os.path.exists(stl): build_geometry(a.params, tag)
    if os.path.exists(os.path.join(mesh_dir(lv), "constant", "polyMesh", "points")): return mesh_dir(lv)
    return S.make_mesh(f"cv_{tag}_{lv}", stl, dx0=DX0[lv])
def base(M, lv, t_end=0.056):
    nm = f"cv_{tag}_{lv}_M{int(round(M*100)):03d}_a0"
    if done(nm): return
    mc = mesh(lv); case, t = S.run_baseline(mc, nm + "_base", M)
    S.set_ctl(case, t_end, 0.004, start="latestTime", maxco=0.4); S.sh("sed -i 's/purgeWrite [0-9]*;/purgeWrite 6;/' system/controlDict", case); S.mpirun(case)
    r = S.post(case, nm, M, 0, 0, wall_s=t, extra=dict(level=lv, cells=S.cells(mesh_dir(lv)), dx0=DX0[lv], tag=tag), ntimes=5)
    print(nm, "CD %.5f spread %.5f cells %d" % (r["CD"], r["CD_spread"], r["cells"]), flush=True)
# ---------------- F.1 configurations (clean airframe + external items) at the medium mesh
CFG = {"clean": (), "g2c_ctl": ("cad_wing", "cad_canard", "cad_fin", "plume"),
       "dc_dorsal": ("cad_wing", "cad_canard", "dc_dorsal:45:0.03", "plume"),
       "dc_plumeC": ("cad_wing", "cad_canard", "cad_fin", "plumeC"),
       "dc_nosepoint": ("cad_wing", "cad_canard", "cad_fin", "plumeC"),
       "dc_plumeX": ("cad_wing", "cad_canard", "cad_fin", "plumeX"),
       "dc_plumeD": ("cad_wing", "cad_canard", "cad_fin", "plumeD"),
       "dc_fin235": ("cad_wing", "cad_canard", "dc_fin:0.03:0.03:45:0.235:0.178:0.071", "plume"),
       "dc_fin235s": ("cad_wing", "cad_canard", "dc_fin:0.03:0.03:18.1:0.235:0.178:0.071", "plume"),
       "dc_gear_d": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d", "plume"),
       "dc_gear_c": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_c", "plume"),
       "dc_gear_d2": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d2", "plume"),
       "dc_gear_d3": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3", "plume"),
       "dc_gear_d3b": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3b", "plume"),
       "dc_gear_d3bT": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3b", "plume"),
       "dc_gear_d3c": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3c", "plume"),
       "dc_gear_d3cT": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3c", "plume"),
       "dc_gear_d3d": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3d", "plume"),
       "dc_gear_d3g": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3g", "plume"),
       "dc_gear_c2": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_c2", "plume"),
       "dc_gear_c2b": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_c2b", "plume"),
       "dc_gear_c3b": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_c3b", "plume"),
       "dc_gear_d3h": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3h", "plume"),
       "dc_gear_d3i": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3i", "plume"),
       "dc_gear_d3h2": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3h2", "plume"),
       "dc_gear_d3h3": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3h3", "plume"),
       "dc_gear_d3h4": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3h4", "plume"),
       "dc_gear_d3h5": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3h5", "plume"),
       "dc_gear_d3h6": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3e", "plume"),
       "dc_gear_d3h7": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3e", "plume"),
       "dc_gear_d3h8": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3e", "plume"),
       "dc_gear_d3h6b": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3e", "plume"),
       "dc_gear_d3h7b": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3e", "plume"),
       "dc_gear_d3h8b": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3e", "plume"),
       "dc_gear_d3e": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3e", "plume"),
       "dc_gear_d3f": ("cad_wing", "cad_canard", "cad_fin", "cad_gear_d3f", "plume"),
       "dc_ref": ("dc_wing:0.04:0.04", "dc_canard:0.04:0.04", "dc_fin:0.03:0.03", "plume"),
       "dc_t75": ("dc_wing:0.03:0.03", "dc_canard:0.03:0.03", "dc_fin:0.0225:0.0225", "plume"),
       "dc_t75o": ("dc_wing:0.04:0.025", "dc_canard:0.04:0.025", "dc_fin:0.03:0.01875", "plume"),
       "dc_fil20": ("dc_wing:0.04:0.04", "dc_canard:0.04:0.04", "dc_fin:0.03:0.03", "dc_fillet:20", "plume"),
       "dc_fin40": ("dc_wing:0.04:0.04", "dc_canard:0.04:0.04", "dc_fin:0.03:0.03:40", "plume"),
 "g2c_fin40": ("cad_wing", "cad_canard", "swfin:40", "plume"), "g2c_fin45": ("cad_wing", "cad_canard", "swfin:45", "plume"), "g2c_t75": ("cad_wing:t0.75", "cad_canard:t0.75", "cad_fin:t0.75", "plume"), "g2c": ("cad_wing", "cad_canard", "cad_fin", "plume"), "g2c_gearJ": ("cad_wing", "cad_canard", "cad_fin", "plume", "gearJ"), "g2c_gear": ("cad_wing", "cad_canard", "cad_fin", "plume", "cad_gear"), "g2c_spine": ("cad_wing", "cad_canard", "cad_fin", "plume", "cad_spine"), "g2c_nose": ("cad_wing", "cad_canard", "cad_fin", "plume", "cad_nose"), "g2c_chute": ("cad_wing", "cad_canard", "cad_fin", "plume", "cad_chute"), "g2c_all": ("cad_wing", "cad_canard", "cad_fin", "plume", "cad_spine", "cad_nose", "cad_gear"), "g2long": ("plume",), "tailR": ("tailR",), "bodyonly": ("bodyonly",), "smooth": ("bm_smooth",), "smoothwaist": ("bm_smoothwaist",), "swell15": ("bprime15",), "bprime20": ("bprime20", "fpv2"), "tailA": ("tailA",), "tailAj": ("tailAj",), "tailB": ("tailB",), "tailBj": ("tailBj",), "bprime": ("bprime", "fpv2"), "aprime": ("aprime", "fpv2"), "gear2": ("gear2",), "g0all_b": ("bprime", "gear2", "fpv2"), "g0all_a": ("aprime", "gear2", "fpv2"), "all": ("pod", "fpv", "gear", "nose") + (("chute",) if tag.startswith("f2") else ()), "chute": ("chute",), "pod": ("pod",), "fpv": ("fpv",), "gear": ("gear",), "nose": ("nose",)}
if tag.startswith("g2c"): CFG["clean"] = CFG["g2c"]      # CAD G.2 airframe (body + wing + canard + up fins + reheat-on plume stand-in)
def cfg_stl(cfg, **kw):
    import ext_geom
    ex = "_".join(f"{k}{v:g}" for k, v in sorted(kw.items()))
    out = os.path.join(ROOT, "cad", "revE", f"cfd_cv_{tag}_{cfg}{('_'+ex) if ex else ''}.stl")
    if not os.path.exists(out): ext_geom.build(a.params, out, CFG[cfg], body_csv=a.body_csv, **kw)
    return out
def fbase(M):                 # clean-airframe baseline (mesh from the clean geometry)
    nm = f"cv_{tag}_clean_M{int(round(M*100)):03d}_a0"
    if done(nm): return
    mc = S.make_mesh(f"cv_{tag}_clean_mesh", cfg_stl("clean")) if not os.path.exists(os.path.join(S.CASES, f"cv_{tag}_clean_mesh", "constant", "polyMesh", "points")) else os.path.join(S.CASES, f"cv_{tag}_clean_mesh")
    case, t = S.run_baseline(mc, nm + "_base", M)
    S.set_ctl(case, 0.056, 0.004, start="latestTime", maxco=0.4); S.sh("sed -i 's/purgeWrite [0-9]*;/purgeWrite 6;/' system/controlDict", case); S.mpirun(case)
    r = S.post(case, nm, M, 0, 0, wall_s=t, extra=dict(cfg="clean", tag=tag, cells=S.cells(mc)), ntimes=5); print(nm, "CD %.5f" % r["CD"], flush=True)
def fmap(cfg, M, alpha=0.0, **kw):   # mapped run of a configuration from the clean baseline (36 ms); kw = geometry kwargs, e.g. canard=-10
    ex = "".join(f"_{k}{v:g}" for k, v in sorted(kw.items())); hs = "" if a.alt == 3000.0 else f"_h{a.alt/1000:g}"; nm = f"cv_{tag}_{cfg}{ex}_M{int(round(M*100)):03d}{hs}_a{alpha:g}" + ("" if a.level == "medium" else "_" + a.level)
    if done(nm): return
    stl = cfg_stl(cfg, **kw); mc = S.make_mesh(nm + "_mesh", stl, dx0=DX0[a.level])
    base_case = os.path.join(S.CASES, f"cv_{a.base_tag or tag}_{a.base_cfg}_M{int(round(M*100)):03d}{hs}_a0_base")
    case = S.clone(mc, nm); S.shutil.copytree(os.path.join(mc, "constant", "polyMesh"), os.path.join(case, "constant", "polyMesh"), dirs_exist_ok=True)
    t_b = S.latest(base_case); tt = f"{t_b:g}"
    if not os.path.exists(os.path.join(base_case, tt, ".ascii")): S.ascii_state(base_case, t_b); open(os.path.join(base_case, tt, ".ascii"), "w").write("1")
    S.write_fields(case, M, alpha, 0.0)
    S.xo.w(f"{case}/system/mapFieldsDict", "dictionary", "mapFieldsDict", "patchMap ( inlet inlet outlet outlet sides sides aircraft aircraft ); cuttingPatches ();")
    import time; t0 = time.time()
    S.sh(f"mapFields {base_case} -sourceTime {tt} > log.map 2>&1; decomposePar -force > log.decompose 2>&1", case)
    S.set_ctl(case, 0.036 if a.level == "medium" else 0.030, 0.004, start="startTime", scheme="vanLeer", maxco=0.4); S.sh("sed -i 's/purgeWrite [0-9]*;/purgeWrite 6;/' system/controlDict", case); S.mpirun(case)
    r = S.post(case, nm, M, alpha, 0, wall_s=time.time() - t0, extra=dict(cfg=cfg, tag=tag, kw=kw, mapped=True, cells=S.cells(mc)), ntimes=5)
    print(nm, "CD %.5f CL %.4f Cm %.4f" % (r["CD"], r["CL"], r["Cm"]), flush=True)
    S.shutil.rmtree(mc, ignore_errors=True); S.shutil.rmtree(os.path.join(case, "VTK"), ignore_errors=True)
def fatt(cfg, M, alpha, beta=0.0):   # alpha/beta restart from the mapped a0 case of the configuration
    nm = f"cv_{tag}_{cfg}_M{int(round(M*100)):03d}_a{alpha:g}_b{beta:g}"
    if done(nm): return
    src = os.path.join(S.CASES, f"cv_{tag}_{cfg}_M{int(round(M*100)):03d}_a0"); mc = S.make_mesh(nm + "_mesh", cfg_stl(cfg))
    case, t = S.run_restart(src, mc, nm, M, alpha, beta, dt=0.036)
    r = S.post(case, nm, M, alpha, beta, wall_s=t, extra=dict(cfg=cfg, tag=tag, restart=True), ntimes=5)
    print(nm, "CD %.5f CL %.4f Cm %.4f" % (r["CD"], r["CL"], r["Cm"]), flush=True)
    S.shutil.rmtree(mc, ignore_errors=True); S.shutil.rmtree(os.path.join(case, "VTK"), ignore_errors=True)
def abase(cfg, M):             # impulsive-start baseline of a configuration at --alt (own mesh), 56 ms
    nm = f"cv_{tag}_{cfg}_M{int(round(M*100)):03d}_h{a.alt/1000:g}_a0"
    if done(nm): return
    mn = f"cv_{tag}_{cfg}_mesh"; mc = os.path.join(S.CASES, mn)
    if not os.path.exists(os.path.join(mc, "constant", "polyMesh", "points")): mc = S.make_mesh(mn, cfg_stl(cfg))
    case, t = S.run_baseline(mc, nm + "_base", M)
    S.set_ctl(case, 0.056, 0.004, start="latestTime", maxco=0.4); S.sh("sed -i 's/purgeWrite [0-9]*;/purgeWrite 6;/' system/controlDict", case); S.mpirun(case)
    r = S.post(case, nm, M, 0, 0, wall_s=t, extra=dict(cfg=cfg, tag=tag, alt_m=a.alt, cells=S.cells(mc), baseline=True), ntimes=5); print(nm, "CD %.5f CL %.4f Cm %.4f" % (r["CD"], r["CL"], r["Cm"]), flush=True)
def arest(cfg, M, M_from, alpha=0.0, dt=0.044, beta=0.0):   # restart on the same mesh from a baseline of the same config at another Mach / alpha
    nm = f"cv_{tag}_{cfg}_M{int(round(M*100)):03d}_h{a.alt/1000:g}_a{alpha:g}" + (f"_b{beta:g}" if beta else "")
    if done(nm): return
    src = os.path.join(S.CASES, f"cv_{tag}_{cfg}_M{int(round(M_from*100)):03d}_h{(a.src_alt or a.alt)/1000:g}_a0_base"); mc = os.path.join(S.CASES, f"cv_{tag}_{cfg}_mesh")
    if not os.path.exists(src): src = src[:-5]      # chained restart: the source is itself a restart case (no _base suffix)
    if not os.path.exists(os.path.join(mc, "constant", "polyMesh", "points")): mc = S.make_mesh(f"cv_{tag}_{cfg}_mesh", cfg_stl(cfg))     # drag-cut: variant meshes are deleted after their mapped run
    t_s = S.latest(src); pf = os.path.join(src, f"{t_s:g}", "p")
    if os.path.exists(pf) and b"format      ascii" not in open(pf, "rb").read(400) and os.path.exists(os.path.join(src, f"{t_s:g}", ".ascii")): os.remove(os.path.join(src, f"{t_s:g}", ".ascii"))     # a later reconstructPar (split/beta scripts) rewrote the fields in binary
    case, t = S.run_restart(src, mc, nm, M, alpha, beta, dt=dt)
    r = S.post(case, nm, M, alpha, beta, wall_s=t, extra=dict(cfg=cfg, tag=tag, alt_m=a.alt, restart_from_M=M_from, cells=S.cells(mc)), ntimes=5); print(nm, "CD %.5f CL %.4f Cm %.4f" % (r["CD"], r["CL"], r["Cm"]), flush=True)
    S.shutil.rmtree(os.path.join(case, "VTK"), ignore_errors=True)
if a.stage == "abase": abase(a.rest[0], float(a.rest[1]))
elif a.stage == "arest": arest(a.rest[0], float(a.rest[1]), float(a.rest[2]), float(a.rest[3]) if len(a.rest) > 3 else 0.0, beta=float(a.rest[4]) if len(a.rest) > 4 else 0.0)
elif a.stage == "fbase": fbase(float(a.rest[0]))
elif a.stage == "fmap": fmap(a.rest[0], float(a.rest[1]), float(a.rest[2]) if len(a.rest) > 2 else 0.0, **{k: float(v) for k, v in (x.split("=") for x in a.rest[3:])})
elif a.stage == "fatt": fatt(a.rest[0], float(a.rest[1]), float(a.rest[2]), float(a.rest[3]) if len(a.rest) > 3 else 0.0)
elif a.stage == "geom": print(build_geometry(a.params, tag))
elif a.stage == "mesh": mesh(a.rest[0])
elif a.stage == "base": base(float(a.rest[0]), a.rest[1], float(a.rest[2]) if len(a.rest) > 2 else 0.056)
