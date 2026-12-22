"""Rev E full-aircraft Euler CFD sweep driver (OpenFOAM ESI v1912, rhoCentralFoam, Kurganov flux, vanLeer reconstruction).

Strategy (see README.md in this folder):
  * one body/wing/canard/fin mesh per resolution (snappyHexMesh), reused for every Mach / alpha / beta;
  * freestream direction is set by the boundary values, the aircraft never moves (STL is body-axes, x aft, z up, nose at x=0);
  * baseline (alpha = beta = 0) run per Mach from impulsive start (first order 6 ms -> second order to 20 ms);
  * every other attitude restarts from the converged baseline fields (ascii) and runs a further `dt_restart` seconds, forces are
    averaged over the last three written times and the spread is reported as the convergence uncertainty.

Usage (from repo src/):  PYTHONPATH=. python3 ../cfd/revE_sweep/sweep.py <command> ...   (see main)
"""
import os, sys, re, json, glob, shutil, subprocess, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from ssrc import export_openfoam as xo                     # noqa: E402
from ssrc.atmos import isa                                 # noqa: E402

CASES = os.path.join(ROOT, "cfd", "openfoam")              # git-ignored raw cases
DB = os.path.join(HERE, "results", "runs.jsonl")           # one JSON line per finished run (appended)
ENV = "source /usr/share/openfoam/etc/bashrc 2>/dev/null; "
NP = 4
# reference quantities (Rev E): wing planform area, wing MAC, wing span; moments are stored about the nose origin so any CG can be applied later
SREF, CBAR, BSPAN = 0.25, 0.4834887331662397, 0.6324555320336759
X_CG_REF = 2.0066010031882056                              # Rev E dash CG used in analysis/revE_cfd_alpha.json
H = 3000.0


def sh(cmd, cwd, timeout=None):
    return subprocess.run(["bash", "-c", ENV + cmd], cwd=cwd, capture_output=True, text=True, timeout=timeout)


def freestream(M, alpha, beta, h=H):
    T, p, rho, a, mu = isa(h); T, p, rho, a = map(float, (T, p, rho, a)); U = M * a
    ar, br = np.radians(alpha), np.radians(beta)
    # body axes (x aft, y right, z up): nose-up alpha -> +z component; beta>0 = wind from the right -> -y component
    v = U * np.array([np.cos(ar) * np.cos(br), -np.sin(br) * np.cos(ar), np.sin(ar) * np.cos(br)])
    return dict(T=T, p=p, rho=rho, a=a, U=U, v=v, q=0.5 * rho * U * U)


# ---------------------------------------------------------------- meshing
def make_mesh(name, stl, level=(2, 3), dx0=0.1, ref=None):
    """Generate + mesh a template case; `ref` = prefix of the per-surface STLs for distance refinement (fine mesh)."""
    kw = {}
    if ref:
        kw = dict(ref_stls={n: f"{ref}_{n}.stl" for n in ("wing", "htail", "vtail")},
                  ref_levels={n: ((0.025, level[1] + 1), (0.08, level[1])) for n in ("wing", "htail", "vtail")})
    case, info = xo.make(M=1.1, name=name, stl=stl, level=level, dx0=dx0, **kw)
    t0 = time.time()
    sh("blockMesh > log.blockMesh 2>&1; snappyHexMesh -overwrite > log.snappy 2>&1; checkMesh > log.checkMesh 2>&1", case)
    n = re.search(r"cells:\s+(\d+)", open(os.path.join(case, "log.checkMesh")).read())
    ok = "Mesh OK" in open(os.path.join(case, "log.checkMesh")).read()
    print(f"mesh {name}: {n.group(1) if n else '?'} cells, OK={ok}, {time.time()-t0:.0f}s")
    return case


# ---------------------------------------------------------------- case set-up
def boundary_block(fs, field, M):
    v = fs["v"]
    if field == "U":
        iv = f"({v[0]:.6f} {v[1]:.6f} {v[2]:.6f})"; val = iv
        far = f"type inletOutlet; phi phi; inletValue uniform {iv}; value uniform {val};"
        out = "type zeroGradient;"
    elif field == "p":
        far = f"type inletOutlet; phi phi; inletValue uniform {fs['p']}; value uniform {fs['p']};"
        out = f"type fixedValue; value uniform {fs['p']};" if M < 1.0 else "type zeroGradient;"
    else:
        far = f"type inletOutlet; phi phi; inletValue uniform {fs['T']}; value uniform {fs['T']};"
        out = "type zeroGradient;"
    return far, out


def write_fields(case, M, alpha, beta, tdir="0"):
    fs = freestream(M, alpha, beta)
    for fld, cls, dims, val in (("p", "volScalarField", "[1 -1 -2 0 0 0 0]", f"{fs['p']}"),
                                ("T", "volScalarField", "[0 0 0 1 0 0 0]", f"{fs['T']}"),
                                ("U", "volVectorField", "[0 1 -1 0 0 0 0]", f"({fs['v'][0]:.6f} {fs['v'][1]:.6f} {fs['v'][2]:.6f})")):
        far, out = boundary_block(fs, fld, M)
        xo.w(f"{case}/{tdir}/{fld}", cls, fld, f"""dimensions {dims}; internalField uniform {val};
boundaryField {{ inlet {{ {far} }} sides {{ {far} }} outlet {{ {out} }} aircraft {{ type {'slip' if fld=='U' else 'zeroGradient'}; }} }}""")
    return fs


def clone(mesh_case, name):
    case = os.path.join(CASES, name)
    if os.path.exists(case): shutil.rmtree(case)
    os.makedirs(case)
    for d in ("constant", "system"):
        shutil.copytree(os.path.join(mesh_case, d), os.path.join(case, d))
    return case


def set_ctl(case, end, write_every, start="latestTime", scheme="vanLeer", maxco=0.3):
    sh(f"cp system/fvSchemes.{scheme} system/fvSchemes" if scheme == "vanLeer" else "true", case)
    ctl = open(os.path.join(case, "system", "controlDict")).read()
    ctl = re.sub(r"startFrom \w+;", f"startFrom {start};", ctl)
    ctl = re.sub(r"endTime [0-9.e-]+;", f"endTime {end};", ctl)
    ctl = re.sub(r"writeInterval [0-9.e-]+;", f"writeInterval {write_every};", ctl)
    ctl = re.sub(r"purgeWrite \d+;", "purgeWrite 4;", ctl)
    ctl = re.sub(r"maxCo [0-9.e-]+;", f"maxCo {maxco};", ctl)
    open(os.path.join(case, "system", "controlDict"), "w").write(ctl)


def mpirun(case, wall=None):
    t0 = time.time()
    r = sh(f"mpirun --allow-run-as-root --oversubscribe -np {NP} rhoCentralFoam -parallel >> log.run 2>&1", case, timeout=wall)
    return time.time() - t0


def latest(case):
    ts = []
    for d in glob.glob(os.path.join(case, "processor0", "*")):
        try: ts.append(float(os.path.basename(d)))
        except ValueError: pass
    return max([t for t in ts if t > 0] or [0.0])


def run_baseline(mesh_case, name, M, t_end=0.020):
    """Impulsive start at (alpha, beta) = (0, 0): 6 ms first order (CFL 0.2) then vanLeer to t_end."""
    case = clone(mesh_case, name); fs = write_fields(case, M, 0.0, 0.0)
    t0 = time.time()
    sh("decomposePar -force > log.decompose 2>&1", case)
    set_ctl(case, 0.006, 0.006, start="startTime", scheme="upwind", maxco=0.2)
    sh("cp system/fvSchemes system/fvSchemes.keep", case)    # make() wrote the upwind variant as fvSchemes
    mpirun(case)
    set_ctl(case, t_end, 0.002, start="latestTime", scheme="vanLeer", maxco=0.3)
    mpirun(case)
    return case, time.time() - t0


# ---------------------------------------------------------------- restart from baseline
def ascii_state(base_case, t):
    """Reconstruct baseline time t and convert to ascii (so boundary values can be rewritten)."""
    tt = f"{t:g}"
    sh(f"rm -rf {tt}; reconstructPar -time {tt} -fields '(p T U)' > log.rec 2>&1; sed -i 's/writeFormat binary/writeFormat ascii/' system/controlDict; foamFormatConvert -time {tt} > log.fmt 2>&1; sed -i 's/writeFormat ascii/writeFormat binary/' system/controlDict", base_case)
    return tt


def run_restart(base_case, mesh_case, name, M, alpha, beta, dt=0.036, geom_mesh=None, maxco=0.4):
    """New case from a baseline's final fields with a new freestream direction; runs dt further."""
    t_b = latest(base_case); tt = f"{t_b:g}"
    src = os.path.join(base_case, tt)
    if not os.path.exists(os.path.join(src, '.ascii')):
        ascii_state(base_case, t_b); open(os.path.join(src, '.ascii'), 'w').write('1')
    case = clone(geom_mesh or mesh_case, name); fs = freestream(M, alpha, beta)
    shutil.copytree(src, os.path.join(case, tt))
    # rewrite boundary values inside each ascii field file (internal field kept)
    for fld in ("p", "T", "U"):
        f = os.path.join(case, tt, fld); s = open(f).read()
        far, out = boundary_block(fs, fld, M)
        i = s.index("boundaryField"); head = s[:i]
        s = head + f"boundaryField {{ inlet {{ {far} }} sides {{ {far} }} outlet {{ {out} }} aircraft {{ type {'slip' if fld=='U' else 'zeroGradient'}; }} }}\n"
        open(f, "w").write(s)
    t0 = time.time()
    sh(f"decomposePar -force -time {tt} > log.decompose 2>&1", case)
    set_ctl(case, t_b + dt, 0.002, start="latestTime", scheme="vanLeer", maxco=maxco)
    sh(f"sed -i 's/startTime [0-9.e-]*;/startTime {t_b};/' system/controlDict", case)
    mpirun(case)
    return case, time.time() - t0


# ---------------------------------------------------------------- post-processing
def forces_at(case, t, fs):
    import pyvista as pv
    tt = f"{t:g}"
    sh(f"rm -rf VTK; reconstructPar -time {tt} -fields '(p)' > log.rec 2>&1; foamToVTK -time {tt} -fields '(p)' -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    dF = ((p - fs["p"]) * A)[:, None] * n                      # force on body (OpenFOAM face normals point into the body)
    comp = np.where(c[:, 0] < 1.5, 0, 1)                          # placeholder, refined below
    from ssrc.design import Design
    from ssrc.reve import load_E
    d = Design(load_E()); r = np.hypot(c[:, 1], c[:, 2]); rb = np.interp(c[:, 0], d.x, d.r)
    ex = r > rb + 0.004
    lab = np.zeros(len(c), int)                                   # 0 body, 1 canard, 2 wing, 3 fin
    lab[ex & (c[:, 0] < 1.5)] = 1
    lab[ex & (c[:, 0] >= 1.5) & (c[:, 2] > 0.03)] = 3
    lab[ex & (c[:, 0] >= 1.5) & (c[:, 2] <= 0.03)] = 2
    lab[ex & (c[:, 0] >= 1.5) & (c[:, 2] < -0.03)] = 4
    out = {"F": dF.sum(0).tolist(), "M0": np.cross(c, dF).sum(0).tolist(), "comp": {}}
    for k, nm in enumerate(("body", "canard", "wing", "fin_up", "fin_down")):
        m = lab == k
        out["comp"][nm] = {"F": dF[m].sum(0).tolist(), "M0": np.cross(c[m], dF[m]).sum(0).tolist()}
    out["n_faces"] = int(len(c))
    return out


def coefficients(F, M0, fs, alpha, beta, x_cg=X_CG_REF):
    """Body-axes (x aft, y right, z up) forces about x=0 -> wind-axes CL, CD, CY and body-axes Cl, Cm, Cn about x_cg."""
    F = np.asarray(F); M0 = np.asarray(M0); q = fs["q"]
    M = M0 - np.cross([x_cg, 0, 0], F)                               # moment about CG
    ar, br = np.radians(alpha), np.radians(beta)
    wx = np.array([np.cos(ar) * np.cos(br), -np.sin(br) * np.cos(ar), np.sin(ar) * np.cos(br)])   # flow direction
    D = F @ wx
    # lift direction: perpendicular to flow, in the plane containing z (nose-up positive force on +z): l = z - (z.w)w, normalised
    z = np.array([0, 0, 1.0]); l = z - (z @ wx) * wx; l /= np.linalg.norm(l)
    s = np.cross(wx, l)                                              # completes right-handed set (points to -y or +y; sign fixed below)
    Y_b = F[1]                                                       # body +y = right
    L = F @ l
    return dict(CL=L / (q * SREF), CD=D / (q * SREF), CY=Y_b / (q * SREF),
                Cl=-M[0] / (q * SREF * BSPAN), Cm=M[1] / (q * SREF * CBAR), Cn=-M[2] / (q * SREF * BSPAN),
                CX_b=-F[0] / (q * SREF), CZ_b=-F[2] / (q * SREF))


def post(case, name, M, alpha, beta, extra=None, wall_s=None, ntimes=3):
    fs = freestream(M, alpha, beta)
    tl = sorted(float(os.path.basename(d)) for d in glob.glob(os.path.join(case, "processor0", "*")) if os.path.basename(d).replace('.', '', 1).replace('e-', '').isdigit() and float(os.path.basename(d)) > 0)
    ts = tl[-ntimes:]; rows = []
    for t in ts:
        r = forces_at(case, t, fs); r.update(coefficients(r["F"], r["M0"], fs, alpha, beta), t=t); rows.append(r)
    last = rows[-1]
    rec = dict(name=name, M=M, alpha=alpha, beta=beta, h=H, q=fs["q"], t_last=ts[-1], times=ts, wall_s=wall_s, x_cg=X_CG_REF,
               F=last["F"], M0=last["M0"], comp=last["comp"], n_faces=last["n_faces"])
    for k in ("CL", "CD", "CY", "Cl", "Cm", "Cn"):
        v = np.array([r[k] for r in rows]); rec[k] = float(v[-1]); rec[k + "_mean"] = float(v.mean()); rec[k + "_spread"] = float(np.ptp(v))
    if extra: rec.update(extra)
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    open(DB, "a").write(json.dumps(rec, default=float) + "\n")
    return rec


def cells(case):
    s = open(os.path.join(case, "log.checkMesh")).read()
    return int(re.search(r"cells:\s+(\d+)", s).group(1))


# ---------------------------------------------------------------- control-surface cases (new mesh + mapFields from the baseline)
def run_control(base_case, name, M, alpha, defl, dt=0.036, maxco=0.4, level=(2, 3), beta=0.0):
    """defl: dict(canard=, elevon=, aileron=, rudder=) in deg. Re-meshes the deflected geometry, maps the baseline solution, runs dt."""
    import geom
    stl = os.path.join(ROOT, "cad", "revE", f"cfd_{name}.stl")
    geom.build(out=stl, **defl)
    mc = make_mesh(name + "_mesh", stl, level=level)
    case = clone(mc, name); shutil.copytree(os.path.join(mc, "constant", "polyMesh"), os.path.join(case, "constant", "polyMesh"), dirs_exist_ok=True)
    t_b = latest(base_case); tt = f"{t_b:g}"
    if not os.path.exists(os.path.join(base_case, tt, ".ascii")):
        ascii_state(base_case, t_b); open(os.path.join(base_case, tt, ".ascii"), "w").write("1")
    write_fields(case, M, alpha, beta)
    xo.w(f"{case}/system/mapFieldsDict", "dictionary", "mapFieldsDict", "patchMap ( inlet inlet outlet outlet sides sides aircraft aircraft ); cuttingPatches ();")
    t0 = time.time()
    sh(f"mapFields {base_case} -sourceTime {tt} > log.map 2>&1; decomposePar -force > log.decompose 2>&1", case)
    set_ctl(case, dt, 0.002, start="startTime", scheme="vanLeer", maxco=maxco)
    mpirun(case)
    shutil.rmtree(mc, ignore_errors=True)
    return case, time.time() - t0
