"""rc6 yaw damping: rudder on the 235 mm up fins vs ELEVON DIFFERENTIAL (no rudder), linear 4-state lateral model [v p r phi] from the sim linearisation.
Cn_beta at the dash = drag-cut CFD for the 235 mm straight fin (M1.05, 8 km, CG 1.51/1.55/1.58: +0.48/+0.41/+0.36 per rad, CY_beta -1.16, CFD reference S 0.25 m2, b 0.6325 m); low speed = sim chain Cn_b x KLS (1 / 1.5 / 2 sensitivity).
Elevon-differential input = (B[:,1]-B[:,2])/2 (sim aero, signs as in the sim); control law d = -(Kr r + Kp p)."""
import math, numpy as np, json
from . import revg_fin_cfd as RF
RF.CFD["235 straight"] = ([0.48, 0.41, 0.36], -1.16)
from . import vehicle as V
def zmin(Am):
    ev = np.linalg.eigvals(Am); pr = [e for e in ev if e.imag > 1e-6]
    if not pr: return None, None
    e = min(pr, key=lambda e: -e.real/abs(e)); return float(-e.real/abs(e)), float(abs(e))
def run():
    from .sim import Sim; from .analysis import linearize, modes; from .scenarios import save
    V.load = RF.load_p; out = []
    for klw in (1.0, 1.5, 2.0):
        RF.state.update(case="235 straight", klw=klw)
        for pn, M, h, f, xd in (("approach 140 kt", 0.21, 300.0, 0.10, None), ("climb M0.65 5 km", 0.65, 5000.0, 0.75, None), ("dash M1.05 CG1.51", 1.05, 8000.0, 0.35, 1.51), ("dash M1.05 CG1.55", 1.05, 8000.0, 0.35, 1.55), ("dash M1.05 CG1.58", 1.05, 8000.0, 0.35, 1.58)):
            if klw != 1.0 and M > 0.7: continue
            RF.state["xdash"] = 1.55; s = Sim(noise=False); mp = s.veh.mass_props(f*s.veh.fuel_full); RF.state["xdash"] = xd if xd else mp["x_cg"]
            V.load = RF.load_p; s = Sim(noise=False)
            A, B, x0, tr = linearize(s, M, h, f); T = A[np.ix_([1, 3, 5, 6], [1, 3, 5, 6])]; rho, a = s.env.atm(h); q = 0.5*rho*(M*a)**2; mp = s.veh.mass_props(s.fuel); Sw, bb, Izz = s.veh.S, s.veh.b, mp["Izz"]
            cla = 2.5 if M > 0.6 else 3.5; Nd = q*Sw*bb*(0.45*cla*0.0586*1.07/(Sw*bb))/Izz; Bd = np.array([[0.0], [0.0], [Nd], [0.0]])
            Bdiff = ((B[:, 1]-B[:, 2])/2.0)[[1, 3, 5, 6]].reshape(4, 1)       # per rad of differential elevon
            row = dict(klw=klw, point=pn, xcg=float(RF.state["xdash"]), q_kPa=q/1e3, open=zmin(T), Cn_dr_Nd=Nd, Lda=float(Bdiff[1, 0]), Nda=float(Bdiff[2, 0]), Yda=float(Bdiff[0, 0]))
            row["rudder_r0.1"] = zmin(T-Bd@np.array([[0, 0, 0.1, 0]])); row["rudder_r0.1_p-0.4"] = zmin(T-Bd@np.array([[0, -0.4, 0.1, 0]]))
            best = None; grid = []
            for Kr in (0.0, 0.05, 0.1, 0.2, 0.4, 0.8, 1.2, 1.6, 2.4):
                for Kp in (-1.0, -0.5, -0.25, 0.0, 0.25, 0.5, 1.0, 2.0):
                    z = zmin(T-Bdiff@np.array([[0, Kp, Kr, 0]]))
                    if z[0] is None or np.linalg.eigvals(T-Bdiff@np.array([[0, Kp, Kr, 0]])).real.max() > 0.02: continue
                    grid.append((Kr, Kp, z[0], z[1]))
            row["elevon_Kp0_by_Kr"] = {str(g[0]): round(g[2], 3) for g in grid if g[1] == 0.0}
            gb = max(grid, key=lambda g: g[2]); row["elevon_best"] = dict(Kr=gb[0], Kp=gb[1], zeta=gb[2], wn=gb[3]); row["elevon_r0.1"] = zmin(T-Bdiff@np.array([[0, 0, 0.1, 0]]))
            # all closed-loop poles stable for the best gains?
            row["elevon_best_maxRe"] = float(np.linalg.eigvals(T-Bdiff@np.array([[0, gb[1], gb[0], 0]])).real.max())
            out.append(row); print(klw, pn, "xcg %.3f q %.1f" % (row["xcg"], row["q_kPa"]), "open", [round(x, 3) for x in row["open"]], "rud r.1", [round(x, 2) for x in row["rudder_r0.1"]], "rud+p", [round(x, 2) for x in row["rudder_r0.1_p-0.4"]], "elevon r.1", row["elevon_r0.1"][0] and round(row["elevon_r0.1"][0], 3), "best", row["elevon_best"], "Lda %.1f Nda %.2f" % (row["Lda"], row["Nda"]), flush=True)
    save("rc6_yaw", out)
if __name__ == "__main__": run()
