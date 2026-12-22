"""Incompressible viscous axisymmetric RANS (simpleFoam, k-omega SST, y+~1) of the inlet duct: separation and exit-profile check.
Inlet velocity = throat velocity of the real flow (Mach 0.66), kinematic viscosity from the throat static state, so Reynolds number and area ratio
match; compressibility is neglected (it changes Cp slightly, not the separation tendency). Reports wall shear sign, exit total-pressure profile, loss.
Usage: python3 duct_simple.py <tag> <L0> <half_angle_deg> [iters]"""
import sys, os, json, glob, shutil, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duct_rans as D
from duct_rans import *
def make_inc(tag, L0, th_deg, M=1.1, h=3000.0, nx=500, nr=80, x0=0.03):
    x1 = XF-0.05; tn = np.tan(np.radians(th_deg)); Ld = (RCAS-rc)/tn
    rw = lambda x: rc if x < L0 else (rc+(x-L0)*tn if x < L0+Ld else RCAS)
    case = os.path.join(HERE, "..", "cfd", "openfoam", f"dsi_{tag}"); shutil.rmtree(case, ignore_errors=True)
    B = Blk(); q = grading_geo(nr, 2.0e-5, rc)
    blk = B.block(x0, x1, lambda x: 0.0, rw, (nx, nr), ("1", "%.6f" % (1/q)))
    B.add("inlet", "patch", blk, "l"); B.add("outlet", "patch", blk, "r"); B.add("wall", "wall", blk, "t"); B.write(f"{case}/system/blockMeshDict")
    eng = engine(); T0, p0, rho0, a0, mu0 = [float(v) for v in isa(h)]; F, mf, md = eng.perf(M, h); Tt = T0*(1+0.2*M*M); pt = p0*(1+0.2*M*M)**3.5*float(mil5008(M))
    Mi = brentq(lambda m: np.sqrt(G/R)*m*(1+0.2*m*m)**-3 - md*np.sqrt(Tt)/(np.pi*rc**2*pt), 1e-5, 1.0); Ti = Tt/(1+0.2*Mi*Mi); pi_ = pt*(1+0.2*Mi*Mi)**-3.5
    Ui = Mi*np.sqrt(G*R*Ti); rho = pi_/(R*Ti); nu = 1.458e-6*Ti**1.5/(Ti+110.4)/rho
    k = 1.5*(0.02*Ui)**2; om = k**0.5/(0.09**0.25*0.07*rc)
    w(f"{case}/system/controlDict", "dictionary", "controlDict", "application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 2000; deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat ascii; timeFormat general; runTimeModifiable true;")
    w(f"{case}/system/fvSchemes", "dictionary", "fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind; div((nuEff*dev2(T(grad(U))))) Gauss linear; } laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; } wallDist { method meshWave; }")
    w(f"{case}/system/fvSolution", "dictionary", "fvSolution", 'solvers { p { solver GAMG; smoother GaussSeidel; tolerance 1e-9; relTol 0.05; } "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0.1; } } SIMPLE { nNonOrthogonalCorrectors 0; consistent yes; residualControl { p 1e-6; U 1e-7; "(k|omega)" 1e-6; } } relaxationFactors { equations { U 0.9; k 0.8; omega 0.8; ".*" 0.8; } }')
    w(f"{case}/constant/transportProperties", "dictionary", "transportProperties", f"transportModel Newtonian; nu {nu:.6e};")
    w(f"{case}/constant/turbulenceProperties", "dictionary", "turbulenceProperties", "simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }")
    def fld(name, cls, dim, val, inl, out, wall):
        w(f"{case}/0/{name}", cls, name, f"dimensions {dim}; internalField uniform {val}; boundaryField {{ inlet {{ {inl} }} outlet {{ {out} }} wall {{ {wall} }} front {{ type wedge; }} back {{ type wedge; }} }}")
    fld("p", "volScalarField", "[0 2 -2 0 0 0 0]", "0", "type zeroGradient;", "type fixedValue; value uniform 0;", "type zeroGradient;")
    fld("U", "volVectorField", "[0 1 -1 0 0 0 0]", f"({0.3*Ui:.3f} 0 0)", f"type fixedValue; value uniform ({Ui:.3f} 0 0);", "type zeroGradient;", "type noSlip;")
    fld("k", "volScalarField", "[0 2 -2 0 0 0 0]", f"{k:.4f}", f"type fixedValue; value uniform {k:.4f};", "type zeroGradient;", "type kqRWallFunction; value uniform %.4f;" % k)
    fld("omega", "volScalarField", "[0 0 -1 0 0 0 0]", f"{om:.2f}", f"type fixedValue; value uniform {om:.2f};", "type zeroGradient;", "type omegaWallFunction; value uniform %.2f;" % om)
    fld("nut", "volScalarField", "[0 2 -1 0 0 0 0]", "1e-5", "type calculated; value uniform 1e-5;", "type calculated; value uniform 1e-5;", "type nutLowReWallFunction; value uniform 0;")
    json.dump(dict(tag=tag, L0=L0, half_angle=th_deg, Ui=Ui, nu=nu, rho=rho, Mi=Mi, AR_end=(RCAS/rc)**2, x0=x0, x1=x1, rw=[float(rw(x)) for x in np.linspace(x0, x1, 200)], xs=[float(x) for x in np.linspace(x0, x1, 200)]), open(f"{case}/info.json", "w"))
    return case
def post(case):
    import pyvista as pv
    info = json.load(open(f"{case}/info.json"))
    sh("foamToVTK -latestTime > log.vtk 2>&1", case)
    f = sorted(glob.glob(f"{case}/VTK/*/internal.vtu")); m = pv.read(f[-1]); c = m.cell_centers().points; U = np.asarray(m.cell_data["U"]); p = np.asarray(m.cell_data["p"]); Ui = info["Ui"]
    xs, rw = np.array(info["xs"]), np.array(info["rw"]); rwc = np.interp(c[:, 0], xs, rw); y = c[:, 1]
    # reverse flow: axial velocity component negative anywhere in the interior
    rev = U[:, 0] < 0
    # wall-adjacent cells (outer 4 % of local radius)
    near = y > 0.96*rwc; revw = rev & near
    # exit plane cells
    ex = c[:, 0] > info["x1"]-0.01; pt = p[ex]+0.5*(U[ex]**2).sum(1); Ux = U[ex, 0]; A = 2*np.pi*y[ex]; q = Ux*A
    ptm = float(np.sum(pt*q)/np.sum(q)); 
    # throat-inlet total pressure for loss
    cin = c[:, 0] < info["x0"]+0.01; ptin = float(np.mean((p[cin]+0.5*(U[cin]**2).sum(1))))
    Cp = (float(np.sum(p[ex]*q)/np.sum(q)) - float(np.mean(p[cin])))/(0.5*Ui**2)
    out = dict(info, n_cells=int(m.n_cells), reverse_cells=int(rev.sum()), reverse_wall_cells=int(revw.sum()), min_Ux_over_Ui=float(U[:, 0].min()/Ui), x_first_reverse=float(c[revw, 0].min()) if revw.any() else None,
               pt_loss_over_q_in=float((ptin-ptm)/(0.5*Ui**2)), Cp_recovery=Cp, Cp_ideal=float(1-1/info["AR_end"]**2), exit_pt_min_over_mean=float(pt.min()/ptm if ptm else 0), exit_Ux_wall_over_mean=float(Ux[y[ex] > 0.96*rwc[ex]].mean()/(np.sum(q)/np.sum(A))))
    for k in ("rw", "xs"): out.pop(k)
    json.dump(out, open(os.path.join(HERE, "results", f"duct_simple_{info['tag']}.json"), "w"), indent=1, default=float); return out
if __name__ == "__main__":
    tag, L0, th = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); it = int(sys.argv[4]) if len(sys.argv) > 4 else 2000
    case = make_inc(tag, L0, th); sh("blockMesh > log.blockMesh 2>&1", case); sh(f"sed -i 's/endTime [0-9]*;/endTime {it};/' system/controlDict; simpleFoam > log.run 2>&1", case)
    print(sh("grep -E '^Time =|converged' log.run | tail -2; grep 'Solving for p' log.run | tail -1", case).stdout); print(json.dumps(post(case), indent=1, default=float))
