"""Generate an OpenFOAM (ESI v1912) inviscid compressible case (rhoCentralFoam + snappyHexMesh) from the parametric design.
Case: full aircraft (inlet-subtracted equivalent body) at the requested Mach and test altitude. Euler => pressure (wave + induced) drag only;
friction and base/inlet terms come from the engineering model (see report Sec. 7)."""
import os, shutil, sys, numpy as np
from .design import Design, ROOT
from .atmos import isa

HDR = "FoamFile\n{\n    version 2.0;\n    format ascii;\n    class %s;\n    object %s;\n}\n"

def w(path, cls, obj, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write("/*--------------------------------*- C++ -*----------------------------------*/\n" + HDR % (cls, obj) + "\n" + body + "\n")

def make(M=1.2, h=3000.0, name=None, level=(2, 3), end_time=0.030, d=None, stl=None, bbox=None, loc=None, ref_stls=None, ref_levels=None, dx0=0.1, nproc=4):
    """bbox=(xmin,xmax,ymax,zmax) overrides the domain; ref_stls={name: path} adds distance-refinement geometry with ref_levels={name: ((dist, level), ...)}; dx0 base cell size."""
    d = d or Design()
    name = name or f"ssrc1_M{int(round(M*100)):03d}"
    case = os.path.join(ROOT, "cfd", "openfoam", name)
    if os.path.exists(case): shutil.rmtree(case)
    T, p, rho, a, mu = isa(h); T, p, rho, a = float(T), float(p), float(rho), float(a); U = M*a
    os.makedirs(os.path.join(case, "constant", "triSurface"), exist_ok=True)
    shutil.copy(stl or os.path.join(ROOT, "cad", "ssrc1_cfd_equivalent.stl"), os.path.join(case, "constant", "triSurface", "aircraft.stl"))
    L = d.L
    xmin, xmax, ymax, zmax = bbox if bbox else (-1.2, L+3.6, 2.2, 2.2)
    nx, ny, nz = int(round((xmax-xmin)/dx0)), int(round(2*ymax/dx0)), int(round(2*zmax/dx0))
    ref_stls = ref_stls or {}; ref_levels = ref_levels or {}
    for k, pth in ref_stls.items(): shutil.copy(pth, os.path.join(case, 'constant', 'triSurface', k+'.stl'))
    geo_extra = ''.join(f' {k}.stl {{ type triSurfaceMesh; name {k}; }}' for k in ref_stls)
    reg_extra = ''.join(f' {k} {{ mode distance; levels ({" ".join(f"({dd} {ll})" for dd, ll in ref_levels[k])}); }}' for k in ref_stls)
    loc = loc or (xmin+0.337, 0.317, 0.273)
    w(f"{case}/system/blockMeshDict", "dictionary", "blockMeshDict", f"""convertToMeters 1;
vertices ( ({xmin} {-ymax} {-zmax}) ({xmax} {-ymax} {-zmax}) ({xmax} {ymax} {-zmax}) ({xmin} {ymax} {-zmax})
           ({xmin} {-ymax} {zmax}) ({xmax} {-ymax} {zmax}) ({xmax} {ymax} {zmax}) ({xmin} {ymax} {zmax}) );
blocks ( hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1) );
edges ();
boundary (
 inlet  {{ type patch; faces ((0 4 7 3)); }}
 outlet {{ type patch; faces ((1 2 6 5)); }}
 sides  {{ type patch; faces ((0 1 5 4) (3 7 6 2) (0 3 2 1) (4 5 6 7)); }}
);
mergePatchPairs ();""")
    l0, l1 = level
    w(f"{case}/system/snappyHexMeshDict", "dictionary", "snappyHexMeshDict", f"""castellatedMesh true; snap true; addLayers false;
geometry {{ aircraft.stl {{ type triSurfaceMesh; name aircraft; }}{geo_extra} }}
castellatedMeshControls {{
 maxLocalCells 1500000; maxGlobalCells 2500000; minRefinementCells 0; maxLoadUnbalance 0.2; nCellsBetweenLevels 3;
 features ();
 refinementSurfaces {{ aircraft {{ level ({l0} {l1}); }} }}
 resolveFeatureAngle 25;
 refinementRegions {{ aircraft {{ mode distance; levels ((0.04 {l1}) (0.15 {l0}) (0.5 1)); }}{reg_extra} }}
 locationInMesh ({loc[0]} {loc[1]} {loc[2]}); allowFreeStandingZoneFaces true;
}}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 40; nRelaxIter 6; nFeatureSnapIter 10; implicitFeatureSnap false; explicitFeatureSnap false; multiRegionFeatureSnap false; }}
addLayersControls {{ layers {{}} relativeSizes true; expansionRatio 1.2; finalLayerThickness 0.3; minThickness 0.1; nGrow 0; featureAngle 60; nRelaxIter 3; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10; maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedianAxisAngle 90; nBufferCellsNoExtrude 0; nLayerIter 50; }}
meshQualityControls {{ maxNonOrtho 65; maxBoundarySkewness 20; maxInternalSkewness 4; maxConcave 80; minVol 1e-13; minTetQuality -1e30; minArea -1; minTwist 0.02; minDeterminant 0.001; minFaceWeight 0.02; minVolRatio 0.01; minTriangleTwist -1; nSmoothScale 4; errorReduction 0.75; }}
mergeTolerance 1e-6; debug 0;""")
    def ctl(end, start, maxco):
        return f"""application rhoCentralFoam; startFrom {start}; startTime 0; stopAt endTime; endTime {end};
deltaT 1e-7; adjustTimeStep yes; maxCo {maxco}; maxDeltaT 5e-6; writeControl adjustableRunTime; writeInterval {end/3:.5f}; purgeWrite 2;
writeFormat binary; writePrecision 8; writeCompression off; timeFormat general; timePrecision 6; runTimeModifiable true;"""
    w(f"{case}/system/controlDict.stage1", "dictionary", "controlDict", ctl(0.006, "startTime", 0.2))
    w(f"{case}/system/controlDict.stage2", "dictionary", "controlDict", ctl(end_time, "latestTime", 0.3))
    w(f"{case}/system/controlDict", "dictionary", "controlDict", ctl(0.006, "startTime", 0.2))
    sch = """fluxScheme Kurganov;
ddtSchemes { default Euler; }
gradSchemes { default Gauss linear; }
divSchemes { default none; div(tauMC) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; reconstruct(rho) vanLeer; reconstruct(U) vanLeerV; reconstruct(T) vanLeer; }
snGradSchemes { default corrected; }"""
    w(f"{case}/system/fvSchemes.vanLeer", "dictionary", "fvSchemes", sch)
    w(f"{case}/system/fvSchemes", "dictionary", "fvSchemes", sch.replace("vanLeerV", "upwind").replace("vanLeer", "upwind").replace("reconstruct(U) upwind", "reconstruct(U) upwind"))
    w(f"{case}/system/fvSolution", "dictionary", "fvSolution", """solvers { "(rho|rhoU|rhoE)" { solver diagonal; } U { solver smoothSolver; smoother GaussSeidel; nSweeps 2; tolerance 1e-09; relTol 0; } "(e|h)" { $U; tolerance 1e-10; relTol 0; } }
PIMPLE { nOuterCorrectors 1; }""")
    w(f"{case}/system/decomposeParDict", "dictionary", "decomposeParDict", f"numberOfSubdomains {nproc}; method simple; simpleCoeffs {{ n ({nproc} 1 1); delta 0.001; }}")
    w(f"{case}/constant/thermophysicalProperties", "dictionary", "thermophysicalProperties", """thermoType { type hePsiThermo; mixture pureMixture; transport const; thermo hConst; equationOfState perfectGas; specie specie; energy sensibleInternalEnergy; }
mixture { specie { nMoles 1; molWeight 28.96; } thermodynamics { Cp 1005; Hf 0; } transport { mu 0; Pr 1; } }""")
    w(f"{case}/constant/turbulenceProperties", "dictionary", "turbulenceProperties", "simulationType laminar;")
    bf = lambda cls, fld, dim, val, inl, aircraft: w(f"{case}/0/{fld}", cls, fld, f"""dimensions {dim}; internalField uniform {val};
boundaryField {{ inlet {{ type fixedValue; value uniform {inl}; }} outlet {{ type zeroGradient; }} sides {{ type zeroGradient; }} aircraft {{ {aircraft} }} }}""")
    bf("volScalarField", "p", "[1 -1 -2 0 0 0 0]", p, p, "type zeroGradient;")
    bf("volScalarField", "T", "[0 0 0 1 0 0 0]", T, T, "type zeroGradient;")
    bf("volVectorField", "U", "[0 1 -1 0 0 0 0]", f"({U} 0 0)", f"({U} 0 0)", "type slip;")
    open(os.path.join(case, "Allrun"), "w").write(f"""#!/bin/bash
source /usr/share/openfoam/etc/bashrc 2>/dev/null
cd "$(dirname "$0")"
blockMesh > log.blockMesh 2>&1
snappyHexMesh -overwrite > log.snappy 2>&1
checkMesh > log.checkMesh 2>&1
decomposePar -force > log.decompose 2>&1
# stage 1: first-order upwind, small CFL, until 6 ms (robust start-up of the impulsive flow)
cp system/controlDict.stage1 system/controlDict
mpirun --allow-run-as-root --oversubscribe -np 4 rhoCentralFoam -parallel > log.rhoCentralFoam.stage1 2>&1
# stage 2: second-order vanLeer
cp system/fvSchemes.vanLeer system/fvSchemes
cp system/controlDict.stage2 system/controlDict
mpirun --allow-run-as-root --oversubscribe -np 4 rhoCentralFoam -parallel > log.rhoCentralFoam 2>&1
reconstructPar -latestTime > log.reconstruct 2>&1
""")
    os.chmod(os.path.join(case, "Allrun"), 0o755)
    return case, dict(M=M, h=h, T=T, p=p, rho=rho, U=U, a=a, name=name)

if __name__ == "__main__":
    M = float(sys.argv[1]) if len(sys.argv) > 1 else 1.2
    print(make(M=M))
