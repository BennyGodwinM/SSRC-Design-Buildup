"""Viscous axisymmetric RANS (rhoSimpleFoam, kOmega SST, low-Re wall) of the subsonic inlet duct, from the capture plane to the engine-face plane.
Checks wall-shear sign (separation) and radial total-pressure distortion at the exit for a diffuser half-angle and throat-length choice.
Inlet: uniform flow at the 1-D state (thin BL grows from the lip). Outlet: static pressure from 1-D with an assumed 4 % total-pressure loss; mass flow settles.
Usage: python3 duct_rans.py <tag> <L0> <half_angle_deg> <M> <h_m> [iters]"""
import sys, os, json, subprocess, glob, shutil, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from ssrc.export_cfd_axi import Blk, grading_geo
from ssrc.export_openfoam import w
from gd import *
HERE = os.path.dirname(os.path.abspath(__file__)); P = load_params(); d = Design(P); XF = d.x_eng_face; RCAS = d.r_eng_casing
Ac = d.inlet_capture_area(3000.0); rc = np.sqrt(Ac/np.pi)
def sh(cmd, cwd, timeout=None): return subprocess.run(["bash", "-lc", "source /usr/share/openfoam/etc/bashrc 2>/dev/null; unset FOAM_SIGFPE; " + cmd], cwd=cwd, capture_output=True, text=True, timeout=timeout)
def make(tag, L0, th_deg, M, h, nx=500, nr=80, x0=0.03, x1=None):
    x1 = x1 or XF-0.05; tn = np.tan(np.radians(th_deg)); Ld = (RCAS-rc)/tn
    rw = lambda x: rc if x < L0 else (rc+(x-L0)*tn if x < L0+Ld else RCAS)
    case = os.path.join(HERE, "..", "cfd", "openfoam", f"duct_{tag}"); shutil.rmtree(case, ignore_errors=True)
    B = Blk(); first = 2.0e-5; q = grading_geo(nr, first, rc)
    xs = np.linspace(x0, x1, 80)[1:-1]
    blk = B.block(x0, x1, lambda x: 0.0, rw, (nx, nr), ("1", "%.6f" % (1/q)))
    B.add("inlet", "patch", blk, "l"); B.add("outlet", "patch", blk, "r"); B.add("wall", "wall", blk, "t")
    B.write(f"{case}/system/blockMeshDict")
    eng = engine(); T0, p0, rho0, a0, mu0 = [float(v) for v in isa(h)]; F, mf, md = eng.perf(M, h)
    Tt = T0*(1+0.2*M*M); pt = p0*(1+0.2*M*M)**3.5*float(mil5008(M))
    Mi = brentq(lambda m: np.sqrt(G/R)*m*(1+0.2*m*m)**-3 - md*np.sqrt(Tt)/(np.pi*rc**2*pt), 1e-5, 1.0)
    Me = brentq(lambda m: np.sqrt(G/R)*m*(1+0.2*m*m)**-3 - md*np.sqrt(Tt)/(np.pi*RCAS**2*pt*0.96), 1e-5, 1.0)
    Ti = Tt/(1+0.2*Mi*Mi); pi_ = pt*(1+0.2*Mi*Mi)**-3.5; Ui = Mi*np.sqrt(G*R*Ti); pe = pt*0.96*(1+0.2*Me*Me)**-3.5
    k = 1.5*(0.02*Ui)**2; om = k**0.5/(0.09**0.25*0.07*rc)*1.0
    w(f"{case}/system/controlDict", "dictionary", "controlDict", f"application rhoSimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 3000; deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat ascii; writePrecision 8; timeFormat general; timePrecision 6; runTimeModifiable true;")
    w(f"{case}/system/fvSchemes", "dictionary", "fvSchemes", "ddtSchemes { default steadyState; } gradSchemes { default Gauss linear; } divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,e) bounded Gauss upwind; div(phi,h) bounded Gauss upwind; div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind; div(phi,Ekp) bounded Gauss upwind; div(phi,K) bounded Gauss upwind; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear; } laplacianSchemes { default Gauss linear corrected; } interpolationSchemes { default linear; } snGradSchemes { default corrected; } wallDist { method meshWave; }")
    w(f"{case}/system/fvSolution", "dictionary", "fvSolution", 'solvers { p { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.01; } "(U|e|h|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; } } SIMPLE { nNonOrthogonalCorrectors 0; transonic no; consistent yes; pMinFactor 0.3; pMaxFactor 3.0; residualControl { p 1e-5; U 1e-6; "(k|omega|e|h)" 1e-5; } } relaxationFactors { fields { p 0.3; rho 0.05; } equations { U 0.5; e 0.5; h 0.5; k 0.5; omega 0.5; ".*" 0.5; } }')
    w(f"{case}/constant/thermophysicalProperties", "dictionary", "thermophysicalProperties", "thermoType { type hePsiThermo; mixture pureMixture; transport sutherland; thermo hConst; equationOfState perfectGas; specie specie; energy sensibleEnthalpy; } mixture { specie { nMoles 1; molWeight 28.96; } thermodynamics { Cp 1005; Hf 0; } transport { As 1.458e-06; Ts 110.4; } }")
    w(f"{case}/constant/turbulenceProperties", "dictionary", "turbulenceProperties", "simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }")
    def fld(name, cls, dim, val, inl, out, wall, extra_w=""):
        w(f"{case}/0/{name}", cls, name, f"dimensions {dim}; internalField uniform {val}; boundaryField {{ inlet {{ {inl} }} outlet {{ {out} }} wall {{ {wall} }} front {{ type wedge; }} back {{ type wedge; }} }}")
    # mass-flow controlled: total pressure/temperature at the inlet, prescribed mass flow at the outlet (wedge = 1/72 of the annulus)
    fld("p", "volScalarField", "[1 -1 -2 0 0 0 0]", f"{pe:.2f}", f"type totalPressure; p0 uniform {pt:.2f}; value uniform {pi_:.2f};", "type zeroGradient;", "type zeroGradient;")
    fld("T", "volScalarField", "[0 0 0 1 0 0 0]", f"{Ti:.3f}", f"type totalTemperature; T0 uniform {Tt:.3f}; gamma 1.4; value uniform {Ti:.3f};", "type zeroGradient;", "type zeroGradient;")
    fld("U", "volVectorField", "[0 1 -1 0 0 0 0]", f"({0.3*Ui:.3f} 0 0)", "type pressureInletVelocity; value uniform (%.3f 0 0);" % Ui, f"type flowRateOutletVelocity; massFlowRate constant {md/72:.6f}; rho rho; value uniform (50 0 0);", "type noSlip;")
    fld("k", "volScalarField", "[0 2 -2 0 0 0 0]", f"{k:.4f}", f"type fixedValue; value uniform {k:.4f};", "type zeroGradient;", "type kqRWallFunction; value uniform %.4f;" % k)
    fld("omega", "volScalarField", "[0 0 -1 0 0 0 0]", f"{om:.2f}", f"type fixedValue; value uniform {om:.2f};", "type zeroGradient;", "type omegaWallFunction; value uniform %.2f;" % om)
    fld("nut", "volScalarField", "[0 2 -1 0 0 0 0]", "1e-5", "type calculated; value uniform 1e-5;", "type calculated; value uniform 1e-5;", "type nutLowReWallFunction; value uniform 0;")
    fld("alphat", "volScalarField", "[1 -1 -1 0 0 0 0]", "0", "type calculated; value uniform 0;", "type calculated; value uniform 0;", "type compressible::alphatWallFunction; value uniform 0;")
    info = dict(tag=tag, L0=L0, half_angle=th_deg, M=M, h=h, mdot_demand=md, M_in=Mi, M_out_1D=Me, pt_in=pt, pe=pe, Ui=Ui, x0=x0, x1=x1, r_in=rc, r_end=RCAS, nx=nx, nr=nr, y1=first)
    json.dump(info, open(f"{case}/info.json", "w")); return case, info
def run(case, iters):
    sh("blockMesh > log.blockMesh 2>&1; checkMesh > log.checkMesh 2>&1", case)
    sh(f"sed -i 's/endTime [0-9]*;/endTime {iters};/' system/controlDict; rhoSimpleFoam > log.run 2>&1", case, timeout=560)
    return sh("tail -n 5 log.run; ls", case).stdout
def post(case):
    info = json.load(open(f"{case}/info.json"))
    sh("foamToVTK -latestTime -fields '(p U T k)' -patches '(wall outlet inlet)' > log.vtk 2>&1", case)
    import pyvista as pv
    def f(patch):
        fl = sorted(glob.glob(f"{case}/VTK/*/boundary/{patch}.vtp")) or sorted(glob.glob(f"{case}/VTK/*/{patch}/*.vtp"))
        return pv.read(fl[-1]).compute_cell_sizes(length=False, area=True, volume=False)
    o = f("outlet"); A = np.asarray(o.cell_data["Area"]); rho_ = None
    p = np.asarray(o.cell_data["p"]); T = np.asarray(o.cell_data["T"]); U = np.asarray(o.cell_data["U"])[:, 0]
    rr = np.asarray(o.cell_centers().points)[:, 1]*1.0; M = U/np.sqrt(1.4*287.053*T); pt = p*(1+0.2*M*M)**3.5
    rho = p/(287.053*T); md = float(np.sum(rho*U*A)*72)
    ptm = float(np.sum(pt*rho*U*A)/np.sum(rho*U*A))
    i = o.cell_data.keys(); wl = f("wall"); tau = None
    # axial wall shear proxy: sign of axial velocity in first cell off the wall (U at wall-adjacent cell centres)
    Uw = np.asarray(wl.cell_data["U"])[:, 0] if "U" in wl.cell_data else None
    xw = np.asarray(wl.cell_centers().points)[:, 0]
    # separation check: patch U at wall is zero; use internal slice instead
    mesh = [pv.read(x) for x in sorted(glob.glob(f"{case}/VTK/*.vtk"))]
    out = dict(info, mdot_out=md, pt_out_mass_avg=ptm, pt_ratio=ptm/info["pt_in"], dpt_pct=100*(1-ptm/info["pt_in"]), pt_min_over_avg=float(pt.min()/ptm), radial_DC=float((ptm-pt.min())/(0.5*1.4*p.mean()*M.mean()**2+1e-9)), reverse_flow_cells=None)
    if mesh:
        m = mesh[-1]; U3 = np.asarray(m.cell_data["U"])[:, 0]; out["reverse_flow_cell_fraction"] = float((U3 < 0).mean()); out["min_axial_U"] = float(U3.min())
        # wall-adjacent: cells with r within 3% of local wall radius
        pts = np.asarray(m.cell_centers().points); out["n_cells"] = int(m.n_cells)
    json.dump(out, open(os.path.join(HERE, "results", f"duct_rans_{info['tag']}.json"), "w"), indent=1, default=float); return out
if __name__ == "__main__":
    tag, L0, th, M, h = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]); iters = int(sys.argv[6]) if len(sys.argv) > 6 else 1500
    if os.environ.get("POST_ONLY"): print(json.dumps(post(os.path.join(HERE, "..", "cfd", "openfoam", f"duct_{tag}")), indent=1, default=float)); sys.exit()
    case, info = make(tag, L0, th, M, h); sh("blockMesh > log.blockMesh 2>&1", case); sh(f"sed -i 's/endTime [0-9]*;/endTime {iters};/' system/controlDict; rhoSimpleFoam > log.run 2>&1", case); print(json.dumps(post(case), indent=1, default=float))
