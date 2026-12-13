"""Body-fitted (axisymmetric wedge, open sharp-lip inlet, jet) CFD study of the aft body. Each variant overrides fuselage knots /
engine tail gap / aft taper fraction in a COPY of params, runs rhoCentralFoam (first-order 4 ms then second-order to t_end) and returns
lip/body/base force and the cumulative axial pressure-drag distribution along x.  Usage: python3 -m ssrc.aft_study <tag> <M> <f> [json overrides]"""
import sys, json, os, numpy as np, glob, pyvista as pv
from . import export_cfd_axi as X, cfd_run as R, cfd_axi_study as S
from .design import Design, load, ROOT
RES = os.path.join(ROOT, "analysis", "aft_study.json")

def build(over=None):
    P = load(); over = over or {}
    if "nose_x" in over: P["fuselage"]["nose_x"] = over["nose_x"]
    if "nose_r" in over: P["fuselage"]["nose_r"] = over["nose_r"]
    for k in ("aft_taper_frac", "tail_gap", "model", "wall_extra_m", "aft_shape_n"):
        if k in over: P["engine"][k] = over[k]
    if "length" in over: P["fuselage"]["length"] = over["length"]
    return P

def cum_drag(case, d, nb=40):
    """cumulative axial pressure force on the outer wall (patch body) from x=0 to x (N)."""
    f = sorted(glob.glob(os.path.join(case, "VTK", "*", "boundary", "body.vtp")))[-1]
    b = pv.read(f).compute_cell_sizes(length=False, area=True, volume=False).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=False, consistent_normals=False)
    p = np.asarray(b.cell_data["p"]); A = np.asarray(b.cell_data["Area"]); n = np.asarray(b.cell_data["Normals"])[:, 0]
    xc = np.asarray(b.cell_centers().points)[:, 0]
    F = (p-S.PINF)*n*A*360/5.0
    xs = np.linspace(0, d.L, nb+1); return xs.tolist(), [float(F[xc <= x].sum()) for x in xs]

def run(tag, M=1.1, f=0.35, over=None, t_end=0.024, h=3000.0, fresh=True):
    P = build(over); d = Design(P)
    name = f"aft_{tag}_M{int(round(M*100))}_f{f:g}"
    case, info = X.make_inlet(M=M, h=h, f=f, d=d, pback=None, name=name)
    R.advance(case, 0.004, "first", 100); tl = R.advance(case, t_end, "second", 500)
    if tl < t_end-1e-9: return dict(tag=tag, incomplete=tl)
    r = S.P.forces(case, S.PINF, ["lip", "body", "base"])
    q = 0.5*1.4*S.PINF*M*M
    xs, cd = cum_drag(case, d)
    out = dict(tag=tag, M=M, f=f, over=over, t=tl, lip=r["lip"]["Fx"], body=r["body"]["Fx"], base=r["base"]["Fx"], DoQ=(r["lip"]["Fx"]+r["body"]["Fx"])/q,
               rmax=float(d.r.max()), Vfus=d.fus_volume(), Swet=d.fus_wetted(), x=xs, cum=cd)
    db = json.load(open(RES)) if os.path.exists(RES) else {}
    db[f"{tag}_M{M}_f{f}"] = out; json.dump(db, open(RES, "w"), indent=1); return out

if __name__ == "__main__":
    tag = sys.argv[1]; M = float(sys.argv[2]); f = float(sys.argv[3]); over = json.loads(sys.argv[4]) if len(sys.argv) > 4 else None
    o = run(tag, M, f, over); print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in o.items() if k not in ("x", "cum")}))
