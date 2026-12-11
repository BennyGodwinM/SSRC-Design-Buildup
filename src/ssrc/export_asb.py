"""AeroSandbox model from the parametric design + exports to OpenVSP (.vspscript), XFLR5 (.xml), AVL (.avl); AeroBuildup cross-check."""
import os, json, numpy as np, aerosandbox as asb
from .design import Design, ROOT
from .stability import Stab
from .aero import Aero

def airplane(d=None):
    d = d or Design()
    xcg = Stab(d).x_cg
    def wing_xsecs(s, name, mirror=True, vertical=False):
        t = np.tan(s["sweep_le"]); af = asb.Airfoil("naca00%02d" % int(round(s["tc"]*100)))
        if not vertical:
            xs = [asb.WingXSec(xyz_le=[s["x_le"], 0, 0], chord=s["cr"], airfoil=af),
                  asb.WingXSec(xyz_le=[s["x_le"]+t*s["semi"], s["semi"], 0], chord=s["ct"], airfoil=af)]
        else:
            xs = [asb.WingXSec(xyz_le=[s["x_le"], 0, 0], chord=s["cr"], airfoil=af),
                  asb.WingXSec(xyz_le=[s["x_le"]+t*s["semi"], 0, s["semi"]], chord=s["ct"], airfoil=af)]
        return asb.Wing(name=name, xsecs=xs, symmetric=not vertical)
    xs = np.linspace(0, d.L, 18); r = np.interp(xs, d.x, d.r)
    fus = asb.Fuselage(name="Fuselage", xsecs=[asb.FuselageXSec(xyz_c=[float(x), 0, 0], radius=float(rr)) for x, rr in zip(xs, r)])
    ap = asb.Airplane(name="SSRC-1", xyz_ref=[xcg, 0, 0], wings=[wing_xsecs(d.wing, "Main Wing"), wing_xsecs(d.htail, "Horizontal Tail"), wing_xsecs(d.vtail, "Vertical Tail", vertical=True)],
                      fuselages=[fus], s_ref=d.Sref, c_ref=d.wing["mac"], b_ref=d.wing["span"])
    return ap, xcg

f1 = lambda v: float(np.asarray(v).reshape(-1)[0])

def run(out=os.path.join(ROOT, "exports")):
    os.makedirs(out, exist_ok=True); d = Design(); ap, xcg = airplane(d)
    for fn, name in (("export_OpenVSP_vspscript", "ssrc1_asb.vspscript"), ("export_XFLR", "ssrc1_xflr5.xml"), ("export_AVL", "ssrc1.avl")):
        try:
            getattr(ap, fn)(os.path.join(out, name)); print("wrote", name)
        except Exception as e:
            print("export", fn, "failed:", repr(e)[:160])
    A = Aero(d); S = Stab(d, A); rows = []
    for M in (0.3, 0.6, 0.8, 0.95, 1.1, 1.2, 1.3):
        from .atmos import isa
        T, p, rho, a, mu = isa(3000.0)
        op = asb.OperatingPoint(atmosphere=asb.Atmosphere(altitude=3000.0), velocity=M*float(a), alpha=0.0)
        r0 = asb.AeroBuildup(airplane=ap, op_point=op, xyz_ref=[xcg, 0, 0]).run()
        op2 = asb.OperatingPoint(atmosphere=asb.Atmosphere(altitude=3000.0), velocity=M*float(a), alpha=2.0)
        r2 = asb.AeroBuildup(airplane=ap, op_point=op2, xyz_ref=[xcg, 0, 0]).run()
        cla = (f1(r2["CL"])-f1(r0["CL"]))/np.radians(2.0); cma = (f1(r2["Cm"])-f1(r0["Cm"]))/np.radians(2.0)
        D = S.derivs(M, 3000.0)
        rows.append(dict(M=M, asb_CD0=f1(r0["CD"]), ssrc_CD0=A.cd_parts(M, 0.0)["total"], asb_CLa=cla, ssrc_CLa=D["CLa"], asb_Cma=cma, ssrc_Cma=D["Cm_a"]))
        print({k: round(v, 3) for k, v in rows[-1].items()})
    json.dump(rows, open(os.path.join(ROOT, "analysis", "asb_crosscheck.json"), "w"), indent=1)

if __name__ == "__main__":
    run()
