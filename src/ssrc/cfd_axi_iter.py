"""Find the engine-face back pressure that makes the CFD duct swallow the engine's design mass flow (secant on p_back)."""
import sys, json
from . import export_cfd_axi as X, cfd_run as R, cfd_axi_study as S
def run_one(f, pback, t_end, name=None, **kw):
    case, info = X.make_inlet(f=f, pback=pback, name=name, **kw)
    R.advance(case, 0.004, "first", 150)
    tl = 0.004
    while tl < t_end-1e-9:
        tl = R.advance(case, t_end, "second", 500)
        if tl < t_end-1e-9: break
    r, m, pf = S.report(case)
    return case, info, r, m, pf
if __name__ == "__main__":
    f = float(sys.argv[1]); t_end = float(sys.argv[2]); p1 = float(sys.argv[3]); p2 = float(sys.argv[4])
    hist = []
    for pb in (p1, p2):
        c, info, r, m, pf = run_one(f, pb, t_end); hist.append((pb, m)); print(pb, m, {k: round(v["Fx"], 1) for k, v in r.items()}, flush=True)
    target = info["mdot"]
    pb = hist[1][0]+(target-hist[1][1])*(hist[1][0]-hist[0][0])/(hist[1][1]-hist[0][1]); print("secant p_back for mdot %.3f: %.0f" % (target, pb))
