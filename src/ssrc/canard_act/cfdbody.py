"""Canard + nose-body 3-D Euler CFD (OpenFOAM): hinge torque about a pivot axis x = x_p with the real fuselage (radius 0.075 m at the canard).
Case = (Mach, body angle of attack alpha, canard deflection delta about the pivot). Loads on canard faces only (outside the body radius).
python3 -m ssrc.canard_act.cfdbody <Mach> <alpha_deg> <delta_deg> [t_end] [xp_m_abs]   -> analysis/canard/cfd_body.json"""
import os, sys, json, time, glob, numpy as np
from .. import export_openfoam as xo, cfd_run
from ..design import ROOT, Design
from ..reve import load_E, canard_surface
from ..atmos import isa
DB = os.path.join(ROOT, "analysis", "canard", "cfd_body.json")
XP0 = 0.73     # pivot used for the geometry rotation only (any axis gives the same panel pose family; torque is re-referenced afterwards)

def build_stl(path, delta, xp=XP0, xend=1.55):
    import cadquery as cq
    from ..export_cad import surface_solid
    P = load_E(); d = Design(P); can = canard_surface(P)
    xs = np.linspace(0.0, xend, 70); r = np.maximum(np.interp(xs, d.x, d.r), 0.003); r[-6:] *= np.linspace(1, 0.05, 6)
    body = cq.Workplane("XY").add(cq.Solid.makeLoft([cq.Wire.makeCircle(float(rr), cq.Vector(float(x), 0, 0), cq.Vector(1, 0, 0)) for x, rr in zip(xs, r)], True))
    cs = surface_solid(can, 0).rotate((xp, 0, 0), (xp, 1, 0), float(delta))
    cq.exporters.export(body.union(cs, clean=False), path, tolerance=0.0005, angularTolerance=0.06); return path

def forces(case, t, pinf):
    import pyvista as pv
    tt = f"{t:g}"
    cfd_run.sh(f"rm -rf VTK; reconstructPar -time {tt} > log.rec 2>&1; foamToVTK -time {tt} -patches '(aircraft)' > log.vtk 2>&1", case)
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "aircraft.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"]); c = b.cell_centers().points
    return (p-pinf)[:, None]*n*A[:, None], c

def post(case, M, alpha, delta, h=3000.0, t=None, xps=None):
    P = load_E(); d = Design(P); can = canard_surface(P); T, p, rho, a, mu = isa(h); q = 0.5*float(rho)*(M*float(a))**2
    t = t or cfd_run.latest(case); F, c = forces(case, t, float(p))
    rb = np.interp(c[:, 0], d.x, d.r); ex = (np.hypot(c[:, 1], c[:, 2]) > rb+0.002) & (c[:, 0] > can["x_le"]-0.01) & (c[:, 0] < can["x_le"]+can["cr"]+0.03) & (c[:, 1] > 0)
    Fz = F[ex, 2]; Fx = F[ex, 0]; x = c[ex, 0]-can["x_le"]; z = c[ex, 2]; y = c[ex, 1]
    N = Fz.sum(); out = dict(M=M, alpha_deg=alpha, delta_deg=delta, h=h, q=float(q), t=float(t), N_exposed=float(N), xcp_m=float((x*Fz).sum()/N), ycp_m=float((y*Fz).sum()/N), Fx=float(Fx.sum()),
                             Mx_root_Nm=float((y*Fz).sum()), S_exposed_check=None)
    out["moment_about_LE_root"] = float((x*Fz).sum()); out["z_Fx"] = float((z*Fx).sum()); out["wall_note"] = "x from canard root LE; torque about axis x_p = N*(xcp - x_p) (+ restoring when CP aft of pivot)"
    return out

def run(M, alpha, delta, t_end=0.003, level=(1, 3), tag=None):
    tag = tag or f"cb_M{int(round(M*100)):03d}_a{alpha:g}_d{delta:g}"
    sp = os.path.join(ROOT, "cfd", "stl"); os.makedirs(sp, exist_ok=True); s = build_stl(os.path.join(sp, f"{tag}.stl"), delta)
    case, info = xo.make(M=M, name=tag, stl=s, bbox=(-0.1, 1.6, 0.8, 0.8), level=level, dx0=0.04, loc=(0.3, 0.3, 0.3))
    ar = np.radians(alpha); U = info["U"]
    pth = os.path.join(case, "0", "U"); txt = open(pth).read().replace(f"({U} 0 0)", f"({U*np.cos(ar):.4f} 0 {U*np.sin(ar):.4f})"); open(pth, "w").write(txt)
    cfd_run.sh("blockMesh > log.blockMesh 2>&1; snappyHexMesh -overwrite > log.snappy 2>&1; checkMesh > log.checkMesh 2>&1", case)
    cfd_run.advance(case, 0.0008, "first", 3000); cfd_run.advance(case, t_end, "second", 6000)
    r = post(case, M, alpha, delta); r["tag"] = tag
    rows = json.load(open(DB)) if os.path.exists(DB) else []
    rows = [x for x in rows if x["tag"] != tag]+[r]; json.dump(rows, open(DB, "w"), indent=1); print(r, flush=True); return r

if __name__ == "__main__":
    M = float(sys.argv[1]); al = float(sys.argv[2]); de = float(sys.argv[3]); te = float(sys.argv[4]) if len(sys.argv) > 4 else 0.003
    run(M, al, de, te)
