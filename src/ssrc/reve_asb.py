"""Independent cross-check of Rev E lift slope and neutral point with AeroSandbox AeroBuildup (fast empirical build-up; NOT a validation: it disagrees strongly with
our model supersonically for Rev A-D too). python3 -m ssrc.reve_asb -> analysis/revE_asb.json"""
import json, os, numpy as np, aerosandbox as asb
from .reve import load_E, RevE, canard_surface
from .design import ROOT
from .atmos import isa

def run():
    P = load_E(); R = RevE(P, 1.0); R.set_fuel(1.0, 0.6); d = R.d; can = canard_surface(P); xcg = R.ms["x_cg"]; mac = d.wing["mac"]
    af = lambda tc: asb.Airfoil("naca00%02d" % int(round(tc*100)))
    def wing(s, name, vertical=False):
        t = np.tan(s["sweep_le"]); tip = [s["x_le"]+t*s["semi"], 0 if vertical else s["semi"], s["semi"] if vertical else 0]
        return asb.Wing(name=name, symmetric=not vertical, xsecs=[asb.WingXSec(xyz_le=[s["x_le"], 0, 0], chord=s["cr"], airfoil=af(s["tc"])), asb.WingXSec(xyz_le=tip, chord=s["ct"], airfoil=af(s["tc"]))])
    xs = np.linspace(0, d.L, 40); fus = asb.Fuselage(name="F", xsecs=[asb.FuselageXSec(xyz_c=[float(x), 0, 0], radius=float(np.interp(x, d.x, d.r))) for x in xs])
    ap = asb.Airplane(name="E", xyz_ref=[xcg, 0, 0], wings=[wing(d.wing, "W"), wing(can, "C"), wing(d.vtail, "V", True)], fuselages=[fus], s_ref=d.wing["area"], c_ref=mac, b_ref=d.wing["span"])
    rows = []; f1 = lambda v: float(np.asarray(v).reshape(-1)[0])
    for M in (0.3, 0.6, 0.8, 0.95, 1.1, 1.2):
        h = 0.0 if M < 0.5 else 3000.0; a = float(isa(h)[3]); r = {}
        for al in (0.0, 2.0):
            r[al] = asb.AeroBuildup(airplane=ap, op_point=asb.OperatingPoint(atmosphere=asb.Atmosphere(altitude=h), velocity=M*a, alpha=al), xyz_ref=[xcg, 0, 0]).run()
        cla = (f1(r[2.0]["CL"])-f1(r[0.0]["CL"]))/np.radians(2); cma = (f1(r[2.0]["Cm"])-f1(r[0.0]["Cm"]))/np.radians(2)
        mdl = RevE(P, 1.0 if M >= 0.9 else 0.0); mdl.set_fuel(1.0 if M >= 0.9 else 0.0, 0.6); D = mdl.pitch(M, h)
        rows.append(dict(M=M, asb_CLa=cla, asb_Cma=cma, asb_SM_pct=float(-100*cma/cla), model_CLa=float(D["CLa"]), model_Cma=float(D["Cm_a"]), model_SM_pct=float(100*D["SM"])))
        print({k: round(v, 3) for k, v in rows[-1].items()})
    json.dump(rows, open(os.path.join(ROOT, "analysis", "revE_asb.json"), "w"), indent=1); return rows
if __name__ == "__main__": run()
