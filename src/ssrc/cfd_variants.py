import sys, copy, json
from . import export_cfd_axi as X, cfd_run as R, cfd_axi_study as S
from .design import Design, load
def go(kind, f, t_end=0.024, frac=None, pback=143000.0):
    P = load()
    if frac is not None: P["engine"]["aft_taper_frac"] = frac
    d = Design(P)
    if kind == "equiv":
        case, info = X.make_equiv(f=f, d=d, name=f"axi_equiv_f{f:g}")
        R.advance(case, 0.004, "first", 100)
        tl = R.advance(case, t_end, "second", 400)
        r = S.P.forces(case, S.PINF, ["nose", "body"]); return {k: round(v["Fx"], 1) for k, v in r.items()}, tl
    name = f"axi_inlet_f{f:g}" + ("" if frac is None else f"_aft{frac:g}")
    case, info = X.make_inlet(f=f, d=d, pback=pback, name=name)
    R.advance(case, 0.004, "first", 100)
    tl = R.advance(case, t_end, "second", 480)
    if tl < t_end-1e-9: return "incomplete", tl
    r, m, pf = S.report(case); return dict(forces={k: round(v["Fx"], 1) for k, v in r.items()}, mdot=round(m, 3), p_face=round(pf)), tl
if __name__ == "__main__" and sys.argv[1] != "aft":
    kind = sys.argv[1]; f = float(sys.argv[2]); frac = float(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "-" else None
    print(kind, f, frac, go(kind, f, frac=frac))

def aft_variant(r82, r92, f=0.35, t_end=0.024, tag=None, frac=None):
    P = load()
    if frac is not None: P["engine"]["aft_taper_frac"] = frac
    P["fuselage"]["nose_r"][8] = r82; P["fuselage"]["nose_r"][9] = r92
    d = Design(P); name = f"axi_aft_{tag or ('%g_%g' % (r82, r92))}{'' if frac is None else '_fr%g' % frac}_f{f:g}"
    case, info = X.make_inlet(f=f, d=d, pback=143000.0, name=name)
    R.advance(case, 0.004, "first", 100); tl = R.advance(case, t_end, "second", 400)
    r, m, pf = S.report(case)
    return dict(r82=r82, r92=r92, forces={k: round(v["Fx"], 1) for k, v in r.items()}, t=tl, Amax=float(np.pi*d.r.max()**2), rmax=float(d.r.max()))
import numpy as np
if __name__ == "__main__" and sys.argv[1] == "aft":
    print(json.dumps(aft_variant(float(sys.argv[2]), float(sys.argv[3]), f=float(sys.argv[4]) if len(sys.argv) > 4 else 0.35, frac=float(sys.argv[5]) if len(sys.argv) > 5 else None)))
