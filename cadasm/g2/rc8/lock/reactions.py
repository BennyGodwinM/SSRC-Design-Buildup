"""Brace force, pivot-pin reaction and anchor reaction for the PR 149 load cases (ultimate), leg free body at f=0. N, mm.
usage: SSRC_REV=G2E PYTHONPATH=.:src python3 -m cadasm.g2.rc8.lock.reactions"""
import json, numpy as np
from .. import brace as B
dz = B.design(np.array(json.load(open("cadasm/g2/rc8/brace_design.json"))["x"]))
p1, p2, E, N, D = B.brace_pts(dz, 0.0, -1); A = dz["A"]
u = (N-E)/np.linalg.norm(N-E)       # link 2 direction E->N; force on leg from a compressed brace acts along +u (pushes N away from E)
P, kk = B.P, B.kk; TC = B.TC
arm = float(kk@np.cross((N-P)/1000, u)); print("arm about k (mm)", round(arm*1000, 1), " u", np.round(u, 3))
# skin normal at A (body is a tube about the x axis, centre z~0?) : use outward radial direction from the body axis
c = np.array([0, 0.0, 0.0]); nA = np.array([0, A[1], A[2]]); nA /= np.linalg.norm(nA)
cases = {"V+D (289,0,578)": [289, 0, 578], "V+side out (0,257,578)": [0, 257, 578], "V+side in (0,-257,578)": [0, -257, 578], "spin-up (-289,0,578)": [-289, 0, 578], "V+side+drag (289,257,578)": [289, 257, 578]}
res = {}
for k, Fg in cases.items():
    Fg = np.array(Fg, float); Mg = kk@np.cross((TC-P)/1000, Fg)          # N m, + toward stow
    Fb = -Mg/arm                                                        # brace force (+ compression) needed so the k-moment balances
    Fbv = Fb*u*-1                                                       # force ON the leg is along +u when compressive: balance gives Fb_on_leg = Fb_comp*u; sign handled in Fb
    on_leg = (-Mg/arm)*u                                                # equilibrium about k
    R = -(Fg+on_leg)                                                    # pin reaction on the leg
    onbody = -on_leg                                                    # anchor reaction on the body = minus brace force on leg (brace is a two-force member)
    res[k] = dict(M_k_Nm=round(float(Mg), 1), brace_force_N=round(float(abs(on_leg@u)), 0), brace_sense="tension" if (on_leg@u) < 0 else "compression", pin_reaction_N=round(float(np.linalg.norm(R)), 0), anchor_normal_N=round(float(onbody@nA), 0), anchor_tangent_N=round(float(np.linalg.norm(onbody-(onbody@nA)*nA)), 0))
    print(k, res[k])
json.dump(res, open("cadasm/g2/rc8/lock/reactions.json", "w"), indent=1)
