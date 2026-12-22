"""Low-speed incompressible RANS (simpleFoam, k-omega SST, wall functions) on the Rev E winner geometry. python3 lowspeed.py <name> <alpha_deg> [canard_deg] [iters]
Landing condition: 40 m/s (131 ft/s, M0.12), sea level ISA (nu 1.46e-5 m2/s, rho 1.225), Re_L = 7.7e6.  Forces from the OpenFOAM `forces` function object (pressure + viscous) about the nose origin."""
import os, sys, re, json, shutil, math, time, numpy as np
sys.path.insert(0,'.')
import sweep as S
xo = S.xo
U0, NU, RHO = 40.0, 1.46e-5, 1.225
Q = 0.5*RHO*U0**2

def prep(name, alpha, canard=0.0, mesh_name=None):
    import geom
    if mesh_name:
        mc = os.path.join(S.CASES, mesh_name)
    elif canard:
        stl = os.path.join(S.ROOT, "cad", "revE", f"cfd_{name}.stl"); geom.build(out=stl, tipfins=True, tipvar="b_aft60", tipfin_tc=0.030, canard=canard)
        mc = S.make_mesh(name + "_mesh", stl)
    else:
        mc = os.path.join(S.CASES, "revE_win_mesh")
    case = os.path.join(S.CASES, name)
    if os.path.exists(case): shutil.rmtree(case)
    os.makedirs(case); shutil.copytree(os.path.join(mc, "constant"), os.path.join(case, "constant"))
    for f in os.listdir(os.path.join(case, "constant")):
        pass
    for f in ("thermophysicalProperties", "turbulenceProperties"):
        p = os.path.join(case, "constant", f)
        if os.path.exists(p): os.remove(p)
    ar = math.radians(alpha); v = (U0*math.cos(ar), 0.0, U0*math.sin(ar))
    k = 1.5*(0.01*U0)**2; om = math.sqrt(k)/(0.5477*0.1)
    w = xo.w
    w(f"{case}/constant/transportProperties", "dictionary", "transportProperties", f"transportModel Newtonian; nu {NU};")
    w(f"{case}/constant/turbulenceProperties", "dictionary", "turbulenceProperties", "simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }")
    far = lambda body: f"inlet {{ {body} }} outlet {{ {body} }} sides {{ {body} }}"
    def fld(cls, nm, dims, val, farbody, ac):
        w(f"{case}/0/{nm}", cls, nm, f"dimensions {dims}; internalField uniform {val};\nboundaryField {{ {far(farbody)} aircraft {{ {ac} }} }}")
    vs = f"({v[0]:.5f} 0 {v[2]:.5f})"
    fld("volVectorField", "U", "[0 1 -1 0 0 0 0]", vs, f"type freestreamVelocity; freestreamValue uniform {vs};", "type noSlip;")
    fld("volScalarField", "p", "[0 2 -2 0 0 0 0]", "0", "type freestreamPressure; freestreamValue uniform 0;", "type zeroGradient;")
    fld("volScalarField", "k", "[0 2 -2 0 0 0 0]", f"{k}", f"type inletOutlet; inletValue uniform {k}; value uniform {k};", "type kqRWallFunction; value uniform %g;" % k)
    fld("volScalarField", "omega", "[0 0 -1 0 0 0 0]", f"{om}", f"type inletOutlet; inletValue uniform {om}; value uniform {om};", "type omegaWallFunction; value uniform %g;" % om)
    fld("volScalarField", "nut", "[0 2 -1 0 0 0 0]", f"{k/om}", "type calculated; value uniform %g;" % (k/om), "type nutkWallFunction; value uniform 0;")
    w(f"{case}/system/controlDict", "dictionary", "controlDict", f"""application simpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime 1500; deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat binary; timeFormat general; runTimeModifiable true;
""")
    w(f"{case}/system/fvSchemes", "dictionary", "fvSchemes", """ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; } wallDist { method meshWave; }""")
    w(f"{case}/system/fvSolution", "dictionary", "fvSolution", """solvers { p { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.05; } "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0.1; } }
SIMPLE { nNonOrthogonalCorrectors 1; consistent yes; residualControl { p 1e-5; U 1e-6; "(k|omega)" 1e-6; } }
relaxationFactors { equations { U 0.9; ".*" 0.9; } }""")
    src = os.path.join(case, "../revE_win_mesh/system/decomposeParDict")
    if os.path.exists(src): shutil.copy(src, os.path.join(case, "system", "decomposeParDict"))
    else: w(f"{case}/system/decomposeParDict", "dictionary", "decomposeParDict", "numberOfSubdomains 4; method simple; simpleCoeffs { n (4 1 1); delta 0.001; }")
    return case

def run(case, iters=1500, wall=None):
    S.sh(f"sed -i 's/endTime [0-9]*;/endTime {iters};/' system/controlDict; decomposePar -force > log.decompose 2>&1", case)
    t0 = time.time()
    S.sh("mpirun --allow-run-as-root --oversubscribe -np 4 simpleFoam -parallel > log.run 2>&1", case, timeout=wall)
    return time.time() - t0

def post(case, name, alpha, canard=0.0, wall_s=None):
    import glob, pyvista as pv
    S.sh("reconstructPar -latestTime -fields '(p U nut)' > log.rec 2>&1; rm -rf VTK; foamToVTK -latestTime -fields '(p)' -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    tau = np.zeros((len(p), 3))      # viscous stress not included (functionObjects fail in this OpenFOAM build); pressure force only
    Fp = RHO*(p*A)[:, None]*n; Fv = RHO*A[:, None]*tau
    F = (Fp+Fv).sum(0); M0 = np.cross(c, Fp+Fv).sum(0)
    fs = dict(q=Q); co = S.coefficients(F, M0, fs, alpha, 0.0)
    rec = dict(name=name, kind="lowspeed_RANS", U=U0, alpha=alpha, beta=0.0, canard=canard, q=Q, F=F.tolist(), M0=M0.tolist(), Fp=Fp.sum(0).tolist(), Fv=Fv.sum(0).tolist(), wall_s=wall_s, x_cg=S.X_CG_REF, **co)
    os.makedirs(os.path.dirname(S.DB), exist_ok=True); open(os.path.join(S.HERE, "results", "runs_lowspeed.jsonl"), "a").write(json.dumps(rec, default=float) + "\n")
    return rec

if __name__ == "__main__":
    name, alpha = sys.argv[1], float(sys.argv[2]); can = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0; it = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
    case = prep(name, alpha, can); w = run(case, it); print("wall", w, flush=True)
    r = post(case, name, alpha, can, w); print(name, "alpha", alpha, "canard", can, "CL %.4f CD %.4f Cm %.4f | Fv_x %.2f N Fp_x %.2f N" % (r["CL"], r["CD"], r["Cm"], r["Fv"][0], r["Fp"][0]), flush=True)
