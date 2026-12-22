"""Refit of the G.2 skin on the agreed basis: growth over the frozen master skin, tank x 0.08 to (face - 0.08), 6.87 L usable after deductions.
Primary = engine at master station, fuselage 2.57 m ('long'); secondary = engine 0.07 m forward, 2.50 m ('fwd'). Writes out/study2.json"""
import os, sys, json
import numpy as np
from scipy.optimize import minimize
from .oml import G2
from . import area as A
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
NEED = 6.87; K = 8
VAR = dict(long=dict(L=2.57, tail_gap=0.72), fwd=dict(L=None, tail_gap=0.72))
def make(var, v):
    kw = dict(VAR[var]); g0 = G2(**kw); gx = np.linspace(0.08, g0.tank_end(), K)
    return G2(growth=(gx, np.asarray(v)), **kw), gx
def dash(g):
    n, _ = A.nose_gear(g); c = A.components(g, n, shift_gear=(-0.07 if g.L < 2.55 else 0.0)); return A.D_screen(c, 1.05, 8000.0, nphi=3)[0]
def fit(var):
    obj = lambda v: dash(make(var, v)[0])
    con = lambda v: make(var, v)[0].fuel()["usable_L"]-NEED
    v0 = np.full(K, 9.0)
    r = minimize(obj, v0, method="SLSQP", bounds=[(0.0, 30.0)]*K, constraints=[dict(type="ineq", fun=con)], options=dict(maxiter=40, ftol=1e-3, eps=0.5))
    return r
if __name__ == "__main__":
    R = {}
    for var in VAR:
        r = fit(var); g, gx = make(var, r.x); gu = None
        # uniform equivalent
        us = np.linspace(2, 20, 19); fu = [make(var, np.full(K, u))[0].fuel()["usable_L"] for u in us]; ueq = float(np.interp(NEED, fu, us))
        R[var] = dict(knots_x=gx.tolist(), growth_mm=r.x.tolist(), ok=bool(r.success), D_N=dash(g), fuel={k: v for k, v in g.fuel().items() if k != "gap"}, uniform_equiv_mm=ueq,
                      D_uniform_N=dash(make(var, np.full(K, ueq))[0]), L=g.L, x_face=g.xf, x_flange=g.xe, tank_end=g.tank_end(), max_r_mm=float(g.oml.max()*1e3), r_end_mm=float(g.oml[-1]*1e3))
        print(var, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in R[var].items() if k not in ("fuel", "knots_x")}, R[var]["fuel"])
    json.dump(R, open(os.path.join(OUT, "study2.json"), "w"), indent=1, default=float)
