"""Dutch roll at the dash with the drag-cut CFD Cn_beta/CY_beta (Euler M1.05, 8 km, beta 3 deg; Sref 0.25, bref 0.6325 -> sim ref x1.3976 for Cn, x1.25 for CY).
CFD tables (CG 1.51/1.55/1.58): Cn_b present 292 mm +0.66/+0.58/+0.52; 235 swept +0.48/+0.42/+0.37; dorsal 0.07 +0.25/+0.17/+0.11; CY_b -1.27/-1.07/-1.20 (dorsal).
At the approach the low-speed Cn_b (sim chain value) is scaled by KLS (1, 1.5, 2) as a sensitivity (the CFD/sim ratio at the dash is about 2.0)."""
import copy, math, sys, numpy as np
from . import vehicle as V
from .revg_fins import _orig
XC = [1.51, 1.55, 1.58]
CFD = {"present 292 mm": ([0.66, 0.58, 0.52], -1.27), "235 swept": ([0.48, 0.42, 0.37], -1.07), "dorsal 0.07": ([0.25, 0.17, 0.11], -1.20)}
RC = 0.25*0.6325/(0.2*0.5656854); RY = 0.25/0.2
state = dict(case=None, klw=1.0, xdash=None)
def load_p(*a, **k):
    db = copy.deepcopy(_orig(*a, **k)); Ms = db["M"]; t = db["tab"]; b = db["b"]
    for key in ("Cy_b", "Cn_b", "Cn_r"): t[key] = [v*0.80 for v in t[key]]; t["Cl_b"] = [v*1.05 for v in t["Cl_b"]]
    if state["case"] is None: return db
    cn, cy = CFD[state["case"]]; x = state["xdash"]; j = int(np.argmin([abs(m-1.05) for m in Ms]))
    cn_t = float(np.interp(x, XC, cn))*RC; cy_t = cy*RY
    xt = t["x_cg"][j]; t["Cy_b"][j] = cy_t; t["Cn_b"][j] = cn_t-cy_t*(x-xt)/b
    for i, m in enumerate(Ms):
        if m < 0.7: t["Cn_b"][i] *= state["klw"]
    return db
def run():
    from .sim import Sim; from .analysis import linearize, modes; from .scenarios import save
    V.load = load_p; out = []
    for case in (None, "present 292 mm", "235 swept", "dorsal 0.07"):
        for klw in ((1.0, 1.5, 2.0) if case else (1.0,)):
            state.update(case=case, klw=klw)
            for pn, M, h, f in (("approach 140 kt", 0.21, 300.0, 0.10), ("climb M0.65 5 km", 0.65, 5000.0, 0.75), ("dash M1.05 8 km CG sim", 1.05, 8000.0, 0.35), ("dash CG1.55", 1.05, 8000.0, 0.35)):
                if klw != 1.0 and M > 0.7: continue
                s = Sim(noise=False); mp = s.veh.mass_props(f*s.veh.fuel_full); state["xdash"] = 1.55 if pn.endswith("1.55") else mp["x_cg"]
                if M > 0.7: V.load = load_p; s = Sim(noise=False)
                A, B, x0, tr = linearize(s, M, h, f); m = modes(A); T = A[np.ix_([1, 3, 5, 6], [1, 3, 5, 6])]
                rho, a = s.env.atm(h); q = 0.5*rho*(M*a)**2; mp = s.veh.mass_props(s.fuel); Sw, bb = s.veh.S, s.veh.b
                ar = (0.07*0.90) if case == "dorsal 0.07" else (0.0586*1.07); cla = 2.5 if M > 0.6 else 3.5; Nd = q*Sw*bb*(0.45*cla*ar/(Sw*bb))/mp["Izz"]; Bd = np.array([[0], [0], [Nd], [0]])
                def zmin(Am):
                    ev = np.linalg.eigvals(Am); pr = [e for e in ev if e.imag > 1e-6]; return float(min(-e.real/abs(e) for e in pr)) if pr else None
                dr = m.get("dr") or {}
                row = dict(case=case or "sim chain up-only x0.80", klw=klw, point=pn, xcg=mp["x_cg"], Cn_b_tab=None, dr_zeta=dr.get("zeta"), dr_wn=dr.get("wn"), zeta_r01=zmin(T-Bd@np.array([[0, 0, 0.1, 0]])), zeta_r01_p04=zmin(T-Bd@np.array([[0, -0.4, 0.1, 0]])))
                out.append(row); print(row["case"], klw, pn, {k: (round(float(v), 3) if isinstance(v, (float, np.floating)) else v) for k, v in row.items() if k in ("xcg", "dr_zeta", "dr_wn", "zeta_r01", "zeta_r01_p04")}, flush=True)
    save("revg_fin_cfd", out)
if __name__ == "__main__": run()
