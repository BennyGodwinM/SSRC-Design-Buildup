"""Fast axisymmetric Euler drag of an equivalent body (minutes per case): D/q table for a net-area profile S(x) (closed equivalent body).
python3 axi_body.py --params params/ssrc1_revG.json --alt 9000 --M 0.9,1.0,1.05,1.1 [--profile profile.csv] [--tag t] [--f 0.35]
profile.csv: columns x_m, S_cm2 (net cross-section area incl. engine/jet subtraction); default = chain S_net_closed of --params at --alt.
Method (same as Rev D aft study, src/ssrc/export_cfd_axi.py make_equiv): 5-degree wedge, rhoCentralFoam, 4 ms first order then second order to 24 ms; D = pressure force on the wall x 72.
Outputs results/axi_<tag>.json: D_N, D_over_q_m2 per Mach, cumulative drag vs x."""
import sys, os, json, argparse, time, numpy as np
from common import S, ROOT, HERE
from ssrc import export_cfd_axi as X, cfd_run as R, cfd_post as PP, aero as AERO
from ssrc.design import Design
from ssrc.atmos import isa
from ssrc.aft_study import cum_drag

def adv(case, t_end, scheme, nproc):
    """Like cfd_run.advance but with no timeout and NO pkill (the 3-D queue shares this container)."""
    R.setup(case, nproc); R.sh(f"cp system/fvSchemes.{scheme} system/fvSchemes", case)
    R.sh(f"sed -i 's/endTime [0-9.e-]*;/endTime {t_end};/; s/writeInterval [0-9.e-]*;/writeInterval 0.0005;/' system/controlDict", case)
    if R.latest(case) < t_end - 1e-9: R.sh(f"mpirun --allow-run-as-root --oversubscribe -np {nproc} rhoCentralFoam -parallel >> log.run 2>&1", case)
    return R.latest(case)

def run(params, alt, Ms, profile=None, tag="axi", f=0.35, t_end=0.024, nproc=4):
    P = json.load(open(params)); d = Design(P); out = dict(tag=tag, params=params, alt_m=alt, f=f, cases={})
    A0 = AERO.Aero(d, h=alt); S_net = np.asarray(A0.S_net_closed, float)
    if profile:
        a = np.loadtxt(profile, delimiter=",", skiprows=1); S_net = np.interp(d.x, a[:, 0], a[:, 1] * 1e-4)
    class FakeA:
        def __init__(self, d_): self.S_net_closed = S_net
    orig = AERO.Aero; AERO.Aero = FakeA
    try:
        for M in Ms:
            T, p, rho, a_, mu = isa(alt); pinf = float(p); q = 0.5 * 1.4 * pinf * M * M; t0 = time.time()
            name = f"axb_{tag}_M{int(round(M*100))}_h{alt/1000:g}"
            case, info = X.make_equiv(M=M, h=alt, f=f, name=name, d=d, nproc=nproc)
            tl = adv(case, 0.004, "first", nproc); tl = adv(case, t_end, "second", nproc)
            r = PP.forces(case, pinf, ["body"]); Fx = float(r["body"]["Fx"])
            xs, cum = cum_drag(case, d); k = 72.0 / 72.0
            out["cases"][f"{M:g}"] = dict(t=tl, D_N=Fx, D_over_q_m2=Fx / q, q=q, wall_s=time.time() - t0, x=xs, cum_N=cum)
            print(name, "t %.4f D %.1f N  D/q %.5f m2  (%.0f s)" % (tl, Fx, Fx / q, time.time() - t0), flush=True)
            S.shutil.rmtree(case, ignore_errors=True)
    finally: AERO.Aero = orig
    json.dump(out, open(os.path.join(HERE, "results", f"axi_{tag}.json"), "w"), indent=1); return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--params", default="params/ssrc1_revG.json"); ap.add_argument("--alt", type=float, default=9000.0); ap.add_argument("--M", default="1.05")
    ap.add_argument("--profile"); ap.add_argument("--tag", default="axi"); ap.add_argument("--f", type=float, default=0.35); ap.add_argument("--nproc", type=int, default=4); a = ap.parse_args()
    run(a.params, a.alt, [float(x) for x in a.M.split(",")], a.profile, a.tag, a.f, nproc=a.nproc)
