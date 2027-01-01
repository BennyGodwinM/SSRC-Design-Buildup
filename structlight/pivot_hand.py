"""Hand analysis of the gear pivot saddle at x 1.74 m (parametric). python3 structlight/pivot_hand.py
Ultimate loads (structure 10.16): Fz 578 N, Fx 289 N, Fy 258 N, pitch couple My 127 N.m, roll couple Mx 77 N.m. Pedestal standoff 8 mm (REPORT_PIVOT.md, fff74a2)."""
import numpy as np, json, os
def run(sx=0.060, sa=0.050, stand=0.008, t_sk=0.375e-3, tau_bond=22e6*0.35, peel_bond=8e6*0.35, S_sk=90e6*0.55, band_t=0.8e-3, band_w=0.020, R=0.0966):
    Fz, Fx, Fy, My, Mx = 578., 289., 258., 127., 77.
    A = sx*sa; # rectangle polygon perimeter points
    n = 400; xs = np.linspace(-sx/2, sx/2, n); ys = np.linspace(-sa/2, sa/2, n)
    per = [(x, s*sa/2) for x in xs for s in (-1, 1)]; per += [(s*sx/2, y) for y in ys for s in (-1, 1)]
    ds = (2*sx+2*sa)/len(per); Jl = sum((x*x+y*y)*ds for x, y in per); rmax = np.hypot(sx/2, sa/2)
    J = A*(sx**2+sa**2)/12                                   # polar moment of the bonded area
    # my about the surface normal (flank normal = y): in-plane twist of saddle; the pedestal offset adds Fx*stand and Fz*stand as in-plane moments? No: they are about tangent axes (peel)
    tau_twist = My*rmax/J; tau_V = np.hypot(Fz, Fx)/A
    tau_tot = tau_twist+tau_V                                # conservative direct sum at the corner
    # peel: roll couple Mx about the x axis (tangent): normal stress from the saddle bending, plus side load Fy and moments Fx*stand, Fz*stand about tangent axes
    M_peel = np.hypot(Mx, Fz*stand)                          # about tangent axes in the surface (roll + vertical force offset)
    I_x = sx*sa**3/12; sig_peel = M_peel*(sa/2)/I_x + Fy/A + 0*Fx*stand
    # edge line load carried into the 0.375 mm skin by the twist couple
    q_edge = My*rmax/Jl; t_req = q_edge/S_sk; plies_req = np.ceil(max(t_req-t_sk, 0)/0.125e-3)
    return dict(sx=sx, sa=sa, tau_bond_MPa=tau_tot/1e6, MS_bond_shear=tau_bond/tau_tot-1, peel_MPa=sig_peel/1e6, MS_peel=peel_bond/sig_peel-1,
                q_edge_N_per_mm=q_edge/1e3, skin_shear_MPa=q_edge/t_sk/1e6, MS_skin_shear=S_sk/(q_edge/t_sk)-1, t_skin_req_mm=t_req*1e3, extra_plies_req=float(plies_req))
if __name__ == "__main__":
    out = {f"{int(sx*1e3)}x{int(sa*1e3)}": run(sx, sa) for sx, sa in ((0.06, 0.05), (0.10, 0.08), (0.12, 0.10), (0.15, 0.12))}
    for k, v in out.items(): print(k, {a: round(b, 2) for a, b in v.items() if isinstance(b, float)})
    json.dump(out, open("structlight/out/pivot_hand.json", "w"), indent=1)
