"""Fuselage area-rule / packaging optimisation: minimise thrust-normalised drag at M1.10 and M1.20 subject to packaging, boattail and volume constraints."""
import copy, json, numpy as np
from scipy.optimize import minimize
from .design import Design, load
from .aero import Aero
from .mass import summary

KNOTS = [0.0, 0.03, 0.10, 0.20, 0.35, 0.50, 0.62, 0.72, 0.82, 0.92, 1.0]
V_FREE_MIN = 0.0165     # m3: fuel 5.5 L x1.25 + avionics 3 L + gear bay 3 L + servos/plumbing 2 L (usable 80 %)

def build(p, L, r):
    q = copy.deepcopy(p); q["fuselage"]["length"] = float(L); q["fuselage"]["nose_x"] = KNOTS; q["fuselage"]["nose_r"] = [float(v) for v in r]
    return q

def evaluate(p, Ms=(1.10, 1.20)):
    d = Design(p); A = Aero(d); W = p["mission"]["mtow_kg"]*9.81*0.85
    obj = 0.0
    for M in Ms:
        D, c, q, CL = A.drag(M, W); T = d.engine.perf(M, A.h, install=p["engine"]["install_loss"])[0]*d.n_eng
        obj += D/T
    return obj/len(Ms), d, A

def constraints(p, L, r):
    d = Design(build(p, L, r)); x = d.x; rr = d.r; xe = d.x_eng_face
    c = [d.free_volume()*0.8 - V_FREE_MIN]
    sl = np.gradient(rr, x)
    c.append(np.tan(np.radians(9)) + sl[x > xe+0.3*d.engine.length].min())     # boattail <= 9 deg
    c.append(np.tan(np.radians(12)) - sl.max())                                 # nose/cowl growth <= 12 deg
    c.append(0.003 - abs(rr[-1]-(d.r_jet+0.006)))
    return np.array(c)

def run(p, L, r0=None, verbose=False):
    d0 = Design(build(p, L, np.full(len(KNOTS), 0.1)))
    if r0 is None:
        xk = np.array(KNOTS)*L
        r0 = np.interp(xk, d0.x, d0.duct_radius()+0.03); r0 = np.maximum(r0, 0.07)
        r0[xk > d0.x_eng_face] = d0.r_eng_casing+0.02; r0[-1] = d0.r_jet+0.004; r0[0] = 0.06
    f = lambda r: evaluate(build(p, L, r))[0]
    cons = [{'type': 'ineq', 'fun': lambda r, i=i: constraints(p, L, r)[i]} for i in range(4)]
    res = minimize(f, r0, method='SLSQP', constraints=cons, bounds=[(0.045, 0.2)]*len(KNOTS), options=dict(maxiter=60, ftol=1e-7))
    return res

if __name__ == "__main__":
    p = load(); best = None
    for L in (2.8, 3.2, 3.6):
        res = run(p, L)
        c = constraints(p, L, res.x)
        q = build(p, L, res.x); d = Design(q); m = summary(d)
        print("L=%.2f  obj(D/T)=%.4f  cons_min=%.4f  r=%s  mass=%.2f kg" % (L, res.fun, c.min(), np.round(res.x, 3), m["mass"]))
        if c.min() > -2e-3 and (best is None or res.fun < best[0]): best = (res.fun, L, res.x)
    if best:
        q = build(p, best[1], best[2]); json.dump(q, open("params/ssrc1.json", "w"), indent=1)
        print("wrote best L=", best[1])
