"""Extra 3-D Euler lift runs for calibrating the fast aero model (same pipeline/mesh as reve_cfd_alpha, Rev E at 3 km).
python3 -m ssrc.aerofast.cfd_matrix <tag> <stl> <M> <alpha_deg>  -> analysis/aerofast/cfd_lift.json (rows incl. component split, CLa, NP).
Forces from surface pressure; wing/canard/body split by distance from the fuselage radius (as reve_cfd_alpha). Pressure only (Euler): no friction."""
import os, sys, json, time, numpy as np
from .. import reve_cfd_alpha as rc, export_openfoam as xo, cfd_run
from ..reve import load_E, RevE
from ..atmos import isa, GAMMA
from ..design import ROOT

def config(cfg):
    """Return (Design, xcg, canard-or-None, ctrl surface dict) for config 'E' (Rev E canard-delta) or 'D' (Rev D clipped delta + aft tail, params/ssrc1.json)."""
    from ..design import Design, load
    from ..mass import summary
    if cfg == "E":
        from . import data; P = data.reve_cfd_params(); P.pop("cfd_pitch_cal", None); R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); return R.d, R.ms["x_cg"], R.d.wing["mac"]
    d = Design(load()); return d, summary(d)["x_cg"], d.wing["mac"]

def analyse(tag, case, M, alpha, cfg="E"):
    d, xcg, mac = config(cfg); S = d.wing["area"]
    T, p, rho, a, mu = isa(3000.0); q = 0.5*float(rho)*(M*float(a))**2
    f = rc.forces(case, alpha); ca, sa = np.cos(np.radians(alpha)), np.sin(np.radians(alpha))
    Lc = f["Fz"]*ca - f["Fx"]*sa; L = Lc.sum(); Mnu = ((xcg-f["x"])*f["Fz"]).sum()      # lift normal to the freestream; moment from Fz (nose-up positive for lift ahead of CG)
    ex = f["r"] > np.interp(f["x"], d.x, d.r)+0.004; flat = np.abs(f["y"]) > np.abs(f["z"])
    w = d.wing; t = d.htail if cfg == "D" else None
    if cfg == "E": wing = ex & flat & (f["x"] > 1.5); ctl = ex & (f["x"] < 1.5)
    else: wing = ex & flat & (f["x"] < t["x_le"]-0.02); ctl = ex & flat & (f["x"] >= t["x_le"]-0.02)
    mom = lambda m: float(((xcg-f["x"][m])*f["Fz"][m]).sum()); ar = np.radians(alpha) if alpha else np.nan
    return dict(tag=tag, cfg=cfg, M=M, alpha=alpha, L_N=float(L), CLa=float(L/(q*S*ar)), dM_dalpha=float(Mnu/ar), M_nose_Nm=float(Mnu), x_np=float(xcg-Mnu/L) if alpha else None, SM_pct=float(100*(-Mnu/L)/mac) if alpha else None,
                L_wing_N=float(Lc[wing].sum()), L_canard_N=float(Lc[ctl].sum()), L_body_N=float(Lc[~ex].sum()), Mnu_wing=mom(wing), Mnu_canard=mom(ctl), Mnu_body=mom(~ex),
                x_cg=float(xcg), mac=float(mac), q=float(q), t=f["t"], CD_press=float((f["Fx"]*ca + f["Fz"]*sa).sum()/(q*S)))

def reanalyse(tag, M, alpha, cfg="E"):
    """Re-run the post-processing of an existing case (after reconstruct) and store the row."""
    case = os.path.join(ROOT, "cfd", "openfoam", tag); res = analyse(tag, case, M, alpha, cfg)
    db = os.path.join(ROOT, "analysis", "aerofast", "cfd_lift.json"); rows = json.load(open(db)) if os.path.exists(db) else []
    old = [r for r in rows if r["tag"] == tag]; res["wall_s"] = old[0]["wall_s"] if old else None
    json.dump([r for r in rows if r["tag"] != tag]+[res], open(db, "w"), indent=1); return res

if __name__ == "__main__":
    if sys.argv[1] == "reanalyse": print(reanalyse(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), os.environ.get("AF_CFG", "E"))); sys.exit()
    if os.environ.get("AF_DX0"):
        import functools; xo.make = functools.partial(xo.make, dx0=float(os.environ["AF_DX0"]))   # mesh-convergence runs: base cell size, surface cell = dx0/8
    if os.environ.get("AF_BBOX"):          # reduced domain (supersonic: nothing travels upstream): "xmin,xmax,ymax,zmax"
        import functools; xo.make = functools.partial(xo.make, bbox=tuple(float(v) for v in os.environ["AF_BBOX"].split(",")))
    if os.environ.get("AF_REFCANARD"):      # local refinement around the canard: 3 mm cells within 25 mm, 6 mm within 60 mm (canard is under-resolved at the base 12.5 mm)
        import functools; xo.make = functools.partial(xo.make, ref_stls={"canard": os.path.abspath(sys.argv[2]).replace(".stl", "_htail.stl")}, ref_levels={"canard": ((0.025, 5), (0.06, 4))})
    tag, stl, M, alpha = sys.argv[1], os.path.abspath(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    case, info, wall = rc.run(tag, stl, alpha, M=M, t_end=float(os.environ.get("AF_TEND", 0.020))); res = analyse(tag, case, M, alpha, os.environ.get("AF_CFG", "E")); res["wall_s"] = wall
    db = os.path.join(ROOT, "analysis", "aerofast", "cfd_lift.json"); os.makedirs(os.path.dirname(db), exist_ok=True)
    rows = json.load(open(db)) if os.path.exists(db) else []
    json.dump([r for r in rows if r["tag"] != tag]+[res], open(db, "w"), indent=1); print(res, flush=True)
