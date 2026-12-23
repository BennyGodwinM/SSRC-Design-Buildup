"""Side and plan sketch of gear_d3 (extended, mid, stowed). python3 -m cadasm.g2.geard3_fig"""
import os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from . import oml3d as O
from .geard3_kin import g, P, We, Ws, kk, Th, rot, Rb
from .gearvar import wing_half_t
x = g.x; r = np.array(g.oml)
fig, ax = plt.subplots(2, 1, figsize=(11, 7.5), gridspec_kw=dict(height_ratios=[1.1, 1]))
ax[0].fill_between(x, -r, r, color="0.85"); ax[0].plot(x, -r, "k", lw=.8)
xw = np.linspace(1.93, 2.4, 40); ax[0].fill_between(xw, -np.array([wing_half_t(v, 0.115) for v in xw]), 0, color="tab:gray", alpha=.5, label="wing root section (y 0.115)")
for f, c in ((0, "tab:green"), (0.5, "tab:orange"), (1, "tab:red")):
    Rf = rot(kk, f*Th); W = P+Rf@(We-P); ax[0].plot([P[0], W[0]], [P[2], W[2]], c=c, lw=3, label=f"leg, {f*100:.0f}% of {np.degrees(Th):.0f} deg swing"); ax[0].add_patch(plt.Circle((W[0], W[2]), .025, fill=False, ec=c))
ax[0].axvspan(1.73, 1.75, color="tab:purple", alpha=.4, label="MG-115 belt band x 1.74")
ax[0].set_xlim(1.4, 2.4); ax[0].set_ylim(-.40, .12); ax[0].set_aspect("equal"); ax[0].legend(fontsize=7, loc="lower left"); ax[0].set_title("gear_d3 side view (x aft, z up, m); pivot x 1.74, leg raked forward 0.07 m, stowed wheel x 2.085 flat between the spars")
ax[1].plot(x, r, "k", lw=.8); ax[1].plot(x, -r, "k", lw=.8)
for f, c in ((0, "tab:green"), (0.5, "tab:orange"), (1, "tab:red")):
    Rf = rot(kk, f*Th); W = P+Rf@(We-P); ax[1].plot([P[0], W[0]], [P[1], W[1]], c=c, lw=3)
ax[1].axvline(2.032, c="k", ls=":"); ax[1].text(2.034, 0.17, "30% spar", fontsize=7)
ax[1].set_xlim(1.4, 2.4); ax[1].set_ylim(0, .3); ax[1].set_aspect("equal"); ax[1].set_title("plan view, right side (y outboard)")
fig.tight_layout(); fig.savefig(os.path.join(O.OUT, "gear_d3", "gear_d3_fig1.png"), dpi=130)
