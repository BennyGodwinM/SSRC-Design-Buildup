"""Figure: folding brace MG-106 positions f = 0 (locked), 0.3, 0.6, 0.9, 1 (stowed) in plan (x-y) and side (x-z) over the stowed hardware sections. mm."""
import os, json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, trimesh
from . import shell as S, brace as B
dz = B.design(np.array(json.load(open(os.path.join(os.path.dirname(__file__), "brace_design.json")))["x"])); Hs = S.hw_meshes("R")
fig, ax = plt.subplots(1, 2, figsize=(13, 6.4)); cols = ["#1f3a93", "#3a6fd8", "#7aa2f7", "#f59e0b", "#d13b3b"]
for k, (a, (i, j, nm)) in enumerate(zip(ax, ((0, 1, "plan (x aft, y outboard)"), (0, 2, "side (x aft, z up)")))):
    for name, m in Hs.items():
        for pl in (m.convex_hull.vertices,):
            from scipy.spatial import ConvexHull
            P2 = pl[:, [i, j]]; h = ConvexHull(P2); a.fill(P2[h.vertices, 0], P2[h.vertices, 1], color="#cfd4dc", alpha=0.6, lw=0)
    for f, c in zip((0, 0.3, 0.6, 0.9, 1.0), cols):
        p1, p2, E, N, D = B.brace_pts(dz, f, -1 if f == 0 else 1); A = dz["A"]; pts = np.array([A, E, N])
        a.plot(pts[:, i], pts[:, j], "-o", color=c, lw=2.2, ms=4, label="f = %.1f  (D = %.0f mm)" % (f, D))
    a.plot(*dz["A"][[i, j]], "ks", ms=7); a.set_aspect("equal"); a.set_title(nm); a.grid(alpha=0.3); a.set_xlabel("x, mm"); a.set_ylabel("y, mm" if j == 1 else "z, mm")
ax[0].legend(loc="lower left", fontsize=8); fig.suptitle("rc8 folding down-lock brace MG-106: anchor A (square), elbow, leg collar through the retract stroke (grey = stowed hardware envelopes)")
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs", "fig_rc8_brace.png"); fig.savefig(out, dpi=130, bbox_inches="tight"); print(out)
