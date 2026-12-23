"""Side and plan sketch of gear_d2 (extended, mid, stowed). python3 -m cadasm.g2.geard2_fig"""
import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from . import oml3d as O
from .geard2_kin import *   # reruns the kinematics (cheap), gives P, We, Rr, kk, Th, phi, ls, ae, rot
from .geard2 import build_side, P as PP
Rj = json.load(open(os.path.join(os.path.dirname(O.OUT), "study2.json")))["long"]
X, yz, a, b = build_side(g, 1)[1:]
fig, ax = plt.subplots(2, 1, figsize=(11, 7.5), gridspec_kw=dict(height_ratios=[1.1, 1]))
x = g.x; r = np.array(g.oml)
ax[0].fill_between(x, -r, r, color="0.85"); ax[0].plot(x, -r, "k", lw=.8)
ax[0].fill_between(X, yz[:, 1]-b, yz[:, 1], color="tab:blue", alpha=.4, label="cover + root bulge (below skin)")
for f, c in ((0, "tab:green"), (0.5, "tab:orange"), (1, "tab:red")):
    Rf = rot(kk, f*Th); W = P+Rf@(We-P); ax[0].plot([P[0], W[0]], [P[2], W[2]], c=c, lw=3, label=f"leg, {f*100:.0f}% of {np.degrees(Th):.0f} deg swing"); ax[0].add_patch(plt.Circle((W[0], W[2]), .025, fill=False, ec=c))
ax[0].set_xlim(1.4, 2.4); ax[0].set_ylim(-.40, .12); ax[0].set_aspect("equal"); ax[0].legend(fontsize=7, loc="lower left"); ax[0].set_title("gear_d2 side view (x aft, z up, m); wheel shown as 50 mm circle (stowed: flat, seen edge-on)")
ax[1].plot(x, r, "k", lw=.8); ax[1].plot(x, -r, "k", lw=.8)
ax[1].fill_between(X, yz[:, 0]-a, yz[:, 0]+a, color="tab:blue", alpha=.4)
for f, c in ((0, "tab:green"), (0.5, "tab:orange"), (1, "tab:red")):
    Rf = rot(kk, f*Th); W = P+Rf@(We-P); ax[1].plot([P[0], W[0]], [P[1], W[1]], c=c, lw=3)
ax[1].axvline(2.032, c="k", ls=":"); ax[1].text(2.034, 0.17, "30% spar", fontsize=7)
ax[1].set_xlim(1.4, 2.4); ax[1].set_ylim(0, .3); ax[1].set_aspect("equal"); ax[1].set_title("plan view, right side (y outboard)")
fig.tight_layout(); fig.savefig(os.path.join(O.OUT, "gear_d2", "gear_d2_fig1.png"), dpi=130)
