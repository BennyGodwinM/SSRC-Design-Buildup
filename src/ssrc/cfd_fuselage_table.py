"""Run the axisymmetric open-inlet body (current params) at several Mach numbers and store D/q of the external pressure drag
(lip + outer wall, base excluded because the engineering model carries base drag separately) into params['cfd_fuselage']."""
import sys, json
from . import export_cfd_axi as X, cfd_run as R, cfd_axi_study as S
from .design import Design, load, PARAMS
from .atmos import isa
def one(M, f, t_end=0.024):
    d = Design(); name = f"axi_tab_M{int(M*100)}_f{f:g}"
    case, info = X.make_inlet(M=M, f=f, d=d, pback=None, name=name, uface_scale=1.0)
    R.advance(case, 0.004, "first", 100); tl = R.advance(case, t_end, "second", 450)
    r = S.P.forces(case, S.PINF, ["lip", "body", "base"])
    q = 0.5*1.4*S.PINF*M*M
    return dict(M=M, f=f, t=tl, lip=r["lip"]["Fx"], body=r["body"]["Fx"], base=r["base"]["Fx"], DoQ=(r["lip"]["Fx"]+r["body"]["Fx"])/q)
if __name__ == "__main__":
    M = float(sys.argv[1]); f = float(sys.argv[2]); out = one(M, f); print(json.dumps(out))
    P = load(); tab = P.setdefault("cfd_fuselage", {"_doc": "D/q [m2] of lip + outer-wall pressure drag from axisymmetric Euler CFD of the real open-inlet body (see report CFD section)", "table": {}})
    tab["table"][str(M)] = dict(DoQ=out["DoQ"], f=f, lip_N=out["lip"], body_N=out["body"], base_N=out["base"]); json.dump(P, open(PARAMS, "w"), indent=1)
