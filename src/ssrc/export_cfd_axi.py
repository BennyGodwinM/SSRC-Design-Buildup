"""Axisymmetric (5-degree wedge) OpenFOAM cases from the parametric fuselage: (a) a sharp cone for solver verification against
Taylor-Maccoll, (b) the SSRC-1 body of revolution with the REAL open inlet (sharp cowl lip, duct bore, engine-face outlet).
Mesh: blockMesh multi-block, body fitted; solver rhoCentralFoam (Kurganov, vanLeer reconstruction, Euler time, Euler equations).
Forces are integrated in post.py from the wall patches (foamToVTK + pyvista) and reported per patch so lip, outer skin, duct wall
and base can be bookkept separately."""
import os, shutil, numpy as np
from .design import Design, ROOT
from .atmos import isa
from .export_openfoam import w

TH = np.radians(5.0)          # wedge angle
TAN = np.tan(TH/2)

def _pl(pts):
    return "(" + " ".join("(%.12f %.12f %.12f)" % p for p in pts) + ")"

class Blk:
    """Collects vertices/blocks/edges for blockMesh in the (x, r) half plane with z = +-r tan(th/2)."""
    def __init__(self): self.v = []; self.idx = {}; self.blocks = []; self.edges = []; self.patches = {}
    def V(self, x, r, side):
        z = (r*TAN)*(1 if side == "f" else -1) if r > 0 else 0.0
        key = (round(x, 9), round(r, 9), side if r > 0 else "a")
        if key not in self.idx: self.idx[key] = len(self.v); self.v.append((x, r, z))
        return self.idx[key]
    def edge(self, a, b, pts):
        if len(pts) > 0: self.edges.append("polyLine %d %d %s" % (a, b, _pl(pts)))
    def block(self, x0, x1, rb, rt, n, gr, zone="fluid"):
        """rb(x), rt(x): bottom/top radius functions; n=(nx,nr); gr=(grx,grr) simpleGrading strings. Returns face-vertex ids."""
        c = {}
        for s in ("b", "f"):
            side = "b" if s == "b" else "f"
            c[(0, 0, s)] = self.V(x0, rb(x0), side); c[(1, 0, s)] = self.V(x1, rb(x1), side)
            c[(1, 1, s)] = self.V(x1, rt(x1), side); c[(0, 1, s)] = self.V(x0, rt(x0), side)
        ids = [c[(0, 0, "b")], c[(1, 0, "b")], c[(1, 1, "b")], c[(0, 1, "b")], c[(0, 0, "f")], c[(1, 0, "f")], c[(1, 1, "f")], c[(0, 1, "f")]]
        self.blocks.append("hex (%s) fluid (%d %d 1) simpleGrading (%s %s 1)" % (" ".join(map(str, ids)), n[0], n[1], gr[0], gr[1]))
        xs = np.linspace(x0, x1, 41)[1:-1]
        for side, a, b in (("b", c[(0, 0, "b")], c[(1, 0, "b")]), ("f", c[(0, 0, "f")], c[(1, 0, "f")])):
            pts = [(x, rb(x), (rb(x)*TAN)*(1 if side == "f" else -1)) for x in xs]
            if max(abs(rb(x)-np.interp(x, [x0, x1], [rb(x0), rb(x1)])) for x in xs) > 1e-9: self.edge(a, b, pts)
        for side, a, b in (("b", c[(0, 1, "b")], c[(1, 1, "b")]), ("f", c[(0, 1, "f")], c[(1, 1, "f")])):
            pts = [(x, rt(x), (rt(x)*TAN)*(1 if side == "f" else -1)) for x in xs]
            if max(abs(rt(x)-np.interp(x, [x0, x1], [rt(x0), rt(x1)])) for x in xs) > 1e-9: self.edge(a, b, pts)
        return dict(c=c, ids=ids)
    def face(self, blk, which):
        """Return a face (4 vertex ids) of a block: 'l','r','b','t'."""
        c = blk["c"]
        m = {"l": [(0, 0, "b"), (0, 0, "f"), (0, 1, "f"), (0, 1, "b")], "r": [(1, 0, "b"), (1, 1, "b"), (1, 1, "f"), (1, 0, "f")],
             "b": [(0, 0, "b"), (1, 0, "b"), (1, 0, "f"), (0, 0, "f")], "t": [(0, 1, "b"), (0, 1, "f"), (1, 1, "f"), (1, 1, "b")]}[which]
        return "(" + " ".join(str(c[k]) for k in m) + ")"
    def add(self, patch, ptype, blk, which):
        self.patches.setdefault(patch, [ptype, []])[1].append(self.face(blk, which))
    def write(self, path, front_back="wedge"):
        v = "\n".join("  (%.12f %.12f %.12f)" % p for p in self.v)
        b = "\n".join("  " + s for s in self.blocks)
        e = "\n".join("  " + s for s in self.edges)
        pt = ""
        for n, (t, fs) in self.patches.items(): pt += " %s { type %s; faces ( %s ); }\n" % (n, t, " ".join(fs))
        # front and back wedge faces of every block
        fr = []; bk = []
        for blk in self.blocks:
            ids = list(map(int, blk.split("(")[1].split(")")[0].split()))
            bk.append("(%d %d %d %d)" % (ids[0], ids[3], ids[2], ids[1])); fr.append("(%d %d %d %d)" % (ids[4], ids[5], ids[6], ids[7]))
        pt += " front { type wedge; faces ( %s ); }\n back { type wedge; faces ( %s ); }\n" % (" ".join(fr), " ".join(bk))
        txt = "convertToMeters 1;\nvertices (\n%s\n);\nblocks (\n%s\n);\nedges (\n%s\n);\nboundary (\n%s);\nmergePatchPairs ();\n" % (v, b, e, pt)
        w(path, "dictionary", "blockMeshDict", txt)

def grading_geo(n, first, total):
    """simpleGrading expansion ratio (last/first) for n cells with the first cell = first, total length total."""
    from scipy.optimize import brentq
    f = lambda q: first*(q**n-1)/(q-1)-total if abs(q-1) > 1e-9 else first*n-total
    q = brentq(f, 1.000001, 3.0) if first*n < total else 1.0
    return q**(n-1)

def common_files(case, M, h, nproc, end_time, co):
    T, p, rho, a, mu = isa(h); T, p, rho, a = float(T), float(p), float(rho), float(a); U = M*a
    ctl = f"""application rhoCentralFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime {end_time};
deltaT 1e-7; adjustTimeStep yes; maxCo {co}; maxDeltaT 2e-5; writeControl adjustableRunTime; writeInterval {end_time/4:.6f}; purgeWrite 2;
writeFormat ascii; writePrecision 9; writeCompression off; timeFormat general; timePrecision 7; runTimeModifiable true;"""
    w(f"{case}/system/controlDict", "dictionary", "controlDict", ctl)
    def sch(flux, interp):
        return f"""fluxScheme {flux};
ddtSchemes {{ default Euler; }}
gradSchemes {{ default Gauss linear; }}
divSchemes {{ default none; div(tauMC) Gauss linear; }}
laplacianSchemes {{ default Gauss linear corrected; }}
interpolationSchemes {{ default linear; reconstruct(rho) {interp}; reconstruct(U) {interp}V; reconstruct(T) {interp}; }}
snGradSchemes {{ default corrected; }}"""
    w(f"{case}/system/fvSchemes", "dictionary", "fvSchemes", sch("Kurganov", "vanLeer").replace("upwindV", "upwind"))
    w(f"{case}/system/fvSchemes.first", "dictionary", "fvSchemes", sch("Kurganov", "upwind").replace("upwindV", "upwind"))
    w(f"{case}/system/fvSchemes.second", "dictionary", "fvSchemes", sch("Kurganov", "vanLeer"))
    w(f"{case}/system/fvSolution", "dictionary", "fvSolution", """solvers { "(rho|rhoU|rhoE)" { solver diagonal; } U { solver smoothSolver; smoother GaussSeidel; nSweeps 2; tolerance 1e-09; relTol 0; } "(e|h)" { $U; tolerance 1e-10; relTol 0; } }
PIMPLE { nOuterCorrectors 1; }""")
    w(f"{case}/system/decomposeParDict", "dictionary", "decomposeParDict", f"numberOfSubdomains {nproc}; method simple; simpleCoeffs {{ n ({nproc} 1 1); delta 0.001; }}")
    w(f"{case}/constant/thermophysicalProperties", "dictionary", "thermophysicalProperties", """thermoType { type hePsiThermo; mixture pureMixture; transport const; thermo hConst; equationOfState perfectGas; specie specie; energy sensibleInternalEnergy; }
mixture { specie { nMoles 1; molWeight 28.96; } thermodynamics { Cp 1005; Hf 0; } transport { mu 0; Pr 1; } }""")
    w(f"{case}/constant/turbulenceProperties", "dictionary", "turbulenceProperties", "simulationType laminar;")
    return dict(T=T, p=p, rho=rho, a=a, U=U, M=M, h=h)

def fields(case, fs, walls, extra_p="", extra_U="", extra_T="", wedge=True):
    T, p, U = fs["T"], fs["p"], fs["U"]
    def w3(fld, cls, dim, val, inl, wallbc, ex):
        wb = "".join(f" {n} {{ {wallbc} }}" for n in walls)
        w(f"{case}/0/{fld}", cls, fld, f"dimensions {dim}; internalField uniform {val};\nboundaryField {{ inlet {{ type fixedValue; value uniform {inl}; }} outlet {{ type zeroGradient; }} top {{ type zeroGradient; }}{wb}{ex} front {{ type wedge; }} back {{ type wedge; }} }}")
    w3("p", "volScalarField", "[1 -1 -2 0 0 0 0]", p, p, "type zeroGradient;", extra_p)
    w3("T", "volScalarField", "[0 0 0 1 0 0 0]", T, T, "type zeroGradient;", extra_T)
    w3("U", "volVectorField", "[0 1 -1 0 0 0 0]", f"({U} 0 0)", f"({U} 0 0)", "type slip;", extra_U)

def make_cone(M=1.2, h=3000.0, half_deg=10.0, Lc=1.0, f=1.0, name=None, nproc=4, end_time=0.012, co=0.3):
    name = name or f"axi_cone_f{f:g}"
    case = os.path.join(ROOT, "cfd", "openfoam", name)
    if os.path.exists(case): shutil.rmtree(case)
    th = np.radians(half_deg); Rb = Lc*np.tan(th); R = 1.5; X0 = -0.4; X1 = Lc+0.8
    B = Blk(); r_cone = lambda x: x*np.tan(th); zero = lambda x: 0.0; top = lambda x: R
    nx1, nx3, nx4 = int(40*f), int(100*f), int(40*f); nr = int(60*f)
    b1 = B.block(X0, 0.0, zero, top, (nx1, nr), ("1", "10"))
    b3 = B.block(0.0, Lc, r_cone, top, (nx3, nr), ("1", "10"))
    b4a = B.block(Lc, X1, zero, lambda x: Rb, (nx4, int(0.2*nr)+3), ("4", "1"))
    b4b = B.block(Lc, X1, lambda x: Rb, top, (nx4, nr), ("4", "10"))
    B.add("inlet", "patch", b1, "l"); B.add("top", "patch", b1, "t"); B.add("top", "patch", b3, "t"); B.add("top", "patch", b4b, "t")
    B.add("outlet", "patch", b4a, "r"); B.add("outlet", "patch", b4b, "r")
    B.add("cone", "wall", b3, "b"); B.add("base", "wall", b4a, "l")
    # b1 bottom is the axis (collapsed); b4a bottom axis too
    B.write(f"{case}/system/blockMeshDict")
    fs = common_files(case, M, h, nproc, end_time, co); fields(case, fs, ["cone", "base"], wedge=True)
    return case, fs, dict(Rb=Rb, Lc=Lc, half_deg=half_deg)

RUN = """#!/bin/bash
source /usr/share/openfoam/etc/bashrc 2>/dev/null
cd "$(dirname "$0")"
[ -d constant/polyMesh ] || { blockMesh > log.blockMesh 2>&1; checkMesh > log.checkMesh 2>&1; }
"""

def _face_Mach(mdot, A, p0, T0):
    from scipy.optimize import brentq
    R, g = 287.053, 1.4
    f = lambda M: A*p0/np.sqrt(R*T0)*M*np.sqrt(g)*(1+0.2*M*M)**-3 - mdot
    return brentq(f, 1e-4, 0.95)

def make_inlet(M=1.2, h=3000.0, f=1.0, mdot_scale=1.0, name=None, nproc=4, end_time=0.016, co=0.3, d=None, X0=-0.5, R=1.6, tail=1.0, closed=False, jet=True, uface_scale=1.0, d_override=None, pback=None):
    """Body of revolution of SSRC-1 with open sharp-lip inlet and duct to the engine face (patch 'engineface', fixed-velocity outflow = engine demand)."""
    d = d or Design(); L = d.L; xf = d.x_eng_face
    name = name or f"axi_inlet_f{f:g}"
    case = os.path.join(ROOT, "cfd", "openfoam", name)
    if os.path.exists(case): shutil.rmtree(case)
    rout = lambda x: float(np.interp(x, d.x, d.r)); rin = lambda x: float(np.interp(x, d.x, d.duct_radius()))
    rc = rin(0.0); ro0 = rout(0.0); X1 = L+tail
    zero = lambda x: 0.0; top = lambda x: R; rcf = lambda x: rc; roo = lambda x: ro0
    B = Blk()
    nxu = int(70*f); nA = max(int(16*f), 4); nb = max(int(round(2*f)), 1); nc = int(60*f)
    first = 1.0e-3/f; q = grading_geo(nc, first, R-ro0)
    qu = 1.0/grading_geo(nxu, 1.2e-3/f, -X0)
    gx_o = "((0.1071 %d 3) (0.6429 %d 1) (0.25 %d 1))" % (int(60*f), int(150*f), int(50*f)); nxo = int(60*f)+int(150*f)+int(50*f)
    Ua = B.block(X0, 0.0, zero, rcf, (nxu, nA), (f"{qu:.4f}", "1"))
    Ub = B.block(X0, 0.0, rcf, roo, (nxu, nb), (f"{qu:.4f}", "1"))
    Uc = B.block(X0, 0.0, roo, top, (nxu, nc), (f"{qu:.4f}", f"{q:.4f}"))
    gx_d = "((0.14 %d 3) (0.86 %d 1))" % (int(50*f), int(130*f)); nxd = int(50*f)+int(130*f)
    D = B.block(0.0, xf, zero, rin, (nxd, nA), (gx_d, "1"))
    O = B.block(0.0, L, rout, top, (nxo, nc), (gx_o, f"{q:.4f}"))
    ntl = int(40*f); rL = rout(L); rj = float(d.r_jet)
    Aj = B.block(L, X1, zero, lambda x: rj, (ntl, max(int(8*f), 3)), ("6", "1"))
    Ak = B.block(L, X1, lambda x: rj, lambda x: rL, (ntl, max(int(round(3*f)), 2)), ("6", "1"))
    Ab = B.block(L, X1, lambda x: rL, top, (ntl, nc), ("6", f"{q:.4f}"))
    B.add("inlet", "patch", Ua, "l"); B.add("inlet", "patch", Ub, "l"); B.add("inlet", "patch", Uc, "l")
    for b in (Uc, O, Ab): B.add("top", "patch", b, "t")
    B.add("outlet", "patch", Aj, "r"); B.add("outlet", "patch", Ak, "r"); B.add("outlet", "patch", Ab, "r")
    B.add("lip", "wall", Ub, "r"); B.add("body", "wall", O, "b"); B.add("duct", "wall", D, "t"); B.add("base", "wall", Ak, "l"); B.add("jet", "patch" if jet else "wall", Aj, "l")
    B.add("engineface", "patch", D, "r")
    B.write(f"{case}/system/blockMeshDict")
    fs = common_files(case, M, h, nproc, end_time, co)
    # engine demand at the engine face
    T, p, a = fs["T"], fs["p"], fs["a"]; p0 = p*(1+0.2*M*M)**3.5*0.993; T0 = T*(1+0.2*M*M)       # normal-shock total-pressure recovery at M1.2 ~ 0.993
    mdot = d.engine.perf(M, h, install=d.p["engine"]["install_loss"])[2]*mdot_scale if not closed else 0.0
    Af = np.pi*rin(xf)**2
    if closed: Mf = 0.0
    else: Mf = _face_Mach(mdot, Af, p0, T0)
    Tf = T0/(1+0.2*Mf**2); Uf = Mf*np.sqrt(1.4*287.053*Tf)*uface_scale
    walls = ["lip", "body", "duct", "base"] + ([] if jet else ["jet"])
    ex_U = f" engineface {{ type fixedValue; value uniform ({Uf:.5f} 0 0); }}"; ex_p = " engineface { type zeroGradient; }"; ex_T = " engineface { type zeroGradient; }"
    if pback is not None:
        ex_U = " engineface { type zeroGradient; }"; ex_p = f" engineface {{ type fixedValue; value uniform {pback:.2f}; }}"
    jinfo = {}
    if jet:
        F_net, mf, md = d.engine.perf(M, h, install=d.p["engine"]["install_loss"]); F_net, mf, md = float(F_net), float(mf), float(md)
        Fg = F_net+md*mdot_scale*fs["U"]; me = md*mdot_scale+mf; Ae = np.pi*rj**2; g = 1.4; Rg = 287.053
        sq = (Fg+p*Ae)/(me*(np.sqrt(g)+1/np.sqrt(g))); Te = sq**2/Rg; ue = np.sqrt(g*Rg*Te); pe = me*np.sqrt(Rg*Te)/(np.sqrt(g)*Ae)
        jinfo = dict(Fg=Fg, mdot_e=me, Te=float(Te), ue=float(ue), pe=float(pe), pe_over_pinf=float(pe/p))
        ex_U += f" jet {{ type fixedValue; value uniform ({ue:.4f} 0 0); }}"; ex_p += f" jet {{ type fixedValue; value uniform {pe:.3f}; }}"; ex_T += f" jet {{ type fixedValue; value uniform {Te:.3f}; }}"
    fields(case, fs, walls, extra_p=ex_p, extra_U=ex_U, extra_T=ex_T)
    # initialise the duct at the engine-face state (subsonic ram-compressed air) so the slow duct flush does not control convergence
    pf = p0/(1+0.2*Mf**2)**3.5
    cyl = ""
    xs_ = np.arange(0.0005, xf-0.01, 0.1)
    for x_a in xs_:
        x_b = min(x_a+0.1, xf-0.005); rr = rin(x_a)*0.92
        cyl += f"  cylinderToCell {{ p1 ({x_a:.4f} 0 0); p2 ({x_b:.4f} 0 0); radius {rr:.5f}; fieldValues ( volScalarFieldValue p {pf:.2f} volScalarFieldValue T {Tf:.3f} volVectorFieldValue U ({Uf:.4f} 0 0) ); }}\n"
    w(f"{case}/system/setFieldsDict", "dictionary", "setFieldsDict", "defaultFieldValues ( );\nregions (\n"+cyl+");")
    info = dict(fs, mdot=float(mdot), M_face=float(Mf), U_face=float(Uf), A_face=float(Af), rc=float(rc), A_cap=float(np.pi*rc**2), f=f, cells=None,
                mdot_capture=float(fs["rho"]*fs["U"]*np.pi*rc**2), name=name, jet=jinfo)
    return case, info


def make_equiv(M=1.2, h=3000.0, f=1.0, name=None, nproc=4, end_time=0.016, co=0.3, d=None, X0=-0.5, R=1.6, tail=1.0):
    """Closed, nearly-sharp equivalent body whose area distribution is exactly the area-rule S_net_closed (A_fus - A_cap - base closure)."""
    from .aero import Aero
    d = d or Design(); L = d.L; A = Aero(d)
    name = name or f"axi_equiv_f{f:g}"
    case = os.path.join(ROOT, "cfd", "openfoam", name)
    if os.path.exists(case): shutil.rmtree(case)
    req = np.sqrt(np.maximum(A.S_net_closed, 0)/np.pi); req[-1] = 0.0
    rout = lambda x: float(np.interp(x, d.x, req)); r0 = rout(0.0); X1 = L+tail
    zero = lambda x: 0.0; top = lambda x: R; r0f = lambda x: r0
    B = Blk(); nxu = int(70*f); nc = int(60*f); nA = max(int(round(3*f)), 2)
    q = grading_geo(nc, 1.0e-3/f, R-r0); qu = 1.0/grading_geo(nxu, 1.2e-3/f, -X0)
    gx_o = "((0.1071 %d 3) (0.6429 %d 1) (0.25 %d 1))" % (int(60*f), int(150*f), int(50*f)); nxo = int(60*f)+int(150*f)+int(50*f)
    Ua = B.block(X0, 0.0, zero, r0f, (nxu, nA), (f"{qu:.4f}", "1"))
    Uc = B.block(X0, 0.0, r0f, top, (nxu, nc), (f"{qu:.4f}", f"{q:.4f}"))
    O = B.block(0.0, L, rout, top, (nxo, nc), (gx_o, f"{q:.4f}"))
    Ab = B.block(L, X1, zero, top, (int(40*f), nc), ("6", f"{q:.4f}"))
    B.add("inlet", "patch", Ua, "l"); B.add("inlet", "patch", Uc, "l")
    for b in (Uc, O, Ab): B.add("top", "patch", b, "t")
    B.add("outlet", "patch", Ab, "r"); B.add("nose", "wall", Ua, "r"); B.add("body", "wall", O, "b")
    B.write(f"{case}/system/blockMeshDict")
    fs = common_files(case, M, h, nproc, end_time, co); fields(case, fs, ["nose", "body"])
    return case, dict(fs, name=name, f=f)
